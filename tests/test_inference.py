"""Application inference boundaries and graceful degradation with real artifacts."""
from dataclasses import replace
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import Mock
import numpy as np
import pandas as pd
from app_src.artifacts import load_artifacts, load_metrics, threshold
from app_src.config import ROOT, DEFAULTS, RAW_FEATURES, PATHS
from app_src.inference import predict
from app_src.validation import validate_input


class InferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tensorflow as tf
        tf.config.threading.set_intra_op_parallelism_threads(1)
        tf.config.threading.set_inter_op_parallelism_threads(1)
        cls.bundle = load_artifacts()

    def test_all_real_models_load(self):
        self.assertEqual(set(self.bundle.models), {'random_forest', 'svm', 'mlp'})
        self.assertFalse(self.bundle.errors)
        self.assertEqual(load_metrics().shape, (3, 14))

    def test_strict_raw_validation(self):
        variants = [{**DEFAULTS, 'Type': 'X'}, {**DEFAULTS, 'UDI': 3}, {'Type': 'M'}]
        for invalid in [True, np.bool_(False), np.nan, np.inf, -1, 0, None, '300']:
            variants.append({**DEFAULTS, RAW_FEATURES[1]: invalid})
        variants.append({**DEFAULTS, 'Tool wear [min]': -1})
        for raw in variants:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_input(raw)

    def test_extrapolation_is_warning_not_rejection(self):
        results, warnings, errors = predict({**DEFAULTS, 'Torque [Nm]': 100.0}, self.bundle)
        self.assertEqual(len(results), 3)
        self.assertTrue(warnings)
        self.assertFalse(errors)

    def test_exactly_one_transform_and_dynamic_thresholds(self):
        spy = Mock(wraps=self.bundle.preprocessor)
        bundle = replace(self.bundle, preprocessor=spy)
        results, _, _ = predict(DEFAULTS, bundle)
        self.assertEqual(spy.transform.call_count, 1)
        self.assertEqual(list(spy.transform.call_args.args[0].columns), RAW_FEATURES)
        for row in results:
            self.assertEqual(row['threshold'], threshold(bundle.metadata, row['model']))
            self.assertEqual(row['predicted_class'], int(row['raw_score'] >= row['threshold']))
        metadata = {**bundle.metadata, 'models': {**bundle.metadata['models'], 'random_forest': {'threshold': 0.0}}}
        changed, _, _ = predict(DEFAULTS, replace(bundle, metadata=metadata))
        self.assertEqual(changed[0]['threshold'], 0.0)
        self.assertEqual(changed[0]['predicted_class'], 1)

    def test_invalid_scores_and_shape_are_not_normal_fallback(self):
        for value in [np.nan, np.inf, -0.1, 1.1]:
            model = Mock(classes_=np.array([0, 1]))
            model.predict_proba.return_value = np.array([[0.0, value]])
            results, _, errors = predict(DEFAULTS, replace(self.bundle, models={'random_forest': model}))
            self.assertEqual(results, [])
            self.assertIn('random_forest', errors)
        model.predict_proba.return_value = np.array([0.1, 0.9])
        self.assertFalse(predict(DEFAULTS, replace(self.bundle, models={'random_forest': model}))[0])

    def test_wrong_preprocessor_schema_blocks_inference(self):
        preprocessor = Mock()
        preprocessor.get_feature_names_out.return_value = ['wrong']
        with self.assertRaises(ValueError):
            predict(DEFAULTS, replace(self.bundle, preprocessor=preprocessor))
        preprocessor.get_feature_names_out.return_value = self.bundle.preprocessor.get_feature_names_out()
        preprocessor.transform.return_value = np.zeros((1, 7))
        with self.assertRaises(ValueError):
            predict(DEFAULTS, replace(self.bundle, preprocessor=preprocessor))

    def test_missing_or_corrupt_artifacts(self):
        for kind in ['mlp', 'preprocessor', 'random_forest']:
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as folder:
                path = Path(folder)
                shutil.copytree(ROOT / 'models', path / 'models')
                (path / 'results').mkdir()
                for name in ['metadata.json', 'feature_names.json']:
                    shutil.copyfile(ROOT / 'results' / name, path / 'results' / name)
                (path / PATHS[kind]).unlink()
                bundle = load_artifacts(path)
                if kind == 'preprocessor':
                    self.assertIsNone(bundle.preprocessor)
                    with self.assertRaises(ValueError):
                        predict(DEFAULTS, bundle)
                else:
                    self.assertNotIn(kind, bundle.models)
                    results, _, errors = predict(DEFAULTS, bundle)
                    self.assertEqual(len(results), 2)
                    self.assertIn(kind, errors)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            shutil.copytree(ROOT / 'models', path / 'models')
            shutil.copytree(ROOT / 'results', path / 'results')
            (path / PATHS['svm']).write_bytes(b'corrupt fixture')
            self.assertIn('svm', load_artifacts(path).errors)

    def test_real_model_disagreement(self):
        metadata = self.bundle.metadata
        raw = pd.read_csv(ROOT / 'data/raw/ai4i2020.csv').set_index('UDI').loc[metadata['split_udi']['test'], RAW_FEATURES]
        X = np.load(ROOT / 'data/processed/dataset_splits.npz')['X_test']
        decisions = []
        for name, model in self.bundle.models.items():
            scores = model(X, training=False).numpy().ravel() if name == 'mlp' else model.predict_proba(X)[:, 1]
            decisions.append(scores >= threshold(metadata, name))
        index = np.flatnonzero(np.any(np.array(decisions) != decisions[0], axis=0))[0]
        results, _, errors = predict(raw.iloc[index].to_dict(), self.bundle)
        self.assertFalse(errors)
        self.assertEqual(len({row['predicted_class'] for row in results}), 2)


if __name__ == '__main__':
    unittest.main()
