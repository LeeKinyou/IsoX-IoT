"""Training pipeline for IsoX-IoT intrusion detection system."""

from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)

from isox_iot.cloud.evaluator import ModelEvaluator
from isox_iot.cloud.xgboost_classifier import XGBoostAttackClassifier
from isox_iot.config import Config
from isox_iot.data.loader import WSNDSAdapter
from isox_iot.data.preprocessor import DataPreprocessor
from isox_iot.edge.isolation_forest import IsolationForestDetector


DATASET_MAP = {
    "wsn-ds": (WSNDSAdapter, "data/raw/WSN-DS.csv"),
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
    if_time = time.time() - t0
    print(f"  Done in {if_time:.1f}s")

    # Evaluate IF on test set (binary: normal vs attack)
    if has_labels:
        y_pred_if = edge_model.predict(X_test)
        y_binary = (y_test != 0).astype(int)  # 0=Normal, 1+=attack
        y_pred_binary = (y_pred_if == -1).astype(int)  # -1→1 (attack), 1→0 (normal)

        if_eval = {
            "accuracy": accuracy_score(y_binary, y_pred_binary),
            "precision": precision_score(y_binary, y_pred_binary, zero_division=0),
            "recall": recall_score(y_binary, y_pred_binary, zero_division=0),
            "f1": f1_score(y_binary, y_pred_binary, zero_division=0),
            "filter_rate": y_pred_binary.mean(),
            "time": if_time,
        }
        print(f"  IF Evaluation (binary): Acc={if_eval['accuracy']:.4f}, "
              f"P={if_eval['precision']:.4f}, R={if_eval['recall']:.4f}, "
              f"F1={if_eval['f1']:.4f}, Filter={if_eval['filter_rate']:.1%}")
    print()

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

        # 4b. Decision Tree
        print("Training Decision Tree...")
        t0 = time.time()
        dt_model = DecisionTreeClassifier(random_state=cfg.data.random_state)
        dt_model.fit(X_train, y_train)
        dt_time = time.time() - t0
        dt_pred = dt_model.predict(X_test)
        all_results["Decision Tree"] = evaluator.evaluate(y_test, dt_pred)
        all_times["Decision Tree"] = dt_time
        print(f"  Done in {dt_time:.1f}s, Acc={all_results['Decision Tree']['accuracy']:.4f}\n")

        # 4c. SVM (LinearSVC for speed on large dataset)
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

        # 4d. MLP (Deep Neural Network, 5 hidden layers)
        print("Training MLP (Deep NN, 5 hidden layers: 512-256-128-64-32)...")
        t0 = time.time()
        mlp_model = MLPClassifier(
            hidden_layer_sizes=(512, 256, 128, 64, 32),
            activation="relu",
            solver="adam",
            alpha=0.0001,
            batch_size=256,
            learning_rate="adaptive",
            learning_rate_init=0.001,
            max_iter=200,
            early_stopping=True,
            validation_fraction=0.1,
            n_iter_no_change=10,
            random_state=cfg.data.random_state,
            verbose=False,
        )
        mlp_model.fit(X_train, y_train)
        mlp_time = time.time() - t0
        mlp_pred = mlp_model.predict(X_test)
        mlp_proba = mlp_model.predict_proba(X_test)
        all_results["MLP"] = evaluator.evaluate(y_test, mlp_pred, mlp_proba)
        all_times["MLP"] = mlp_time
        print(f"  Done in {mlp_time:.1f}s, Acc={all_results['MLP']['accuracy']:.4f}")
        print(f"  Iterations: {mlp_model.n_iter_}, Loss: {mlp_model.loss_:.6f}\n")

        # 4e. Gaussian Naive Bayes
        print("Training Gaussian Naive Bayes...")
        t0 = time.time()
        gnb_model = GaussianNB()
        gnb_model.fit(X_train, y_train)
        gnb_time = time.time() - t0
        gnb_pred = gnb_model.predict(X_test)
        gnb_proba = gnb_model.predict_proba(X_test)
        all_results["Naive Bayes"] = evaluator.evaluate(y_test, gnb_pred, gnb_proba)
        all_times["Naive Bayes"] = gnb_time
        print(f"  Done in {gnb_time:.1f}s, Acc={all_results['Naive Bayes']['accuracy']:.4f}\n")

        # --- 5. Print comparison ---
        print("=" * 60)
        print("Model Comparison (on held-out test set)")
        print("=" * 60)
        comparison_df = evaluator.compare_models(all_results)
        print(comparison_df.to_string())
        print()

        # --- 6. Save all models ---
        joblib.dump(xgb_model, models_dir / "cloud_xgboost.joblib")
        joblib.dump(dt_model, models_dir / "cloud_decision_tree.joblib")
        joblib.dump(svm_model, models_dir / "cloud_svm.joblib")
        joblib.dump(mlp_model, models_dir / "cloud_mlp.joblib")
        joblib.dump(gnb_model, models_dir / "cloud_naive_bayes.joblib")
        # Save training metadata for run.py
        joblib.dump({
            "all_results": all_results,
            "all_times": all_times,
            "if_eval": if_eval,
            "y_pred_if": y_pred_if,
        }, models_dir / "training_meta.joblib")
    else:
        print("No labels available - skipping cloud model training.")

    joblib.dump(edge_model, models_dir / "edge_isolation_forest.joblib")
    joblib.dump(preprocessor, models_dir / "preprocessor.joblib")
    print(f"Models saved to {models_dir}/")


if __name__ == "__main__":
    run_training()
