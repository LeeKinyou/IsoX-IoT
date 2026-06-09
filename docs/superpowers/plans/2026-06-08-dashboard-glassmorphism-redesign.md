# Dashboard Glassmorphism Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform the IsoX-IoT dashboard into Apple-style dark glassmorphism with sidebar navigation, card-based layout, and micro-interactions.

**Architecture:** Pure CSS refactor of two Streamlit pages. Shared glassmorphism CSS injected via `st.markdown` on each page. Sidebar navigation replaces the current `st.link_button` approach. All Plotly charts use transparent backgrounds to blend with glass cards.

**Tech Stack:** Streamlit, Plotly, CSS (backdrop-filter, rgba, transitions)

---

## File Structure

| File | Action | Responsibility |
|------|--------|----------------|
| `src/isox_iot/dashboard/glass.py` | **Create** | Shared CSS constants and `inject_glass_css()` function |
| `src/isox_iot/dashboard/app.py` | **Rewrite** | Main dashboard with glassmorphism layout |
| `src/isox_iot/dashboard/pages/1_📊_数据统计分析.py` | **Rewrite** | Statistics page with glassmorphism layout |

---

### Task 1: Create Shared Glass CSS Module

**Files:**
- Create: `src/isox_iot/dashboard/glass.py`

- [ ] **Step 1: Create the shared CSS module**

```python
"""Shared glassmorphism CSS for IsoX-IoT dashboard."""

from __future__ import annotations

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


def inject_glass_css(sidebar_active: str = "dashboard"):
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


def plotly_layout(fig, height=400, title=None):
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
```

- [ ] **Step 2: Verify import works**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && python -c "from isox_iot.dashboard.glass import inject_glass_css, plotly_layout, C_PRIMARY; print('OK')"`

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add src/isox_iot/dashboard/glass.py
git commit -m "feat(dashboard): add shared glassmorphism CSS module"
```

---

### Task 2: Rewrite Main Dashboard Page

**Files:**
- Rewrite: `src/isox_iot/dashboard/app.py`

- [ ] **Step 1: Rewrite app.py with glassmorphism layout**

Replace the entire `app.py` with the following. Key changes:
- Import `glass.py` for CSS and theme constants
- Sidebar with logo + navigation links
- Remove tabs, use card-grid layout instead
- Sankey in glass card
- MQTT log / Topology / Cloud results in 3-column grid
- Stats trend in glass card at bottom

```python
"""IsoX-IoT — Three-layer IoT intrusion detection dashboard with MQTT."""

from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import joblib
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from isox_iot.dashboard.glass import (
    ATTACK_COLORS, C_GREEN, C_ORANGE, C_PRIMARY, C_RED, C_TEXT,
    C_TEXT_DIM, inject_glass_css, plotly_layout,
)
from isox_iot.dashboard.simulation import SimulationEngine, SimulationState


# ── Sidebar ──

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-logo">
            <h2>IsoX-IoT</h2>
            <p>IoT Intrusion Detection System</p>
        </div>
        <div class="sidebar-nav">
            <a href="/" class="active">🛡️ 态势感知</a>
            <a href="/数据统计分析">📊 数据统计分析</a>
        </div>
        """, unsafe_allow_html=True)


# ── Engine ──

def init_engine() -> SimulationEngine:
    if "engine" not in st.session_state:
        try:
            model = joblib.load("models/cloud_xgboost.joblib")
            preprocessor = joblib.load("models/preprocessor.joblib")
            if model is not None and hasattr(model, "model"):
                model.model.set_params(device="cpu")
        except FileNotFoundError:
            model = None
            preprocessor = None
        st.session_state["engine"] = SimulationEngine(
            n_nodes=150, malicious_ratio=0.09,
            contamination=0.05, random_state=42,
            xgb_model=model, preprocessor=preprocessor,
        )
    return st.session_state["engine"]


# ── Header ──

def render_header():
    st.markdown("## 🛡️ 态势感知系统")
    st.caption("Device → MQTT → Edge(Isolation Forest) → MQTT → Cloud(XGBoost)")


# ── KPI ──

def render_kpi(state: SimulationState, engine: SimulationEngine):
    stats = engine.total_stats
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("仿真轮次", f"{stats['ticks']}")
    c2.metric("总数据包", f"{stats['total_packets']:,}")
    c3.metric("边缘过滤", f"{stats['total_filtered']:,}")
    c4.metric("云端分类", f"{stats['total_classified']:,}")
    c5.metric("设备延迟", f"{state.device_time_ms:.1f}ms")
    c6.metric("边缘延迟", f"{state.edge_time_ms:.1f}ms")


# ── Pipeline Flow (Sankey) ──

def render_pipeline_flow(state: SimulationState):
    device_n = state.n_devices_sent
    edge_in = state.edge_received
    edge_out = state.edge_filtered
    edge_drop = edge_in - edge_out
    cloud_in = state.cloud_received

    labels = [
        f"终端层<br>{device_n}个节点",
        f"MQTT publish<br>{device_n} msgs",
        f"边缘网关<br>IF过滤",
        f"丢弃正常流量<br>{edge_drop}",
        f"MQTT publish<br>{edge_out} msgs",
        f"云端XGBoost<br>分类",
        f"检测结果<br>{cloud_in}",
    ]
    source = [0, 1, 2, 2, 4, 5]
    target = [1, 2, 3, 4, 5, 6]
    value = [
        max(1, device_n), max(1, device_n),
        max(1, edge_drop), max(1, edge_out),
        max(1, edge_out), max(1, cloud_in),
    ]
    link_color = [C_GREEN, C_PRIMARY, "#555", C_ORANGE, C_PRIMARY, C_GREEN]

    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15, thickness=20,
            line=dict(color="rgba(255,255,255,0.1)", width=0.5),
            label=labels,
            color=[C_GREEN, C_PRIMARY, C_ORANGE, "#555", C_PRIMARY, C_PRIMARY, C_GREEN],
        ),
        link=dict(source=source, target=target, value=value, color=link_color),
    )])
    plotly_layout(fig, height=300, title="三层数据流 · Device → MQTT → Edge → MQTT → Cloud")
    st.plotly_chart(fig, width="stretch")


# ── MQTT Log ──

def render_mqtt_log(state: SimulationState):
    if not state.mqtt_log:
        st.info("尚未运行仿真，点击「运行一轮」开始")
        return

    src_icon = {"device": "📡", "edge": "🔍", "cloud": "☁️"}
    src_color = {"device": C_GREEN, "edge": C_ORANGE, "cloud": C_PRIMARY}

    for msg in state.mqtt_log[-20:]:
        icon = src_icon.get(msg.source, "❓")
        color = src_color.get(msg.source, C_TEXT)
        arrow = "→" if msg.direction == "PUB" else "←"
        st.markdown(
            f"{icon} `{msg.source.upper()}` {arrow} `{msg.topic}` "
            f"[{msg.size_bytes}B] — **{msg.summary}**"
        )


# ── Topology ──

def render_topology(state: SimulationState):
    if state.device_df is None:
        return

    df = state.device_df
    n = len(df)
    rng = np.random.RandomState(42)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    radii = 0.35 + rng.uniform(-0.05, 0.05, n)
    xs = 0.5 + radii * np.cos(angles)
    ys = 0.5 + radii * np.sin(angles)

    normal_x, normal_y, anomaly_x, anomaly_y = [], [], [], []
    for i, row in df.iterrows():
        atk = row["Attack type"]
        if atk == "Normal":
            normal_x.append(xs[i]); normal_y.append(ys[i])
        else:
            anomaly_x.append(xs[i]); anomaly_y.append(ys[i])

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=normal_x, y=normal_y, mode="markers",
        marker=dict(size=6, color=C_GREEN, line=dict(width=0.5, color="white")),
        name=f"Normal ({len(normal_x)})",
    ))
    fig.add_trace(go.Scatter(
        x=anomaly_x, y=anomaly_y, mode="markers",
        marker=dict(size=10, color=C_RED, symbol="diamond", line=dict(width=1, color="white")),
        name=f"Anomaly ({len(anomaly_x)})",
    ))
    plotly_layout(fig, height=320, title=f"终端层 · {n}个传感器节点 · tick={state.tick}")
    st.plotly_chart(fig, width="stretch")

    c1, c2, c3 = st.columns(3)
    c1.metric("终端节点", f"{state.n_devices_sent}")
    c2.metric("边缘通过", f"{state.edge_filtered}/{state.edge_received}")
    c3.metric("云端分类", f"{state.cloud_received}")


# ── Cloud Results ──

def render_cloud_results(state: SimulationState):
    if not state.cloud_results:
        st.info("本轮无异常流量到达云端")
        return

    for r in state.cloud_results:
        correct = r["prediction"] == r["true_label"]
        icon = "✓" if correct else "✗"
        st.write(
            f"{icon} **Node {r['node_id']}** | "
            f"真实: {r['true_label']} → 预测: **{r['prediction']}** | "
            f"置信度: {r['confidence']:.1%}"
        )


# ── Stats Trend ──

def render_stats_trend(engine: SimulationEngine):
    stats = engine.total_stats
    if stats["ticks"] == 0:
        st.info("点击「运行一轮」开始仿真")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("总轮次", stats["ticks"])
    c2.metric("总数据包", f"{stats['total_packets']:,}")
    c3.metric("总过滤量", f"{stats['total_filtered']:,}")
    c4.metric("总分类量", f"{stats['total_classified']:,}")

    if stats["total_classified"] > 0:
        accuracy = stats["total_correct"] / stats["total_classified"]
        st.metric("云端分类准确率", f"{accuracy:.1%}")

    ticks = list(range(len(engine.history)))
    filtered = [s.edge_filtered for s in engine.history]
    classified = [s.cloud_received for s in engine.history]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ticks, y=filtered, mode="lines+markers",
        name="边缘过滤", line=dict(color=C_ORANGE, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=ticks, y=classified, mode="lines+markers",
        name="云端分类", line=dict(color=C_PRIMARY, width=2),
    ))
    plotly_layout(fig, height=280, title="每轮数据量趋势")
    st.plotly_chart(fig, width="stretch")


# ── Main ──

def main():
    st.set_page_config(page_title="IsoX-IoT", layout="wide", initial_sidebar_state="expanded")
    inject_glass_css(sidebar_active="dashboard")
    render_sidebar()
    engine = init_engine()

    render_header()

    # Control bar
    c1, c2, c3 = st.columns([1, 1, 4])
    with c1:
        if st.button("▶ 运行一轮", width="stretch", type="primary"):
            try:
                engine.step()
            except Exception as e:
                st.error(f"仿真错误: {e}")
            st.rerun()
    with c2:
        n_batch = st.number_input("批量轮次", 1, 20, 5)
        if st.button(f"▶ 运行{n_batch}轮", width="stretch"):
            try:
                for _ in range(n_batch):
                    engine.step()
            except Exception as e:
                st.error(f"仿真错误: {e}")
            st.rerun()

    state = engine.history[-1] if engine.history else SimulationState()

    # KPI
    render_kpi(state, engine)

    # Sankey
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        render_pipeline_flow(state)
        st.markdown("</div>", unsafe_allow_html=True)

    # Three-column grid: MQTT log, topology, cloud results
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="glass-card"><h3>📡 MQTT 通信日志</h3>', unsafe_allow_html=True)
        render_mqtt_log(state)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>🌐 终端拓扑</h3>', unsafe_allow_html=True)
        render_topology(state)
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="glass-card"><h3>☁️ 云端检测结果</h3>', unsafe_allow_html=True)
        render_cloud_results(state)
        st.markdown("</div>", unsafe_allow_html=True)

    # Stats trend
    with st.container():
        st.markdown('<div class="glass-card"><h3>📊 累计统计</h3>', unsafe_allow_html=True)
        render_stats_trend(engine)
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Restart Streamlit and verify main page loads**

Run: `cd D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT && python -m streamlit run src/isox_iot/dashboard/app.py --server.port 8502`

Verify in browser:
- Sidebar shows with logo and two navigation links
- Glass cards have frosted glass effect
- KPI metrics display correctly
- Sankey chart renders with transparent background
- Three-column grid layout works
- Hover effects on cards work

- [ ] **Step 3: Click "运行一轮" and verify simulation works**

Verify:
- Button click triggers `engine.step()`
- Page reruns with new data
- MQTT log populates
- Topology shows nodes
- Cloud results appear
- Stats trend chart updates

- [ ] **Step 4: Commit**

```bash
git add src/isox_iot/dashboard/app.py
git commit -m "feat(dashboard): rewrite main page with glassmorphism layout"
```

---

### Task 3: Rewrite Statistics Analysis Page

**Files:**
- Rewrite: `src/isox_iot/dashboard/pages/1_📊_数据统计分析.py`

- [ ] **Step 1: Rewrite the statistics page with glassmorphism layout**

Replace the entire file. Key changes:
- Import `glass.py` for CSS and theme constants
- Sidebar navigation (same as main page)
- Glass-card wrapped content
- Transparent Plotly backgrounds via `plotly_layout()`
- Two-column grid for related charts

```python
"""数据统计分析 — Plotly 交互式可视化 with glassmorphism."""

from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

from isox_iot.dashboard.glass import (
    ATTACK_COLORS, C_GREEN, C_ORANGE, C_PRIMARY, C_RED,
    C_TEXT, C_TEXT_DIM, MODEL_COLORS,
    inject_glass_css, plotly_layout,
)
from isox_iot.data.loader import WSNDSAdapter


# ── Sidebar ──

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-logo">
            <h2>IsoX-IoT</h2>
            <p>IoT Intrusion Detection System</p>
        </div>
        <div class="sidebar-nav">
            <a href="/">🛡️ 态势感知</a>
            <a href="/数据统计分析" class="active">📊 数据统计分析</a>
        </div>
        """, unsafe_allow_html=True)


# ── Cached data loading ──

@st.cache_data
def load_dataset():
    adapter = WSNDSAdapter()
    df = adapter.load("data/raw/WSN-DS.csv")
    return df, adapter.get_features(), adapter.get_label_column()

@st.cache_data
def load_training_meta():
    return joblib.load("models/training_meta.joblib")

@st.cache_data
def load_model():
    model = joblib.load("models/cloud_xgboost.joblib")
    preprocessor = joblib.load("models/preprocessor.joblib")
    if model is not None and hasattr(model, "model"):
        model.model.set_params(device="cpu")
    return model, preprocessor

@st.cache_data
def load_test_data():
    X_test = np.load("models/X_test.npy")
    y_test = np.load("models/y_test.npy")
    return X_test, y_test


# ── Dataset ──

def render_dataset(df, features, label_col):
    labels = df[label_col]
    counts = labels.value_counts().sort_index()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("总样本数", f"{len(df):,}")
    c2.metric("特征数", f"{len(features)}")
    c3.metric("攻击类型", f"{len(counts) - 1}")
    c4.metric("正常流量占比", f"{counts.get('Normal', 0) / len(df):.1%}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        colors = [ATTACK_COLORS.get(name, C_TEXT_DIM) for name in counts.index]
        fig = go.Figure(data=[go.Bar(
            x=counts.index.tolist(), y=counts.values.tolist(),
            marker_color=colors, text=[f"{v:,}" for v in counts.values],
            textposition="outside", textfont=dict(color=C_TEXT, size=11),
        )])
        plotly_layout(fig, 400, "攻击类型分布")
        fig.update_layout(xaxis_title="类型", yaxis_title="样本数")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        fig = go.Figure(data=[go.Pie(
            labels=counts.index.tolist(), values=counts.values.tolist(),
            marker=dict(colors=colors),
            textinfo="label+percent", textfont=dict(color=C_TEXT, size=11),
            hole=0.35,
        )])
        plotly_layout(fig, 400, "攻击类型占比")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # Feature statistics
    st.markdown('<div class="glass-card"><h3>特征统计摘要</h3>', unsafe_allow_html=True)
    feat_df = df[features].describe().T
    feat_df["missing"] = df[features].isnull().sum().values
    st.dataframe(
        feat_df.style.format("{:.2f}").background_gradient(subset=["mean", "std"], cmap="Blues"),
        width="stretch", height=350,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # Correlation heatmap
    st.markdown('<div class="glass-card"><h3>特征相关性矩阵</h3>', unsafe_allow_html=True)
    corr = df[features].corr()
    fig = go.Figure(data=go.Heatmap(
        z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
        colorscale="Blues", zmid=0,
        text=np.round(corr.values, 2), texttemplate="%{text}",
        textfont=dict(size=8),
    ))
    plotly_layout(fig, 650, "Pearson 相关系数热力图")
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    # Feature boxplots
    st.markdown('<div class="glass-card"><h3>特征分布箱线图</h3>', unsafe_allow_html=True)
    feat_vals = df[features].copy()
    for col in features:
        col_range = feat_vals[col].max() - feat_vals[col].min()
        if col_range > 0:
            feat_vals[col] = (feat_vals[col] - feat_vals[col].min()) / col_range

    fig = go.Figure()
    for col in features:
        fig.add_trace(go.Box(
            y=feat_vals[col], name=col,
            marker_color=C_PRIMARY, line_color=C_PRIMARY, opacity=0.7,
        ))
    plotly_layout(fig, 450, "特征归一化分布 (Min-Max)")
    fig.update_layout(yaxis_title="归一化值")
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


# ── Model Evaluation ──

def render_model_eval():
    model, preprocessor = load_model()
    X_test, y_test = load_test_data()
    meta = load_training_meta()

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)
    class_names = list(preprocessor.label_encoder.classes_)

    from sklearn.metrics import accuracy_score, f1_score
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average="weighted")
    c1, c2, c3 = st.columns(3)
    c1.metric("准确率", f"{acc:.4f}")
    c2.metric("F1 (weighted)", f"{f1:.4f}")
    c3.metric("测试样本", f"{len(y_test):,}")

    # Confusion matrix
    from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(y_test, y_pred)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card"><h3>混淆矩阵</h3>', unsafe_allow_html=True)
        fig = go.Figure(data=go.Heatmap(
            z=cm, x=class_names, y=class_names,
            colorscale="Blues",
            text=cm, texttemplate="%{text}", textfont=dict(size=10),
        ))
        plotly_layout(fig, 450)
        fig.update_layout(xaxis_title="预测", yaxis_title="真实")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>各类别指标</h3>', unsafe_allow_html=True)
        from sklearn.metrics import precision_score, recall_score
        prec = precision_score(y_test, y_pred, average=None)
        rec = recall_score(y_test, y_pred, average=None)
        f1_per = f1_score(y_test, y_pred, average=None)

        fig = go.Figure()
        fig.add_trace(go.Bar(name="Precision", x=class_names, y=prec.tolist(), marker_color=C_PRIMARY))
        fig.add_trace(go.Bar(name="Recall", x=class_names, y=rec.tolist(), marker_color=C_GREEN))
        fig.add_trace(go.Bar(name="F1", x=class_names, y=f1_per.tolist(), marker_color=C_ORANGE))
        plotly_layout(fig, 450, "Precision / Recall / F1")
        fig.update_layout(barmode="group", yaxis_title="分数")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # ROC curves
    st.markdown('<div class="glass-card"><h3>ROC 曲线 (One-vs-Rest)</h3>', unsafe_allow_html=True)
    from sklearn.metrics import roc_curve, auc
    fig = go.Figure()
    for i, name in enumerate(class_names):
        fpr, tpr, _ = roc_curve((y_test == i).astype(int), y_proba[:, i])
        roc_auc = auc(fpr, tpr)
        fig.add_trace(go.Scatter(
            x=fpr, y=tpr, mode="lines", name=f"{name} (AUC={roc_auc:.3f})",
            line=dict(color=MODEL_COLORS[i % len(MODEL_COLORS)], width=2),
        ))
    fig.add_trace(go.Scatter(
        x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash", color="#555"),
        showlegend=False,
    ))
    plotly_layout(fig, 450)
    fig.update_layout(xaxis_title="FPR", yaxis_title="TPR")
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


# ── Edge IF ──

def render_edge():
    meta = load_training_meta()
    X_test, y_test = load_test_data()
    y_pred_if = meta["y_pred_if"]

    from sklearn.metrics import confusion_matrix, accuracy_score, f1_score

    y_binary = (y_test != 0).astype(int)
    y_pred_binary = np.where(y_pred_if == -1, 1, 0)
    cm = confusion_matrix(y_binary, y_pred_binary, labels=[0, 1])
    acc = accuracy_score(y_binary, y_pred_binary)
    f1 = f1_score(y_binary, y_pred_binary, average="binary")

    c1, c2, c3 = st.columns(3)
    c1.metric("二分类准确率", f"{acc:.4f}")
    c2.metric("F1 Score", f"{f1:.4f}")
    c3.metric("检测模式", "异常 vs 正常")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card"><h3>IF 混淆矩阵</h3>', unsafe_allow_html=True)
        fig = go.Figure(data=go.Heatmap(
            z=cm, x=["Normal", "Attack"], y=["Normal", "Attack"],
            colorscale="Oranges",
            text=cm, texttemplate="%{text}", textfont=dict(size=14),
        ))
        plotly_layout(fig, 400)
        fig.update_layout(xaxis_title="预测", yaxis_title="真实")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>IF 评估指标</h3>', unsafe_allow_html=True)
        if_eval = meta.get("if_eval", {})
        if if_eval and "accuracy" in if_eval:
            metrics_names = ["accuracy", "precision", "recall", "f1"]
            metrics_vals = [if_eval.get(m, 0) for m in metrics_names]
            fig = go.Figure(data=[go.Bar(
                x=metrics_names, y=metrics_vals,
                marker_color=[C_PRIMARY, C_GREEN, C_ORANGE, "#ffea00"],
                text=[f"{v:.3f}" for v in metrics_vals],
                textposition="outside", textfont=dict(color=C_TEXT),
            )])
            plotly_layout(fig, 350, "IF 二分类指标")
            fig.update_layout(yaxis_title="分数")
            st.plotly_chart(fig, width="stretch")

            filter_rate = if_eval.get("filter_rate", 0)
            st.metric("过滤率", f"{filter_rate:.1%}")
            st.caption("边缘网关使用 Isolation Forest 进行二分类粗过滤")
        st.markdown("</div>", unsafe_allow_html=True)


# ── Features ──

def render_features():
    model, preprocessor = load_model()
    X_test, y_test = load_test_data()
    df, features, label_col = load_dataset()

    importance = model.get_feature_importance(features)
    imp_df = importance.reset_index()
    imp_df.columns = ["特征", "重要性"]
    imp_df = imp_df.sort_values("重要性", ascending=True).tail(15)

    st.markdown('<div class="glass-card"><h3>Top 15 特征重要性</h3>', unsafe_allow_html=True)
    fig = go.Figure(data=[go.Bar(
        x=imp_df["重要性"].tolist(), y=imp_df["特征"].tolist(),
        orientation="h", marker_color=C_PRIMARY,
        text=[f"{v:.3f}" for v in imp_df["重要性"]],
        textposition="outside", textfont=dict(color=C_TEXT, size=10),
    )])
    plotly_layout(fig, 500, "XGBoost Gain")
    fig.update_layout(xaxis_title="重要性")
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    # PCA + t-SNE
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card"><h3>PCA 2D 降维</h3>', unsafe_allow_html=True)
        pca = PCA(n_components=2, random_state=42)
        X_pca = pca.fit_transform(X_test)
        class_names = list(preprocessor.label_encoder.classes_)
        labels = [class_names[int(y)] for y in y_test]

        fig = go.Figure()
        for name in class_names:
            mask = [l == name for l in labels]
            fig.add_trace(go.Scatter(
                x=X_pca[mask, 0], y=X_pca[mask, 1],
                mode="markers", name=name,
                marker=dict(size=3, color=ATTACK_COLORS.get(name, C_TEXT_DIM), opacity=0.5),
            ))
        plotly_layout(fig, 450, f"PCA (解释方差: {pca.explained_variance_ratio_.sum():.1%})")
        fig.update_layout(xaxis_title="PC1", yaxis_title="PC2")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>t-SNE 2D 降维</h3>', unsafe_allow_html=True)
        rng = np.random.RandomState(42)
        n_sample = min(2000, len(X_test))
        idx = rng.choice(len(X_test), n_sample, replace=False)
        X_sub = X_test[idx]
        y_sub = y_test[idx]

        tsne = TSNE(n_components=2, random_state=42, perplexity=30)
        X_tsne = tsne.fit_transform(X_sub)
        labels_sub = [class_names[int(y)] for y in y_sub]

        fig = go.Figure()
        for name in class_names:
            mask = [l == name for l in labels_sub]
            fig.add_trace(go.Scatter(
                x=X_tsne[mask, 0], y=X_tsne[mask, 1],
                mode="markers", name=name,
                marker=dict(size=3, color=ATTACK_COLORS.get(name, C_TEXT_DIM), opacity=0.5),
            ))
        plotly_layout(fig, 450, "t-SNE 2D 可视化")
        fig.update_layout(xaxis_title="dim1", yaxis_title="dim2")
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)


# ── Comparison ──

def render_comparison():
    meta = load_training_meta()
    all_results = meta["all_results"]
    all_times = meta["all_times"]

    rows = []
    for name, res in all_results.items():
        rows.append({
            "模型": name, "Accuracy": res["accuracy"],
            "Precision": res["precision"], "Recall": res["recall"], "F1": res["f1"],
        })
    comp_df = pd.DataFrame(rows)

    best = comp_df.loc[comp_df["Accuracy"].idxmax()]
    c1, c2, c3 = st.columns(3)
    c1.metric("最佳模型", best["模型"])
    c2.metric("最高准确率", f"{best['Accuracy']:.4f}")
    c3.metric("XGBoost 训练时间", f"{all_times.get('XGBoost', 0):.1f}s")

    metrics = ["Accuracy", "Precision", "Recall", "F1"]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card"><h3>模型性能对比</h3>', unsafe_allow_html=True)
        fig = go.Figure()
        for i, name in enumerate(comp_df["模型"]):
            vals = comp_df.loc[comp_df["模型"] == name, metrics].values[0]
            fig.add_trace(go.Bar(
                name=name, x=metrics, y=vals.tolist(),
                marker_color=MODEL_COLORS[i % len(MODEL_COLORS)],
                text=[f"{v:.3f}" for v in vals], textposition="outside",
                textfont=dict(size=9, color=C_TEXT),
            ))
        all_vals = comp_df[metrics].values.flatten()
        y_min = max(0, float(all_vals.min()) - 0.01)
        y_max = min(1.0, float(all_vals.max()) + 0.015)
        plotly_layout(fig, 450)
        fig.update_layout(barmode="group", yaxis_title="分数", yaxis_range=[y_min, y_max])
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>雷达图对比</h3>', unsafe_allow_html=True)
        fig = go.Figure()
        for i, name in enumerate(comp_df["模型"]):
            vals = comp_df.loc[comp_df["模型"] == name, metrics].values[0].tolist()
            vals += vals[:1]
            fig.add_trace(go.Scatterpolar(
                r=vals, theta=metrics + [metrics[0]],
                fill="toself", name=name,
                line=dict(color=MODEL_COLORS[i % len(MODEL_COLORS)]),
                opacity=0.15,
            ))
        r_min = max(0, float(all_vals.min()) - 0.02)
        r_max = min(1.0, float(all_vals.max()) + 0.01)
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[r_min, r_max])),
            height=450,
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color=C_TEXT, family="Inter, sans-serif"),
            legend=dict(font=dict(color=C_TEXT), bgcolor="rgba(0,0,0,0)"),
            margin=dict(l=60, r=60, t=40, b=40),
        )
        st.plotly_chart(fig, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # Training time
    st.markdown('<div class="glass-card"><h3>训练时间对比</h3>', unsafe_allow_html=True)
    names = list(all_times.keys())
    times = list(all_times.values())
    fig = go.Figure(data=[go.Bar(
        x=names, y=times,
        marker_color=MODEL_COLORS[:len(names)],
        text=[f"{t:.1f}s" for t in times], textposition="outside",
        textfont=dict(color=C_TEXT),
    )])
    plotly_layout(fig, 350, "训练时间")
    fig.update_layout(yaxis_title="秒")
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    # Detailed table
    st.markdown('<div class="glass-card"><h3>详细评估指标</h3>', unsafe_allow_html=True)
    st.dataframe(
        comp_df.style.format({m: "{:.4f}" for m in metrics}).background_gradient(
            subset=metrics, cmap="Blues",
        ),
        width="stretch",
    )
    st.markdown("</div>", unsafe_allow_html=True)


# ── Architecture ──

def render_architecture():
    from pathlib import Path
    fig_dir = Path("outputs/figures/architecture")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card"><h3>三层系统架构</h3>', unsafe_allow_html=True)
        p = fig_dir / "system_architecture.png"
        if p.exists():
            st.image(str(p), width="stretch")
        else:
            st.info("架构图未生成，请先运行 python -m isox_iot.analysis.run")
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="glass-card"><h3>数据流水线</h3>', unsafe_allow_html=True)
        p = fig_dir / "data_pipeline.png"
        if p.exists():
            st.image(str(p), width="stretch")
        else:
            st.info("流水线图未生成")
        st.markdown("</div>", unsafe_allow_html=True)


# ── Main ──

def main():
    st.set_page_config(page_title="IsoX-IoT 数据分析", layout="wide", initial_sidebar_state="expanded")
    inject_glass_css(sidebar_active="analysis")
    render_sidebar()

    st.markdown("## 📊 数据统计分析")
    st.caption("WSN-DS 数据集 · XGBoost 模型评估 · 特征工程 · 多模型对比 · 边缘 IF · 系统架构")

    try:
        df, features, label_col = load_dataset()
    except Exception as e:
        st.error(f"数据集加载失败: {e}")
        st.info("请确保 data/raw/WSN-DS.csv 存在")
        return

    try:
        meta = load_training_meta()
    except Exception as e:
        st.warning(f"训练元数据加载失败: {e}")
        meta = None

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📁 数据集分析", "☁️ 云端模型", "🔍 边缘模型",
        "🧪 特征分析", "⚖️ 模型对比", "🏗️ 系统架构",
    ])

    with tab1:
        render_dataset(df, features, label_col)
    with tab2:
        if meta:
            render_model_eval()
        else:
            st.info("请先训练模型")
    with tab3:
        if meta:
            render_edge()
        else:
            st.info("请先训练模型")
    with tab4:
        if meta:
            render_features()
        else:
            st.info("请先训练模型")
    with tab5:
        if meta:
            render_comparison()
        else:
            st.info("请先训练模型")
    with tab6:
        render_architecture()


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Restart Streamlit and verify statistics page loads**

Navigate to `http://localhost:8502/数据统计分析` and verify:
- Sidebar shows with both navigation links, "数据分析" is active
- Glass cards wrap each chart section
- Tabs have glass style
- Charts render with transparent backgrounds
- Hover effects on cards work

- [ ] **Step 3: Verify all 6 tabs render without errors**

Check each tab:
- 数据集分析: KPIs, bar chart, pie chart, stats table, heatmap, boxplots
- 云端模型: confusion matrix, P/R/F1 bars, ROC curves
- 边缘模型: IF confusion matrix, IF metrics
- 特征分析: feature importance, PCA, t-SNE
- 模型对比: grouped bars, radar, training time, detail table
- 系统架构: architecture PNGs

- [ ] **Step 4: Check server logs for errors**

Run: `Get-Content streamlit.log -Tail 20`

Expected: No Python tracebacks or errors.

- [ ] **Step 5: Commit**

```bash
git add src/isox_iot/dashboard/pages/1_📊_数据统计分析.py
git commit -m "feat(dashboard): rewrite statistics page with glassmorphism layout"
```

---

### Task 4: Final Verification

- [ ] **Step 1: Test sidebar navigation between pages**

From main page, click "📊 数据统计分析" in sidebar → should navigate to statistics page.
From statistics page, click "🛡️ 态势感知" in sidebar → should navigate back to main page.

- [ ] **Step 2: Test main page simulation flow**

Click "▶ 运行一轮" → verify KPI updates, Sankey populates, MQTT log shows, topology renders, cloud results appear.

- [ ] **Step 3: Verify no console errors**

Open browser DevTools → Console → check for JS errors.
Check `streamlit.log` for Python errors.

- [ ] **Step 4: Final commit with all changes**

```bash
git add -A
git commit -m "feat(dashboard): complete glassmorphism redesign for both pages"
```
