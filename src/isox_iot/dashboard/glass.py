"""Shared glassmorphism CSS for IsoX-IoT dashboard."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import plotly.graph_objects as go

# ── Lucide Icon SVG Library ──
# Embedded SVG path data from Lucide (https://lucide.dev) — no CDN needed.
# Each value is the inner content of an <svg> element (paths only).

LUCIDE_ICONS: dict[str, str] = {
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "bar-chart-3": '<path d="M18 20V10"/><path d="M12 20V4"/><path d="M6 20v-6"/>',
    "radio": '<path d="M4.9 19.1C1 15.2 1 8.8 4.9 4.9"/><path d="M7.8 16.2c-2.3-2.3-2.3-6.1 0-8.4"/><circle cx="12" cy="12" r="2"/><path d="M16.2 7.8c2.3 2.3 2.3 6.1 0 8.4"/><path d="M19.1 4.9C23 8.8 23 15.1 19.1 19"/>',
    "scan-eye": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="1"/><path d="M5 12s2.5-5 7-5 7 5 7 5-2.5 5-7 5-7-5-7-5"/>',
    "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "network": '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "shield-check": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "server": '<rect width="20" height="8" x="2" y="2" rx="2" ry="2"/><rect width="20" height="8" x="2" y="14" rx="2" ry="2"/><line x1="6" x2="6.01" y1="6" y2="6"/><line x1="6" x2="6.01" y1="18" y2="18"/>',
    "filter": '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
}


def glass_icon(name: str, size: int = 16, color: str | None = None) -> str:
    """Return an inline SVG string for a Lucide icon.

    Args:
        name: Lucide icon name (must be in LUCIDE_ICONS).
        size: Icon width/height in pixels.
        color: SVG stroke color. Defaults to currentColor.
    """
    path_data = LUCIDE_ICONS.get(name, "")
    if not path_data:
        return ""
    stroke = f' stroke="{color}"' if color else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round"{stroke}>{path_data}</svg>'
    )


# ── Color Tokens ──
C_BG_START = "#0a0a1a"
C_BG_END = "#0d1b2a"
C_GLASS = "rgba(255, 255, 255, 0.04)"
C_GLASS_HOVER = "rgba(255, 255, 255, 0.08)"
C_GLASS_BORDER = "rgba(255, 255, 255, 0.08)"
C_PRIMARY = "#00d4ff"
C_GREEN = "#00e676"
C_RED = "#ff1744"
C_ORANGE = "#ff9100"
C_YELLOW = "#ffea00"
C_PURPLE = "#d500f9"
C_TEXT = "#e8e8e8"
C_TEXT_DIM = "#8899aa"

ATTACK_COLORS = {
    "Normal": C_GREEN, "Blackhole": C_RED, "Grayhole": C_ORANGE,
    "Flooding": C_PURPLE, "TDMA": "#2979ff",
}
MODEL_COLORS = [C_PRIMARY, "#70AD47", "#9B59B6", "#E67E22", "#1ABC9C"]


def inject_glass_css(sidebar_active: str = "dashboard") -> None:
    """Inject full glassmorphism CSS into the page.

    Args:
        sidebar_active: Which sidebar item is active ("dashboard" or "analysis").
    """
    import streamlit as st

    active_dashboard = "active" if sidebar_active == "dashboard" else ""
    active_analysis = "active" if sidebar_active == "analysis" else ""

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* ── Reset & Base ── */
    #MainMenu, header, footer,
    div[data-testid="stToolbar"],
    div[data-testid="stDecoration"],
    div[data-testid="stStatusWidget"] {{ display: none !important; }}

    .stApp {{
        background: linear-gradient(135deg, {C_BG_START} 0%, {C_BG_END} 100%);
        color: {C_TEXT};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background: rgba(13, 27, 42, 0.85);
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
        border-right: 1px solid {C_GLASS_BORDER};
    }}

    [data-testid="stSidebar"] .block-container {{
        padding-top: 1.5rem;
    }}

    .sidebar-logo {{
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
        margin-bottom: 1rem;
        border-bottom: 1px solid {C_GLASS_BORDER};
    }}

    .sidebar-logo h2 {{
        color: {C_PRIMARY} !important;
        font-size: 1.4rem !important;
        font-weight: 700 !important;
        margin: 0 !important;
        letter-spacing: -0.5px;
    }}

    .sidebar-logo p {{
        color: {C_TEXT_DIM};
        font-size: 0.75rem;
        margin: 0.3rem 0 0 0;
    }}

    .sidebar-nav {{
        display: flex;
        flex-direction: column;
        gap: 4px;
        margin-top: 0.5rem;
    }}

    .sidebar-nav a {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 14px;
        border-radius: 10px;
        color: {C_TEXT_DIM};
        text-decoration: none;
        font-size: 0.9rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }}

    .sidebar-nav a:hover {{
        background: {C_GLASS_HOVER};
        color: {C_TEXT};
    }}

    .sidebar-nav a.active {{
        background: rgba(0, 212, 255, 0.1);
        color: {C_PRIMARY};
        border: 1px solid rgba(0, 212, 255, 0.2);
    }}

    /* ── Glass Card ── */
    .glass-card {{
        background: {C_GLASS};
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid {C_GLASS_BORDER};
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}

    .glass-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        border-color: rgba(255, 255, 255, 0.12);
    }}

    .glass-card h3 {{
        color: {C_PRIMARY} !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        margin: 0 0 1rem 0 !important;
    }}

    /* ── KPI Cards ── */
    [data-testid="stMetric"] {{
        background: {C_GLASS};
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid {C_GLASS_BORDER};
        border-radius: 14px;
        padding: 16px 20px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        border-color: rgba(255, 255, 255, 0.12);
    }}

    [data-testid="stMetric"] label {{
        color: {C_TEXT_DIM} !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
    }}

    [data-testid="stMetricValue"] {{
        color: {C_PRIMARY} !important;
        font-size: 1.4rem !important;
        font-weight: 600 !important;
    }}

    [data-testid="stMetricDelta"] {{
        font-size: 0.8rem !important;
    }}

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {{
        background: {C_GLASS};
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid {C_GLASS_BORDER};
        border-radius: 12px;
        padding: 4px;
        gap: 4px;
    }}

    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        color: {C_TEXT_DIM};
        border-radius: 10px;
        padding: 8px 16px;
        font-weight: 500;
        border: none;
        transition: all 0.2s ease;
    }}

    .stTabs [data-baseweb="tab"]:hover {{
        background: {C_GLASS_HOVER};
        color: {C_TEXT};
    }}

    .stTabs [aria-selected="true"] {{
        background: rgba(0, 212, 255, 0.12) !important;
        color: {C_PRIMARY} !important;
        border: 1px solid rgba(0, 212, 255, 0.2) !important;
    }}

    .stTabs [data-baseweb="tab-highlight"] {{
        display: none;
    }}

    .stTabs [data-baseweb="tab-border"] {{
        display: none;
    }}

    /* ── Buttons ── */
    .stButton > button {{
        background: rgba(0, 212, 255, 0.12);
        color: {C_PRIMARY};
        border: 1px solid rgba(0, 212, 255, 0.25);
        border-radius: 12px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }}

    .stButton > button:hover {{
        background: rgba(0, 212, 255, 0.2);
        transform: translateY(-1px);
        box-shadow: 0 4px 16px rgba(0, 212, 255, 0.2);
    }}

    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {{
        background: linear-gradient(135deg, {C_PRIMARY}, #0088cc);
        color: #000;
        border: none;
    }}

    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {{
        background: linear-gradient(135deg, #00e5ff, {C_PRIMARY});
        box-shadow: 0 4px 20px rgba(0, 212, 255, 0.4);
    }}

    /* ── Headings ── */
    h1, h2, h3 {{
        color: {C_TEXT} !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }}

    h2 {{
        font-weight: 600 !important;
        letter-spacing: -0.5px;
    }}

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {{
        background: {C_GLASS};
        border: 1px solid {C_GLASS_BORDER};
        border-radius: 12px;
        overflow: hidden;
    }}

    /* ── Info/Warning boxes ── */
    .stAlert {{
        background: {C_GLASS};
        backdrop-filter: blur(12px);
        border-radius: 12px;
        border: 1px solid {C_GLASS_BORDER};
    }}

    /* ── Scrollbar ── */
    ::-webkit-scrollbar {{
        width: 6px;
        height: 6px;
    }}
    ::-webkit-scrollbar-track {{
        background: transparent;
    }}
    ::-webkit-scrollbar-thumb {{
        background: rgba(255,255,255,0.1);
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: rgba(255,255,255,0.2);
    }}

    /* ── Number Input ── */
    [data-testid="stNumberInput"] {{
        background: {C_GLASS};
        border: 1px solid {C_GLASS_BORDER};
        border-radius: 10px;
    }}

    /* ── Link Button ── */
    .stLinkButton > a {{
        background: rgba(0, 212, 255, 0.12);
        color: {C_PRIMARY};
        border: 1px solid rgba(0, 212, 255, 0.25);
        border-radius: 12px;
        transition: all 0.2s ease;
    }}

    .stLinkButton > a:hover {{
        background: rgba(0, 212, 255, 0.2);
        box-shadow: 0 4px 16px rgba(0, 212, 255, 0.2);
    }}
    </style>
    """, unsafe_allow_html=True)


def plotly_layout(fig: go.Figure, height: int = 400, title: str | None = None) -> go.Figure:
    """Apply transparent glass-theme to a Plotly figure."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0.1)",
        font=dict(color=C_TEXT, family="Inter, sans-serif"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", color=C_TEXT_DIM),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", color=C_TEXT_DIM),
        legend=dict(font=dict(color=C_TEXT), bgcolor="rgba(0,0,0,0)"),
        height=height,
        margin=dict(l=40, r=20, t=40 if title else 20, b=40),
    )
    if title:
        fig.update_layout(title=dict(text=title, font=dict(color=C_PRIMARY, size=14)))
    return fig
