from __future__ import annotations

import numpy as np
import pandas as pd
import xgboost as xgb

from isox_iot.exceptions import ModelNotTrainedError


class XGBoostAttackClassifier:
    """XGBoost-based attack type classifier for cloud-side precise classification."""

    def __init__(self, params: dict | None = None):
        default_params = {
            "max_depth": 6,
            "learning_rate": 0.1,
            "n_estimators": 200,
            "objective": "multi:softprob",
            "eval_metric": "mlogloss",
            "random_state": 42,
            "device": "cpu",
        }
        merged = {**default_params, **(params or {})}
        self.model = xgb.XGBClassifier(**merged)
        self._is_trained = False

    def train(
        self,
        X: np.ndarray,
        y: np.ndarray,
        X_val: np.ndarray | None = None,
        y_val: np.ndarray | None = None,
    ) -> None:
        fit_params: dict = {}
        if X_val is not None and y_val is not None:
            fit_params["eval_set"] = [(X_val, y_val)]
            fit_params["verbose"] = False
        self.model.fit(X, y, **fit_params)
        self._is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict_proba(X)

    def get_feature_importance(self, feature_names: list[str]) -> pd.Series:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        importance = self.model.feature_importances_
        return pd.Series(importance, index=feature_names).sort_values(ascending=False)
