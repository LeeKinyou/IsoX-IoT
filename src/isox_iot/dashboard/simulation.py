"""Simulation engine — drives device → edge → cloud pipeline with MQTT."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from isox_iot.device.sensor_node import SensorNetwork
from isox_iot.edge.gateway import EdgeGateway
from isox_iot.mqtt.protocol import (
    TOPIC_EDGE_FILTERED,
    encode_dataframe,
    encode_packet,
)
from isox_iot.mqtt.publisher import MqttPublisher
from isox_iot.mqtt.subscriber import MqttSubscriber


@dataclass
class MqttMessage:
    """A single MQTT message for the log display."""
    direction: str       # "PUB" or "SUB"
    topic: str
    size_bytes: int
    source: str          # "device", "edge", "cloud"
    summary: str         # human-readable description


@dataclass
class SimulationState:
    """Accumulated state of one simulation tick."""
    tick: int = 0
    # Device layer
    device_packets: list[dict] = field(default_factory=list)
    device_df: pd.DataFrame | None = None
    n_devices_sent: int = 0
    # Edge layer
    edge_received: int = 0
    edge_filtered: int = 0
    edge_forwarded_df: pd.DataFrame | None = None
    # Cloud layer
    cloud_received: int = 0
    cloud_results: list[dict] = field(default_factory=list)
    # MQTT log
    mqtt_log: list[MqttMessage] = field(default_factory=list)
    # Timing
    device_time_ms: float = 0
    edge_time_ms: float = 0
    cloud_time_ms: float = 0


class SimulationEngine:
    """Runs the full device → MQTT → edge → MQTT → cloud pipeline."""

    def __init__(
        self,
        n_nodes: int = 150,
        malicious_ratio: float = 0.09,
        contamination: float = 0.05,
        random_state: int = 42,
        xgb_model=None,
        preprocessor=None,
    ):
        self.network = SensorNetwork(
            n_nodes=n_nodes,
            malicious_ratio=malicious_ratio,
            random_state=random_state,
        )
        self.gateway = EdgeGateway(
            contamination=contamination,
            random_state=random_state,
        )
        self.xgb_model = xgb_model
        self.preprocessor = preprocessor

        # MQTT communication (offline mode — no real broker needed)
        self.device_pub = MqttPublisher(client_id="device_network")
        self.edge_pub = MqttPublisher(client_id="edge_gateway")
        self.edge_sub = MqttSubscriber(client_id="edge_sub")
        self.cloud_sub = MqttSubscriber(client_id="cloud_sub")

        self._tick = 0
        self._history: list[SimulationState] = []

    def step(self) -> SimulationState:
        """Execute one simulation tick: device→edge→cloud."""
        state = SimulationState(tick=self._tick)
        mqtt_log: list[MqttMessage] = []

        # ── Step 1: Device layer — generate sensor data ──
        t0 = time.perf_counter()
        df = self.network.generate_batch(tick=self._tick)
        state.device_df = df
        state.device_packets = df.to_dict(orient="records")
        state.n_devices_sent = len(df)
        state.device_time_ms = (time.perf_counter() - t0) * 1000

        # MQTT: each device publishes its packet
        for _, row in df.iterrows():
            pkt = row.to_dict()
            node_id = int(pkt[" id"])
            payload = encode_packet(pkt)
            self.device_pub.publish_packet(node_id, pkt)
            mqtt_log.append(MqttMessage(
                direction="PUB", topic=f"isox/device/{node_id}/telemetry",
                size_bytes=len(payload), source="device",
                summary=f"SN-{node_id:03d} → edge | {pkt['Attack type']}",
            ))

        # ── Step 2: Edge layer — IF filtering ──
        t0 = time.perf_counter()
        state.edge_received = len(df)
        suspicious = self.gateway.filter(df)
        state.edge_filtered = len(suspicious)
        state.edge_time_ms = (time.perf_counter() - t0) * 1000

        # MQTT: edge forwards filtered batch to cloud
        if len(suspicious) > 0:
            state.edge_forwarded_df = suspicious
            payload = encode_dataframe(suspicious)
            self.edge_pub.publish_dataframe(suspicious)
            mqtt_log.append(MqttMessage(
                direction="PUB", topic=TOPIC_EDGE_FILTERED,
                size_bytes=len(payload), source="edge",
                summary=f"edge → cloud | {len(suspicious)} suspicious packets",
            ))

        # ── Step 3: Cloud layer — XGBoost classification ──
        t0 = time.perf_counter()
        if self.xgb_model is not None and self.preprocessor is not None and len(suspicious) > 0:
            feature_cols = [c for c in suspicious.columns if c != "Attack type"]
            X = suspicious[feature_cols].values.astype(float)
            # Impute NaN
            col_means = np.nanmean(X, axis=0)
            nan_mask = np.isnan(X)
            if nan_mask.any():
                X[nan_mask] = np.take(col_means, np.where(nan_mask)[1])

            preds = self.xgb_model.predict(X)
            probas = self.xgb_model.predict_proba(X)
            class_names = list(self.preprocessor.label_encoder.classes_)

            for i, (pred, proba) in enumerate(zip(preds, probas)):
                result = {
                    "node_id": int(suspicious.iloc[i].get(" id", i)),
                    "prediction": class_names[int(pred)],
                    "confidence": round(float(proba.max()), 3),
                    "true_label": suspicious.iloc[i].get("Attack type", "Unknown"),
                }
                state.cloud_results.append(result)
                mqtt_log.append(MqttMessage(
                    direction="PUB", topic="isox/cloud/result",
                    size_bytes=len(str(result).encode()), source="cloud",
                    summary=f"cloud → {result['prediction']} ({result['confidence']:.1%})",
                ))
            state.cloud_received = len(suspicious)
        state.cloud_time_ms = (time.perf_counter() - t0) * 1000

        state.mqtt_log = mqtt_log
        self._tick += 1
        self._history.append(state)
        return state

    @property
    def history(self) -> list[SimulationState]:
        return self._history

    @property
    def total_stats(self) -> dict:
        """Aggregate statistics across all ticks."""
        if not self._history:
            return {"ticks": 0, "total_packets": 0, "total_filtered": 0, "total_classified": 0}
        return {
            "ticks": len(self._history),
            "total_packets": sum(s.n_devices_sent for s in self._history),
            "total_filtered": sum(s.edge_filtered for s in self._history),
            "total_classified": sum(s.cloud_received for s in self._history),
            "total_correct": sum(
                1 for s in self._history for r in s.cloud_results
                if r["prediction"] == r["true_label"]
            ),
        }
