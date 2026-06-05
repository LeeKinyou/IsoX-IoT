"""IsoX-IoT Situational Awareness Dashboard."""

import streamlit as st


def main():
    st.set_page_config(page_title="IsoX-IoT", layout="wide")
    st.title("IsoX-IoT 物联网态势感知大屏")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("检测样本数", "—")
    with col2:
        st.metric("异常事件", "—")
    with col3:
        st.metric("检测准确率", "—")
    with col4:
        st.metric("平均延迟", "—")

    left, right = st.columns(2)

    with left:
        st.subheader("网络拓扑")
        st.info("拓扑可视化区域（待接入数据）")

        st.subheader("异常趋势")
        st.info("趋势图表区域（待接入数据）")

    with right:
        st.subheader("攻击类型分布")
        st.info("饼图区域（待接入数据）")

        st.subheader("模型性能")
        st.info("性能指标区域（待接入数据）")


if __name__ == "__main__":
    main()
