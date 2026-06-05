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
