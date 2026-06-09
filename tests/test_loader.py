import pandas as pd
import pytest

from isox_iot.data.loader import WSNDSAdapter, NBaIoTAdapter
from isox_iot.exceptions import DatasetLoadError


class TestWSNDSAdapter:
    def test_get_label_column(self):
        adapter = WSNDSAdapter()
        assert adapter.get_label_column() == "Attack type"

    def test_get_features_before_load_returns_empty(self):
        adapter = WSNDSAdapter()
        features = adapter.get_features()
        assert isinstance(features, list)
        assert len(features) == 0

    def test_get_features_after_load(self, tmp_path):
        adapter = WSNDSAdapter()
        df = pd.DataFrame({
            "feature_a": [1.0, 2.0],
            "feature_b": [3.0, 4.0],
            "Attack type": ["Normal", "Blackhole"],
        })
        csv_path = tmp_path / "test.csv"
        df.to_csv(csv_path, index=False)
        adapter.load(str(csv_path))
        features = adapter.get_features()
        assert len(features) == 2
        assert "Attack type" not in features

    def test_load_nonexistent_file_raises(self):
        adapter = WSNDSAdapter()
        with pytest.raises(DatasetLoadError):
            adapter.load("nonexistent.csv")

    def test_load_csv(self, tmp_path):
        adapter = WSNDSAdapter()
        df = pd.DataFrame({
            "feature_a": [1.0, 2.0],
            "feature_b": [3.0, 4.0],
            "Attack type": ["Normal", "Blackhole"],
        })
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

    def test_get_features_from_loaded_data(self, tmp_path):
        adapter = NBaIoTAdapter()
        df = pd.DataFrame(
            {
                "feature_a": [1.0, 2.0],
                "feature_b": [3.0, 4.0],
                "label": ["Benign", "Malware"],
            }
        )
        csv_path = tmp_path / "n-baiot.csv"
        df.to_csv(csv_path, index=False)

        adapter.load(str(csv_path))
        features = adapter.get_features()

        assert isinstance(features, list)
        assert len(features) == 2
        assert "label" not in features
        assert "feature_a" in features
        assert "feature_b" in features
