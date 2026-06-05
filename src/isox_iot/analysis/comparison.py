"""Model comparison charts for paper."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from isox_iot.analysis.base import save_fig, setup_style


def plot_model_comparison(
    results: dict[str, dict[str, float]],
    name: str = "model_comparison",
) -> Path:
    """Grouped bar chart comparing models on multiple metrics."""
    metrics = list(next(iter(results.values())).keys())
    models = list(results.keys())
    x = np.arange(len(metrics))
    width = 0.8 / len(models)

    fig, ax = plt.subplots(figsize=(10, 5))
    grays = np.linspace(0.2, 0.7, len(models))
    for i, (model, gray) in enumerate(zip(models, grays)):
        vals = [results[model][m] for m in metrics]
        bars = ax.bar(x + i * width, vals, width, label=model,
                      color=str(gray), edgecolor="0.1")
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.003,
                    f"{val:.3f}", ha="center", va="bottom", fontsize=8)

    ax.set_xticks(x + width * (len(models) - 1) / 2)
    ax.set_xticklabels(metrics)
    ax.set_ylabel("分数")
    ax.set_title("模型性能对比")
    ax.legend()
    ax.set_ylim(0, 1.08)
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

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    grays = np.linspace(0.2, 0.7, len(models))
    for model, gray in zip(models, grays):
        vals = [results[model][m] for m in metrics]
        vals += vals[:1]
        ax.plot(angles, vals, color=str(gray), label=model, linewidth=1.5)
        ax.fill(angles, vals, color=str(gray), alpha=0.1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics)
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

    fig, ax = plt.subplots(figsize=(6, 4))
    grays = [str(g) for g in np.linspace(0.3, 0.7, len(models))]
    bars = ax.bar(models, vals, color=grays, edgecolor="0.1")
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
