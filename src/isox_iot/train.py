"""Training pipeline for IsoX-IoT intrusion detection system."""

from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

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
        X_processed = preprocessor.fit_transform_X(X)
        X_train, X_test = train_test_split(
            X_processed,
            test_size=cfg.data.train_test_split,
            random_state=cfg.data.random_state,
        )
        y_train = y_test = None

    print(f"Train: {len(X_train)}, Test: {len(X_test)}\n")

    # Save test data for later fair evaluation
    np.save(models_dir / "X_test.npy", X_test)
    if y_test is not None:
        np.save(models_dir / "y_test.npy", y_test)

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

    # --- 4. Cloud models (only if labels exist) ---
    if has_labels:
        evaluator = ModelEvaluator()
        all_results: dict[str, dict] = {}
        all_times: dict[str, float] = {}

        # 4a. XGBoost
        print(f"Training XGBoost (device={cfg.cloud.xgboost.device})...")
        t0 = time.time()
        xgb_model = XGBoostAttackClassifier(params={
            "max_depth": cfg.cloud.xgboost.max_depth,
            "learning_rate": cfg.cloud.xgboost.learning_rate,
            "n_estimators": cfg.cloud.xgboost.n_estimators,
            "device": cfg.cloud.xgboost.device,
        })
        xgb_model.train(X_train, y_train, X_val=X_test, y_val=y_test)
        xgb_time = time.time() - t0
        xgb_pred = xgb_model.predict(X_test)
        xgb_proba = xgb_model.predict_proba(X_test)
        all_results["XGBoost"] = evaluator.evaluate(y_test, xgb_pred, xgb_proba)
        all_times["XGBoost"] = xgb_time
        print(f"  Done in {xgb_time:.1f}s, Acc={all_results['XGBoost']['accuracy']:.4f}\n")

        # 4b. Random Forest
        print("Training Random Forest...")
        t0 = time.time()
        rf_model = RandomForestAttackClassifier(
            n_estimators=cfg.cloud.random_forest.n_estimators,
            random_state=cfg.data.random_state,
        )
        rf_model.train(X_train, y_train)
        rf_time = time.time() - t0
        rf_pred = rf_model.predict(X_test)
        all_results["Random Forest"] = evaluator.evaluate(y_test, rf_pred)
        all_times["Random Forest"] = rf_time
        print(f"  Done in {rf_time:.1f}s, Acc={all_results['Random Forest']['accuracy']:.4f}\n")

        # 4c. Decision Tree
        print("Training Decision Tree...")
        t0 = time.time()
        dt_model = DecisionTreeClassifier(random_state=cfg.data.random_state)
        dt_model.fit(X_train, y_train)
        dt_time = time.time() - t0
        dt_pred = dt_model.predict(X_test)
        all_results["Decision Tree"] = evaluator.evaluate(y_test, dt_pred)
        all_times["Decision Tree"] = dt_time
        print(f"  Done in {dt_time:.1f}s, Acc={all_results['Decision Tree']['accuracy']:.4f}\n")

        # 4d. Logistic Regression
        print("Training Logistic Regression...")
        t0 = time.time()
        lr_model = LogisticRegression(
            max_iter=1000,
            random_state=cfg.data.random_state,
            n_jobs=-1,
        )
        lr_model.fit(X_train, y_train)
        lr_time = time.time() - t0
        lr_pred = lr_model.predict(X_test)
        all_results["Logistic Regression"] = evaluator.evaluate(y_test, lr_pred)
        all_times["Logistic Regression"] = lr_time
        print(f"  Done in {lr_time:.1f}s, Acc={all_results['Logistic Regression']['accuracy']:.4f}\n")

        # 4e. SVM (LinearSVC for speed on large dataset)
        print("Training SVM (LinearSVC)...")
        t0 = time.time()
        svm_model = LinearSVC(
            random_state=cfg.data.random_state,
            max_iter=2000,
        )
        svm_model.fit(X_train, y_train)
        svm_time = time.time() - t0
        svm_pred = svm_model.predict(X_test)
        all_results["SVM"] = evaluator.evaluate(y_test, svm_pred)
        all_times["SVM"] = svm_time
        print(f"  Done in {svm_time:.1f}s, Acc={all_results['SVM']['accuracy']:.4f}\n")

        # --- 5. Print comparison ---
        print("=" * 60)
        print("Model Comparison (on held-out test set)")
        print("=" * 60)
        comparison_df = evaluator.compare_models(all_results)
        print(comparison_df.to_string())
        print()

        # --- 6. Save all models ---
        joblib.dump(xgb_model, models_dir / "cloud_xgboost.joblib")
        joblib.dump(rf_model, models_dir / "cloud_random_forest.joblib")
        joblib.dump(dt_model, models_dir / "cloud_decision_tree.joblib")
        joblib.dump(lr_model, models_dir / "cloud_logistic_regression.joblib")
        joblib.dump(svm_model, models_dir / "cloud_svm.joblib")
        # Save training metadata for run.py
        joblib.dump({
            "all_results": all_results,
            "all_times": all_times,
        }, models_dir / "training_meta.joblib")
    else:
        print("No labels available - skipping cloud model training.")

    joblib.dump(edge_model, models_dir / "edge_isolation_forest.joblib")
    joblib.dump(preprocessor, models_dir / "preprocessor.joblib")
    print(f"Models saved to {models_dir}/")


if __name__ == "__main__":
    run_training()
