"""IsoX-IoT — Three-layer IoT intrusion detection dashboard with MQTT."""

from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import joblib
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from isox_iot.dashboard.glass import (
    C_GREEN, C_ORANGE, C_PRIMARY, C_RED, C_TEXT,
    glass_icon, inject_glass_css, inject_glass_js, plotly_layout,
)
from isox_iot.dashboard.simulation import SimulationEngine, SimulationState


# ── Sidebar ──

def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(f"""
        <div class="sidebar-logo">
            <h2>{glass_icon("shield", 20)} IsoX-IoT</h2>
            <p>IoT Intrusion Detection System</p>
        </div>
        """, unsafe_allow_html=True)
        st.page_link("app.py", label="态势感知", icon=":material/shield:")
        st.page_link("pages/1_📊_数据统计分析.py", label="数据统计分析", icon=":material/bar_chart:")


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

def render_header() -> None:
    st.markdown(
        f'<div style="text-align:center"><h2>{glass_icon("shield", 24)} 态势感知系统</h2></div>',
        unsafe_allow_html=True,
    )
    st.caption("Device → MQTT → Edge(Isolation Forest) → MQTT → Cloud(XGBoost)")


# ── KPI ──

def render_kpi(state: SimulationState, engine: SimulationEngine) -> None:
    stats = engine.total_stats
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("仿真轮次", f"{stats['ticks']}")
    c2.metric("总数据包", f"{stats['total_packets']:,}")
    c3.metric("边缘过滤", f"{stats['total_filtered']:,}")
    c4.metric("云端分类", f"{stats['total_classified']:,}")
    c5.metric("设备延迟", f"{state.device_time_ms:.1f}ms")
    c6.metric("边缘延迟", f"{state.edge_time_ms:.1f}ms")


# ── Pipeline Flow (Sankey) ──

def render_pipeline_flow(state: SimulationState) -> None:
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

def render_mqtt_log(state: SimulationState) -> None:
    if not state.mqtt_log:
        st.info("尚未运行仿真，点击「运行一轮」开始")
        return

    src_icon = {"device": "radio", "edge": "scan-eye", "cloud": "cloud"}
    src_color = {"device": C_GREEN, "edge": C_ORANGE, "cloud": C_PRIMARY}

    for msg in state.mqtt_log[-20:]:
        icon_name = src_icon.get(msg.source, "activity")
        color = src_color.get(msg.source, C_TEXT)
        arrow = "→" if msg.direction == "PUB" else "←"
        st.markdown(
            f"{glass_icon(icon_name, 14, color)} `{msg.source.upper()}` {arrow} `{msg.topic}` "
            f"[{msg.size_bytes}B] — **{msg.summary}**",
            unsafe_allow_html=True,
        )


# ── Topology ──

def render_topology(state: SimulationState) -> None:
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
            normal_x.append(xs[i])
            normal_y.append(ys[i])
        else:
            anomaly_x.append(xs[i])
            anomaly_y.append(ys[i])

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

def render_cloud_results(state: SimulationState) -> None:
    if not state.cloud_results:
        st.info("本轮无异常流量到达云端")
        return

    for r in state.cloud_results:
        correct = r["prediction"] == r["true_label"]
        icon_html = glass_icon("check", 14, C_GREEN) if correct else glass_icon("x", 14, C_RED)
        st.markdown(
            f"{icon_html} **Node {r['node_id']}** | "
            f"真实: {r['true_label']} → 预测: **{r['prediction']}** | "
            f"置信度: {r['confidence']:.1%}",
            unsafe_allow_html=True,
        )


# ── Stats Trend ──

def render_stats_trend(engine: SimulationEngine) -> None:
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

def main() -> None:
    st.set_page_config(page_title="IsoX-IoT", layout="wide", initial_sidebar_state="expanded")
    inject_glass_css(sidebar_active="dashboard")
    render_sidebar()
    engine = init_engine()

    render_header()

    # Control bar
    c1, c2, c3, c4 = st.columns([1, 1, 1, 3])
    with c1:
        if st.button("▶ 运行一轮", width="stretch", type="primary"):
            try:
                engine.step()
            except Exception as e:
                st.error(f"仿真错误: {e}")
            st.rerun()
    with c2:
        n_batch = st.number_input("批量轮次", 1, 20, 5, label_visibility="collapsed")
    with c3:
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    # Three-column grid: MQTT log, topology, cloud results
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("radio")} MQTT 通信日志</h3>', unsafe_allow_html=True)
        render_mqtt_log(state)
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("network")} 终端拓扑</h3>', unsafe_allow_html=True)
        render_topology(state)
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    with col3:
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("cloud")} 云端检测结果</h3>', unsafe_allow_html=True)
        render_cloud_results(state)
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    # Stats trend
    with st.container():
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("bar-chart-3")} 累计统计</h3>', unsafe_allow_html=True)
        render_stats_trend(engine)
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    inject_glass_js()


if __name__ == "__main__":
    main()
