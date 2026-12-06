"""Integration checks for the delivered DL model and its shared ML/data contract.

Run with: python -m unittest discover -s tests -v
These tests load artifacts; they do not retrain the three experimental architectures.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import unittest

os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import joblib
import nbformat
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight

ROOT = Path(__file__).resolve().parents[1]


class DeepLearningIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tf.config.threading.set_intra_op_parallelism_threads(1)
        tf.config.threading.set_inter_op_parallelism_threads(1)
        tf.config.experimental.enable_op_determinism()
        cls.metadata = json.loads((ROOT / 'results/metadata.json').read_text(encoding='utf-8'))
        cls.names = json.loads((ROOT / 'results/feature_names.json').read_text(encoding='utf-8'))
        cls.data = np.load(ROOT / 'data/processed/dataset_splits.npz', allow_pickle=False)
        cls.raw = pd.read_csv(ROOT / 'data/raw/ai4i2020.csv')
        cls.preprocessor = joblib.load(ROOT / 'models/preprocessor.joblib')
        cls.models = {name: joblib.load(ROOT / f'models/{name}.joblib') for name in ['random_forest', 'svm']}
        cls.models['mlp'] = tf.keras.models.load_model(ROOT / 'models/best_mlp_model.keras')
        cls.comparison = pd.read_csv(ROOT / 'results/ml_vs_dl_comparison.csv').set_index('model')
        cls.val_scores = {name: cls.score(name, cls.data['X_val']) for name in cls.models}
        cls.test_scores = {name: cls.score(name, cls.data['X_test']) for name in cls.models}

    @classmethod
    def score(cls, name, X):
        if name == 'mlp':
            return cls.models[name](X, training=False).numpy().ravel()
        return cls.models[name].predict_proba(X)[:, 1]

    def test_notebook_schema_syntax_and_complete_execution(self):
        for path in sorted((ROOT / 'notebooks').glob('*.ipynb')):
            with self.subTest(notebook=path.name):
                nb = nbformat.read(path, as_version=4)
                nbformat.validate(nb)
                for cell in nb.cells:
                    if cell.cell_type == 'code':
                        compile(cell.source, path.name, 'exec')
                        self.assertIsNotNone(cell.execution_count)
                        self.assertFalse(any(o.output_type == 'error' for o in cell.outputs))
        nb = nbformat.read(ROOT / 'notebooks/04_deep_learning.ipynb', as_version=4)
        code = '\n'.join(c.source for c in nb.cells if c.cell_type == 'code')
        self.assertIsNone(re.search(r'(?<![A-Za-z0-9])[A-Za-z]:[\\/]', code))
        self.assertNotIn('fit_transform', code)
        self.assertNotIn('StandardScaler(', code)

    def test_input_hashes_and_original_csv(self):
        for path, expected in self.metadata['deep_learning']['input_artifact_sha256'].items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected)
        self.assertEqual(hashlib.sha256((ROOT / 'data/raw/ai4i2020.csv').read_bytes()).hexdigest(), self.metadata['dataset']['sha256'])
        self.assertEqual(hashlib.sha256((ROOT / 'models/best_mlp_model.keras').read_bytes()).hexdigest(), self.metadata['models']['mlp']['model_sha256'])

    def test_split_membership_labels_and_dense_schema(self):
        y = self.raw['Machine failure']
        train, rest = train_test_split(np.arange(len(y)), test_size=.30, stratify=y, random_state=42)
        val, test = train_test_split(rest, test_size=.50, stratify=y.iloc[rest], random_state=42)
        seen = set()
        for split, idx in zip(['train', 'val', 'test'], [train, val, test]):
            with self.subTest(split=split):
                ids = self.raw.iloc[idx]['UDI'].tolist()
                self.assertEqual(ids, self.metadata['split_udi'][split])
                self.assertFalse(seen.intersection(ids))
                seen.update(ids)
                X = self.data['X_' + split]
                self.assertEqual(X.shape, (len(idx), 8))
                self.assertEqual(X.dtype, np.float32)
                self.assertTrue(np.isfinite(X).all())
                np.testing.assert_array_equal(self.data['y_' + split], y.iloc[idx])
                np.testing.assert_array_equal(X, self.preprocessor.transform(self.raw.iloc[idx][self.names['original_input_features']]).astype(np.float32))
        self.assertEqual(seen, set(self.raw.UDI))

    def test_training_only_preprocessing_and_weights(self):
        expected = ['Type', 'Air temperature [K]', 'Process temperature [K]', 'Rotational speed [rpm]', 'Torque [Nm]', 'Tool wear [min]']
        self.assertEqual(list(self.preprocessor.feature_names_in_), expected)
        self.assertEqual(self.names, self.metadata['feature_names'])
        self.assertEqual(self.names['transformed_features'], list(self.preprocessor.get_feature_names_out()))
        self.assertEqual(self.preprocessor.named_transformers_['type'].categories_[0].tolist(), ['L', 'M', 'H'])
        train = self.raw.set_index('UDI').loc[self.metadata['split_udi']['train'], expected[1:]]
        scaler = self.preprocessor.named_transformers_['numeric']
        self.assertEqual(scaler.n_samples_seen_, 7000)
        np.testing.assert_allclose(scaler.mean_, train.mean())
        np.testing.assert_allclose(scaler.var_, train.var(ddof=0))
        weights = compute_class_weight('balanced', classes=np.array([0, 1]), y=self.data['y_train'])
        np.testing.assert_allclose(weights, [self.metadata['deep_learning']['class_weights'][str(i)] for i in [0, 1]])

    def test_architecture_selection_and_preserved_layers(self):
        rows = self.metadata['deep_learning']['architectures']
        self.assertEqual([r['architecture'] for r in rows], ['MLP_V1', 'MLP_V2', 'MLP_V3'])
        winner = max(rows, key=lambda r: (r['validation_ap'], r['validation_f1_at_05'], r['validation_recall_at_05'], -r['order']))
        self.assertEqual(winner['architecture'], self.metadata['models']['mlp']['architecture'])
        model = self.models['mlp']
        expected = {'MLP_V1': ([32, 16, 1], .2), 'MLP_V2': ([64, 32, 1], .3), 'MLP_V3': ([32, 16, 8, 1], .3)}
        units, dropout = expected[winner['architecture']]
        self.assertEqual([l.units for l in model.layers if isinstance(l, tf.keras.layers.Dense)], units)
        self.assertEqual([l.rate for l in model.layers if isinstance(l, tf.keras.layers.Dropout)], [dropout])
        self.assertEqual(model.input_shape, (None, 8))
        self.assertEqual(model.output_shape, (None, 1))
        self.assertEqual(model.layers[-1].activation.__name__, 'sigmoid')
        self.assertIsInstance(model.optimizer, tf.keras.optimizers.Adam)
        self.assertEqual(model.loss, 'binary_crossentropy')
        self.assertAlmostEqual(winner['validation_ap'], average_precision_score(self.data['y_val'], self.val_scores['mlp']))

    def test_thresholds_are_validation_optima_for_frozen_models(self):
        y = self.data['y_val']
        for name, scores in self.val_scores.items():
            with self.subTest(model=name):
                # Independent exhaustive score-cutoff check, not the notebook's vectorized PR code.
                options = []
                for threshold in np.unique(scores):
                    predicted = scores >= threshold
                    recall = recall_score(y, predicted)
                    if recall >= .80:
                        options.append((f1_score(y, predicted), recall,
                            precision_score(y, predicted, zero_division=0), float(threshold)))
                chosen = max(options)[-1]
                self.assertEqual(chosen, self.metadata['deep_learning']['thresholds'][name]['threshold'])
                self.assertAlmostEqual(chosen, self.comparison.loc[name, 'threshold'])
                self.assertEqual(chosen, self.metadata['models'][name]['threshold'])

    def test_metrics_recalculated_from_saved_artifacts(self):
        expected_columns = ['model', 'split', 'threshold', 'accuracy', 'precision', 'recall', 'f1', 'roc_auc', 'pr_auc', 'tn', 'fp', 'fn', 'tp', 'training_seconds']
        self.assertEqual(['model', *self.comparison.columns], expected_columns)
        self.assertEqual(set(self.comparison.index), {'random_forest', 'svm', 'mlp'})
        y = self.data['y_test']
        for name, scores in self.test_scores.items():
            with self.subTest(model=name):
                self.assertEqual(scores.shape, (1500,))
                self.assertTrue(np.isfinite(scores).all() and ((scores >= 0) & (scores <= 1)).all())
                row = self.comparison.loc[name]
                pred = scores >= self.metadata['models'][name]['threshold']
                values = dict(zip(['tn', 'fp', 'fn', 'tp'], confusion_matrix(y, pred, labels=[0, 1]).ravel()))
                values.update(accuracy=accuracy_score(y, pred), precision=precision_score(y, pred),
                    recall=recall_score(y, pred), f1=f1_score(y, pred), roc_auc=roc_auc_score(y, scores),
                    pr_auc=average_precision_score(y, scores))
                for metric, value in values.items():
                    self.assertAlmostEqual(row[metric], value, places=12)
                self.assertEqual(row['split'], 'test')

    def test_ml_results_unchanged(self):
        baseline = pd.read_csv(ROOT / 'results/ml_metrics.csv').set_index('model')
        columns = ['threshold', 'accuracy', 'precision', 'recall', 'f1', 'roc_auc', 'pr_auc', 'tn', 'fp', 'fn', 'tp', 'training_seconds']
        np.testing.assert_allclose(self.comparison.loc[baseline.index, columns], baseline[columns], rtol=1e-12, atol=1e-12)

    def test_raw_observation_inference_contract(self):
        first_udi = self.metadata['split_udi']['test'][0]
        raw = self.raw.loc[self.raw.UDI == first_udi, self.names['original_input_features']]
        transformed = self.preprocessor.transform(raw).astype(np.float32)
        for name in self.models:
            np.testing.assert_allclose(self.score(name, transformed), self.test_scores[name][:1], rtol=1e-6, atol=1e-7)

    def test_training_reproducibility_probe(self):
        predictions = []
        for repeat in range(2):
            tf.keras.utils.set_random_seed(42)
            model = tf.keras.Sequential([tf.keras.layers.Input((8,)), tf.keras.layers.Dense(32, activation='relu'),
                tf.keras.layers.Dropout(.2), tf.keras.layers.Dense(16, activation='relu'), tf.keras.layers.Dense(1, activation='sigmoid')])
            model.compile(optimizer='adam', loss='binary_crossentropy')
            options = tf.data.Options()
            options.threading.private_threadpool_size = 1
            dataset = tf.data.Dataset.from_tensor_slices((self.data['X_train'][:128], self.data['y_train'][:128]))
            dataset = dataset.shuffle(128, seed=42).batch(32).with_options(options)
            model.fit(dataset, epochs=2, shuffle=False, verbose=0)
            predictions.append(model(self.data['X_val'][:16], training=False).numpy())
        np.testing.assert_array_equal(*predictions)

    def test_figures_and_documentation_links(self):
        from PIL import Image
        for filename in ['13_dl_training_curves.png', '14_dl_confusion_matrix.png', '15_ml_dl_curves.png', '16_ml_dl_comparison.png']:
            with Image.open(ROOT / 'results/figures' / filename) as image:
                self.assertGreaterEqual(min(image.info['dpi']), 150)
                image.verify()
        for filename in ['README.md', 'README_DL.md', 'results/DEEP_LEARNING_INTEGRATION_REPORT.md']:
            path = ROOT / filename
            text = path.read_text(encoding='utf-8')
            for target in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text):
                if not target.startswith(('https://', 'http://')):
                    self.assertTrue((path.parent / target).is_file(), target)


if __name__ == '__main__':
    unittest.main()
