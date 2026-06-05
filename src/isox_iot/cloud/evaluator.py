from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


class ModelEvaluator:
    """Model evaluation and comparison utility."""

    def evaluate(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_proba: np.ndarray | None = None,
    ) -> dict:
        results = {
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred, average="weighted", zero_division=0),
            "recall": recall_score(y_true, y_pred, average="weighted", zero_division=0),
            "f1": f1_score(y_true, y_pred, average="weighted", zero_division=0),
            "confusion_matrix": confusion_matrix(y_true, y_pred),
            "classification_report": classification_report(y_true, y_pred, zero_division=0),
        }

        if y_proba is not None:
            n_classes = y_proba.shape[1]
            if n_classes == 2:
                results["roc_auc"] = roc_auc_score(y_true, y_proba[:, 1])
            else:
                results["roc_auc"] = roc_auc_score(
                    y_true, y_proba, multi_class="ovr", average="weighted"
                )

        return results

    def compare_models(self, models_results: dict[str, dict]) -> pd.DataFrame:
        comparison = pd.DataFrame(
            {
                name: {
                    "Accuracy": r["accuracy"],
                    "Precision": r["precision"],
                    "Recall": r["recall"],
                    "F1": r["f1"],
                }
                for name, r in models_results.items()
            }
        ).T
        return comparison
