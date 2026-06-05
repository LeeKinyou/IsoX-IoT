from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest

from isox_iot.exceptions import ModelNotTrainedError


class IsolationForestDetector:
    """Isolation Forest anomaly detector for edge-side coarse filtering."""

    def __init__(
        self,
        n_estimators: int = 100,
        contamination: float = 0.05,
        random_state: int = 42,
    ):
        self.model = IsolationForest(
            n_estimators=n_estimators,
            contamination=contamination,
            random_state=random_state,
            n_jobs=-1,
        )
        self._is_trained = False

    def train(self, X: np.ndarray) -> None:
        self.model.fit(X)
        self._is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict(X)

    def score(self, X: np.ndarray) -> np.ndarray:
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.decision_function(X)

    def filter_anomalies(
        self, X: np.ndarray, threshold: float | None = None
    ) -> tuple[np.ndarray, np.ndarray]:
        scores = self.score(X)
        if threshold is None:
            threshold = np.percentile(scores, 5)
        anomaly_mask = scores < threshold
        return X[anomaly_mask], scores[anomaly_mask]
