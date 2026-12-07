"""Exercise the documented application contract, without implementing Streamlit."""
from pathlib import Path
import os
import re
import unittest
import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class ApplicationContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tensorflow as tf
        tf.config.threading.set_intra_op_parallelism_threads(1)
        tf.config.threading.set_inter_op_parallelism_threads(1)
        tf.config.experimental.enable_op_determinism()
        source = (ROOT / 'docs/STREAMLIT_INTEGRATION_CONTRACT.md').read_text(encoding='utf-8')
        blocks = re.findall(r'```python\n(.*?)```', source, re.S)
        assert len(blocks) == 1
        cls.scope = {}
        previous = Path.cwd()
        try:
            os.chdir(ROOT)
            exec(compile(blocks[0], 'documented inference example', 'exec'), cls.scope)
        finally:
            os.chdir(previous)

    def test_documented_inference_output(self):
        outputs = self.scope['predict_machine'](self.scope['example'])
        self.assertEqual([o['model'] for o in outputs], ['random_forest', 'svm', 'mlp'])
        for output in outputs:
            self.assertEqual(set(output), {'model', 'raw_score', 'score_type', 'threshold', 'predicted_class', 'display_label'})
            self.assertEqual(output['predicted_class'], int(output['raw_score'] >= output['threshold']))
            self.assertEqual(output['display_label'], 'Machine Failure' if output['predicted_class'] else 'Normal Operation')

    def test_invalid_raw_inputs_rejected(self):
        example = self.scope['example']
        invalid = [{**example, 'Type': 'UNKNOWN'}, {**example, 'UDI': 1},
                   {k: v for k, v in example.items() if k != 'Type'}]
        for value in [np.nan, np.inf, True, '300', None, -1, 0]:
            invalid.append({**example, 'Air temperature [K]': value})
        invalid.append({**example, 'Tool wear [min]': -1})
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    self.scope['predict_machine'](raw)

    def test_saved_ml_configuration_and_data_quality(self):
        m = self.scope['metadata']
        for name in ['random_forest', 'svm']:
            model = self.scope['models'][name]
            self.assertEqual(model.class_weight, 'balanced')
            self.assertEqual(model.random_state, 42)
            for parameter, expected in m['models'][name]['parameters'].items():
                self.assertEqual(model.get_params()[parameter], expected)
        self.assertEqual(self.scope['models']['svm'].kernel, 'rbf')
        self.assertTrue(self.scope['models']['svm'].probability)
        raw = pd.read_csv(ROOT / 'data/raw/ai4i2020.csv')
        self.assertEqual(raw.shape, (10000, 14))
        self.assertEqual(int(raw.isna().sum().sum()), 0)
        self.assertEqual(int(raw.duplicated().sum()), 0)
        self.assertEqual(raw['Machine failure'].value_counts().to_dict(), {0: 9661, 1: 339})


if __name__ == '__main__':
    unittest.main()
