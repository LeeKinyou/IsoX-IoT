"""Tests for dashboard.data — pure data functions for the dashboard."""

import numpy as np
import pytest

from isox_iot.dashboard.data import (
    compute_kpi_metrics,
    compute_attack_distribution,
    compute_model_comparison,
    generate_alert_events,
    generate_sensor_readings,
    generate_traffic_flow,
    generate_wsn_topology,
    sample_detection_log,
)


class TestComputeKpiMetrics:
    """Tests for compute_kpi_metrics()."""

    @pytest.fixture
    def training_meta(self):
        return {
            "all_results": {
                "XGBoost": {"accuracy": 0.9971, "precision": 0.9971, "recall": 0.9971, "f1": 0.9971},
            },
            "all_times": {"XGBoost": 2.7},
            "if_eval": {"filter_rate": 0.049},
        }

    def test_returns_required_keys(self, training_meta):
        y_test = np.array([0, 0, 1, 1, 2])
        result = compute_kpi_metrics(y_test, training_meta)
        assert "total_samples" in result
        assert "anomaly_count" in result
        assert "accuracy" in result
        assert "avg_latency_ms" in result

    def test_total_samples(self, training_meta):
        y_test = np.array([0, 0, 1, 1, 2])
        result = compute_kpi_metrics(y_test, training_meta)
        assert result["total_samples"] == 5

    def test_anomaly_count(self, training_meta):
        y_test = np.array([0, 0, 1, 1, 2])
        result = compute_kpi_metrics(y_test, training_meta)
        assert result["anomaly_count"] == 3  # non-zero labels

    def test_accuracy_from_meta(self, training_meta):
        y_test = np.array([0, 0, 1, 1, 2])
        result = compute_kpi_metrics(y_test, training_meta)
        assert result["accuracy"] == pytest.approx(0.9971)

    def test_latency_computed(self, training_meta):
        y_test = np.array([0, 0, 1, 1, 2])
        result = compute_kpi_metrics(y_test, training_meta)
        assert result["avg_latency_ms"] > 0


class TestComputeAttackDistribution:
    """Tests for compute_attack_distribution()."""

    def test_returns_dict(self):
        y_test = np.array([0, 0, 0, 1, 1, 2])
        class_names = ["Normal", "Blackhole", "Grayhole"]
        result = compute_attack_distribution(y_test, class_names)
        assert isinstance(result, dict)

    def test_counts_correct(self):
        y_test = np.array([0, 0, 0, 1, 1, 2])
        class_names = ["Normal", "Blackhole", "Grayhole"]
        result = compute_attack_distribution(y_test, class_names)
        assert result["Normal"] == 3
        assert result["Blackhole"] == 2
        assert result["Grayhole"] == 1

    def test_empty_classes_excluded(self):
        y_test = np.array([0, 0, 1])
        class_names = ["Normal", "Blackhole", "Grayhole", "Flooding"]
        result = compute_attack_distribution(y_test, class_names)
        assert "Flooding" not in result


class TestComputeModelComparison:
    """Tests for compute_model_comparison()."""

    def test_returns_dict_of_dicts(self):
        all_results = {
            "XGBoost": {"accuracy": 0.99, "precision": 0.98, "recall": 0.97, "f1": 0.96},
            "MLP": {"accuracy": 0.95, "precision": 0.94, "recall": 0.93, "f1": 0.92},
        }
        result = compute_model_comparison(all_results)
        assert "XGBoost" in result
        assert "MLP" in result
        assert set(result["XGBoost"].keys()) == {"Accuracy", "Precision", "Recall", "F1"}


class TestSampleDetectionLog:
    """Tests for sample_detection_log()."""

    def test_returns_list_of_dicts(self):
        rng = np.random.RandomState(42)
        X_test = rng.randn(100, 5)
        y_test = np.array([0] * 80 + [1] * 10 + [2] * 10)
        y_pred = y_test.copy()
        class_names = ["Normal", "Blackhole", "Grayhole"]
        result = sample_detection_log(X_test, y_test, y_pred, class_names, n=5, random_state=42)
        assert isinstance(result, list)
        assert len(result) == 5

    def test_each_entry_has_fields(self):
        rng = np.random.RandomState(42)
        X_test = rng.randn(100, 5)
        y_test = np.array([0] * 80 + [1] * 10 + [2] * 10)
        y_pred = y_test.copy()
        class_names = ["Normal", "Blackhole", "Grayhole"]
        result = sample_detection_log(X_test, y_test, y_pred, class_names, n=3, random_state=42)
        for entry in result:
            assert "node_id" in entry
            assert "true_label" in entry
            assert "pred_label" in entry
            assert "is_correct" in entry
            assert "confidence" in entry

    def test_correctness_flag(self):
        rng = np.random.RandomState(42)
        X_test = rng.randn(100, 5)
        y_test = np.array([0] * 90 + [1] * 10)
        y_pred = np.array([0] * 95 + [1] * 5)  # 5 misclassified
        class_names = ["Normal", "Blackhole"]
        result = sample_detection_log(X_test, y_test, y_pred, class_names, n=100, random_state=42)
        correct_count = sum(1 for r in result if r["is_correct"])
        assert correct_count == 95


class TestGenerateWsnTopology:
    """Tests for generate_wsn_topology()."""

    def test_returns_graph(self):
        G = generate_wsn_topology(n_nodes=50, anomaly_ratio=0.1, random_state=42)
        assert G.number_of_nodes() == 50

    def test_nodes_have_attributes(self):
        G = generate_wsn_topology(n_nodes=30, anomaly_ratio=0.2, random_state=42)
        for node, data in G.nodes(data=True):
            assert "status" in data
            assert data["status"] in ("normal", "anomaly")
            assert "pos" in data

    def test_anomaly_ratio_approximate(self):
        G = generate_wsn_topology(n_nodes=100, anomaly_ratio=0.15, random_state=42)
        anomaly_count = sum(1 for _, d in G.nodes(data=True) if d["status"] == "anomaly")
        assert 5 <= anomaly_count <= 25  # roughly 15%

    def test_graph_is_connected(self):
        import networkx as nx
        G = generate_wsn_topology(n_nodes=50, anomaly_ratio=0.1, random_state=42)
        assert nx.is_connected(G)


class TestGenerateSensorReadings:
    """Tests for generate_sensor_readings()."""

    @pytest.fixture
    def G(self):
        return generate_wsn_topology(n_nodes=20, anomaly_ratio=0.2, random_state=42)

    def test_returns_list_of_dicts(self, G):
        readings = generate_sensor_readings(G, tick=0, random_state=42)
        assert isinstance(readings, list)
        assert len(readings) == 20

    def test_each_reading_has_fields(self, G):
        readings = generate_sensor_readings(G, tick=0, random_state=42)
        for r in readings:
            assert "node_id" in r
            assert "status" in r
            assert "temperature" in r
            assert "humidity" in r
            assert "energy" in r
            assert "rssi" in r
            assert "packet_rate" in r

    def test_energy_in_range(self, G):
        readings = generate_sensor_readings(G, tick=0, random_state=42)
        for r in readings:
            assert 0 <= r["energy"] <= 1

    def test_tick_changes_values(self, G):
        r0 = generate_sensor_readings(G, tick=0, random_state=42)
        r1 = generate_sensor_readings(G, tick=50, random_state=42)
        # Values should differ due to sinusoidal drift
        assert r0[0]["temperature"] != r1[0]["temperature"]


class TestGenerateTrafficFlow:
    """Tests for generate_traffic_flow()."""

    def test_returns_list_of_dicts(self):
        y_test = np.array([0, 0, 1, 1, 2])
        y_pred = y_test.copy()
        class_names = ["Normal", "Blackhole", "Grayhole"]
        packets = generate_traffic_flow(y_test, y_pred, class_names, n_packets=10, tick=0)
        assert isinstance(packets, list)
        assert len(packets) == 10

    def test_each_packet_has_fields(self):
        y_test = np.array([0, 0, 1, 1, 2])
        y_pred = y_test.copy()
        class_names = ["Normal", "Blackhole", "Grayhole"]
        packets = generate_traffic_flow(y_test, y_pred, class_names, n_packets=5, tick=0)
        for p in packets:
            assert "seq" in p
            assert "src_node" in p
            assert "dst_node" in p
            assert "protocol" in p
            assert "is_threat" in p
            assert "confidence" in p

    def test_threat_flag_consistent(self):
        y_test = np.array([0, 0, 0, 1, 1])
        y_pred = y_test.copy()
        class_names = ["Normal", "Blackhole"]
        packets = generate_traffic_flow(y_test, y_pred, class_names, n_packets=100, tick=0, random_state=42)
        for p in packets:
            assert isinstance(p["is_threat"], (bool, np.bool_))


class TestGenerateAlertEvents:
    """Tests for generate_alert_events()."""

    @pytest.fixture
    def G(self):
        return generate_wsn_topology(n_nodes=30, anomaly_ratio=0.2, random_state=42)

    def test_returns_list(self, G):
        alerts = generate_alert_events(G, tick=0, random_state=42)
        assert isinstance(alerts, list)

    def test_alerts_only_for_anomaly_nodes(self, G):
        alerts = generate_alert_events(G, tick=0, random_state=42)
        anomaly_ids = {n for n, d in G.nodes(data=True) if d["status"] == "anomaly"}
        for a in alerts:
            assert a["node_id"] in anomaly_ids

    def test_alert_has_severity(self, G):
        alerts = generate_alert_events(G, tick=0, random_state=42)
        for a in alerts:
            assert "severity" in a
            assert a["severity"] in ("critical", "high", "medium", "low")
