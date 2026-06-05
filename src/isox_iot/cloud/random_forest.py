from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from isox_iot.exceptions import ModelNotTrainedError


class RandomForestAttackClassifier:
    """Random Forest attack classifier for cloud-side classification."""

    def __init__(
        self,
        n_estimators: int = 200,
        class_weight: str = "balanced",
        random_state: int = 42,
    ):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            class_weight=class_weight,
            random_state=random_state,
            n_jobs=-1,
        )
        self._is_trained = False

    def train(self, X: np.ndarray, y: np.ndarray) -> None:
        self.model.fit(X, y)
        self._is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict(X)

    def get_feature_importance(self, feature_names: list[str]) -> pd.Series:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        importance = self.model.feature_importances_
        return pd.Series(importance, index=feature_names).sort_values(ascending=False)
