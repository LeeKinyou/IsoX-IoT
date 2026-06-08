"""System architecture diagrams for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from isox_iot.analysis.base import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_GRAY_DARK, COLOR_GRAY_MID,
    save_fig, setup_style,
)


def plot_system_architecture() -> Path:
    """Edge-cloud collaborative architecture diagram."""
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")

    # Title
    ax.text(6, 6.5, "IsoX-IoT 边缘-云协同架构", ha="center", fontsize=16, fontweight="bold")

    # Edge layer
    edge_rect = mpatches.FancyBboxPatch((0.5, 4), 4.5, 2, boxstyle="round,pad=0.1",
                                         facecolor=COLOR_PRIMARY, alpha=0.3, edgecolor=COLOR_PRIMARY, linewidth=1.5)
    ax.add_patch(edge_rect)
    ax.text(2.75, 5.6, "边缘层", ha="center", fontsize=13, fontweight="bold")
    ax.text(2.75, 5.1, "Isolation Forest", ha="center", fontsize=11)
    ax.text(2.75, 4.6, "异常检测 + 初筛", ha="center", fontsize=10, color=COLOR_GRAY_MID)

    # Cloud layer
    cloud_rect = mpatches.FancyBboxPatch((7, 4), 4.5, 2, boxstyle="round,pad=0.1",
                                          facecolor=COLOR_SECONDARY, alpha=0.3, edgecolor=COLOR_SECONDARY, linewidth=1.5)
    ax.add_patch(cloud_rect)
    ax.text(9.25, 5.6, "云端层", ha="center", fontsize=13, fontweight="bold")
    ax.text(9.25, 5.1, "XGBoost / RF", ha="center", fontsize=11)
    ax.text(9.25, 4.6, "攻击分类 + 精细识别", ha="center", fontsize=10, color=COLOR_GRAY_MID)

    # Data source
    data_rect = mpatches.FancyBboxPatch((3, 1), 6, 1.5, boxstyle="round,pad=0.1",
                                         facecolor="#E8F0FE", edgecolor=COLOR_PRIMARY, linewidth=1.5)
    ax.add_patch(data_rect)
    ax.text(6, 2.1, "IoT 设备 / 网络流量数据", ha="center", fontsize=12)
    ax.text(6, 1.5, "WSN-DS / N-BaIoT", ha="center", fontsize=10, color=COLOR_GRAY_MID)

    # Arrows
    ax.annotate("", xy=(5, 5), xytext=(6, 2.5),
                arrowprops=dict(arrowstyle="->", color=COLOR_GRAY_DARK, lw=1.5))
    ax.annotate("", xy=(7, 5), xytext=(5.2, 5),
                arrowprops=dict(arrowstyle="->", color=COLOR_GRAY_DARK, lw=1.5))
    ax.text(5.5, 3.5, "预处理", ha="center", fontsize=9, color=COLOR_GRAY_MID)
    ax.text(6.1, 5.2, "异常样本", ha="center", fontsize=9, color=COLOR_GRAY_MID)

    return save_fig(fig, "system_architecture", "architecture")


def plot_data_pipeline() -> Path:
    """Data processing pipeline diagram."""
    fig, ax = plt.subplots(figsize=(14, 3))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 3)
    ax.axis("off")

    steps = [
        ("数据加载", "CSV → DataFrame"),
        ("缺失值填充", "SimpleImputer"),
        ("特征缩放", "StandardScaler"),
        ("标签编码", "LabelEncoder"),
        ("训练/测试划分", "80/20 Split"),
        ("模型训练", "XGBoost/RF"),
        ("评估", "Acc/F1/ROC"),
    ]

    for i, (title, desc) in enumerate(steps):
        x = 1 + i * 1.75
        color = COLOR_PRIMARY if i % 2 == 0 else COLOR_SECONDARY
        rect = mpatches.FancyBboxPatch((x, 0.8), 1.5, 1.4, boxstyle="round,pad=0.08",
                                        facecolor=color, alpha=0.3, edgecolor=color, linewidth=1)
        ax.add_patch(rect)
        ax.text(x + 0.75, 1.8, title, ha="center", fontsize=9, fontweight="bold")
        ax.text(x + 0.75, 1.2, desc, ha="center", fontsize=7, color=COLOR_GRAY_MID)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 1.6, 1.5), xytext=(x + 1.5, 1.5),
                        arrowprops=dict(arrowstyle="->", color=COLOR_GRAY_DARK, lw=1))

    ax.text(7, 2.7, "数据处理流水线", ha="center", fontsize=14, fontweight="bold")
    return save_fig(fig, "data_pipeline", "architecture")


def generate_all() -> list[Path]:
    """Generate all architecture diagrams."""
    setup_style()
    return [
        plot_system_architecture(),
        plot_data_pipeline(),
    ]
