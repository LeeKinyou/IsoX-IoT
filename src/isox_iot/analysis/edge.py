"""Isolation Forest edge detection evaluation charts."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from isox_iot.analysis.base import (
    COLOR_BG,
    COLOR_GRAY_DARK,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    save_fig,
    setup_style,
)


def evaluate_if_predictions(
    y_true: np.ndarray,
    y_pred_if: np.ndarray,
    normal_label: int = 0,
) -> dict:
    """Evaluate IF anomaly detection against true binary labels.

    Args:
        y_true: True multi-class labels (0=Normal, 1+=attacks)
        y_pred_if: IF predictions (-1=anomaly, 1=normal)
        normal_label: Label value for normal class

    Returns:
        Dict with evaluation metrics.
    """
    # Convert to binary: 0=normal, 1=attack
    y_binary = (y_true != normal_label).astype(int)

    # Convert IF output: -1→1 (attack), 1→0 (normal)
    y_pred_binary = (y_pred_if == -1).astype(int)

    cm = confusion_matrix(y_binary, y_pred_binary, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()

    total = len(y_true)
    normal_count = (y_binary == 0).sum()
    attack_count = (y_binary == 1).sum()
    filtered = y_pred_binary.sum()
    filter_rate = filtered / total

    return {
        "accuracy": accuracy_score(y_binary, y_pred_binary),
        "precision": precision_score(y_binary, y_pred_binary, zero_division=0),
        "recall": recall_score(y_binary, y_pred_binary, zero_division=0),
        "f1": f1_score(y_binary, y_pred_binary, zero_division=0),
        "confusion_matrix": cm,
        "filter_rate": filter_rate,
        "total": total,
        "normal_count": normal_count,
        "attack_count": attack_count,
        "filtered": filtered,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
    }


def plot_if_confusion_matrix(
    cm: np.ndarray,
    name: str = "if_confusion_matrix",
) -> Path:
    """Plot IF binary confusion matrix (normal vs attack)."""
    setup_style()
    fig, ax = plt.subplots(figsize=(6, 5))

    labels = ["Normal", "Attack"]
    im = ax.imshow(cm, cmap="Blues", aspect="auto")

    for i in range(2):
        for j in range(2):
            color = "white" if cm[i, j] > cm.max() / 2 else COLOR_GRAY_DARK
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    fontsize=16, fontweight="bold", color=color)

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(labels)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title("Isolation Forest Confusion Matrix")

    fig.colorbar(im, ax=ax, shrink=0.8)
    return save_fig(fig, name, "edge")


def plot_contamination_sweep(
    y_true: np.ndarray,
    X_test: np.ndarray,
    contamination_values: list[float],
    random_state: int = 42,
    name: str = "contamination_sweep",
) -> Path:
    """Plot IF performance across different contamination thresholds."""
    from sklearn.ensemble import IsolationForest

    setup_style()

    precisions = []
    recalls = []
    f1s = []
    filter_rates = []

    y_binary = (y_true != 0).astype(int)
    attack_ratio = y_binary.mean()

    for contam in contamination_values:
        model = IsolationForest(
            n_estimators=100,
            contamination=contam,
            random_state=random_state,
            n_jobs=-1,
        )
        model.fit(X_test)  # unsupervised, fit on test for demo
        preds = model.predict(X_test)
        pred_binary = (preds == -1).astype(int)

        precisions.append(precision_score(y_binary, pred_binary, zero_division=0))
        recalls.append(recall_score(y_binary, pred_binary, zero_division=0))
        f1s.append(f1_score(y_binary, pred_binary, zero_division=0))
        filter_rates.append(pred_binary.mean())

    fig, ax1 = plt.subplots(figsize=(10, 6))

    ax1.plot(contamination_values, precisions, "o-", color=COLOR_PRIMARY,
             label="Precision", linewidth=2)
    ax1.plot(contamination_values, recalls, "s-", color=COLOR_SECONDARY,
             label="Recall", linewidth=2)
    ax1.plot(contamination_values, f1s, "^-", color="#70AD47",
             label="F1", linewidth=2)

    ax1.axhline(y=attack_ratio, color=COLOR_GRAY_DARK, linestyle="--",
                alpha=0.5, label=f"True attack ratio ({attack_ratio:.1%})")
    ax1.axvline(x=0.05, color="#FFC000", linestyle="--",
                alpha=0.7, label="Current (contamination=0.05)")

    ax1.set_xlabel("Contamination")
    ax1.set_ylabel("Score")
    ax1.set_title("IF Performance vs Contamination Threshold")
    ax1.legend(loc="center right")
    ax1.set_ylim(0, 1.05)
    ax1.set_xlim(min(contamination_values) - 0.01, max(contamination_values) + 0.01)

    ax2 = ax1.twinx()
    ax2.plot(contamination_values, filter_rates, "x--", color="#9B59B6",
             alpha=0.6, label="Filter rate")
    ax2.set_ylabel("Filter rate")
    ax2.legend(loc="upper left")

    return save_fig(fig, name, "edge")


def plot_if_vs_baselines(
    results: dict[str, dict],
    name: str = "if_vs_baselines",
) -> Path:
    """Bar chart comparing IF against baselines."""
    setup_style()

    methods = list(results.keys())
    metrics = ["precision", "recall", "f1", "filter_rate"]
    metric_labels = ["Precision", "Recall", "F1", "Filter Rate"]

    x = np.arange(len(metrics))
    width = 0.8 / len(methods)
    colors = [COLOR_PRIMARY, COLOR_SECONDARY, "#70AD47", "#FFC000"]

    fig, ax = plt.subplots(figsize=(12, 5))
    for i, method in enumerate(methods):
        vals = [results[method][m] for m in metrics]
        bars = ax.bar(x + i * width, vals, width, label=method,
                      color=colors[i % len(colors)], edgecolor=COLOR_GRAY_DARK)
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                    f"{val:.3f}", ha="center", va="bottom", fontsize=8)

    ax.set_xticks(x + width * (len(methods) - 1) / 2)
    ax.set_xticklabels(metric_labels)
    ax.set_ylabel("Score")
    ax.set_title("Isolation Forest vs Baselines")
    ax.legend()
    ax.set_ylim(0, 1.15)

    return save_fig(fig, name, "edge")


def generate_all(
    y_true: np.ndarray,
    y_pred_if: np.ndarray,
    X_test: np.ndarray,
) -> list[Path]:
    """Generate all IF evaluation charts."""
    setup_style()
    paths = []

    # 1. Confusion matrix
    if_eval = evaluate_if_predictions(y_true, y_pred_if)
    paths.append(plot_if_confusion_matrix(if_eval["confusion_matrix"]))

    # 2. Contamination sweep
    paths.append(plot_contamination_sweep(
        y_true, X_test,
        contamination_values=[0.01, 0.02, 0.03, 0.05, 0.08, 0.10, 0.15, 0.20, 0.30],
    ))

    # 3. IF vs baselines
    # Random filter (5%)
    rng = np.random.RandomState(42)
    y_random = rng.choice([0, 1], size=len(y_true), p=[0.95, 0.05])
    y_binary = (y_true != 0).astype(int)

    # No filter (all normal)
    y_none = np.zeros(len(y_true), dtype=int)

    # All attack (all anomaly)
    y_all = np.ones(len(y_true), dtype=int)

    baselines = {
        "IF (contamination=0.05)": if_eval,
        "Random 5%": {
            "precision": precision_score(y_binary, y_random, zero_division=0),
            "recall": recall_score(y_binary, y_random, zero_division=0),
            "f1": f1_score(y_binary, y_random, zero_division=0),
            "filter_rate": y_random.mean(),
        },
        "No filter": {
            "precision": 0,
            "recall": 0,
            "f1": 0,
            "filter_rate": 0.0,
        },
        "Filter all": {
            "precision": y_binary.mean(),
            "recall": 1.0,
            "f1": 2 * y_binary.mean() / (1 + y_binary.mean()),
            "filter_rate": 1.0,
        },
    }
    paths.append(plot_if_vs_baselines(baselines))

    return paths
