from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class DataConfig:
    dataset: str = "wsn-ds"
    train_test_split: float = 0.2
    random_state: int = 42


@dataclass
class EdgeConfig:
    model: str = "isolation_forest"
    n_estimators: int = 100
    contamination: float = 0.05


@dataclass
class CloudModelConfig:
    max_depth: int = 6
    learning_rate: float = 0.1
    n_estimators: int = 200
    device: str = "cpu"


@dataclass
class CloudConfig:
    model: str = "xgboost"
    xgboost: CloudModelConfig = field(default_factory=CloudModelConfig)
    random_forest: CloudModelConfig = field(default_factory=lambda: CloudModelConfig(n_estimators=200))


@dataclass
class DashboardConfig:
    refresh_interval: int = 5
    port: int = 8501


@dataclass
class Config:
    data: DataConfig
    edge: EdgeConfig
    cloud: CloudConfig
    dashboard: DashboardConfig

    @classmethod
    def load(cls, path: str = "config.yaml") -> Config:
        config_path = Path(path)
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(config_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        data_raw = raw.get("data", {})
        edge_raw = raw.get("edge", {})
        cloud_raw = raw.get("cloud", {})
        dash_raw = raw.get("dashboard", {})

        xgb_raw = cloud_raw.get("xgboost", {})
        rf_raw = cloud_raw.get("random_forest", {})

        return cls(
            data=DataConfig(
                dataset=data_raw.get("dataset", "wsn-ds"),
                train_test_split=data_raw.get("train_test_split", 0.2),
                random_state=data_raw.get("random_state", 42),
            ),
            edge=EdgeConfig(
                model=edge_raw.get("model", "isolation_forest"),
                n_estimators=edge_raw.get("n_estimators", 100),
                contamination=edge_raw.get("contamination", 0.05),
            ),
            cloud=CloudConfig(
                model=cloud_raw.get("model", "xgboost"),
                xgboost=CloudModelConfig(
                    max_depth=xgb_raw.get("max_depth", 6),
                    learning_rate=xgb_raw.get("learning_rate", 0.1),
                    n_estimators=xgb_raw.get("n_estimators", 200),
                    device=xgb_raw.get("device", "cpu"),
                ),
                random_forest=CloudModelConfig(
                    max_depth=rf_raw.get("max_depth", 6),
                    learning_rate=rf_raw.get("learning_rate", 0.1),
                    n_estimators=rf_raw.get("n_estimators", 200),
                ),
            ),
            dashboard=DashboardConfig(
                refresh_interval=dash_raw.get("refresh_interval", 5),
                port=dash_raw.get("port", 8501),
            ),
        )
