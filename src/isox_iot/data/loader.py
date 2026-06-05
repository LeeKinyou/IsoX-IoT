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

    FEATURES = [
        "id", "timestamp", "packet_length", "packet_type",
        "hop_count", "next_hop", "energy_remaining",
        "rssi", "seq_num", "src_node", "dst_node",
        "flag", "payload", "delay", "throughput",
        "pdr", "energy_consumption", "distance",
    ]

    LABEL = "attack_type"

    ATTACK_TYPES = {
        "Normal": 0,
        "Blackhole": 1,
        "Grayhole": 2,
        "Flooding": 3,
        "Scheduling": 4,
    }

    def load(self, path: str) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DatasetLoadError(f"Dataset file not found: {path}")
        return pd.read_csv(csv_path)

    def get_features(self) -> list[str]:
        return list(self.FEATURES)

    def get_label_column(self) -> str:
        return self.LABEL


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
