import pytest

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

    assert config.data.dataset == "wsn-ds"
    assert config.data.train_test_split == 0.2
    assert config.edge.n_estimators == 100
    assert config.cloud.model == "xgboost"
    assert config.dashboard.port == 8501


def test_config_default_path(tmp_path, monkeypatch):
    yaml_content = """
data:
  dataset: wsn-ds
"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(yaml_content)
    monkeypatch.chdir(tmp_path)

    config = Config.load("config.yaml")
    assert config.data.dataset == "wsn-ds"


def test_config_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        Config.load(str(tmp_path / "nonexistent.yaml"))


def test_config_has_typed_fields():
    config = Config.load("config.yaml")
    assert isinstance(config.data.dataset, str)
    assert isinstance(config.data.train_test_split, float)
    assert isinstance(config.data.random_state, int)
    assert isinstance(config.edge.n_estimators, int)
    assert isinstance(config.edge.contamination, float)
    assert isinstance(config.cloud.model, str)
    assert isinstance(config.dashboard.refresh_interval, int)
    assert isinstance(config.dashboard.port, int)
