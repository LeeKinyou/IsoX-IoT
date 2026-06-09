"""MQTT subscriber — receives and dispatches messages."""

from __future__ import annotations

import logging
import re
from typing import Callable

from isox_iot.mqtt.protocol import (
    TOPIC_ALERT,
    TOPIC_CLOUD_RESULT,
    TOPIC_DEVICE_TELEMETRY,
    TOPIC_EDGE_FILTERED,
    decode_alert,
    decode_dataframe,
    decode_packet,
    decode_result,
)

logger = logging.getLogger(__name__)


class MqttSubscriber:
    """Subscribes to MQTT topics and dispatches to callbacks.

    Uses paho-mqtt when connected; supports simulated delivery for testing.
    """

    def __init__(
        self,
        client_id: str = "subscriber",
        broker_host: str = "localhost",
        broker_port: int = 1883,
    ):
        self.client_id = client_id
        self.broker_host = broker_host
        self.broker_port = broker_port
        self._client = None
        self._connected = False
        self._callbacks: dict[str, list[Callable]] = {}

    def connect(self) -> None:
        """Connect to MQTT broker and subscribe to all registered topics."""
        try:
            import paho.mqtt.client as mqtt

            self._client = mqtt.Client(
                client_id=self.client_id,
                protocol=mqtt.MQTTv311,
            )
            self._client.on_message = self._on_message
            self._client.connect(self.broker_host, self.broker_port)

            for topic in self._callbacks:
                self._client.subscribe(topic)
                logger.info(f"[{self.client_id}] Subscribed to {topic}")

            self._client.loop_start()
            self._connected = True
        except Exception as e:
            logger.warning(f"[{self.client_id}] Broker unavailable: {e}")

    def disconnect(self) -> None:
        if self._client and self._connected:
            self._client.loop_stop()
            self._client.disconnect()
            self._connected = False

    def _on_message(self, client, userdata, msg) -> None:
        """Internal callback for paho-mqtt."""
        self._dispatch(msg.topic, msg.payload)

    @staticmethod
    def _mqtt_match(pattern: str, topic: str) -> bool:
        """Match MQTT topic filter against topic string.

        Supports + (single level) and # (multi level) wildcards.
        """
        # Escape regex special chars, then convert MQTT wildcards
        p = pattern.replace(".", r"\.")
        p = p.replace("+", "[^/]+")
        p = p.replace("#", ".*")
        return bool(re.fullmatch(p, topic))

    def _dispatch(self, topic: str, payload: bytes) -> None:
        """Route incoming message to registered callbacks by topic pattern."""
        for pattern, callbacks in self._callbacks.items():
            if self._mqtt_match(pattern, topic):
                for cb in callbacks:
                    try:
                        cb(payload)
                    except Exception as e:
                        logger.error(f"Callback error on {topic}: {e}")

    def _simulate_receive(self, topic: str, payload: bytes) -> None:
        """Simulate receiving a message (for testing without broker)."""
        self._dispatch(topic, payload)

    # ── Registration methods ──

    def on_device_telemetry(self, callback: Callable[[dict], None]) -> None:
        """Register callback for device telemetry packets."""
        topic = TOPIC_DEVICE_TELEMETRY

        def _wrapper(payload: bytes):
            callback(decode_packet(payload))

        self._callbacks.setdefault(topic, []).append(_wrapper)
        if self._client and self._connected:
            self._client.subscribe(topic)

    def on_edge_filtered(self, callback: Callable, raw: bool = False) -> None:
        """Register callback for edge-filtered DataFrames.

        Args:
            callback: Receives DataFrame (or bytes if raw=True).
            raw: If True, pass raw bytes instead of decoded DataFrame.
        """
        topic = TOPIC_EDGE_FILTERED

        def _wrapper(payload: bytes):
            if raw:
                callback(payload)
            else:
                callback(decode_dataframe(payload))

        self._callbacks.setdefault(topic, []).append(_wrapper)
        if self._client and self._connected:
            self._client.subscribe(topic)

    def on_cloud_result(self, callback: Callable[[dict], None]) -> None:
        """Register callback for cloud detection results."""
        topic = TOPIC_CLOUD_RESULT

        def _wrapper(payload: bytes):
            callback(decode_result(payload))

        self._callbacks.setdefault(topic, []).append(_wrapper)
        if self._client and self._connected:
            self._client.subscribe(topic)

    def on_alert(self, callback: Callable[[dict], None]) -> None:
        """Register callback for alert events."""
        topic = TOPIC_ALERT

        def _wrapper(payload: bytes):
            callback(decode_alert(payload))

        self._callbacks.setdefault(topic, []).append(_wrapper)
        if self._client and self._connected:
            self._client.subscribe(topic)
