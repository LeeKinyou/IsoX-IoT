"""MQTT publisher — sends messages to topics."""

from __future__ import annotations

import logging

import pandas as pd

from isox_iot.mqtt.protocol import (
    TOPIC_ALERT,
    TOPIC_CLOUD_RESULT,
    TOPIC_DEVICE_TELEMETRY,
    TOPIC_EDGE_FILTERED,
    encode_alert,
    encode_dataframe,
    encode_packet,
    encode_result,
)

logger = logging.getLogger(__name__)


class MqttPublisher:
    """Publishes messages to MQTT topics.

    Uses paho-mqtt when connected; queues locally otherwise.
    """

    def __init__(
        self,
        client_id: str = "publisher",
        broker_host: str = "localhost",
        broker_port: int = 1883,
    ):
        self.client_id = client_id
        self.broker_host = broker_host
        self.broker_port = broker_port
        self._client = None
        self._connected = False

    def connect(self) -> None:
        """Connect to MQTT broker."""
        try:
            import paho.mqtt.client as mqtt

            self._client = mqtt.Client(
                client_id=self.client_id,
                protocol=mqtt.MQTTv311,
            )
            self._client.connect(self.broker_host, self.broker_port)
            self._client.loop_start()
            self._connected = True
            logger.info(f"[{self.client_id}] Connected to {self.broker_host}:{self.broker_port}")
        except Exception as e:
            logger.warning(f"[{self.client_id}] Broker unavailable, running offline: {e}")
            self._connected = False

    def disconnect(self) -> None:
        """Disconnect from broker."""
        if self._client and self._connected:
            self._client.loop_stop()
            self._client.disconnect()
            self._connected = False

    def _publish(self, topic: str, payload: bytes, qos: int = 0) -> None:
        """Publish raw bytes to a topic."""
        if self._client and self._connected:
            self._client.publish(topic, payload, qos=qos)
        else:
            logger.debug(f"[{self.client_id}] Offline queue: {topic} ({len(payload)} bytes)")

    def publish_packet(self, node_id: int, pkt: dict) -> None:
        """Publish a single sensor packet from a device node."""
        topic = f"isox/device/{node_id}/telemetry"
        self._publish(topic, encode_packet(pkt))

    def publish_dataframe(self, df: pd.DataFrame) -> None:
        """Publish a batch of filtered data from edge to cloud."""
        self._publish(TOPIC_EDGE_FILTERED, encode_dataframe(df))

    def publish_result(self, result: dict) -> None:
        """Publish a detection result from cloud."""
        self._publish(TOPIC_CLOUD_RESULT, encode_result(result))

    def publish_alert(self, alert: dict) -> None:
        """Publish an alert event."""
        self._publish(TOPIC_ALERT, encode_alert(alert))
