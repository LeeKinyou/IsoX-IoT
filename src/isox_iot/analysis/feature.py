"""Feature analysis charts for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

from isox_iot.analysis.base import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_GRAY_DARK,
    save_fig, setup_style,
)


def plot_feature_importance(
    importance: pd.Series,
    name: str = "feature_importance",
    top_n: int = 20,
) -> Path:
    """Feature importance bar chart (horizontal)."""
    top = importance.nlargest(top_n).sort_values()
    fig, ax = plt.subplots(figsize=(8, max(6, top_n * 0.35)))
    ax.barh(range(len(top)), top.values, color=COLOR_PRIMARY, edgecolor=COLOR_GRAY_DARK)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(top.index)
    ax.set_xlabel("重要性")
    ax.set_title(f"特征重要性 Top {top_n}")
    return save_fig(fig, name, "feature")


def plot_pca_2d(
    X: np.ndarray,
    y: np.ndarray,
    class_names: list[str],
    name: str = "pca_visualization",
) -> Path:
    """PCA 2D visualization."""
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X)

    fig, ax = plt.subplots(figsize=(8, 6))
    colors = [COLOR_PRIMARY, COLOR_SECONDARY, "#A8D4F0", "#F5A8A0", "#6C8EBF"]
    for i, label in enumerate(class_names):
        mask = y == i
        ax.scatter(X_pca[mask, 0], X_pca[mask, 1],
                   c=colors[i % len(colors)], label=label, s=10, alpha=0.6)
    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
    ax.set_title("PCA 降维可视化")
    ax.legend()
    return save_fig(fig, name, "feature")


def plot_tsne_2d(
    X: np.ndarray,
    y: np.ndarray,
    class_names: list[str],
    name: str = "tsne_visualization",
    sample_size: int = 5000,
) -> Path:
    """t-SNE 2D visualization (with sampling for speed)."""
    if len(X) > sample_size:
        idx = np.random.choice(len(X), sample_size, replace=False)
        X_sample, y_sample = X[idx], y[idx]
    else:
        X_sample, y_sample = X, y

    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    X_tsne = tsne.fit_transform(X_sample)

    fig, ax = plt.subplots(figsize=(8, 6))
    colors = [COLOR_PRIMARY, COLOR_SECONDARY, "#A8D4F0", "#F5A8A0", "#6C8EBF"]
    for i, label in enumerate(class_names):
        mask = y_sample == i
        ax.scatter(X_tsne[mask, 0], X_tsne[mask, 1],
                   c=colors[i % len(colors)], label=label, s=10, alpha=0.6)
    ax.set_xlabel("t-SNE 1")
    ax.set_ylabel("t-SNE 2")
    ax.set_title("t-SNE 降维可视化")
    ax.legend()
    return save_fig(fig, name, "feature")


def generate_all(
    X: np.ndarray,
    y: np.ndarray,
    feature_importance: pd.Series,
    class_names: list[str],
) -> list[Path]:
    """Generate all feature analysis charts."""
    setup_style()
    return [
        plot_feature_importance(feature_importance),
        plot_pca_2d(X, y, class_names),
        plot_tsne_2d(X, y, class_names),
    ]
