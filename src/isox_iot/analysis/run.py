"""One-click generation of all analysis charts."""

from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from isox_iot.analysis import architecture, comparison, dataset, feature, model
from isox_iot.analysis.base import setup_style
from isox_iot.data.loader import NBaIoTAdapter, WSNDSAdapter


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

    # Model performance (requires trained model)
    print("Generating model performance charts...")
    cloud_model = joblib.load("models/cloud_xgboost.joblib")
    preprocessor = joblib.load("models/preprocessor.joblib")

    label_col = wsn_adapter.get_label_column()
    feature_cols = wsn_adapter.get_features()
    X = wsn_df[feature_cols]
    y = wsn_df[label_col]

    X_processed = preprocessor.transform(X)
    y_encoded = preprocessor.transform_y(y)
    y_pred = cloud_model.predict(X_processed)
    y_proba = cloud_model.predict_proba(X_processed)

    class_names = list(preprocessor.label_encoder.classes_)
    all_paths.extend(model.generate_all(y_encoded, y_pred, y_proba, class_names))

    # Feature importance
    print("Generating feature charts...")
    importance = cloud_model.get_feature_importance(feature_cols)
    all_paths.extend(feature.generate_all(X_processed, y_encoded, importance, class_names))

    # --- N-BaIoT ---
    print("Generating N-BaIoT charts...")
    nbaiot_adapter = NBaIoTAdapter()
    nbaiot_df = nbaiot_adapter.load("data/raw/N-BaIoT.csv")
    all_paths.extend(dataset.generate_all_nbaiot(nbaiot_df))

    # --- Comparison ---
    print("Generating comparison charts...")
    # Train RF for comparison
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split

    X_train, X_test, y_train, y_test = train_test_split(
        X_processed, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded,
    )

    rf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    t_rf = time.time()
    rf.fit(X_train, y_train)
    rf_time = time.time() - t_rf

    t_xgb = time.time()
    xgb_pred = cloud_model.predict(X_test)
    xgb_time = time.time() - t_xgb

    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
    rf_pred = rf.predict(X_test)

    comparison_results = {
        "XGBoost": {
            "Accuracy": accuracy_score(y_test, xgb_pred),
            "Precision": precision_score(y_test, xgb_pred, average="weighted", zero_division=0),
            "Recall": recall_score(y_test, xgb_pred, average="weighted", zero_division=0),
            "F1": f1_score(y_test, xgb_pred, average="weighted", zero_division=0),
        },
        "Random Forest": {
            "Accuracy": accuracy_score(y_test, rf_pred),
            "Precision": precision_score(y_test, rf_pred, average="weighted", zero_division=0),
            "Recall": recall_score(y_test, rf_pred, average="weighted", zero_division=0),
            "F1": f1_score(y_test, rf_pred, average="weighted", zero_division=0),
        },
    }
    all_paths.extend(comparison.generate_all(
        comparison_results,
        {"XGBoost": xgb_time, "Random Forest": rf_time},
        time_label="推理时间",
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
