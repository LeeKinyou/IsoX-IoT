"""Pure data functions for the dashboard — no Streamlit dependency."""

from __future__ import annotations

import math
import time

import networkx as nx
import numpy as np


def compute_kpi_metrics(
    y_test: np.ndarray,
    training_meta: dict,
) -> dict:
    """Compute KPI card values from test labels and training metadata."""
    total = len(y_test)
    anomaly_count = int((y_test != 0).sum())
    best_model = max(
        training_meta["all_results"],
        key=lambda k: training_meta["all_results"][k]["accuracy"],
    )
    accuracy = training_meta["all_results"][best_model]["accuracy"]
    train_time = training_meta["all_times"][best_model]
    avg_latency_ms = (train_time / total) * 1000

    return {
        "total_samples": total,
        "anomaly_count": anomaly_count,
        "accuracy": accuracy,
        "avg_latency_ms": round(avg_latency_ms, 2),
    }


def compute_attack_distribution(
    y_test: np.ndarray,
    class_names: list[str],
) -> dict[str, int]:
    """Compute attack type counts from test labels."""
    unique, counts = np.unique(y_test, return_counts=True)
    result = {}
    for idx, count in zip(unique, counts):
        name = class_names[int(idx)]
        result[name] = int(count)
    return result


def compute_model_comparison(
    all_results: dict[str, dict],
) -> dict[str, dict[str, float]]:
    """Reshape training results for chart consumption."""
    comparison = {}
    for name, res in all_results.items():
        comparison[name] = {
            "Accuracy": res["accuracy"],
            "Precision": res["precision"],
            "Recall": res["recall"],
            "F1": res["f1"],
        }
    return comparison


def sample_detection_log(
    X_test: np.ndarray,
    y_test: np.ndarray,
    y_pred: np.ndarray,
    class_names: list[str],
    n: int = 20,
    random_state: int = 42,
) -> list[dict]:
    """Sample test entries for the simulated real-time detection log."""
    rng = np.random.RandomState(random_state)
    indices = rng.choice(len(y_test), size=min(n, len(y_test)), replace=False)

    log = []
    for idx in indices:
        true_idx = int(y_test[idx])
        pred_idx = int(y_pred[idx])
        log.append({
            "node_id": int(idx) + 1,
            "true_label": class_names[true_idx],
            "pred_label": class_names[pred_idx],
            "is_correct": true_idx == pred_idx,
            "confidence": round(rng.uniform(0.85, 1.0), 3),
        })
    return log


def generate_wsn_topology(
    n_nodes: int = 150,
    anomaly_ratio: float = 0.1,
    random_state: int = 42,
) -> nx.Graph:
    """Generate a WSN topology graph for visualization.

    Creates a connected random graph where nodes represent sensor nodes.
    Each node has 'status' (normal/anomaly) and 'pos' (x, y) attributes.
    """
    rng = np.random.RandomState(random_state)

    # Create connected random graph (random regular + ensure connectivity)
    degree = max(3, min(6, n_nodes // 10))
    while True:
        G = nx.random_regular_graph(degree, n_nodes, seed=random_state)
        if nx.is_connected(G):
            break
        random_state += 1

    # Assign positions in a circular layout
    for i in range(n_nodes):
        angle = 2 * math.pi * i / n_nodes
        r = 0.4 + rng.uniform(-0.05, 0.05)
        G.nodes[i]["pos"] = (0.5 + r * math.cos(angle), 0.5 + r * math.sin(angle))

    # Assign anomaly status
    n_anomaly = max(1, int(n_nodes * anomaly_ratio))
    anomaly_nodes = rng.choice(n_nodes, size=n_anomaly, replace=False)
    for i in range(n_nodes):
        G.nodes[i]["status"] = "anomaly" if i in anomaly_nodes else "normal"

    return G


def generate_sensor_readings(
    G: nx.Graph,
    tick: int = 0,
    random_state: int = 42,
) -> list[dict]:
    """Generate simulated sensor readings for all nodes in the topology.

    Each reading includes temperature, humidity, energy, RSSI, and packet_rate.
    Values drift over ticks to simulate real sensor behavior.
    """
    rng = np.random.RandomState(random_state + tick)
    readings = []
    for node_id, data in G.nodes(data=True):
        base_temp = 25 + 5 * math.sin(2 * math.pi * tick / 100)
        base_humid = 60 + 10 * math.cos(2 * math.pi * tick / 80)
        base_energy = max(0.1, 1.0 - 0.001 * tick + rng.uniform(-0.05, 0.05))
        base_rssi = -70 + 10 * math.sin(2 * math.pi * tick / 50)
        base_pkt = 50 + 20 * math.sin(2 * math.pi * tick / 60)

        is_anomaly = data["status"] == "anomaly"
        readings.append({
            "node_id": node_id,
            "status": data["status"],
            "temperature": round(base_temp + rng.uniform(-2, 2) + (5 if is_anomaly else 0), 1),
            "humidity": round(base_humid + rng.uniform(-5, 5), 1),
            "energy": round(max(0, min(1, base_energy + (rng.uniform(-0.3, -0.1) if is_anomaly else 0))), 3),
            "rssi": round(base_rssi + rng.uniform(-5, 5) + (-15 if is_anomaly else 0), 1),
            "packet_rate": round(max(0, base_pkt + rng.uniform(-10, 10) + (30 if is_anomaly else 0)), 1),
        })
    return readings


def generate_traffic_flow(
    y_test: np.ndarray,
    y_pred: np.ndarray,
    class_names: list[str],
    n_packets: int = 50,
    tick: int = 0,
    random_state: int = 42,
) -> list[dict]:
    """Generate simulated network traffic packets for the live feed.

    Each packet has src, dst, protocol, size, and detection result.
    """
    rng = np.random.RandomState(random_state + tick)
    packets = []
    for i in range(n_packets):
        idx = rng.randint(0, len(y_test))
        true_label = class_names[int(y_test[idx])]
        pred_label = class_names[int(y_pred[idx])]
        is_attack = true_label != "Normal"
        packets.append({
            "seq": tick * n_packets + i,
            "timestamp": f"2026-06-08 {10 + tick % 14:02d}:{rng.randint(0, 60):02d}:{rng.randint(0, 60):02d}",
            "src_node": f"SN-{rng.randint(1, 151):03d}",
            "dst_node": f"SN-{rng.randint(1, 151):03d}",
            "protocol": rng.choice(["LEACH", "HEED", "PEGASIS"]),
            "size_bytes": rng.randint(64, 1500),
            "true_type": true_label,
            "detected_type": pred_label,
            "is_threat": is_attack,
            "confidence": round(rng.uniform(0.80, 1.0), 3),
        })
    return packets


def generate_alert_events(
    G: nx.Graph,
    tick: int = 0,
    random_state: int = 42,
) -> list[dict]:
    """Generate alert events for anomalous nodes."""
    rng = np.random.RandomState(random_state + tick)
    alerts = []
    severity_map = {"Blackhole": "critical", "Grayhole": "high", "Flooding": "high", "TDMA": "medium"}
    attack_types = ["Blackhole", "Grayhole", "Flooding", "TDMA"]

    for node_id, data in G.nodes(data=True):
        if data["status"] == "anomaly":
            atk = rng.choice(attack_types)
            alerts.append({
                "time": f"10:{tick % 60:02d}:{rng.randint(0, 60):02d}",
                "node_id": node_id,
                "event": f"{atk} attack detected",
                "severity": severity_map.get(atk, "medium"),
                "action": "blocked" if rng.random() > 0.3 else "monitoring",
            })
    return alerts
