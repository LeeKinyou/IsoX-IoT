"""Tests for device.sensor_node — IoT sensor node simulation."""

import numpy as np
import pandas as pd
import pytest

from isox_iot.device.sensor_node import SensorNode, SensorNetwork


class TestSensorNode:
    """Tests for individual SensorNode."""

    def test_create_node(self):
        node = SensorNode(node_id=1, x=0.5, y=0.5)
        assert node.node_id == 1
        assert node.x == 0.5
        assert node.y == 0.5

    def test_initial_energy(self):
        node = SensorNode(node_id=1, x=0.0, y=0.0)
        assert node.energy == 1.0

    def test_generate_packet_returns_series(self):
        node = SensorNode(node_id=1, x=0.5, y=0.5)
        pkt = node.generate_packet(tick=0)
        assert isinstance(pkt, dict)

    def test_packet_has_wsnds_columns(self):
        node = SensorNode(node_id=1, x=0.5, y=0.5)
        pkt = node.generate_packet(tick=0)
        # Must have all WSN-DS columns
        assert " id" in pkt
        assert "Time" in pkt
        assert "Is_CH" in pkt
        assert "Attack type" in pkt
        assert "Expaned Energy" in pkt

    def test_energy_decreases_over_time(self):
        node = SensorNode(node_id=1, x=0.5, y=0.5, initial_energy=1.0)
        node.generate_packet(tick=0)
        e0 = node.energy
        node.generate_packet(tick=1)
        e1 = node.energy
        assert e1 < e0

    def test_node_type_normal(self):
        node = SensorNode(node_id=1, x=0.5, y=0.5, is_malicious=False)
        pkt = node.generate_packet(tick=0)
        assert pkt["Attack type"] == "Normal"

    def test_node_type_blackhole(self):
        node = SensorNode(node_id=1, x=0.5, y=0.5, is_malicious=True, attack_type="Blackhole")
        pkt = node.generate_packet(tick=0)
        assert pkt["Attack type"] == "Blackhole"

    def test_node_type_grayhole(self):
        node = SensorNode(node_id=2, x=0.3, y=0.7, is_malicious=True, attack_type="Grayhole")
        pkt = node.generate_packet(tick=0)
        assert pkt["Attack type"] == "Grayhole"

    def test_node_type_flooding(self):
        node = SensorNode(node_id=3, x=0.8, y=0.2, is_malicious=True, attack_type="Flooding")
        pkt = node.generate_packet(tick=0)
        assert pkt["Attack type"] == "Flooding"


class TestSensorNetwork:
    """Tests for SensorNetwork."""

    def test_create_network(self):
        net = SensorNetwork(n_nodes=50, random_state=42)
        assert len(net.nodes) == 50

    def test_network_has_malicious_nodes(self):
        net = SensorNetwork(n_nodes=100, malicious_ratio=0.1, random_state=42)
        malicious = [n for n in net.nodes if n.is_malicious]
        assert len(malicious) > 0

    def test_generate_batch(self):
        net = SensorNetwork(n_nodes=20, random_state=42)
        df = net.generate_batch(tick=0)
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 20

    def test_batch_columns_match_wsnds(self):
        net = SensorNetwork(n_nodes=10, random_state=42)
        df = net.generate_batch(tick=0)
        # Should have WSN-DS columns
        assert " id" in df.columns
        assert "Attack type" in df.columns
        assert len(df.columns) == 19

    def test_generate_stream_yields_frames(self):
        net = SensorNetwork(n_nodes=10, random_state=42)
        frames = list(net.generate_stream(n_ticks=3))
        assert len(frames) == 3
        for df in frames:
            assert isinstance(df, pd.DataFrame)
