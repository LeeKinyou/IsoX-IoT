"""Edge gateway — preprocesses sensor data and filters anomalies via IF."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

from isox_iot.edge.isolation_forest import IsolationForestDetector


class EdgeGateway:
    """Receives raw sensor data, preprocesses, and runs IF coarse filtering.

    Pipeline:
        raw DataFrame → drop label → impute → scale → IF predict → forward suspicious
    """

    LABEL_COL = "Attack type"

    def __init__(
        self,
        contamination: float = 0.05,
        n_estimators: int = 100,
        random_state: int = 42,
    ):
        self.if_model = IsolationForestDetector(
            n_estimators=n_estimators,
            contamination=contamination,
            random_state=random_state,
        )
        self._scaler = StandardScaler()
        self._fitted = False
        self._total_received = 0
        self._total_filtered = 0

    def _extract_features(self, df: pd.DataFrame) -> np.ndarray:
        """Extract and preprocess feature columns from raw WSN-DS DataFrame."""
        feature_cols = [c for c in df.columns if c != self.LABEL_COL]
        X = df[feature_cols].values.astype(float)
        # Impute NaN with column means
        col_means = np.nanmean(X, axis=0)
        nan_mask = np.isnan(X)
        if nan_mask.any():
            X[nan_mask] = np.take(col_means, np.where(nan_mask)[1])
        return X

    def fit(self, df: pd.DataFrame) -> None:
        """Fit the scaler and IF model on training data."""
        X = self._extract_features(df)
        self._scaler.fit(X)
        X_scaled = self._scaler.transform(X)
        self.if_model.train(X_scaled)
        self._fitted = True

    def filter(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter incoming data through IF. Returns suspicious rows only."""
        if not self._fitted:
            # Auto-fit on first call (unsupervised)
            self.fit(df)

        self._total_received += len(df)

        X = self._extract_features(df)
        X_scaled = self._scaler.transform(X)
        preds = self.if_model.predict(X_scaled)

        # -1 = anomaly, 1 = normal
        anomaly_mask = preds == -1
        self._total_filtered += int(anomaly_mask.sum())

        return df[anomaly_mask].reset_index(drop=True)

    def forward_to_cloud(self, df: pd.DataFrame) -> tuple[np.ndarray, pd.DataFrame]:
        """Preprocess full DataFrame for cloud consumption.

        Returns (X_features, metadata_df) where metadata_df retains
        the label and original columns for evaluation.
        """
        if not self._fitted:
            self.fit(df)

        X = self._extract_features(df)
        X_scaled = self._scaler.transform(X)
        meta = df.copy()
        return X_scaled, meta

    def get_stats(self) -> dict:
        """Return filtering statistics."""
        rate = self._total_filtered / self._total_received if self._total_received > 0 else 0
        return {
            "total_received": self._total_received,
            "total_filtered": self._total_filtered,
            "filter_rate": round(rate, 4),
        }
