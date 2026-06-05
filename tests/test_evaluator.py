import numpy as np
import pandas as pd

from isox_iot.cloud.evaluator import ModelEvaluator


class TestModelEvaluator:
    def test_evaluate_returns_all_metrics(self):
        y_true = np.array([0, 0, 1, 1, 2, 2])
        y_pred = np.array([0, 0, 1, 2, 2, 2])

        ev = ModelEvaluator()
        results = ev.evaluate(y_true, y_pred)

        assert "accuracy" in results
        assert "precision" in results
        assert "recall" in results
        assert "f1" in results
        assert "confusion_matrix" in results
        assert "classification_report" in results
        assert 0 <= results["accuracy"] <= 1

    def test_evaluate_with_proba(self):
        y_true = np.array([0, 1, 2])
        y_pred = np.array([0, 1, 2])
        y_proba = np.array([[0.9, 0.05, 0.05], [0.1, 0.8, 0.1], [0.1, 0.1, 0.8]])

        ev = ModelEvaluator()
        results = ev.evaluate(y_true, y_pred, y_proba)

        assert "roc_auc" in results

    def test_compare_models(self):
        ev = ModelEvaluator()
        results_a = {
            "accuracy": 0.95, "precision": 0.94,
            "recall": 0.93, "f1": 0.935,
        }
        results_b = {
            "accuracy": 0.90, "precision": 0.89,
            "recall": 0.88, "f1": 0.885,
        }

        comparison = ev.compare_models({"XGB": results_a, "RF": results_b})
        assert isinstance(comparison, pd.DataFrame)
        assert "XGB" in comparison.index
        assert "RF" in comparison.index
        assert comparison.loc["XGB", "Accuracy"] > comparison.loc["RF", "Accuracy"]
