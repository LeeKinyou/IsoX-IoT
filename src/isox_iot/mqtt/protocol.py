"""MQTT message protocol — topic definitions and serialization."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

# ── Topic definitions ──
TOPIC_DEVICE_TELEMETRY = "isox/device/+/telemetry"
TOPIC_EDGE_FILTERED = "isox/edge/filtered"
TOPIC_CLOUD_RESULT = "isox/cloud/result"
TOPIC_ALERT = "isox/alert"


def _to_json_serializable(obj):
    """Convert numpy types to JSON-serializable Python types."""
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def _clean_dict(d: dict) -> dict:
    """Ensure all dict values are JSON-serializable."""
    return {k: _to_json_serializable(v) for k, v in d.items()}


# ── Single packet ──

def encode_packet(pkt: dict) -> bytes:
    """Serialize a single sensor packet to JSON bytes."""
    return json.dumps(_clean_dict(pkt), ensure_ascii=False).encode("utf-8")


def decode_packet(data: bytes) -> dict:
    """Deserialize JSON bytes to a sensor packet dict."""
    return json.loads(data.decode("utf-8"))


# ── DataFrame (batch) ──

def encode_dataframe(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame to JSON bytes (orient='records')."""
    records = df.to_dict(orient="records")
    cleaned = [_clean_dict(r) for r in records]
    return json.dumps(cleaned, ensure_ascii=False).encode("utf-8")


def decode_dataframe(data: bytes) -> pd.DataFrame:
    """Deserialize JSON bytes to a DataFrame."""
    records = json.loads(data.decode("utf-8"))
    return pd.DataFrame(records)


# ── Detection result ──

def encode_result(result: dict) -> bytes:
    """Serialize a cloud detection result to JSON bytes."""
    return json.dumps(_clean_dict(result), ensure_ascii=False).encode("utf-8")


def decode_result(data: bytes) -> dict:
    """Deserialize JSON bytes to a detection result dict."""
    return json.loads(data.decode("utf-8"))


# ── Alert event ──

def encode_alert(alert: dict) -> bytes:
    """Serialize an alert event to JSON bytes."""
    return json.dumps(_clean_dict(alert), ensure_ascii=False).encode("utf-8")


def decode_alert(data: bytes) -> dict:
    """Deserialize JSON bytes to an alert event dict."""
    return json.loads(data.decode("utf-8"))
