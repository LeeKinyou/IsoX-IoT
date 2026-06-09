"""Tests for dashboard.simulation — three-layer pipeline simulation."""

import numpy as np
import pytest

from isox_iot.dashboard.simulation import SimulationEngine, SimulationState


class TestSimulationEngine:
    """Tests for SimulationEngine."""

    def test_create_engine(self):
        engine = SimulationEngine(n_nodes=20, random_state=42)
        assert engine is not None

    def test_step_returns_state(self):
        engine = SimulationEngine(n_nodes=20, random_state=42)
        state = engine.step()
        assert isinstance(state, SimulationState)

    def test_step_generates_device_data(self):
        engine = SimulationEngine(n_nodes=20, random_state=42)
        state = engine.step()
        assert state.n_devices_sent == 20
        assert len(state.device_packets) == 20

    def test_edge_filters_data(self):
        engine = SimulationEngine(n_nodes=50, contamination=0.1, random_state=42)
        state = engine.step()
        assert state.edge_received == 50
        assert state.edge_filtered > 0
        assert state.edge_filtered < 50

    def test_mqtt_log_has_device_messages(self):
        engine = SimulationEngine(n_nodes=10, random_state=42)
        state = engine.step()
        device_msgs = [m for m in state.mqtt_log if m.source == "device"]
        assert len(device_msgs) == 10
        assert all("isox/device/" in m.topic for m in device_msgs)

    def test_mqtt_log_has_edge_message(self):
        engine = SimulationEngine(n_nodes=30, contamination=0.1, random_state=42)
        state = engine.step()
        edge_msgs = [m for m in state.mqtt_log if m.source == "edge"]
        assert len(edge_msgs) >= 1

    def test_timing_recorded(self):
        engine = SimulationEngine(n_nodes=20, random_state=42)
        state = engine.step()
        assert state.device_time_ms >= 0
        assert state.edge_time_ms >= 0

    def test_multiple_ticks(self):
        engine = SimulationEngine(n_nodes=10, random_state=42)
        s1 = engine.step()
        s2 = engine.step()
        assert s2.tick == 1
        assert len(engine.history) == 2

    def test_total_stats(self):
        engine = SimulationEngine(n_nodes=10, random_state=42)
        for _ in range(3):
            engine.step()
        stats = engine.total_stats
        assert stats["ticks"] == 3
        assert stats["total_packets"] == 30


class TestSimulationWithXGBoost:
    """Test simulation with actual XGBoost model (if available)."""

    @pytest.fixture
    def trained_engine(self):
        """Create engine with pre-trained XGBoost model."""
        import joblib
        try:
            model = joblib.load("models/cloud_xgboost.joblib")
            preprocessor = joblib.load("models/preprocessor.joblib")
        except FileNotFoundError:
            pytest.skip("Models not trained yet")

        return SimulationEngine(
            n_nodes=30,
            contamination=0.1,
            random_state=42,
            xgb_model=model,
            preprocessor=preprocessor,
        )

    def test_cloud_classifies(self, trained_engine):
        state = trained_engine.step()
        if state.edge_filtered > 0:
            assert len(state.cloud_results) > 0
            assert state.cloud_received > 0

    def test_cloud_results_have_prediction(self, trained_engine):
        state = trained_engine.step()
        for r in state.cloud_results:
            assert "prediction" in r
            assert "confidence" in r
            assert "true_label" in r

    def test_mqtt_log_has_cloud_messages(self, trained_engine):
        state = trained_engine.step()
        cloud_msgs = [m for m in state.mqtt_log if m.source == "cloud"]
        if state.cloud_results:
            assert len(cloud_msgs) > 0
