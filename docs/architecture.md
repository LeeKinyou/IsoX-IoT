# IsoX-IoT 系统架构设计

## 1. 架构概述

### 1.1 设计目标

- 实现端-边-云三层协同的IoT入侵检测与态势感知系统
- 平衡实时性、准确性和资源开销
- 支持学术研究验证和原型系统演示

### 1.2 架构原则

- **分层解耦**：各层职责清晰，通过标准接口通信
- **模块化**：每个模块可独立开发、测试和替换
- **可扩展**：支持新增数据集和算法模型
- **轻量级**：适合学术项目原型开发

## 2. 总体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        云端层 (Cloud)                        │
│                                                             │
│  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌─────────┐ │
│  │ XGB/RF   │  │  态势感知    │  │ 模型管理 │  │ 数据    │ │
│  │ 精准分类  │  │  可视化大屏  │  │ 训练/评估│  │ 持久化  │ │
│  └────┬─────┘  └──────▲───────┘  └──────────┘  └─────────┘ │
│       │               │                                     │
│       ▼               │                                     │
│  ┌─────────────────────────────┐                           │
│  │      应用服务层 (Service)    │                           │
│  └─────────────┬───────────────┘                           │
└────────────────┼────────────────────────────────────────────┘
                 │
┌────────────────┼────────────────────────────────────────────┐
│                │           边缘层 (Edge)                     │
│  ┌─────────────▼───────────────┐                           │
│  │    IF 异常粗筛引擎          │                           │
│  └─────────────┬───────────────┘                           │
│  ┌─────────────▼───────────────┐                           │
│  │    数据预处理/特征提取       │                           │
│  └─────────────▲───────────────┘                           │
└────────────────┼────────────────────────────────────────────┘
                 │
┌────────────────┼────────────────────────────────────────────┐
│                │           端侧层 (Device)                   │
│  ┌─────────────┴───────────────┐                           │
│  │    传感器节点数据采集        │                           │
│  └─────────────────────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

## 3. 模块详细设计

### 3.1 数据采集层

**职责**：模拟WSN传感器数据流，加载WSN-DS/N-BaIoT数据集

**组件**：
- `DatasetLoader`：数据集加载适配器
- `DataSimulator`：数据流模拟器（支持实时/批量模式）

**接口**：
```python
class DatasetLoader:
    def load(self, dataset_name: str) -> pd.DataFrame
    def get_train_test_split(self, test_size: float = 0.2) -> Tuple

class DataSimulator:
    def stream(self, data: pd.DataFrame, interval: float = 0.1) -> Generator
```

### 3.2 边缘检测引擎

**职责**：运行IF模型进行实时异常粗筛，过滤99%正常流量

**组件**：
- `IsolationForestDetector`：IF异常检测器
- `AnomalyScorer`：异常评分器
- `ThresholdFilter`：阈值过滤器

**接口**：
```python
class IsolationForestDetector:
    def train(self, data: pd.DataFrame) -> None
    def predict(self, data: pd.DataFrame) -> np.ndarray  # -1: anomaly, 1: normal
    def score(self, data: pd.DataFrame) -> np.ndarray     # anomaly scores

class ThresholdFilter:
    def filter(self, data: pd.DataFrame, scores: np.ndarray) -> pd.DataFrame
```

**模型参数**：
- `n_estimators`: 100
- `contamination`: 0.05
- `max_samples`: 'auto'
- `random_state`: 42

### 3.3 云端分类引擎

**职责**：运行XGB/RF模型对疑似异常进行精准分类

**组件**：
- `XGBoostClassifier`：XGBoost分类器
- `RandomForestClassifier`：随机森林分类器
- `ModelEvaluator`：模型评估器

**接口**：
```python
class AttackClassifier:
    def train(self, X: pd.DataFrame, y: pd.Series) -> None
    def predict(self, X: pd.DataFrame) -> np.ndarray
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray
    def get_feature_importance(self) -> pd.Series
```

**模型参数**：

XGBoost：
- `max_depth`: 6
- `learning_rate`: 0.1
- `n_estimators`: 200
- `scale_pos_weight`: 自动计算

Random Forest：
- `n_estimators`: 200
- `max_depth`: None
- `class_weight`: 'balanced'

### 3.4 态势感知大屏

**职责**：实时展示检测结果、网络拓扑、异常趋势

**组件**：
- `DashboardApp`：Streamlit主应用
- `TopologyVisualizer`：网络拓扑可视化
- `TrendChart`：趋势图表
- `AlertPanel`：告警面板

**页面布局**：
```
┌─────────────────────────────────────────────┐
│  IsoX-IoT 态势感知大屏                      │
├──────────────┬──────────────────────────────┤
│  实时统计    │  网络拓扑图                   │
│  - 异常计数  │  - 节点状态                   │
│  - 攻击分布  │  - 连接关系                   │
│  - 检测率    │  - 异常高亮                   │
├──────────────┼──────────────────────────────┤
│  时间趋势图  │  模型性能面板                 │
│  - 异常曲线  │  - 准确率/精确率              │
│  - 攻击类型  │  - 混淆矩阵                  │
│  - 时间范围  │  - 特征重要性                 │
└──────────────┴──────────────────────────────┘
```

### 3.5 模型管理服务

**职责**：模型训练、评估、版本管理、参数配置

**组件**：
- `ModelTrainer`：模型训练器
- `ModelRegistry`：模型注册表
- `HyperparameterTuner`：超参数调优器

### 3.6 数据持久化

**职责**：存储检测结果、告警记录、模型元数据

**存储方案**：
- SQLite数据库：检测结果、告警记录
- CSV文件：数据集、模型评估报告
- Pickle/Joblib：序列化模型文件

## 4. 数据流设计

### 4.1 主数据流

```
传感器数据
    │
    ▼
数据预处理（标准化、编码）
    │
    ▼
[边缘] IF异常粗筛
    │
    ├──→ 正常流量 → 日志记录 → 态势大屏
    │
    └──→ 疑似异常 → [云端] XGB/RF精排
                         │
                         ├──→ 正常 → 日志记录
                         │
                         └──→ 攻击分类 → 告警 → 态势大屏
```

### 4.2 数据格式

**输入数据**：
```python
{
    "node_id": int,
    "timestamp": datetime,
    "features": {
        "packet_length": float,
        "hop_count": int,
        "energy_remaining": float,
        "rssi": float,
        # ... 其他特征
    }
}
```

**检测结果**：
```python
{
    "node_id": int,
    "timestamp": datetime,
    "is_anomaly": bool,
    "anomaly_score": float,
    "attack_type": str,  # normal, blackhole, grayhole, flooding, scheduling
    "confidence": float,
    "feature_importance": dict
}
```

## 5. 技术栈

| 层次 | 技术选型 | 版本 | 理由 |
|------|---------|------|------|
| 语言 | Python | 3.9+ | 生态丰富，ML库支持完善 |
| ML框架 | scikit-learn | 1.3+ | 轻量、高效 |
| ML框架 | XGBoost | 2.0+ | 性能卓越、可解释 |
| 可视化 | Streamlit | 1.28+ | 快速原型、交互式 |
| 图表 | Plotly | 5.18+ | 丰富的图表类型 |
| 图分析 | NetworkX | 3.1+ | 功能完善 |
| 数据处理 | Pandas | 2.0+ | 表格数据标准 |
| 数值计算 | NumPy | 1.24+ | 基础数值库 |
| 持久化 | SQLite | 内置 | 轻量级、无需额外服务 |
| 模型存储 | Joblib | 1.3+ | 高效序列化 |

## 6. 部署架构

### 6.1 单机部署（学术项目）

```
┌─────────────────────────────────────────┐
│            单机部署环境                   │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │  Streamlit Web Server (:8501)   │    │
│  │  (态势感知大屏)                  │    │
│  └───────────────┬─────────────────┘    │
│                  │                       │
│  ┌───────────────▼─────────────────┐    │
│  │  应用服务层                      │    │
│  │  - 边缘检测引擎 (IF)            │    │
│  │  - 云端分类引擎 (XGB/RF)        │    │
│  │  - 模型管理服务                  │    │
│  └───────────────┬─────────────────┘    │
│                  │                       │
│  ┌───────────────▼─────────────────┐    │
│  │  数据层                          │    │
│  │  - SQLite数据库                  │    │
│  │  - CSV数据集文件                 │    │
│  │  - 模型文件 (pickle/joblib)      │    │
│  └─────────────────────────────────┘    │
└─────────────────────────────────────────┘
```

### 6.2 目录结构

```
IsoX-IoT/
├── docs/                          # 文档
│   ├── research/                  # 研究报告
│   ├── PRD.md                     # 产品需求文档
│   ├── architecture.md            # 架构设计
│   ├── technical-design.md        # 技术方案
│   └── test-plan.md              # 测试计划
├── src/                           # 源代码
│   ├── data/                      # 数据管理
│   │   ├── loader.py             # 数据集加载
│   │   ├── preprocessor.py       # 数据预处理
│   │   └── simulator.py          # 数据流模拟
│   ├── edge/                      # 边缘检测
│   │   ├── isolation_forest.py   # IF检测器
│   │   └── filter.py             # 阈值过滤
│   ├── cloud/                     # 云端分类
│   │   ├── xgboost_classifier.py # XGB分类器
│   │   ├── random_forest.py      # RF分类器
│   │   └── evaluator.py          # 模型评估
│   ├── dashboard/                 # 态势大屏
│   │   ├── app.py                # Streamlit主应用
│   │   ├── components/           # UI组件
│   │   └── utils/                # 工具函数
│   └── utils/                     # 通用工具
│       ├── config.py             # 配置管理
│       └── logger.py             # 日志管理
├── data/                          # 数据文件
│   ├── raw/                      # 原始数据集
│   └── processed/                # 处理后数据
├── models/                        # 模型文件
├── tests/                         # 测试代码
├── requirements.txt               # 依赖列表
└── README.md                      # 项目说明
```

## 7. 安全与约束

### 7.1 安全考虑

- 本项目为学术原型，不涉及真实生产环境
- 数据集为公开数据集，无隐私泄露风险
- 模型文件本地存储，无远程访问需求

### 7.2 约束条件

- 单机部署，不涉及分布式架构
- 使用公开数据集，不涉及实时传感器数据
- Python环境，不涉及嵌入式开发
