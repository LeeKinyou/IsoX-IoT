"""Model comparison charts for paper."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from isox_iot.analysis.base import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_GRAY_DARK,
    COLOR_GRAY_MID, save_fig, setup_style,
)

# Extended color palette for multi-model comparison
MODEL_COLORS = [
    COLOR_PRIMARY,      # XGBoost - 浅蓝
    "#70AD47",          # Decision Tree - 绿色
    "#9B59B6",          # SVM - 紫色
    "#E67E22",          # MLP - 橙色
    "#1ABC9C",          # Naive Bayes - 青色
]


def plot_model_comparison(
    results: dict[str, dict[str, float]],
    name: str = "model_comparison",
) -> Path:
    """Grouped bar chart comparing models on multiple metrics."""
    metrics = list(next(iter(results.values())).keys())
    models = list(results.keys())
    x = np.arange(len(metrics))
    width = 0.8 / len(models)

    # Compute y-axis range to zoom into differences
    all_vals = [v for r in results.values() for v in r.values()]
    y_min = max(0, min(all_vals) - 0.01)
    y_max = min(1.0, max(all_vals) + 0.015)

    fig, ax = plt.subplots(figsize=(12, 5))
    for i, model in enumerate(models):
        vals = [results[model][m] for m in metrics]
        bars = ax.bar(x + i * width, vals, width, label=model,
                      color=MODEL_COLORS[i % len(MODEL_COLORS)], edgecolor=COLOR_GRAY_DARK)
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.0005,
                    f"{val:.3f}", ha="center", va="bottom", fontsize=7)

    ax.set_xticks(x + width * (len(models) - 1) / 2)
    ax.set_xticklabels(metrics)
    ax.set_ylabel("分数")
    ax.set_title("模型性能对比")
    ax.legend()
    ax.set_ylim(y_min, y_max)
    return save_fig(fig, name, "comparison")


def plot_radar(
    results: dict[str, dict[str, float]],
    name: str = "model_radar",
) -> Path:
    """Radar chart for multi-dimensional comparison."""
    metrics = list(next(iter(results.values())).keys())
    models = list(results.keys())
    n = len(metrics)
    angles = [i / n * 2 * math.pi for i in range(n)]
    angles += angles[:1]

    # Zoom into the range where differences exist
    all_vals = [v for r in results.values() for v in r.values()]
    r_min = max(0, min(all_vals) - 0.02)
    r_max = min(1.0, max(all_vals) + 0.01)

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    for i, model in enumerate(models):
        color = MODEL_COLORS[i % len(MODEL_COLORS)]
        vals = [results[model][m] for m in metrics]
        vals += vals[:1]
        ax.plot(angles, vals, color=color, label=model, linewidth=1.5)
        ax.fill(angles, vals, color=color, alpha=0.15)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics)
    ax.set_ylim(r_min, r_max)
    ax.set_title("模型性能雷达图", y=1.08)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.0))
    return save_fig(fig, name, "comparison")


def plot_training_time(
    times: dict[str, float],
    name: str = "training_time",
    time_label: str = "训练时间",
) -> Path:
    """Training/inference time comparison bar chart."""
    models = list(times.keys())
    vals = list(times.values())

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(models, vals, color=MODEL_COLORS[:len(models)], edgecolor=COLOR_GRAY_DARK)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                f"{val:.1f}s", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel(f"{time_label} (秒)")
    ax.set_title(f"模型{time_label}对比")
    return save_fig(fig, name, "comparison")


def generate_all(
    results: dict[str, dict[str, float]],
    times: dict[str, float] | None = None,
    time_label: str = "训练时间",
) -> list[Path]:
    """Generate all comparison charts."""
    setup_style()
    paths = [
        plot_model_comparison(results),
        plot_radar(results),
    ]
    if times:
        paths.append(plot_training_time(times, time_label=time_label))
    return paths
