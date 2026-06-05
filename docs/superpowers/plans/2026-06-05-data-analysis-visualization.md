# 数据分析与可视化模块实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 IsoX-IoT 论文创建模块化的数据分析和可视化系统，生成学术论文风格的图表。

**Architecture:** 按图表类别拆分模块（dataset/model/feature/comparison/architecture），每个模块提供 `generate_all()` 函数，统一由 `run.py` 调用。使用 matplotlib + seaborn 生成 300dpi PNG 图表。

**Tech Stack:** matplotlib, seaborn, scikit-learn (PCA/t-SNE), numpy, pandas, joblib

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `src/isox_iot/analysis/__init__.py` | 包入口，导出 generate_all |
| `src/isox_iot/analysis/base.py` | 学术风格配置、save_fig() |
| `src/isox_iot/analysis/dataset.py` | 数据集分析图表 |
| `src/isox_iot/analysis/model.py` | 模型性能图表 |
| `src/isox_iot/analysis/feature.py` | 特征分析图表 |
| `src/isox_iot/analysis/comparison.py` | 模型对比图表 |
| `src/isox_iot/analysis/architecture.py` | 系统架构图 |
| `src/isox_iot/analysis/run.py` | 一键生成入口 |
| `tests/test_analysis.py` | 分析模块测试 |

---

### Task 1: base.py - 基础样式配置

**Files:**
- Create: `src/isox_iot/analysis/__init__.py`
- Create: `src/isox_iot/analysis/base.py`
- Create: `tests/test_analysis.py`

- [ ] **Step 1: 创建包入口**

```python
# src/isox_iot/analysis/__init__.py
"""Data analysis and visualization for IsoX-IoT paper."""
```

- [ ] **Step 2: 编写 base.py 测试**

```python
# tests/test_analysis.py
import matplotlib
matplotlib.use("Agg")

from isox_iot.analysis.base import setup_style, save_fig, get_output_dir


def test_setup_style_sets_academic_defaults():
    setup_style()
    import matplotlib.pyplot as plt
    assert plt.rcParams["font.size"] == 12
    assert plt.rcParams["axes.grid"] is False


def test_get_output_dir_creates_subdirs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out = get_output_dir("dataset")
    assert out.exists()
    assert out.name == "dataset"


def test_save_fig_saves_png(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3])
    path = save_fig(fig, "test_plot", "dataset")
    assert path.exists()
    assert path.suffix == ".png"
    plt.close(fig)
```

- [ ] **Step 3: 运行测试验证失败**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: FAIL (module not found)

- [ ] **Step 4: 实现 base.py**

```python
# src/isox_iot/analysis/base.py
"""Base style configuration for academic paper figures."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


OUTPUT_ROOT = Path("outputs/figures")


def setup_style() -> None:
    """Configure matplotlib for academic paper style."""
    plt.rcParams.update({
        "font.size": 12,
        "font.family": "serif",
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "axes.grid": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 10,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "lines.linewidth": 1.5,
        "lines.markersize": 6,
    })


def get_output_dir(subdir: str) -> Path:
    """Get or create output subdirectory."""
    out = OUTPUT_ROOT / subdir
    out.mkdir(parents=True, exist_ok=True)
    return out


def save_fig(fig: plt.Figure, name: str, subdir: str) -> Path:
    """Save figure as 300dpi PNG."""
    out = get_output_dir(subdir)
    path = out / f"{name}.png"
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return path
```

- [ ] **Step 5: 运行测试验证通过**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 6: 提交**

```bash
git add src/isox_iot/analysis/__init__.py src/isox_iot/analysis/base.py tests/test_analysis.py
git commit -m "feat(analysis): 添加基础样式配置模块"
```

---

### Task 2: dataset.py - 数据集分析图表

**Files:**
- Create: `src/isox_iot/analysis/dataset.py`
- Modify: `tests/test_analysis.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_analysis.py (追加)
import pandas as pd
import numpy as np


def test_class_distribution_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.dataset import plot_class_distribution
    setup_style()

    labels = pd.Series(["Normal"] * 100 + ["Blackhole"] * 50 + ["Grayhole"] * 30)
    path = plot_class_distribution(labels, "test_class_dist")
    assert path.exists()
    assert "class_distribution" in path.name


def test_correlation_heatmap_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.dataset import plot_correlation_heatmap
    setup_style()

    df = pd.DataFrame(np.random.rand(100, 5), columns=["a", "b", "c", "d", "e"])
    path = plot_correlation_heatmap(df, "test_corr")
    assert path.exists()
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py::test_class_distribution_creates_chart -v`
Expected: FAIL

- [ ] **Step 3: 实现 dataset.py**

```python
# src/isox_iot/analysis/dataset.py
"""Dataset analysis charts for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from isox_iot.analysis.base import save_fig, setup_style


def plot_class_distribution(
    labels: pd.Series,
    name_prefix: str = "wsn_ds",
) -> Path:
    """Bar chart of class distribution."""
    counts = labels.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(range(len(counts)), counts.values, color="0.3", edgecolor="0.1")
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
    colors = [str(i / len(counts)) for i in range(len(counts))]
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=counts.index, autopct="%1.1f%%",
        colors=colors, textprops={"fontsize": 10},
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
    sns.heatmap(corr, mask=mask, cmap="gray", center=0,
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
                     boxprops=dict(facecolor="0.9", color="0.3"),
                     medianprops=dict(color="0.0"))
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
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add src/isox_iot/analysis/dataset.py tests/test_analysis.py
git commit -m "feat(analysis): 添加数据集分析图表模块"
```

---

### Task 3: model.py - 模型性能图表

**Files:**
- Create: `src/isox_iot/analysis/model.py`
- Modify: `tests/test_analysis.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_analysis.py (追加)
def test_confusion_matrix_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.model import plot_confusion_matrix
    setup_style()

    cm = np.array([[50, 2], [3, 45]])
    labels = ["Normal", "Attack"]
    path = plot_confusion_matrix(cm, labels, "test_cm")
    assert path.exists()
    assert "confusion_matrix" in path.name


def test_roc_curves_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.model import plot_roc_curves
    setup_style()

    from sklearn.metrics import roc_curve, auc
    y_true = np.array([0, 0, 1, 1, 1])
    y_score = np.array([0.1, 0.4, 0.6, 0.8, 0.9])
    fpr, tpr, _ = roc_curve(y_true, y_score)
    roc_data = {"Normal vs Rest": (fpr, tpr, auc(fpr, tpr))}
    path = plot_roc_curves(roc_data, "test_roc")
    assert path.exists()
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py::test_confusion_matrix_creates_chart -v`
Expected: FAIL

- [ ] **Step 3: 实现 model.py**

```python
# src/isox_iot/analysis/model.py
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
    return save_fig(fig, name, "model")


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
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add src/isox_iot/analysis/model.py tests/test_analysis.py
git commit -m "feat(analysis): 添加模型性能图表模块"
```

---

### Task 4: feature.py - 特征分析图表

**Files:**
- Create: `src/isox_iot/analysis/feature.py`
- Modify: `tests/test_analysis.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_analysis.py (追加)
def test_feature_importance_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.feature import plot_feature_importance
    setup_style()

    import pandas as pd
    importance = pd.Series([0.3, 0.2, 0.15, 0.1, 0.05],
                           index=["f1", "f2", "f3", "f4", "f5"])
    path = plot_feature_importance(importance, "test_importance")
    assert path.exists()
    assert "feature_importance" in path.name


def test_pca_visualization_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.feature import plot_pca_2d
    setup_style()

    X = np.random.rand(200, 10)
    y = np.array([0] * 100 + [1] * 100)
    path = plot_pca_2d(X, y, ["Normal", "Attack"], "test_pca")
    assert path.exists()
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py::test_feature_importance_creates_chart -v`
Expected: FAIL

- [ ] **Step 3: 实现 feature.py**

```python
# src/isox_iot/analysis/feature.py
"""Feature analysis charts for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

from isox_iot.analysis.base import save_fig, setup_style


def plot_feature_importance(
    importance: pd.Series,
    name: str = "feature_importance",
    top_n: int = 20,
) -> Path:
    """Feature importance bar chart (horizontal)."""
    top = importance.head(top_n).sort_values()
    fig, ax = plt.subplots(figsize=(8, max(6, top_n * 0.35)))
    ax.barh(range(len(top)), top.values, color="0.4", edgecolor="0.2")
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
    grays = np.linspace(0.1, 0.8, len(class_names))
    for i, (label, gray) in enumerate(zip(class_names, grays)):
        mask = y == i
        ax.scatter(X_pca[mask, 0], X_pca[mask, 1],
                   c=str(gray), label=label, s=10, alpha=0.6)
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
        X, y = X[idx], y[idx]

    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    X_tsne = tsne.fit_transform(X)

    fig, ax = plt.subplots(figsize=(8, 6))
    grays = np.linspace(0.1, 0.8, len(class_names))
    for i, (label, gray) in enumerate(zip(class_names, grays)):
        mask = y == i
        ax.scatter(X_tsne[mask, 0], X_tsne[mask, 1],
                   c=str(gray), label=label, s=10, alpha=0.6)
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
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add src/isox_iot/analysis/feature.py tests/test_analysis.py
git commit -m "feat(analysis): 添加特征分析图表模块"
```

---

### Task 5: comparison.py - 模型对比图表

**Files:**
- Create: `src/isox_iot/analysis/comparison.py`
- Modify: `tests/test_analysis.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_analysis.py (追加)
def test_model_comparison_bar_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.comparison import plot_model_comparison
    setup_style()

    results = {
        "XGBoost": {"Accuracy": 0.99, "Precision": 0.98, "Recall": 0.99, "F1": 0.985},
        "Random Forest": {"Accuracy": 0.97, "Precision": 0.96, "Recall": 0.97, "F1": 0.965},
    }
    path = plot_model_comparison(results, "test_comparison")
    assert path.exists()
    assert "comparison" in path.name
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py::test_model_comparison_bar_creates_chart -v`
Expected: FAIL

- [ ] **Step 3: 实现 comparison.py**

```python
# src/isox_iot/analysis/comparison.py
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
) -> Path:
    """Training time comparison bar chart."""
    models = list(times.keys())
    vals = list(times.values())

    fig, ax = plt.subplots(figsize=(6, 4))
    grays = np.linspace(0.3, 0.7, len(models))
    bars = ax.bar(models, vals, color=grays, edgecolor="0.1")
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                f"{val:.1f}s", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("训练时间 (秒)")
    ax.set_title("模型训练时间对比")
    return save_fig(fig, name, "comparison")


def generate_all(
    results: dict[str, dict[str, float]],
    times: dict[str, float] | None = None,
) -> list[Path]:
    """Generate all comparison charts."""
    setup_style()
    paths = [
        plot_model_comparison(results),
        plot_radar(results),
    ]
    if times:
        paths.append(plot_training_time(times))
    return paths
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add src/isox_iot/analysis/comparison.py tests/test_analysis.py
git commit -m "feat(analysis): 添加模型对比图表模块"
```

---

### Task 6: architecture.py - 系统架构图

**Files:**
- Create: `src/isox_iot/analysis/architecture.py`
- Modify: `tests/test_analysis.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_analysis.py (追加)
def test_system_architecture_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.architecture import plot_system_architecture
    setup_style()

    path = plot_system_architecture()
    assert path.exists()
    assert "architecture" in path.name
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py::test_system_architecture_creates_chart -v`
Expected: FAIL

- [ ] **Step 3: 实现 architecture.py**

```python
# src/isox_iot/analysis/architecture.py
"""System architecture diagrams for paper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from isox_iot.analysis.base import save_fig, setup_style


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
                                         facecolor="0.9", edgecolor="0.4", linewidth=1.5)
    ax.add_patch(edge_rect)
    ax.text(2.75, 5.6, "边缘层", ha="center", fontsize=13, fontweight="bold")
    ax.text(2.75, 5.1, "Isolation Forest", ha="center", fontsize=11)
    ax.text(2.75, 4.6, "异常检测 + 初筛", ha="center", fontsize=10, color="0.4")

    # Cloud layer
    cloud_rect = mpatches.FancyBboxPatch((7, 4), 4.5, 2, boxstyle="round,pad=0.1",
                                          facecolor="0.9", edgecolor="0.4", linewidth=1.5)
    ax.add_patch(cloud_rect)
    ax.text(9.25, 5.6, "云端层", ha="center", fontsize=13, fontweight="bold")
    ax.text(9.25, 5.1, "XGBoost / RF", ha="center", fontsize=11)
    ax.text(9.25, 4.6, "攻击分类 + 精细识别", ha="center", fontsize=10, color="0.4")

    # Data source
    data_rect = mpatches.FancyBboxPatch((3, 1), 6, 1.5, boxstyle="round,pad=0.1",
                                         facecolor="0.95", edgecolor="0.5", linewidth=1.5)
    ax.add_patch(data_rect)
    ax.text(6, 2.1, "IoT 设备 / 网络流量数据", ha="center", fontsize=12)
    ax.text(6, 1.5, "WSN-DS / N-BaIoT", ha="center", fontsize=10, color="0.4")

    # Arrows
    ax.annotate("", xy=(5, 5), xytext=(6, 2.5),
                arrowprops=dict(arrowstyle="->", color="0.3", lw=1.5))
    ax.annotate("", xy=(7, 5), xytext=(5.2, 5),
                arrowprops=dict(arrowstyle="->", color="0.3", lw=1.5))
    ax.text(5.5, 3.5, "预处理", ha="center", fontsize=9, color="0.5")
    ax.text(6.1, 5.2, "异常样本", ha="center", fontsize=9, color="0.5")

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
        rect = mpatches.FancyBboxPatch((x, 0.8), 1.5, 1.4, boxstyle="round,pad=0.08",
                                        facecolor="0.92", edgecolor="0.4", linewidth=1)
        ax.add_patch(rect)
        ax.text(x + 0.75, 1.8, title, ha="center", fontsize=9, fontweight="bold")
        ax.text(x + 0.75, 1.2, desc, ha="center", fontsize=7, color="0.4")
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 1.6, 1.5), xytext=(x + 1.5, 1.5),
                        arrowprops=dict(arrowstyle="->", color="0.3", lw=1))

    ax.text(7, 2.7, "数据处理流水线", ha="center", fontsize=14, fontweight="bold")
    return save_fig(fig, "data_pipeline", "architecture")


def generate_all() -> list[Path]:
    """Generate all architecture diagrams."""
    setup_style()
    return [
        plot_system_architecture(),
        plot_data_pipeline(),
    ]
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add src/isox_iot/analysis/architecture.py tests/test_analysis.py
git commit -m "feat(analysis): 添加系统架构图模块"
```

---

### Task 7: run.py - 一键生成入口

**Files:**
- Create: `src/isox_iot/analysis/run.py`
- Modify: `src/isox_iot/analysis/__init__.py`

- [ ] **Step 1: 实现 run.py**

```python
# src/isox_iot/analysis/run.py
"""One-click generation of all analysis charts."""

from __future__ import annotations

import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from isox_iot.analysis import architecture, comparison, dataset, feature, model
from isox_iot.analysis.base import setup_style
from isox_iot.data.loader import NBaIoTAdapter, WSNDSAdapter


def run_all() -> None:
    """Generate all charts for the paper."""
    setup_style()
    t0 = time.time()
    all_paths: list[Path] = []

    # --- WSN-DS ---
    print("Generating WSN-DS charts...")
    wsn_adapter = WSNDSAdapter()
    wsn_df = wsn_adapter.load("data/raw/WSN-DS.csv")
    all_paths.extend(dataset.generate_all_wsn_ds(wsn_df))

    # Model performance (requires trained model)
    print("Generating model performance charts...")
    cloud_model = joblib.load("models/cloud_xgboost.joblib")
    preprocessor = joblib.load("models/preprocessor.joblib")

    label_col = wsn_adapter.get_label_column()
    feature_cols = wsn_adapter.get_features()
    X = wsn_df[feature_cols]
    y = wsn_df[label_col]

    X_processed, y_encoded = preprocessor.fit_transform(X, y)
    y_pred = cloud_model.predict(X_processed)
    y_proba = cloud_model.predict_proba(X_processed)

    class_names = list(preprocessor.label_encoder.classes_)
    all_paths.extend(model.generate_all(y_encoded, y_pred, y_proba, class_names))

    # Feature importance
    print("Generating feature charts...")
    importance = cloud_model.get_feature_importance(feature_cols)
    all_paths.extend(feature.generate_all(X_processed, y_encoded, importance, class_names))

    # --- N-BaIoT ---
    print("Generating N-BaIoT charts...")
    nbaiot_adapter = NBaIoTAdapter()
    nbaiot_df = nbaiot_adapter.load("data/raw/N-BaIoT.csv")
    all_paths.extend(dataset.generate_all_nbaiot(nbaiot_df))

    # --- Comparison ---
    print("Generating comparison charts...")
    # Train RF for comparison
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split

    X_train, X_test, y_train, y_test = train_test_split(
        X_processed, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded,
    )

    rf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    t_rf = time.time()
    rf.fit(X_train, y_train)
    rf_time = time.time() - t_rf

    t_xgb = time.time()
    cloud_model.predict(X_test)  # already trained, measure predict time
    xgb_time = time.time() - t_xgb

    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

    xgb_pred = cloud_model.predict(X_test)
    rf_pred = rf.predict(X_test)

    comparison_results = {
        "XGBoost": {
            "Accuracy": accuracy_score(y_test, xgb_pred),
            "Precision": precision_score(y_test, xgb_pred, average="weighted", zero_division=0),
            "Recall": recall_score(y_test, xgb_pred, average="weighted", zero_division=0),
            "F1": f1_score(y_test, xgb_pred, average="weighted", zero_division=0),
        },
        "Random Forest": {
            "Accuracy": accuracy_score(y_test, rf_pred),
            "Precision": precision_score(y_test, rf_pred, average="weighted", zero_division=0),
            "Recall": recall_score(y_test, rf_pred, average="weighted", zero_division=0),
            "F1": f1_score(y_test, rf_pred, average="weighted", zero_division=0),
        },
    }
    all_paths.extend(comparison.generate_all(comparison_results, {"XGBoost": xgb_time, "Random Forest": rf_time}))

    # --- Architecture ---
    print("Generating architecture diagrams...")
    all_paths.extend(architecture.generate_all())

    print(f"\nDone in {time.time() - t0:.1f}s")
    print(f"Generated {len(all_paths)} charts:")
    for p in all_paths:
        print(f"  {p}")


if __name__ == "__main__":
    run_all()
```

- [ ] **Step 2: 更新 __init__.py**

```python
# src/isox_iot/analysis/__init__.py
"""Data analysis and visualization for IsoX-IoT paper."""

from isox_iot.analysis.run import run_all

__all__ = ["run_all"]
```

- [ ] **Step 3: 运行完整流程测试**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m isox_iot.analysis.run`
Expected: All charts generated in `outputs/figures/`

- [ ] **Step 4: 验证输出文件**

Run: `ls -la outputs/figures/*/`
Expected: All PNG files exist

- [ ] **Step 5: 提交**

```bash
git add src/isox_iot/analysis/run.py src/isox_iot/analysis/__init__.py
git commit -m "feat(analysis): 添加一键生成入口"
```

---

### Task 8: 最终验证与提交

- [ ] **Step 1: 运行所有测试**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && .venv/Scripts/python -m pytest tests/test_analysis.py -v`
Expected: All PASS

- [ ] **Step 2: 验证生成的图表**

检查 `outputs/figures/` 目录下所有图表是否正确生成。

- [ ] **Step 3: 最终提交**

```bash
git add -A
git commit -m "feat(analysis): 完成数据分析与可视化模块"
```
