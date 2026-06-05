"""Model performance charts for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import roc_curve, auc, precision_recall_curve

from isox_iot.analysis.base import save_fig, setup_style


def plot_confusion_matrix(
    cm: np.ndarray,
    labels: list[str],
    name: str = "confusion_matrix",
) -> Path:
    """Confusion matrix heatmap."""
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="gray_r",
                xticklabels=labels, yticklabels=labels, ax=ax,
                cbar_kws={"shrink": 0.8})
    ax.set_xlabel("预测标签")
    ax.set_ylabel("真实标签")
    ax.set_title("混淆矩阵")
    suffix = "confusion_matrix" if name == "confusion_matrix" else f"{name}_confusion_matrix"
    return save_fig(fig, suffix, "model")


def plot_roc_curves(
    roc_data: dict[str, tuple[np.ndarray, np.ndarray, float]],
    name: str = "roc_curves",
) -> Path:
    """ROC curves for each class."""
    fig, ax = plt.subplots(figsize=(8, 6))
    grays = np.linspace(0.2, 0.8, len(roc_data))
    for (label, (fpr, tpr, roc_auc)), gray in zip(roc_data.items(), grays):
        ax.plot(fpr, tpr, color=str(gray), label=f"{label} (AUC={roc_auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.3)
    ax.set_xlabel("假正率 (FPR)")
    ax.set_ylabel("真正率 (TPR)")
    ax.set_title("ROC 曲线")
    ax.legend(loc="lower right")
    return save_fig(fig, name, "model")


def plot_precision_recall_curves(
    pr_data: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    name: str = "precision_recall",
) -> Path:
    """Precision-Recall curves for each class."""
    fig, ax = plt.subplots(figsize=(8, 6))
    grays = np.linspace(0.2, 0.8, len(pr_data))
    for (label, (recall, precision, _)), gray in zip(pr_data.items(), grays):
        ax.plot(recall, precision, color=str(gray), label=label)
    ax.set_xlabel("召回率 (Recall)")
    ax.set_ylabel("精确率 (Precision)")
    ax.set_title("Precision-Recall 曲线")
    ax.legend(loc="lower left")
    return save_fig(fig, name, "model")


def generate_all(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray,
    class_names: list[str],
) -> list[Path]:
    """Generate all model performance charts."""
    setup_style()
    from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(y_true, y_pred)
    paths = [plot_confusion_matrix(cm, class_names)]

    # ROC curves (one-vs-rest)
    roc_data = {}
    for i, name in enumerate(class_names):
        y_binary = (y_true == i).astype(int)
        fpr, tpr, _ = roc_curve(y_binary, y_proba[:, i])
        roc_data[name] = (fpr, tpr, auc(fpr, tpr))
    paths.append(plot_roc_curves(roc_data))

    # PR curves
    pr_data = {}
    for i, name in enumerate(class_names):
        y_binary = (y_true == i).astype(int)
        precision, recall, _ = precision_recall_curve(y_binary, y_proba[:, i])
        pr_data[name] = (recall, precision, None)
    paths.append(plot_precision_recall_curves(pr_data))

    return paths
