"""Tests for mqtt module — IoT three-layer MQTT communication."""

import json
import time

import numpy as np
import pandas as pd
import pytest

from isox_iot.mqtt.protocol import (
    TOPIC_DEVICE_TELEMETRY,
    TOPIC_EDGE_FILTERED,
    TOPIC_CLOUD_RESULT,
    TOPIC_ALERT,
    encode_packet,
    decode_packet,
    encode_dataframe,
    decode_dataframe,
    encode_result,
    decode_result,
    encode_alert,
    decode_alert,
)


class TestProtocol:
    """Tests for message serialization."""

    def test_encode_packet_returns_bytes(self):
        pkt = {" id": 1, "Time": 0, "Is_CH": 0, "Attack type": "Normal"}
        msg = encode_packet(pkt)
        assert isinstance(msg, bytes)

    def test_decode_packet_roundtrip(self):
        pkt = {" id": 1, "Time": 0, "Is_CH": 0, "DATA_S": 5, "Attack type": "Normal"}
        msg = encode_packet(pkt)
        decoded = decode_packet(msg)
        assert decoded[" id"] == 1
        assert decoded["DATA_S"] == 5
        assert decoded["Attack type"] == "Normal"

    def test_encode_dataframe_returns_bytes(self):
        df = pd.DataFrame({" id": [1, 2], "Attack type": ["Normal", "Blackhole"]})
        msg = encode_dataframe(df)
        assert isinstance(msg, bytes)

    def test_decode_dataframe_roundtrip(self):
        df = pd.DataFrame({
            " id": [1, 2, 3],
            "Time": [0, 0, 0],
            "Attack type": ["Normal", "Blackhole", "Normal"],
        })
        msg = encode_dataframe(df)
        decoded = decode_dataframe(msg)
        assert len(decoded) == 3
        assert list(decoded["Attack type"]) == ["Normal", "Blackhole", "Normal"]

    def test_encode_result_returns_bytes(self):
        result = {
            "node_id": 1,
            "prediction": "Blackhole",
            "confidence": 0.95,
            "timestamp": "2026-06-08 10:00:00",
        }
        msg = encode_result(result)
        assert isinstance(msg, bytes)

    def test_decode_result_roundtrip(self):
        result = {"node_id": 1, "prediction": "Blackhole", "confidence": 0.95}
        msg = encode_result(result)
        decoded = decode_result(msg)
        assert decoded["node_id"] == 1
        assert decoded["prediction"] == "Blackhole"

    def test_encode_alert_returns_bytes(self):
        alert = {
            "node_id": 5,
            "event": "Blackhole attack detected",
            "severity": "critical",
            "timestamp": "2026-06-08 10:00:00",
        }
        msg = encode_alert(alert)
        assert isinstance(msg, bytes)

    def test_decode_alert_roundtrip(self):
        alert = {"node_id": 5, "event": "Blackhole detected", "severity": "critical"}
        msg = encode_alert(alert)
        decoded = decode_alert(msg)
        assert decoded["severity"] == "critical"

    def test_topic_constants_defined(self):
        assert TOPIC_DEVICE_TELEMETRY.startswith("isox/device")
        assert TOPIC_EDGE_FILTERED.startswith("isox/edge")
        assert TOPIC_CLOUD_RESULT.startswith("isox/cloud")
        assert TOPIC_ALERT.startswith("isox/alert")


class TestMqttPublisher:
    """Tests for MQTT publisher (mocked broker)."""

    def test_create_publisher(self):
        from isox_iot.mqtt.publisher import MqttPublisher
        pub = MqttPublisher(client_id="test_pub")
        assert pub.client_id == "test_pub"

    def test_publish_packet(self):
        from isox_iot.mqtt.publisher import MqttPublisher
        pub = MqttPublisher(client_id="test_pub")
        pkt = {" id": 1, "Attack type": "Normal"}
        # Should not raise even without broker (queued)
        pub.publish_packet(1, pkt)

    def test_publish_dataframe(self):
        from isox_iot.mqtt.publisher import MqttPublisher
        pub = MqttPublisher(client_id="test_pub")
        df = pd.DataFrame({" id": [1], "Attack type": ["Normal"]})
        pub.publish_dataframe(df)

    def test_publish_result(self):
        from isox_iot.mqtt.publisher import MqttPublisher
        pub = MqttPublisher(client_id="test_pub")
        pub.publish_result({"prediction": "Normal", "confidence": 0.99})

    def test_publish_alert(self):
        from isox_iot.mqtt.publisher import MqttPublisher
        pub = MqttPublisher(client_id="test_pub")
        pub.publish_alert({"event": "test", "severity": "low"})


class TestMqttSubscriber:
    """Tests for MQTT subscriber."""

    def test_create_subscriber(self):
        from isox_iot.mqtt.subscriber import MqttSubscriber
        sub = MqttSubscriber(client_id="test_sub")
        assert sub.client_id == "test_sub"

    def test_register_callback(self):
        from isox_iot.mqtt.subscriber import MqttSubscriber
        sub = MqttSubscriber(client_id="test_sub")
        received = []
        sub.on_device_telemetry(lambda pkt: received.append(pkt))
        assert len(sub._callbacks) > 0

    def test_simulate_message_delivery(self):
        from isox_iot.mqtt.subscriber import MqttSubscriber
        sub = MqttSubscriber(client_id="test_sub")
        received = []
        sub.on_device_telemetry(lambda pkt: received.append(pkt))

        # Simulate message delivery
        pkt = {" id": 1, "Attack type": "Normal"}
        sub._simulate_receive(TOPIC_DEVICE_TELEMETRY, encode_packet(pkt))
        assert len(received) == 1
        assert received[0][" id"] == 1


class TestMqttBus:
    """Integration test: publish → subscribe through message bus."""

    def test_device_to_edge_flow(self):
        from isox_iot.mqtt.publisher import MqttPublisher
        from isox_iot.mqtt.subscriber import MqttSubscriber

        edge_received = []
        pub = MqttPublisher(client_id="device_1")
        sub = MqttSubscriber(client_id="edge_gw")
        sub.on_device_telemetry(lambda pkt: edge_received.append(pkt))

        # Wire them together via simulate
        pkt = {" id": 1, "DATA_S": 5, "Attack type": "Normal"}
        msg = encode_packet(pkt)
        sub._simulate_receive(TOPIC_DEVICE_TELEMETRY, msg)

        assert len(edge_received) == 1
        assert edge_received[0]["DATA_S"] == 5

    def test_edge_to_cloud_flow(self):
        from isox_iot.mqtt.subscriber import MqttSubscriber

        cloud_received = []
        sub = MqttSubscriber(client_id="cloud_server")
        sub.on_edge_filtered(lambda df: cloud_received.append(df))

        df = pd.DataFrame({" id": [1, 2], "Attack type": ["Blackhole", "Grayhole"]})
        msg = encode_dataframe(df)
        sub._simulate_receive(TOPIC_EDGE_FILTERED, msg)

        assert len(cloud_received) == 1
        assert len(cloud_received[0]) == 2


class TestFullMqttPipeline:
    """End-to-end: Device → MQTT → Edge → MQTT → Cloud."""

    def test_full_pipeline(self):
        from isox_iot.device.sensor_node import SensorNetwork
        from isox_iot.edge.gateway import EdgeGateway
        from isox_iot.mqtt.publisher import MqttPublisher
        from isox_iot.mqtt.subscriber import MqttSubscriber

        # Wire up message collectors
        edge_packets = []
        cloud_batches = []
        alerts = []

        # Create components
        device_pub = MqttPublisher(client_id="device_net")
        edge_sub = MqttSubscriber(client_id="edge_gw")
        edge_pub = MqttPublisher(client_id="edge_gw_pub")
        cloud_sub = MqttSubscriber(client_id="cloud")

        edge_sub.on_device_telemetry(lambda pkt: edge_packets.append(pkt))
        cloud_sub.on_edge_filtered(lambda df: cloud_batches.append(df))
        cloud_sub.on_alert(lambda a: alerts.append(a))

        # Step 1: Device generates and "publishes" packets
        net = SensorNetwork(n_nodes=10, malicious_ratio=0.2, random_state=42)
        df = net.generate_batch(tick=0)

        for _, row in df.iterrows():
            pkt = row.to_dict()
            msg = encode_packet(pkt)
            # Simulate MQTT delivery to edge
            edge_sub._simulate_receive(
                f"isox/device/{int(pkt[' id'])}/telemetry", msg
            )

        assert len(edge_packets) == 10

        # Step 2: Edge filters and "publishes" suspicious to cloud
        edge_df = pd.DataFrame(edge_packets)
        gw = EdgeGateway(contamination=0.2, random_state=42)
        suspicious = gw.filter(edge_df)

        if len(suspicious) > 0:
            msg = encode_dataframe(suspicious)
            cloud_sub._simulate_receive(TOPIC_EDGE_FILTERED, msg)
            assert len(cloud_batches) == 1

        # Step 3: Verify data integrity through the pipeline
        stats = gw.get_stats()
        assert stats["total_received"] == 10
        assert stats["total_filtered"] > 0
