# IsoX-IoT

三层 IoT 入侵检测与态势感知系统，基于 WSN-DS 数据集，采用 **终端层 → 边缘层 → 云端** 的分层检测架构。

## 系统架构

```
终端传感器节点  ──MQTT──▶  边缘网关(Isolation Forest)  ──MQTT──▶  云端(XGBoost)
   150个节点               二分类粗过滤                            多分类精检测
```

- **终端层**：模拟 150 个 IoT 传感器节点，生成网络流量数据
- **边缘层**：Isolation Forest 进行正常/异常二分类，过滤大部分正常流量
- **云端层**：XGBoost 对异常流量进行细粒度多分类（Blackhole / Grayhole / Flooding / TDMA）

## 快速开始

### 环境要求

- Python >= 3.12
- CUDA（可选，用于 XGBoost GPU 加速）

### 安装

```bash
# 使用 uv（推荐）
uv sync

# 或 pip
pip install -e ".[dev]"
```

### 数据准备

将 WSN-DS 数据集放置于 `data/raw/WSN-DS.csv`。

### 训练模型

```bash
python -m isox_iot.train
```

训练完成后，模型文件保存至 `models/` 目录。

### 生成分析图表

```bash
python -m isox_iot.analysis.run
```

### 启动仪表盘

```bash
streamlit run src/isox_iot/dashboard/app.py
```

## 项目结构

```
IsoX-IoT/
├── src/isox_iot/
│   ├── data/               # 数据加载与预处理
│   │   ├── loader.py       # WSN-DS 数据集适配器
│   │   └── preprocessor.py # 特征工程与标签编码
│   ├── edge/               # 边缘层
│   │   ├── gateway.py      # 边缘网关仿真
│   │   └── isolation_forest.py
│   ├── cloud/              # 云端层
│   │   ├── xgboost_classifier.py
│   │   ├── random_forest.py
│   │   └── evaluator.py
│   ├── device/             # 终端层
│   │   └── sensor_node.py  # 传感器节点仿真
│   ├── mqtt/               # MQTT 通信协议
│   │   └── protocol.py
│   ├── dashboard/          # Streamlit 仪表盘
│   │   ├── app.py          # 主页面 - 态势感知
│   │   ├── glass.py        # Liquid Glass 设计系统
│   │   ├── simulation.py   # 仿真引擎
│   │   └── pages/          # 子页面
│   │       └── 1_📊_数据统计分析.py
│   ├── analysis/           # 分析与可视化
│   │   ├── run.py          # 一键生成所有图表
│   │   ├── dataset.py      # 数据集分析
│   │   ├── model.py        # 模型评估
│   │   ├── feature.py      # 特征分析
│   │   ├── comparison.py   # 多模型对比
│   │   ├── edge.py         # 边缘 IF 分析
│   │   └── architecture.py # 架构图生成
│   └── train.py            # 训练流水线
├── models/                 # 训练好的模型文件
├── data/raw/               # 原始数据集
├── outputs/figures/        # 生成的分析图表
├── paper/                  # 论文生成脚本
├── config.yaml             # 系统配置
└── tests/                  # 测试用例
```

## 仪表盘功能

### 态势感知（主页）

- 实时仿真控制（单轮 / 批量运行）
- 三层数据流 Sankey 图
- MQTT 通信日志
- 终端拓扑可视化
- 云端检测结果
- 累计统计趋势

### 数据统计分析

- 数据集分析：攻击类型分布、特征统计、相关性矩阵、箱线图
- 云端模型：混淆矩阵、ROC 曲线、各类别 Precision/Recall/F1
- 边缘模型：Isolation Forest 二分类评估
- 特征分析：Top 15 特征重要性、PCA / t-SNE 降维可视化
- 模型对比：7 种模型性能对比（柱状图 + 雷达图 + 训练时间）
- 系统架构：三层架构图与数据流水线图

## 技术栈

| 层级 | 技术 |
|------|------|
| 数据 | pandas, numpy, scikit-learn |
| 边缘检测 | Isolation Forest (scikit-learn) |
| 云端分类 | XGBoost, Random Forest, SVM, KNN, MLP, Decision Tree, Logistic Regression, Naive Bayes |
| 仪表盘 | Streamlit, Plotly |
| 通信 | Paho MQTT |
| 设计系统 | Liquid Glass CSS, Lucide Icons |

## 测试

```bash
pytest tests/ -v
```

## License

MIT
