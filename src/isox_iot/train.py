"""Training pipeline for IsoX-IoT intrusion detection system."""

from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from isox_iot.cloud.evaluator import ModelEvaluator
from isox_iot.cloud.random_forest import RandomForestAttackClassifier
from isox_iot.cloud.xgboost_classifier import XGBoostAttackClassifier
from isox_iot.config import Config
from isox_iot.data.loader import NBaIoTAdapter, WSNDSAdapter
from isox_iot.data.preprocessor import DataPreprocessor
from isox_iot.edge.isolation_forest import IsolationForestDetector


DATASET_MAP = {
    "wsn-ds": (WSNDSAdapter, "data/raw/WSN-DS.csv"),
    "n-baivot": (NBaIoTAdapter, "data/raw/N-BaIoT.csv"),
}


def run_training(config_path: str = "config.yaml") -> None:
    cfg = Config.load(config_path)
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)

    # --- 1. Load dataset ---
    dataset_key = cfg.data.dataset.lower()
    entry = DATASET_MAP.get(dataset_key)
    if entry is None:
        raise ValueError(f"Unknown dataset: {cfg.data.dataset}")

    adapter_cls, data_path = entry
    adapter = adapter_cls()
    df = adapter.load(data_path)

    feature_cols = adapter.get_features()
    label_col = adapter.get_label_column()
    has_labels = label_col in df.columns

    # If adapter has no predefined features, use all columns except label
    if not feature_cols:
        if has_labels:
            feature_cols = [c for c in df.columns if c != label_col]
        else:
            feature_cols = list(df.columns)

    X = df[feature_cols]

    print(f"Dataset: {cfg.data.dataset}")
    print(f"Samples: {len(df)}, Features: {len(feature_cols)}")
    print(f"Labels: {'Yes (' + label_col + ')' if has_labels else 'No (unsupervised)'}")

    if has_labels:
        y = df[label_col]
        print(f"Label distribution:\n{y.value_counts().to_string()}\n")
    else:
        print()

    # --- 2. Preprocess ---
    preprocessor = DataPreprocessor()

    if has_labels:
        X_processed, y_encoded = preprocessor.fit_transform(X, y)
        X_train, X_test, y_train, y_test = train_test_split(
            X_processed,
            y_encoded,
            test_size=cfg.data.train_test_split,
            random_state=cfg.data.random_state,
            stratify=y_encoded,
        )
    else:
        # Unsupervised: no labels, just preprocess features
        X_processed = preprocessor.fit_transform_X(X)

        X_train, X_test = train_test_split(
            X_processed,
            test_size=cfg.data.train_test_split,
            random_state=cfg.data.random_state,
        )
        y_train = y_test = None

    print(f"Train: {len(X_train)}, Test: {len(X_test)}\n")

    # --- 3. Edge model: Isolation Forest ---
    print("Training Isolation Forest (edge)...")
    t0 = time.time()
    edge_model = IsolationForestDetector(
        n_estimators=cfg.edge.n_estimators,
        contamination=cfg.edge.contamination,
        random_state=cfg.data.random_state,
    )
    edge_model.train(X_train)
    print(f"  Done in {time.time() - t0:.1f}s\n")

    # --- 4. Cloud model (only if labels exist) ---
    cloud_model = None
    if has_labels:
        cloud_model_name = cfg.cloud.model.lower()
        if cloud_model_name == "xgboost":
            print(f"Training XGBoost (cloud, device={cfg.cloud.xgboost.device})...")
            t0 = time.time()
            cloud_model = XGBoostAttackClassifier(params={
                "max_depth": cfg.cloud.xgboost.max_depth,
                "learning_rate": cfg.cloud.xgboost.learning_rate,
                "n_estimators": cfg.cloud.xgboost.n_estimators,
                "device": cfg.cloud.xgboost.device,
            })
            cloud_model.train(X_train, y_train, X_val=X_test, y_val=y_test)
            print(f"  Done in {time.time() - t0:.1f}s\n")
        elif cloud_model_name == "random_forest":
            print("Training Random Forest (cloud)...")
            t0 = time.time()
            cloud_model = RandomForestAttackClassifier(
                n_estimators=cfg.cloud.random_forest.n_estimators,
                random_state=cfg.data.random_state,
            )
            cloud_model.train(X_train, y_train)
            print(f"  Done in {time.time() - t0:.1f}s\n")
        else:
            raise ValueError(f"Unknown cloud model: {cfg.cloud.model}")

        # --- 5. Evaluate ---
        evaluator = ModelEvaluator()
        y_pred = cloud_model.predict(X_test)
        y_proba = cloud_model.predict_proba(X_test)
        results = evaluator.evaluate(y_test, y_pred, y_proba)

        print("=" * 50)
        print("Cloud Model Evaluation Results")
        print("=" * 50)
        print(f"Accuracy:  {results['accuracy']:.4f}")
        print(f"Precision: {results['precision']:.4f}")
        print(f"Recall:    {results['recall']:.4f}")
        print(f"F1 Score:  {results['f1']:.4f}")
        if "roc_auc" in results:
            print(f"ROC AUC:   {results['roc_auc']:.4f}")
        print(f"\n{results['classification_report']}")
    else:
        print("No labels available - skipping cloud model training.")
        print("Only edge model (Isolation Forest) will be saved.\n")

    # --- 6. Save models ---
    joblib.dump(edge_model, models_dir / "edge_isolation_forest.joblib")
    if cloud_model is not None:
        cloud_model_name = cfg.cloud.model.lower()
        joblib.dump(cloud_model, models_dir / f"cloud_{cloud_model_name}.joblib")
    joblib.dump(preprocessor, models_dir / "preprocessor.joblib")
    print(f"Models saved to {models_dir}/")


if __name__ == "__main__":
    run_training()
