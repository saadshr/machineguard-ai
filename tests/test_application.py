"""Actual Streamlit AppTest flows; browser rendering is tested separately."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from app_src.config import ROOT, DEFAULTS
from app_src.artifacts import Artifacts, cached_artifacts


class ApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tensorflow as tf
        tf.config.threading.set_intra_op_parallelism_threads(1)
        tf.config.threading.set_inter_op_parallelism_threads(1)

    def start(self, page=None):
        app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=90).run()
        if page:
            app.switch_page(page).run()
        self.assertFalse(app.exception)
        return app

    def test_all_pages_and_historical_kpis(self):
        app = self.start()
        self.assertEqual([m.value for m in app.metric], ['3.39%'])
        self.assertTrue(any('339 failures' in m.value for m in app.markdown))
        for page in ['pages/2_Predict_Machine_Failure.py', 'pages/3_Model_Performance.py', 'pages/4_About_Project.py']:
            app.switch_page(page).run()
            self.assertFalse(app.exception)

    def test_prediction_validation_and_reset(self):
        app = self.start('pages/2_Predict_Machine_Failure.py')
        self.assertEqual(len(app.number_input), 5)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 3)
        self.assertIn('prediction', app.session_state)
        app.number_input[0].set_value(0.0)
        app.button[0].click().run()
        self.assertTrue(any('must be positive' in e.value for e in app.error))
        self.assertNotIn('prediction', app.session_state)
        app.button[1].click().run()
        self.assertEqual(app.number_input[0].value, DEFAULTS['Air temperature [K]'])

    def test_extrapolation_feedback(self):
        app = self.start('pages/2_Predict_Machine_Failure.py')
        next(x for x in app.number_input if x.label == 'Torque [Nm]').set_value(100.0)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any('extrapolating' in w.value for w in app.warning))

    def test_unavailable_shared_and_partial_model_states(self):
        self.start()  # Import view modules before patching.
        with patch('app_src.views.cached_artifacts', return_value=Artifacts(errors={'shared': 'Fixture preprocessing unavailable'})):
            app = self.start('pages/2_Predict_Machine_Failure.py')
            self.assertTrue(app.error)
            self.assertEqual(len(app.number_input), 0)
        bundle = cached_artifacts()
        partial = replace(bundle, models={k: v for k, v in bundle.models.items() if k != 'mlp'}, errors={'mlp': 'Fixture MLP unavailable'})
        with patch('app_src.views.cached_artifacts', return_value=partial):
            app = self.start('pages/2_Predict_Machine_Failure.py')
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.metric), 2)
            self.assertTrue(any('MLP unavailable' in e.value for e in app.error))

    def test_missing_csv_and_figure_feedback(self):
        self.start()
        with patch('app_src.analytics.metrics', side_effect=FileNotFoundError('fixture')):
            app = self.start('pages/3_Model_Performance.py')
            self.assertTrue(any('comparison unavailable' in e.value for e in app.error))
            self.assertFalse(app.exception)
        with tempfile.TemporaryDirectory() as folder, patch('app_src.ui_components.ROOT', Path(folder)):
            app = AppTest.from_string("from app_src.ui_components import figure\nfigure('absent.png', 'Missing fixture')").run()
            self.assertFalse(app.exception)
            self.assertTrue(any('Figure unavailable' in w.value for w in app.warning))


if __name__ == '__main__':
    unittest.main()
