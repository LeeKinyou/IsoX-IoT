"""Dataset analysis charts for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from isox_iot.analysis.base import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_GRAY_DARK, COLOR_GRAY_LIGHT,
    save_fig, setup_style,
)


def plot_class_distribution(
    labels: pd.Series,
    name_prefix: str = "wsn_ds",
) -> Path:
    """Bar chart of class distribution."""
    counts = labels.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(range(len(counts)), counts.values, color=COLOR_PRIMARY, edgecolor=COLOR_GRAY_DARK)
    ax.set_xticks(range(len(counts)))
    ax.set_xticklabels(counts.index, rotation=15, ha="right")
    ax.set_ylabel("样本数量")
    ax.set_title("攻击类型分布")
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
                f"{val:,}", ha="center", va="bottom", fontsize=9)
    return save_fig(fig, f"{name_prefix}_class_distribution", "dataset")


def plot_class_pie(
    labels: pd.Series,
    name_prefix: str = "wsn_ds",
) -> Path:
    """Pie chart of class distribution."""
    counts = labels.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(7, 7))
    colors = [COLOR_PRIMARY, COLOR_SECONDARY, "#A8D4F0", "#F5A8A0", COLOR_GRAY_LIGHT]
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=counts.index, autopct="%1.1f%%",
        colors=colors[:len(counts)], textprops={"fontsize": 10},
    )
    ax.set_title("攻击类型占比")
    return save_fig(fig, f"{name_prefix}_class_pie", "dataset")


def plot_correlation_heatmap(
    df: pd.DataFrame,
    name_prefix: str = "wsn_ds",
) -> Path:
    """Feature correlation heatmap."""
    corr = df.corr()
    fig, ax = plt.subplots(figsize=(12, 10))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, cmap="Blues", center=0,
                square=True, linewidths=0.5, ax=ax,
                cbar_kws={"shrink": 0.8})
    ax.set_title("特征相关性矩阵")
    return save_fig(fig, f"{name_prefix}_feature_correlation", "dataset")


def plot_feature_boxplot(
    df: pd.DataFrame,
    name_prefix: str = "wsn_ds",
    max_features: int = 18,
) -> Path:
    """Feature distribution boxplots."""
    cols = df.columns[:max_features]
    fig, ax = plt.subplots(figsize=(14, 6))
    df[cols].boxplot(ax=ax, vert=True, patch_artist=True,
                     boxprops=dict(facecolor=COLOR_PRIMARY, alpha=0.6, edgecolor=COLOR_GRAY_DARK),
                     medianprops=dict(color=COLOR_SECONDARY))
    ax.set_title("特征分布箱线图")
    ax.set_xlabel("特征")
    ax.set_ylabel("值")
    plt.xticks(rotation=45, ha="right")
    return save_fig(fig, f"{name_prefix}_feature_boxplot", "dataset")


def generate_all_wsn_ds(df: pd.DataFrame, label_col: str = "Attack type") -> list[Path]:
    """Generate all WSN-DS dataset analysis charts."""
    setup_style()
    labels = df[label_col]
    features = df.drop(columns=[label_col])
    return [
        plot_class_distribution(labels),
        plot_class_pie(labels),
        plot_correlation_heatmap(features),
        plot_feature_boxplot(features),
    ]


def generate_all_nbaiot(df: pd.DataFrame) -> list[Path]:
    """Generate N-BaIoT dataset analysis charts."""
    setup_style()
    return [
        plot_correlation_heatmap(df, name_prefix="nbaiot"),
        plot_feature_boxplot(df, name_prefix="nbaiot", max_features=20),
    ]
