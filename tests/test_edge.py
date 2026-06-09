"""Tests for analysis.edge — Isolation Forest evaluation charts."""

import numpy as np
import pytest

from isox_iot.analysis.edge import evaluate_if_predictions


class TestEvaluateIfPredictions:
    """Tests for evaluate_if_predictions()."""

    @pytest.fixture
    def perfect_pred(self):
        """IF perfectly separates normal (1) from attack (-1)."""
        y_true = np.array([0, 0, 0, 1, 1, 1, 2, 2])
        # Normal→1, Attack→-1
        y_pred_if = np.array([1, 1, 1, -1, -1, -1, -1, -1])
        return y_true, y_pred_if

    def test_returns_required_keys(self, perfect_pred):
        y_true, y_pred_if = perfect_pred
        result = evaluate_if_predictions(y_true, y_pred_if)
        required = {"accuracy", "precision", "recall", "f1",
                     "confusion_matrix", "filter_rate",
                     "total", "normal_count", "attack_count",
                     "filtered", "tp", "fp", "fn", "tn"}
        assert required <= set(result.keys())

    def test_perfect_accuracy(self, perfect_pred):
        y_true, y_pred_if = perfect_pred
        result = evaluate_if_predictions(y_true, y_pred_if)
        assert result["accuracy"] == 1.0
        assert result["precision"] == 1.0
        assert result["recall"] == 1.0
        assert result["f1"] == 1.0

    def test_total_and_counts(self, perfect_pred):
        y_true, y_pred_if = perfect_pred
        result = evaluate_if_predictions(y_true, y_pred_if)
        assert result["total"] == 8
        assert result["normal_count"] == 3
        assert result["attack_count"] == 5

    def test_filter_rate(self, perfect_pred):
        y_true, y_pred_if = perfect_pred
        result = evaluate_if_predictions(y_true, y_pred_if)
        assert result["filter_rate"] == pytest.approx(5 / 8)

    def test_confusion_matrix_shape(self, perfect_pred):
        y_true, y_pred_if = perfect_pred
        result = evaluate_if_predictions(y_true, y_pred_if)
        cm = result["confusion_matrix"]
        assert cm.shape == (2, 2)

    def test_tn_tp_fn_fp(self, perfect_pred):
        y_true, y_pred_if = perfect_pred
        result = evaluate_if_predictions(y_true, y_pred_if)
        assert result["tp"] == 5
        assert result["tn"] == 3
        assert result["fp"] == 0
        assert result["fn"] == 0

    def test_all_normal_label(self):
        """All samples are normal → attack_count=0."""
        y_true = np.array([0, 0, 0])
        y_pred_if = np.array([1, 1, 1])
        result = evaluate_if_predictions(y_true, y_pred_if)
        assert result["attack_count"] == 0
        assert result["filter_rate"] == 0.0

    def test_all_attack_label(self):
        """All samples are attack → normal_count=0."""
        y_true = np.array([1, 1, 2, 2])
        y_pred_if = np.array([-1, -1, -1, -1])
        result = evaluate_if_predictions(y_true, y_pred_if)
        assert result["normal_count"] == 0
        assert result["filter_rate"] == 1.0
        assert result["recall"] == 1.0

    def test_custom_normal_label(self):
        """normal_label parameter changes what counts as normal."""
        y_true = np.array([1, 1, 2, 2])
        y_pred_if = np.array([1, 1, -1, -1])
        # With normal_label=1, class 1 is normal, class 2 is attack
        result = evaluate_if_predictions(y_true, y_pred_if, normal_label=1)
        assert result["normal_count"] == 2
        assert result["attack_count"] == 2
        assert result["accuracy"] == 1.0
