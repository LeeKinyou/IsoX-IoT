from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import LabelEncoder, StandardScaler


class DataPreprocessor:
    """Data preprocessing pipeline: imputation + scaling + label encoding."""

    def __init__(self):
        self.imputer = SimpleImputer(strategy="mean")
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()

    def fit_transform(self, X: pd.DataFrame, y: pd.Series) -> tuple[np.ndarray, np.ndarray]:
        X_imputed = self.imputer.fit_transform(X)
        X_scaled = self.scaler.fit_transform(X_imputed)
        y_encoded = self.label_encoder.fit_transform(y)
        return X_scaled, y_encoded

    def fit_transform_X(self, X: pd.DataFrame) -> np.ndarray:
        X_imputed = self.imputer.fit_transform(X)
        return self.scaler.fit_transform(X_imputed)

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        X_imputed = self.imputer.transform(X)
        return self.scaler.transform(X_imputed)

    def transform_y(self, y: pd.Series) -> np.ndarray:
        """Transform labels using the already-fitted label encoder."""
        return self.label_encoder.transform(y)
