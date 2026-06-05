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
