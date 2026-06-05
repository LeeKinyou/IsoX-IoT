import matplotlib
matplotlib.use("Agg")

import pandas as pd
import numpy as np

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


def test_confusion_matrix_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.model import plot_confusion_matrix
    setup_style()

    cm = np.array([[50, 2], [3, 45]])
    labels = ["Normal", "Attack"]
    path = plot_confusion_matrix(cm, labels, "test_cm")
    assert path.exists()
    assert "test_cm" in path.name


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


def test_precision_recall_curves_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.model import plot_precision_recall_curves
    setup_style()

    from sklearn.metrics import precision_recall_curve
    y_true = np.array([0, 0, 1, 1, 1])
    y_score = np.array([0.1, 0.4, 0.6, 0.8, 0.9])
    precision, recall, _ = precision_recall_curve(y_true, y_score)
    pr_data = {"Normal vs Rest": (recall, precision, None)}
    path = plot_precision_recall_curves(pr_data, "test_pr")
    assert path.exists()


def test_generate_all_creates_all_charts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.model import generate_all

    rng = np.random.RandomState(42)
    n_samples = 100
    y_true = rng.randint(0, 3, size=n_samples)
    y_pred = rng.randint(0, 3, size=n_samples)
    y_proba = rng.rand(n_samples, 3)
    y_proba = y_proba / y_proba.sum(axis=1, keepdims=True)
    class_names = ["Normal", "Blackhole", "Grayhole"]

    paths = generate_all(y_true, y_pred, y_proba, class_names)
    assert len(paths) == 3
    for p in paths:
        assert p.exists()
        assert p.suffix == ".png"


# --- Feature analysis tests (Task 4) ---

def test_feature_importance_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.feature import plot_feature_importance
    setup_style()

    importance = pd.Series([0.3, 0.2, 0.15, 0.1, 0.05],
                           index=["f1", "f2", "f3", "f4", "f5"])
    path = plot_feature_importance(importance, "test_importance")
    assert path.exists()
    assert "test_importance" in path.name


def test_pca_visualization_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.feature import plot_pca_2d
    setup_style()

    X = np.random.rand(200, 10)
    y = np.array([0] * 100 + [1] * 100)
    path = plot_pca_2d(X, y, ["Normal", "Attack"], "test_pca")
    assert path.exists()


def test_tsne_visualization_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.feature import plot_tsne_2d
    setup_style()

    X = np.random.rand(200, 10)
    y = np.array([0] * 100 + [1] * 100)
    path = plot_tsne_2d(X, y, ["Normal", "Attack"], "test_tsne")
    assert path.exists()
    assert path.suffix == ".png"


def test_tsne_visualization_with_sampling(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.feature import plot_tsne_2d
    setup_style()

    X = np.random.rand(200, 10)
    y = np.array([0] * 100 + [1] * 100)
    path = plot_tsne_2d(X, y, ["Normal", "Attack"], "test_tsne_sample",
                        sample_size=100)
    assert path.exists()


def test_feature_generate_all_creates_charts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.feature import generate_all

    X = np.random.rand(200, 10)
    y = np.array([0] * 100 + [1] * 100)
    importance = pd.Series([0.3, 0.2, 0.15, 0.1, 0.05,
                            0.05, 0.05, 0.04, 0.03, 0.03],
                           index=[f"f{i}" for i in range(10)])
    class_names = ["Normal", "Attack"]

    paths = generate_all(X, y, importance, class_names)
    assert len(paths) == 3
    for p in paths:
        assert p.exists()
        assert p.suffix == ".png"


# --- Model comparison tests (Task 5) ---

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


def test_radar_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.comparison import plot_radar
    setup_style()

    results = {
        "XGBoost": {"Accuracy": 0.99, "Precision": 0.98, "Recall": 0.99, "F1": 0.985},
        "Random Forest": {"Accuracy": 0.97, "Precision": 0.96, "Recall": 0.97, "F1": 0.965},
    }
    path = plot_radar(results, "test_radar")
    assert path.exists()
    assert path.parent.name == "comparison"


def test_training_time_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.comparison import plot_training_time
    setup_style()

    times = {"XGBoost": 12.5, "Random Forest": 8.3}
    path = plot_training_time(times, "test_training_time")
    assert path.exists()
    assert path.parent.name == "comparison"


def test_comparison_generate_all_creates_charts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.comparison import generate_all

    results = {
        "XGBoost": {"Accuracy": 0.99, "Precision": 0.98, "Recall": 0.99, "F1": 0.985},
        "Random Forest": {"Accuracy": 0.97, "Precision": 0.96, "Recall": 0.97, "F1": 0.965},
    }
    times = {"XGBoost": 12.5, "Random Forest": 8.3}
    paths = generate_all(results, times)
    assert len(paths) == 3
    for p in paths:
        assert p.exists()
        assert p.suffix == ".png"


def test_comparison_generate_all_without_times(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.comparison import generate_all

    results = {
        "XGBoost": {"Accuracy": 0.99, "Precision": 0.98, "Recall": 0.99, "F1": 0.985},
        "Random Forest": {"Accuracy": 0.97, "Precision": 0.96, "Recall": 0.97, "F1": 0.965},
    }
    paths = generate_all(results)
    assert len(paths) == 2
    for p in paths:
        assert p.exists()
        assert p.suffix == ".png"


# --- Architecture tests (Task 6) ---

def test_system_architecture_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.architecture import plot_system_architecture
    setup_style()

    path = plot_system_architecture()
    assert path.exists()
    assert "architecture" in path.name


def test_data_pipeline_creates_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.base import setup_style
    from isox_iot.analysis.architecture import plot_data_pipeline
    setup_style()

    path = plot_data_pipeline()
    assert path.exists()
    assert "pipeline" in path.name


def test_architecture_generate_all_creates_charts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from isox_iot.analysis.architecture import generate_all

    paths = generate_all()
    assert len(paths) == 2
    for p in paths:
        assert p.exists()
        assert p.suffix == ".png"
