"""Data analysis and visualization for IsoX-IoT paper."""

from isox_iot.analysis.feature import (
    plot_feature_importance,
    plot_pca_2d,
    plot_tsne_2d,
    generate_all as generate_all_feature,
)
from isox_iot.analysis.model import (
    plot_confusion_matrix,
    plot_roc_curves,
    plot_precision_recall_curves,
    generate_all as generate_all_model,
)
from isox_iot.analysis.comparison import (
    plot_model_comparison,
    plot_radar,
    plot_training_time,
    generate_all as generate_all_comparison,
)
from isox_iot.analysis.architecture import (
    plot_system_architecture,
    plot_data_pipeline,
    generate_all as generate_all_architecture,
)

__all__ = [
    "plot_confusion_matrix",
    "plot_roc_curves",
    "plot_precision_recall_curves",
    "generate_all_model",
    "plot_feature_importance",
    "plot_pca_2d",
    "plot_tsne_2d",
    "generate_all_feature",
    "plot_model_comparison",
    "plot_radar",
    "plot_training_time",
    "generate_all_comparison",
    "plot_system_architecture",
    "plot_data_pipeline",
    "generate_all_architecture",
]
