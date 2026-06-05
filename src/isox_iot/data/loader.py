from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from isox_iot.exceptions import DatasetLoadError


class DatasetAdapter(ABC):
    """Base class for dataset adapters."""

    @abstractmethod
    def load(self, path: str) -> pd.DataFrame:
        """Load dataset from file."""

    @abstractmethod
    def get_features(self) -> list[str]:
        """Return feature column names."""

    @abstractmethod
    def get_label_column(self) -> str:
        """Return label column name."""


class WSNDSAdapter(DatasetAdapter):
    """WSN-DS dataset adapter."""

    LABEL = "Attack type"

    def __init__(self):
        self._columns: list[str] | None = None

    def load(self, path: str) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DatasetLoadError(f"Dataset file not found: {path}")
        df = pd.read_csv(csv_path)
        # Strip whitespace from column names
        df.columns = [c.strip() for c in df.columns]
        self._columns = list(df.columns)
        return df

    def get_features(self) -> list[str]:
        if self._columns is None:
            return []
        label = self.get_label_column()
        return [c for c in self._columns if c != label]

    def get_label_column(self) -> str:
        return "Attack type"


class NBaIoTAdapter(DatasetAdapter):
    """N-BaIoT dataset adapter."""

    def __init__(self, device_id: int = 1):
        self.device_id = device_id
        self._columns: list[str] | None = None

    def load(self, path: str) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DatasetLoadError(f"Dataset file not found: {path}")
        df = pd.read_csv(csv_path)
        self._columns = list(df.columns)
        return df

    def get_features(self) -> list[str]:
        if self._columns is None:
            return []
        label = self.get_label_column()
        return [c for c in self._columns if c != label]

    def get_label_column(self) -> str:
        return "label"
