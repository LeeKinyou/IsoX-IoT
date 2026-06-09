"""Tests for the full device → edge → cloud pipeline."""

import numpy as np
import pandas as pd
import pytest

from isox_iot.device.sensor_node import SensorNetwork
from isox_iot.edge.gateway import EdgeGateway


class TestEndToEndPipeline:
    """Verify the three-layer architecture works end-to-end."""

    def test_device_generates_traffic(self):
        net = SensorNetwork(n_nodes=30, malicious_ratio=0.1, random_state=42)
        df = net.generate_batch(tick=0)
        assert len(df) == 30
        assert "Attack type" in df.columns

    def test_edge_filters_anomalies(self):
        net = SensorNetwork(n_nodes=50, malicious_ratio=0.1, random_state=42)
        df = net.generate_batch(tick=0)

        gw = EdgeGateway(contamination=0.1, random_state=42)
        suspicious = gw.filter(df)
        assert len(suspicious) < len(df)
        assert len(suspicious) > 0

    def test_edge_forwards_to_cloud(self):
        net = SensorNetwork(n_nodes=30, random_state=42)
        df = net.generate_batch(tick=0)

        gw = EdgeGateway(contamination=0.05, random_state=42)
        X, meta = gw.forward_to_cloud(df)
        assert X.shape[0] == 30
        assert "Attack type" in meta.columns

    def test_full_pipeline_preserves_labels(self):
        net = SensorNetwork(n_nodes=50, malicious_ratio=0.1, random_state=42)
        df = net.generate_batch(tick=0)

        gw = EdgeGateway(contamination=0.1, random_state=42)
        suspicious = gw.filter(df)

        # Suspicious rows should still have the label column
        assert "Attack type" in suspicious.columns

    def test_gateway_stats(self):
        net = SensorNetwork(n_nodes=100, malicious_ratio=0.1, random_state=42)
        gw = EdgeGateway(contamination=0.05, random_state=42)

        for tick in range(3):
            df = net.generate_batch(tick=tick)
            gw.filter(df)

        stats = gw.get_stats()
        assert stats["total_received"] == 300
        assert stats["total_filtered"] > 0
        assert 0 < stats["filter_rate"] < 1

    def test_multiple_batches(self):
        net = SensorNetwork(n_nodes=20, random_state=42)
        gw = EdgeGateway(contamination=0.1, random_state=42)

        results = []
        for tick in range(5):
            df = net.generate_batch(tick=tick)
            filtered = gw.filter(df)
            results.append(filtered)

        assert len(results) == 5
        stats = gw.get_stats()
        assert stats["total_received"] == 100
