"""Scientific reconciliation for the redesigned dashboard's new data surfaces."""
import unittest
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score
from app_src import analytics
from app_src.artifacts import cached_artifacts


class DashboardAnalyticsTests(unittest.TestCase):
    def test_class_and_type_denominators_reconcile(self):
        data = analytics.dataset()
        classes = analytics.class_summary(data)
        types = analytics.type_summary(data)
        self.assertEqual(classes.Observations.tolist(), [9661, 339])
        self.assertEqual(int(types.Observations.sum()), 10000)
        self.assertEqual(int(types.Failures.sum()), 339)
        np.testing.assert_allclose(types['Failure rate'], types.Failures / types.Observations)
        subset = data.iloc[:1000]
        chart = analytics.class_chart(subset)
        failures = int(subset['Machine failure'].sum())
        self.assertEqual(chart.data[1].x[0], failures)
        self.assertEqual(chart.layout.annotations[0].text, f'Failure · {failures:,}')

    def test_replayed_scores_reproduce_metrics_and_curve_domains(self):
        scores = analytics.evaluation()
        expected = analytics.metrics().set_index('model')
        self.assertEqual(scores.shape, (4500, 4))
        for name, group in scores.groupby('model'):
            self.assertEqual(group.test_row.nunique(), 1500)
            self.assertEqual(int(group.actual.sum()), 51)
            self.assertAlmostEqual(average_precision_score(group.actual, group.score), expected.loc[name, 'pr_auc'], places=10)
            self.assertAlmostEqual(roc_auc_score(group.actual, group.score), expected.loc[name, 'roc_auc'], places=10)
        for kind in ['pr', 'roc']:
            chart = analytics.curve_chart(scores, kind)
            self.assertEqual(len(chart.data), 3)
            for trace in chart.data:
                self.assertTrue(np.isfinite(trace.x).all())
                self.assertTrue(np.isfinite(trace.y).all())
                self.assertTrue(((np.array(trace.x) >= 0) & (np.array(trace.x) <= 1)).all())

    def test_importance_preserves_saved_forest_total(self):
        model = cached_artifacts().models['random_forest']
        frame = analytics.forest_importance(model)
        self.assertEqual(len(frame), 6)
        self.assertAlmostEqual(frame['Impurity importance'].sum(), 1.0)
        self.assertAlmostEqual(frame.set_index('Feature').loc['Type (L/M/H combined)', 'Impurity importance'], model.feature_importances_[5:].sum())

    def test_confusion_colors_do_not_change_displayed_counts(self):
        for row in analytics.metrics().itertuples():
            trace = analytics.confusion_chart(row).data[0]
            counts = np.array([[row.tn, row.fp], [row.fn, row.tp]])
            np.testing.assert_array_equal(trace.customdata, counts)
            np.testing.assert_allclose(trace.z, counts / counts.sum(axis=1, keepdims=True))
            self.assertEqual(int(counts.sum()), 1500)


if __name__ == '__main__':
    unittest.main()
