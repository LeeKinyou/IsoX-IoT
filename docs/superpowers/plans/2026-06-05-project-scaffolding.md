# IsoX-IoT Project Scaffolding & Core Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Initialize the IsoX-IoT project with uv, create the full directory structure, and implement core modules (data loading, preprocessing, IF detection, XGB/RF classification, model evaluation, config management, and Streamlit dashboard skeleton).

**Architecture:** Bottom-up implementation following the documented edge-cloud collaborative architecture. Each module is independently testable. TDD approach: write failing test -> implement -> verify -> commit.

**Tech Stack:** Python 3.12, uv, scikit-learn, xgboost, streamlit, plotly, networkx, pandas, numpy, pyyaml, joblib, pytest

---

## File Map

```
IsoX-IoT/
├── pyproject.toml                          # Project metadata + dependencies (uv)
├── .python-version                         # Python 3.12 pin
├── config.yaml                             # Runtime configuration
├── src/
│   └── isox_iot/
│       ├── __init__.py                     # Package root
│       ├── config.py                       # Config loader (dataclass)
│       ├── exceptions.py                   # Custom exceptions
│       ├── data/
│       │   ├── __init__.py
│       │   ├── loader.py                   # DatasetAdapter + WSNDSAdapter + NBaIoTAdapter
│       │   └── preprocessor.py             # DataPreprocessor (scaler + encoder)
│       ├── edge/
│       │   ├── __init__.py
│       │   └── isolation_forest.py         # IsolationForestDetector
│       ├── cloud/
│       │   ├── __init__.py
│       │   ├── xgboost_classifier.py       # XGBoostAttackClassifier
│       │   ├── random_forest.py            # RandomForestAttackClassifier
│       │   └── evaluator.py               # ModelEvaluator
│       └── dashboard/
│           ├── __init__.py
│           └── app.py                      # Streamlit main app
├── tests/
│   ├── __init__.py
│   ├── conftest.py                         # Shared fixtures
│   ├── test_config.py
│   ├── test_loader.py
│   ├── test_preprocessor.py
│   ├── test_isolation_forest.py
│   ├── test_xgboost_classifier.py
│   ├── test_random_forest.py
│   └── test_evaluator.py
└── data/
    ├── raw/                                # Original datasets (gitignored)
    └── processed/                          # Processed data (gitignored)
```

---

### Task 1: Project Initialization (git + uv + pyproject.toml)

**Files:**
- Create: `pyproject.toml`
- Create: `.python-version`
- Create: `.gitignore`

- [ ] **Step 1: Initialize git repo**

```bash
git init
```

- [ ] **Step 2: Create .python-version**

```
3.12
```

- [ ] **Step 3: Create pyproject.toml**

```toml
[project]
name = "isox-iot"
version = "0.1.0"
description = "IoT intrusion detection and situational awareness system"
requires-python = ">=3.12"
dependencies = [
    "scikit-learn>=1.4",
    "xgboost>=2.0",
    "streamlit>=1.30",
    "plotly>=5.18",
    "networkx>=3.1",
    "pandas>=2.0",
    "numpy>=1.26",
    "pyyaml>=6.0",
    "joblib>=1.3",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=4.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/isox_iot"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

- [ ] **Step 4: Create .gitignore**

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/

# Data
data/raw/
data/processed/
*.csv
*.pkl
*.joblib

# Models
models/*.pkl
models/*.joblib

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# uv
uv.lock
```

- [ ] **Step 5: Sync dependencies with uv**

```bash
uv sync
```

Expected: uv creates `.venv/`, installs all dependencies, generates `uv.lock`.

- [ ] **Step 6: Verify installation**

```bash
uv run python -c "import sklearn; import xgboost; import streamlit; print('All imports OK')"
```

Expected: `All imports OK`

- [ ] **Step 7: Create directory structure**

```bash
mkdir -p src/isox_iot/data src/isox_iot/edge src/isox_iot/cloud src/isox_iot/dashboard tests data/raw data/processed
```

- [ ] **Step 8: Create all `__init__.py` files**

Create empty `__init__.py` in:
- `src/isox_iot/__init__.py`
- `src/isox_iot/data/__init__.py`
- `src/isox_iot/edge/__init__.py`
- `src/isox_iot/cloud/__init__.py`
- `src/isox_iot/dashboard/__init__.py`
- `tests/__init__.py`

- [ ] **Step 9: Commit**

```bash
git add .python-version pyproject.toml .gitignore src/ tests/ data/
git commit -m "chore: initialize project with uv and directory structure"
```

---

### Task 2: Configuration Management

**Files:**
- Create: `config.yaml`
- Create: `src/isox_iot/config.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_config.py
from isox_iot.config import Config


def test_config_load_from_yaml(tmp_path):
    yaml_content = """
data:
  dataset: wsn-ds
  train_test_split: 0.2
  random_state: 42
edge:
  model: isolation_forest
  n_estimators: 100
  contamination: 0.05
cloud:
  model: xgboost
  xgboost:
    max_depth: 6
    learning_rate: 0.1
    n_estimators: 200
  random_forest:
    n_estimators: 200
    class_weight: balanced
dashboard:
  refresh_interval: 5
  port: 8501
"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(yaml_content)

    config = Config.load(str(config_file))

    assert config.data["dataset"] == "wsn-ds"
    assert config.data["train_test_split"] == 0.2
    assert config.edge["n_estimators"] == 100
    assert config.cloud["model"] == "xgboost"
    assert config.dashboard["port"] == 8501


def test_config_default_path():
    """Test loading from default config.yaml in project root."""
    config = Config.load("config.yaml")
    assert config.data["dataset"] in ("wsn-ds", "n-baiot")
```

- [ ] **Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_config.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'isox_iot.config'`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/config.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Config:
    data: dict
    edge: dict
    cloud: dict
    dashboard: dict

    @classmethod
    def load(cls, path: str = "config.yaml") -> Config:
        config_path = Path(path)
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(config_path, "r", encoding="utf-8") as f:
            config_dict = yaml.safe_load(f)
        return cls(
            data=config_dict.get("data", {}),
            edge=config_dict.get("edge", {}),
            cloud=config_dict.get("cloud", {}),
            dashboard=config_dict.get("dashboard", {}),
        )
```

- [ ] **Step 4: Create config.yaml**

```yaml
data:
  dataset: wsn-ds
  train_test_split: 0.2
  random_state: 42

edge:
  model: isolation_forest
  n_estimators: 100
  contamination: 0.05

cloud:
  model: xgboost
  xgboost:
    max_depth: 6
    learning_rate: 0.1
    n_estimators: 200
  random_forest:
    n_estimators: 200
    class_weight: balanced

dashboard:
  refresh_interval: 5
  port: 8501
```

- [ ] **Step 5: Run test to verify it passes**

```bash
uv run pytest tests/test_config.py -v
```

Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add src/isox_iot/config.py config.yaml tests/test_config.py
git commit -m "feat: add config loader with YAML support"
```

---

### Task 3: Custom Exceptions

**Files:**
- Create: `src/isox_iot/exceptions.py`

- [ ] **Step 1: Create exceptions module**

```python
# src/isox_iot/exceptions.py


class IsoXError(Exception):
    """Base exception for IsoX-IoT."""
    pass


class DatasetLoadError(IsoXError):
    """Failed to load dataset."""
    pass


class ModelNotTrainedError(IsoXError):
    """Model has not been trained yet."""
    pass


class PredictionError(IsoXError):
    """Prediction failed."""
    pass
```

- [ ] **Step 2: Verify import works**

```bash
uv run python -c "from isox_iot.exceptions import IsoXError, DatasetLoadError; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add src/isox_iot/exceptions.py
git commit -m "feat: add custom exception classes"
```

---

### Task 4: Dataset Loader

**Files:**
- Create: `src/isox_iot/data/loader.py`
- Create: `tests/test_loader.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_loader.py
import pandas as pd
import pytest

from isox_iot.data.loader import WSNDSAdapter, NBaIoTAdapter
from isox_iot.exceptions import DatasetLoadError


class TestWSNDSAdapter:
    def test_get_label_column(self):
        adapter = WSNDSAdapter()
        assert adapter.get_label_column() == "attack_type"

    def test_get_features_returns_list(self):
        adapter = WSNDSAdapter()
        features = adapter.get_features()
        assert isinstance(features, list)
        assert len(features) > 0

    def test_attack_types_mapping(self):
        adapter = WSNDSAdapter()
        assert adapter.ATTACK_TYPES["Normal"] == 0
        assert adapter.ATTACK_TYPES["Blackhole"] == 1

    def test_load_nonexistent_file_raises(self):
        adapter = WSNDSAdapter()
        with pytest.raises(DatasetLoadError):
            adapter.load("nonexistent.csv")

    def test_load_csv(self, tmp_path):
        adapter = WSNDSAdapter()
        features = adapter.get_features()
        df = pd.DataFrame({f: [1.0, 2.0] for f in features})
        df[adapter.get_label_column()] = ["Normal", "Blackhole"]
        csv_path = tmp_path / "test.csv"
        df.to_csv(csv_path, index=False)

        loaded = adapter.load(str(csv_path))
        assert len(loaded) == 2
        assert adapter.get_label_column() in loaded.columns


class TestNBaIoTAdapter:
    def test_default_device_id(self):
        adapter = NBaIoTAdapter()
        assert adapter.device_id == 1

    def test_custom_device_id(self):
        adapter = NBaIoTAdapter(device_id=5)
        assert adapter.device_id == 5

    def test_load_nonexistent_raises(self):
        adapter = NBaIoTAdapter()
        with pytest.raises(DatasetLoadError):
            adapter.load("nonexistent.csv")
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_loader.py -v
```

Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/data/loader.py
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

    def load(self, path: str) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DatasetLoadError(f"Dataset file not found: {path}")
        return pd.read_csv(csv_path)

    def get_features(self) -> list[str]:
        # N-BaIoT features vary by device; return all non-label columns
        return []

    def get_label_column(self) -> str:
        return "label"
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_loader.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/data/loader.py tests/test_loader.py
git commit -m "feat: add dataset loader with WSN-DS and N-BaIoT adapters"
```

---

### Task 5: Data Preprocessor

**Files:**
- Create: `src/isox_iot/data/preprocessor.py`
- Create: `tests/test_preprocessor.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_preprocessor.py
import numpy as np
import pandas as pd
import pytest

from isox_iot.data.preprocessor import DataPreprocessor


class TestDataPreprocessor:
    def test_fit_transform_returns_scaled_data(self):
        X = pd.DataFrame({"a": [1, 2, 3, 4, 5], "b": [10, 20, 30, 40, 50]})
        y = pd.Series(["Normal", "Normal", "Attack", "Attack", "Normal"])

        pp = DataPreprocessor()
        X_scaled, y_encoded = pp.fit_transform(X, y)

        assert X_scaled.shape == X.shape
        assert y_encoded.dtype in (np.int64, np.int32)
        assert set(y_encoded) == {0, 1}

    def test_transform_uses_fitted_scaler(self):
        X_train = pd.DataFrame({"a": [1, 2, 3], "b": [10, 20, 30]})
        y_train = pd.Series(["A", "B", "A"])
        X_test = pd.DataFrame({"a": [2], "b": [20]})

        pp = DataPreprocessor()
        pp.fit_transform(X_train, y_train)
        X_test_scaled = pp.transform(X_test)

        assert X_test_scaled.shape == (1, 2)

    def test_transform_before_fit_raises(self):
        pp = DataPreprocessor()
        with pytest.raises(Exception):
            pp.transform(pd.DataFrame({"a": [1]}))

    def test_label_classes_stored(self):
        X = pd.DataFrame({"a": [1, 2, 3]})
        y = pd.Series(["Normal", "Blackhole", "Flooding"])
        pp = DataPreprocessor()
        pp.fit_transform(X, y)
        assert list(pp.label_encoder.classes_) == ["Blackhole", "Flooding", "Normal"]
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_preprocessor.py -v
```

Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/data/preprocessor.py
from __future__ import annotations

from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler


class DataPreprocessor:
    """Data preprocessing pipeline: scaling + label encoding."""

    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()

    def fit_transform(self, X: pd.DataFrame, y: pd.Series) -> Tuple[np.ndarray, np.ndarray]:
        """Fit on training data and transform."""
        X_scaled = self.scaler.fit_transform(X)
        y_encoded = self.label_encoder.fit_transform(y)
        return X_scaled, y_encoded

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        """Transform new data using fitted scaler."""
        return self.scaler.transform(X)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_preprocessor.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/data/preprocessor.py tests/test_preprocessor.py
git commit -m "feat: add data preprocessor with scaling and label encoding"
```

---

### Task 6: Isolation Forest Detector

**Files:**
- Create: `src/isox_iot/edge/isolation_forest.py`
- Create: `tests/test_isolation_forest.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_isolation_forest.py
import numpy as np
import pytest

from isox_iot.edge.isolation_forest import IsolationForestDetector
from isox_iot.exceptions import ModelNotTrainedError


class TestIsolationForestDetector:
    def _make_data(self, n=200):
        rng = np.random.RandomState(42)
        X = rng.randn(n, 4)
        # Inject anomalies
        X[:10] += 10
        return X

    def test_predict_before_train_raises(self):
        det = IsolationForestDetector()
        with pytest.raises(ModelNotTrainedError):
            det.predict(np.array([[1, 2, 3, 4]]))

    def test_train_and_predict(self):
        X = self._make_data()
        det = IsolationForestDetector(n_estimators=50, contamination=0.05)
        det.train(X)

        preds = det.predict(X)
        assert preds.shape == (200,)
        assert set(np.unique(preds)) <= {-1, 1}

    def test_score_returns_float_array(self):
        X = self._make_data()
        det = IsolationForestDetector()
        det.train(X)

        scores = det.score(X)
        assert scores.dtype == np.float64
        assert scores.shape == (200,)

    def test_filter_anomalies_returns_subset(self):
        X = self._make_data()
        det = IsolationForestDetector(contamination=0.05)
        det.train(X)

        X_anomaly, scores = det.filter_anomalies(X)
        assert len(X_anomaly) <= 200
        assert len(X_anomaly) > 0
        assert len(scores) == len(X_anomaly)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_isolation_forest.py -v
```

Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/edge/isolation_forest.py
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
        """Train the model."""
        self.model.fit(X)
        self._is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict: 1=normal, -1=anomaly."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict(X)

    def score(self, X: np.ndarray) -> np.ndarray:
        """Anomaly scores (lower = more anomalous)."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.decision_function(X)

    def filter_anomalies(
        self, X: np.ndarray, threshold: float | None = None
    ) -> tuple[np.ndarray, np.ndarray]:
        """Filter out anomaly samples. Returns (anomaly_samples, anomaly_scores)."""
        scores = self.score(X)
        if threshold is None:
            threshold = np.percentile(scores, 5)
        anomaly_mask = scores < threshold
        return X[anomaly_mask], scores[anomaly_mask]
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_isolation_forest.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/edge/isolation_forest.py tests/test_isolation_forest.py
git commit -m "feat: add Isolation Forest edge detector"
```

---

### Task 7: XGBoost Classifier

**Files:**
- Create: `src/isox_iot/cloud/xgboost_classifier.py`
- Create: `tests/test_xgboost_classifier.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_xgboost_classifier.py
import numpy as np
import pandas as pd
import pytest

from isox_iot.cloud.xgboost_classifier import XGBoostAttackClassifier
from isox_iot.exceptions import ModelNotTrainedError


class TestXGBoostAttackClassifier:
    def _make_data(self, n=200):
        rng = np.random.RandomState(42)
        X = rng.randn(n, 4)
        y = rng.choice([0, 1, 2], size=n)
        return X, y

    def test_predict_before_train_raises(self):
        clf = XGBoostAttackClassifier()
        with pytest.raises(ModelNotTrainedError):
            clf.predict(np.array([[1, 2, 3, 4]]))

    def test_train_and_predict(self):
        X, y = self._make_data()
        clf = XGBoostAttackClassifier(params={"n_estimators": 10, "max_depth": 3})
        clf.train(X, y)

        preds = clf.predict(X)
        assert preds.shape == (200,)
        assert set(np.unique(preds)) <= {0, 1, 2}

    def test_predict_proba(self):
        X, y = self._make_data()
        clf = XGBoostAttackClassifier(params={"n_estimators": 10, "max_depth": 3})
        clf.train(X, y)

        proba = clf.predict_proba(X)
        assert proba.shape == (200, 3)
        assert np.allclose(proba.sum(axis=1), 1.0, atol=1e-5)

    def test_feature_importance(self):
        X, y = self._make_data()
        clf = XGBoostAttackClassifier(params={"n_estimators": 10, "max_depth": 3})
        clf.train(X, y)

        importance = clf.get_feature_importance(["f0", "f1", "f2", "f3"])
        assert isinstance(importance, pd.Series)
        assert len(importance) == 4
        assert importance.sum() > 0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_xgboost_classifier.py -v
```

Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/cloud/xgboost_classifier.py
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
        }
        merged = {**default_params, **(params or {})}
        self.model = xgb.XGBClassifier(**merged)
        self._is_trained = False

    def train(self, X: np.ndarray, y: np.ndarray) -> None:
        """Train the classifier."""
        self.model.fit(X, y)
        self._is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict attack types."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict class probabilities."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict_proba(X)

    def get_feature_importance(self, feature_names: list[str]) -> pd.Series:
        """Get feature importance scores."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        importance = self.model.feature_importances_
        return pd.Series(importance, index=feature_names).sort_values(ascending=False)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_xgboost_classifier.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/cloud/xgboost_classifier.py tests/test_xgboost_classifier.py
git commit -m "feat: add XGBoost attack classifier"
```

---

### Task 8: Random Forest Classifier

**Files:**
- Create: `src/isox_iot/cloud/random_forest.py`
- Create: `tests/test_random_forest.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_random_forest.py
import numpy as np
import pandas as pd
import pytest

from isox_iot.cloud.random_forest import RandomForestAttackClassifier
from isox_iot.exceptions import ModelNotTrainedError


class TestRandomForestAttackClassifier:
    def _make_data(self, n=200):
        rng = np.random.RandomState(42)
        X = rng.randn(n, 4)
        y = rng.choice([0, 1, 2], size=n)
        return X, y

    def test_predict_before_train_raises(self):
        clf = RandomForestAttackClassifier()
        with pytest.raises(ModelNotTrainedError):
            clf.predict(np.array([[1, 2, 3, 4]]))

    def test_train_and_predict(self):
        X, y = self._make_data()
        clf = RandomForestAttackClassifier(n_estimators=50)
        clf.train(X, y)

        preds = clf.predict(X)
        assert preds.shape == (200,)
        assert set(np.unique(preds)) <= {0, 1, 2}

    def test_feature_importance(self):
        X, y = self._make_data()
        clf = RandomForestAttackClassifier(n_estimators=50)
        clf.train(X, y)

        importance = clf.get_feature_importance(["f0", "f1", "f2", "f3"])
        assert isinstance(importance, pd.Series)
        assert len(importance) == 4
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_random_forest.py -v
```

Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/cloud/random_forest.py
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
        """Train the classifier."""
        self.model.fit(X, y)
        self._is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict attack types."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        return self.model.predict(X)

    def get_feature_importance(self, feature_names: list[str]) -> pd.Series:
        """Get feature importance scores."""
        if not self._is_trained:
            raise ModelNotTrainedError("Model has not been trained yet")
        importance = self.model.feature_importances_
        return pd.Series(importance, index=feature_names).sort_values(ascending=False)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_random_forest.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/cloud/random_forest.py tests/test_random_forest.py
git commit -m "feat: add Random Forest attack classifier"
```

---

### Task 9: Model Evaluator

**Files:**
- Create: `src/isox_iot/cloud/evaluator.py`
- Create: `tests/test_evaluator.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_evaluator.py
import numpy as np
import pandas as pd

from isox_iot.cloud.evaluator import ModelEvaluator


class TestModelEvaluator:
    def test_evaluate_returns_all_metrics(self):
        y_true = np.array([0, 0, 1, 1, 2, 2])
        y_pred = np.array([0, 0, 1, 2, 2, 2])

        ev = ModelEvaluator()
        results = ev.evaluate(y_true, y_pred)

        assert "accuracy" in results
        assert "precision" in results
        assert "recall" in results
        assert "f1" in results
        assert "confusion_matrix" in results
        assert "classification_report" in results
        assert 0 <= results["accuracy"] <= 1

    def test_evaluate_with_proba(self):
        y_true = np.array([0, 1, 2])
        y_pred = np.array([0, 1, 2])
        y_proba = np.array([[0.9, 0.05, 0.05], [0.1, 0.8, 0.1], [0.1, 0.1, 0.8]])

        ev = ModelEvaluator()
        results = ev.evaluate(y_true, y_pred, y_proba)

        assert "roc_auc" in results

    def test_compare_models(self):
        ev = ModelEvaluator()
        results_a = {
            "accuracy": 0.95, "precision": 0.94,
            "recall": 0.93, "f1": 0.935,
        }
        results_b = {
            "accuracy": 0.90, "precision": 0.89,
            "recall": 0.88, "f1": 0.885,
        }

        comparison = ev.compare_models({"XGB": results_a, "RF": results_b})
        assert isinstance(comparison, pd.DataFrame)
        assert "XGB" in comparison.index
        assert "RF" in comparison.index
        assert comparison.loc["XGB", "Accuracy"] > comparison.loc["RF", "Accuracy"]
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
uv run pytest tests/test_evaluator.py -v
```

Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Write implementation**

```python
# src/isox_iot/cloud/evaluator.py
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


class ModelEvaluator:
    """Model evaluation and comparison utility."""

    def evaluate(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_proba: np.ndarray | None = None,
    ) -> dict:
        """Compute comprehensive evaluation metrics."""
        results = {
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred, average="weighted", zero_division=0),
            "recall": recall_score(y_true, y_pred, average="weighted", zero_division=0),
            "f1": f1_score(y_true, y_pred, average="weighted", zero_division=0),
            "confusion_matrix": confusion_matrix(y_true, y_pred),
            "classification_report": classification_report(y_true, y_pred, zero_division=0),
        }

        if y_proba is not None:
            n_classes = y_proba.shape[1]
            if n_classes == 2:
                results["roc_auc"] = roc_auc_score(y_true, y_proba[:, 1])
            else:
                results["roc_auc"] = roc_auc_score(
                    y_true, y_proba, multi_class="ovr", average="weighted"
                )

        return results

    def compare_models(self, models_results: dict[str, dict]) -> pd.DataFrame:
        """Compare metrics across multiple models."""
        comparison = pd.DataFrame(
            {
                name: {
                    "Accuracy": r["accuracy"],
                    "Precision": r["precision"],
                    "Recall": r["recall"],
                    "F1": r["f1"],
                }
                for name, r in models_results.items()
            }
        ).T
        return comparison
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_evaluator.py -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/cloud/evaluator.py tests/test_evaluator.py
git commit -m "feat: add model evaluator with comparison support"
```

---

### Task 10: Streamlit Dashboard Skeleton

**Files:**
- Create: `src/isox_iot/dashboard/app.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Create shared test fixtures**

```python
# tests/conftest.py
import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_data():
    """Generate sample data for testing."""
    rng = np.random.RandomState(42)
    n = 200
    X = pd.DataFrame(
        {
            "packet_length": rng.uniform(20, 1500, n),
            "hop_count": rng.randint(1, 10, n),
            "energy_remaining": rng.uniform(0, 1, n),
            "rssi": rng.uniform(-100, 0, n),
        }
    )
    y = pd.Series(rng.choice(["Normal", "Blackhole", "Grayhole", "Flooding"], size=n, p=[0.7, 0.1, 0.1, 0.1]))
    return X, y
```

- [ ] **Step 2: Create Streamlit app**

```python
# src/isox_iot/dashboard/app.py
"""IsoX-IoT Situational Awareness Dashboard."""

import streamlit as st


def main():
    st.set_page_config(page_title="IsoX-IoT", layout="wide")
    st.title("IsoX-IoT 物联网态势感知大屏")

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("检测样本数", "—")
    with col2:
        st.metric("异常事件", "—")
    with col3:
        st.metric("检测准确率", "—")
    with col4:
        st.metric("平均延迟", "—")

    # Main content
    left, right = st.columns(2)

    with left:
        st.subheader("网络拓扑")
        st.info("拓扑可视化区域（待接入数据）")

        st.subheader("异常趋势")
        st.info("趋势图表区域（待接入数据）")

    with right:
        st.subheader("攻击类型分布")
        st.info("饼图区域（待接入数据）")

        st.subheader("模型性能")
        st.info("性能指标区域（待接入数据）")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Verify app loads without error**

```bash
uv run python -c "from isox_iot.dashboard.app import main; print('Import OK')"
```

Expected: `Import OK`

- [ ] **Step 4: Run all tests to confirm nothing is broken**

```bash
uv run pytest -v
```

Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/dashboard/app.py tests/conftest.py
git commit -m "feat: add Streamlit dashboard skeleton"
```

---

### Task 11: Final Integration & Verification

- [ ] **Step 1: Run full test suite with coverage**

```bash
uv run pytest -v --cov=isox_iot --cov-report=term-missing
```

Expected: All tests pass, coverage > 70%

- [ ] **Step 2: Verify dashboard runs**

```bash
uv run streamlit run src/isox_iot/dashboard/app.py --server.headless true
```

Expected: Streamlit starts on port 8501 without errors. Stop with Ctrl+C.

- [ ] **Step 3: Create data directories with .gitkeep**

```bash
touch data/raw/.gitkeep data/processed/.gitkeep
```

- [ ] **Step 4: Final commit**

```bash
git add -A
git commit -m "chore: add gitkeep files and finalize project scaffolding"
```
