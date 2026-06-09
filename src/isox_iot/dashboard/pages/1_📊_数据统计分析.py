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
    glass_icon, inject_glass_css, inject_glass_js, plotly_layout,
)
from isox_iot.data.loader import WSNDSAdapter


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


# ── Cached data loading ──

@st.cache_data
def load_dataset() -> tuple[pd.DataFrame, list[str], str]:
    adapter = WSNDSAdapter()
    df = adapter.load("data/raw/WSN-DS.csv")
    return df, adapter.get_features(), adapter.get_label_column()

@st.cache_data
def load_training_meta() -> dict:
    return joblib.load("models/training_meta.joblib")

@st.cache_data
def load_model() -> tuple:
    model = joblib.load("models/cloud_xgboost.joblib")
    preprocessor = joblib.load("models/preprocessor.joblib")
    if model is not None and hasattr(model, "model"):
        model.model.set_params(device="cpu")
    return model, preprocessor

@st.cache_data
def load_test_data() -> tuple[np.ndarray, np.ndarray]:
    X_test = np.load("models/X_test.npy")
    y_test = np.load("models/y_test.npy")
    return X_test, y_test


# ── Cached expensive computations ──

@st.cache_data
def compute_predictions() -> tuple[np.ndarray, np.ndarray]:
    model, _ = load_model()
    X_test, _ = load_test_data()
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)
    return y_pred, y_proba

@st.cache_data
def compute_pca() -> tuple[np.ndarray, object]:
    X_test, _ = load_test_data()
    pca = PCA(n_components=2, random_state=42)
    X_pca = pca.fit_transform(X_test)
    return X_pca, pca

@st.cache_data
def compute_tsne(n_sample: int = 2000) -> tuple[np.ndarray, np.ndarray]:
    X_test, y_test = load_test_data()
    rng = np.random.RandomState(42)
    idx = rng.choice(len(X_test), n_sample, replace=False)
    X_sub = X_test[idx]
    y_sub = y_test[idx]
    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    X_tsne = tsne.fit_transform(X_sub)
    return X_tsne, y_sub

@st.cache_data
def compute_correlation(features: tuple[str, ...]) -> pd.DataFrame:
    df, _, _ = load_dataset()
    return df[list(features)].corr()


# ── Dataset ──

def render_dataset(df: pd.DataFrame, features: list[str], label_col: str) -> None:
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    # Feature statistics
    st.markdown('<div class="glass-card"><h3>特征统计摘要</h3>', unsafe_allow_html=True)
    feat_df = df[features].describe().T
    feat_df["missing"] = df[features].isnull().sum().values
    st.dataframe(
        feat_df.style.format("{:.2f}").background_gradient(subset=["mean", "std"], cmap="Blues"),
        width="stretch", height=350,
    )
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    # Correlation heatmap
    st.markdown('<div class="glass-card"><h3>特征相关性矩阵</h3>', unsafe_allow_html=True)
    corr = compute_correlation(tuple(features))
    fig = go.Figure(data=go.Heatmap(
        z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
        colorscale="Blues", zmid=0,
        text=np.round(corr.values, 2), texttemplate="%{text}",
        textfont=dict(size=8),
    ))
    plotly_layout(fig, 650, "Pearson 相关系数热力图")
    st.plotly_chart(fig, width="stretch")
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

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
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)


# ── Model Evaluation ──

def render_model_eval() -> None:
    _, preprocessor = load_model()
    _, y_test = load_test_data()
    y_pred, y_proba = compute_predictions()
    class_names = list(preprocessor.label_encoder.classes_)

    from sklearn.metrics import accuracy_score, f1_score
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average="weighted")
    c1, c2, c3 = st.columns(3)
    c1.metric("准确率", f"{acc:.4f}")
    c2.metric("F1 (weighted)", f"{f1:.4f}")
    c3.metric("测试样本", f"{len(y_test):,}")

    # Confusion matrix + per-class metrics side by side
    from sklearn.metrics import confusion_matrix, precision_score, recall_score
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>各类别指标</h3>', unsafe_allow_html=True)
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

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
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)


# ── Edge IF ──

def render_edge() -> None:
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)


# ── Features ──

def render_features() -> None:
    model, preprocessor = load_model()
    _, y_test = load_test_data()
    _, features, _ = load_dataset()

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
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    class_names = list(preprocessor.label_encoder.classes_)

    # PCA + t-SNE
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="glass-card"><h3>PCA 2D 降维</h3>', unsafe_allow_html=True)
        X_pca, pca = compute_pca()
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card"><h3>t-SNE 2D 降维</h3>', unsafe_allow_html=True)
        X_tsne, y_sub = compute_tsne()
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)


# ── Comparison ──

def render_comparison() -> None:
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
    all_vals = comp_df[metrics].values.flatten()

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
        y_min = max(0, float(all_vals.min()) - 0.01)
        y_max = min(1.0, float(all_vals.max()) + 0.015)
        plotly_layout(fig, 450)
        fig.update_layout(barmode="group", yaxis_title="分数", yaxis_range=[y_min, y_max])
        st.plotly_chart(fig, width="stretch")
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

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
        plotly_layout(fig, 450, "雷达图对比")
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[r_min, r_max])),
            margin=dict(l=60, r=60, t=40, b=40),
        )
        st.plotly_chart(fig, width="stretch")
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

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
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)

    # Detailed table
    st.markdown('<div class="glass-card"><h3>详细评估指标</h3>', unsafe_allow_html=True)
    st.dataframe(
        comp_df.style.format({m: "{:.4f}" for m in metrics}).background_gradient(
            subset=metrics, cmap="Blues",
        ),
        width="stretch",
    )
    st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)


# ── Architecture ──

def render_architecture() -> None:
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
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="glass-card"><h3>数据流水线</h3>', unsafe_allow_html=True)
        p = fig_dir / "data_pipeline.png"
        if p.exists():
            st.image(str(p), width="stretch")
        else:
            st.info("流水线图未生成")
        st.markdown('<div class="glass-card-end"></div></div>', unsafe_allow_html=True)


# ── Main ──

def main() -> None:
    st.set_page_config(page_title="IsoX-IoT 数据分析", layout="wide", initial_sidebar_state="expanded")
    inject_glass_css(sidebar_active="analysis")
    render_sidebar()

    st.markdown(
        f'<div style="text-align:center"><h2>{glass_icon("bar-chart-3", 24)} 数据统计分析</h2></div>',
        unsafe_allow_html=True,
    )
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
        "数据集分析", "云端模型", "边缘模型",
        "特征分析", "模型对比", "系统架构",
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

    inject_glass_js()


if __name__ == "__main__":
    main()
