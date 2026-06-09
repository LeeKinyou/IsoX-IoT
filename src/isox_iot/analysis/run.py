"""One-click generation of all analysis charts."""

from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from isox_iot.analysis import architecture, comparison, dataset, edge, feature, model
from isox_iot.analysis.base import setup_style
from isox_iot.data.loader import WSNDSAdapter


def run_all() -> None:
    """Generate all charts for the paper."""
    setup_style()
    t0 = time.time()
    all_paths: list[Path] = []

    # --- WSN-DS ---
    print("Generating WSN-DS charts...")
    wsn_adapter = WSNDSAdapter()
    wsn_df = wsn_adapter.load("data/raw/WSN-DS.csv")
    all_paths.extend(dataset.generate_all_wsn_ds(wsn_df))

    # Load trained model, preprocessor, and saved test data
    print("Generating model performance charts...")
    cloud_model = joblib.load("models/cloud_xgboost.joblib")
    preprocessor = joblib.load("models/preprocessor.joblib")
    X_test = np.load("models/X_test.npy")
    y_test = np.load("models/y_test.npy")

    # Evaluate on held-out test set ONLY (no data leakage)
    y_pred = cloud_model.predict(X_test)
    y_proba = cloud_model.predict_proba(X_test)

    class_names = list(preprocessor.label_encoder.classes_)
    all_paths.extend(model.generate_all(y_test, y_pred, y_proba, class_names))

    # Edge model (IF) evaluation
    print("Generating IF evaluation charts...")
    training_meta = joblib.load("models/training_meta.joblib")
    y_pred_if = training_meta["y_pred_if"]
    all_paths.extend(edge.generate_all(y_test, y_pred_if, X_test))

    # Feature importance
    print("Generating feature charts...")
    feature_cols = wsn_adapter.get_features()
    importance = cloud_model.get_feature_importance(feature_cols)
    all_paths.extend(feature.generate_all(X_test, y_test, importance, class_names))

    # --- Comparison (use saved training metadata for fair comparison) ---
    print("Generating comparison charts...")
    all_results = training_meta["all_results"]
    all_times = training_meta["all_times"]

    # Build comparison results dict for the chart
    comparison_results = {}
    for name, res in all_results.items():
        comparison_results[name] = {
            "Accuracy": res["accuracy"],
            "Precision": res["precision"],
            "Recall": res["recall"],
            "F1": res["f1"],
        }

    all_paths.extend(comparison.generate_all(
        comparison_results,
        all_times,
        time_label="训练时间",
    ))

    # --- Architecture ---
    print("Generating architecture diagrams...")
    all_paths.extend(architecture.generate_all())

    print(f"\nDone in {time.time() - t0:.1f}s")
    print(f"Generated {len(all_paths)} charts:")
    for p in all_paths:
        print(f"  {p}")


if __name__ == "__main__":
    run_all()
