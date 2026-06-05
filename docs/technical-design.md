# IsoX-IoT 技术方案详细设计

## 1. 数据管理模块

### 1.1 数据集适配器

```python
class DatasetAdapter(ABC):
    """数据集适配器基类"""

    @abstractmethod
    def load(self, path: str) -> pd.DataFrame:
        """加载数据集"""
        pass

    @abstractmethod
    def get_features(self) -> List[str]:
        """获取特征列名"""
        pass

    @abstractmethod
    def get_label_column(self) -> str:
        """获取标签列名"""
        pass

class WSNDSAdapter(DatasetAdapter):
    """WSN-DS数据集适配器"""

    FEATURES = [
        'id', 'timestamp', 'packet_length', 'packet_type',
        'hop_count', 'next_hop', 'energy_remaining',
        'rssi', 'seq_num', 'src_node', 'dst_node',
        'flag', 'payload', 'delay', 'throughput',
        'pdr', 'energy_consumption', 'distance'
    ]

    LABEL = 'attack_type'

    ATTACK_TYPES = {
        'Normal': 0,
        'Blackhole': 1,
        'Grayhole': 2,
        'Flooding': 3,
        'Scheduling': 4
    }

class NBaIoTAdapter(DatasetAdapter):
    """N-BaIoT数据集适配器"""

    def __init__(self, device_id: int = 1):
        self.device_id = device_id
```

### 1.2 数据预处理管道

```python
class DataPreprocessor:
    """数据预处理管道"""

    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()

    def fit_transform(self, X: pd.DataFrame, y: pd.Series) -> Tuple:
        """拟合并转换数据"""
        X_scaled = self.scaler.fit_transform(X)
        y_encoded = self.label_encoder.fit_transform(y)
        return X_scaled, y_encoded

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        """转换新数据"""
        return self.scaler.transform(X)
```

### 1.3 数据分割策略

```python
def split_data(X, y, test_size=0.2, random_state=42):
    """分层抽样分割数据"""
    return train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_state,
        stratify=y  # 保持类别比例
    )
```

## 2. 边缘检测模块

### 2.1 Isolation Forest检测器

```python
class IsolationForestDetector:
    """Isolation Forest异常检测器"""

    def __init__(self, n_estimators=100, contamination=0.05, random_state=42):
        self.model = IsolationForest(
            n_estimators=n_estimators,
            contamination=contamination,
            random_state=random_state,
            n_jobs=-1
        )
        self.is_trained = False

    def train(self, X: np.ndarray) -> None:
        """训练模型"""
        self.model.fit(X)
        self.is_trained = True

    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测：1=正常，-1=异常"""
        assert self.is_trained, "Model not trained"
        return self.model.predict(X)

    def score(self, X: np.ndarray) -> np.ndarray:
        """异常分数：越低越异常"""
        assert self.is_trained, "Model not trained"
        return self.model.decision_function(X)

    def filter_anomalies(self, X: np.ndarray, threshold: float = None):
        """过滤异常样本"""
        scores = self.score(X)
        if threshold is None:
            threshold = np.percentile(scores, 5)  # 默认取5%分位数
        anomaly_mask = scores < threshold
        return X[anomaly_mask], scores[anomaly_mask]
```

### 2.2 性能目标

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 推理延迟 | < 100ms | 单样本推理时间 |
| 模型大小 | < 1MB | 内存占用 |
| 过滤率 | ~95% | 正常流量过滤比例 |

## 3. 云端分类模块

### 3.1 XGBoost分类器

```python
class XGBoostAttackClassifier:
    """XGBoost攻击分类器"""

    def __init__(self, params=None):
        default_params = {
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 200,
            'objective': 'multi:softprob',
            'eval_metric': 'mlogloss',
            'use_label_encoder': False,
            'random_state': 42
        }
        self.params = {**default_params, **(params or {})}
        self.model = xgb.XGBClassifier(**self.params)

    def train(self, X_train, y_train, X_val=None, y_val=None):
        """训练模型，支持早停"""
        eval_set = [(X_val, y_val)] if X_val is not None else None
        self.model.fit(
            X_train, y_train,
            eval_set=eval_set,
            early_stopping_rounds=10,
            verbose=False
        )

    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测攻击类型"""
        return self.model.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """预测概率"""
        return self.model.predict_proba(X)

    def get_feature_importance(self, feature_names: List[str]) -> pd.Series:
        """获取特征重要性"""
        importance = self.model.feature_importances_
        return pd.Series(importance, index=feature_names).sort_values(ascending=False)
```

### 3.2 Random Forest分类器

```python
class RandomForestAttackClassifier:
    """随机森林攻击分类器"""

    def __init__(self, n_estimators=200, class_weight='balanced', random_state=42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            class_weight=class_weight,
            random_state=random_state,
            n_jobs=-1
        )

    def train(self, X_train, y_train):
        """训练模型"""
        self.model.fit(X_train, y_train)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测攻击类型"""
        return self.model.predict(X)

    def get_feature_importance(self, feature_names: List[str]) -> pd.Series:
        """获取特征重要性"""
        importance = self.model.feature_importances_
        return pd.Series(importance, index=feature_names).sort_values(ascending=False)
```

### 3.3 类别不平衡处理

```python
from imblearn.over_sampling import SMOTE

class DataBalancer:
    """数据平衡器"""

    def balance(self, X, y, strategy='smote'):
        """平衡数据集"""
        if strategy == 'smote':
            smote = SMOTE(random_state=42)
            X_balanced, y_balanced = smote.fit_resample(X, y)
            return X_balanced, y_balanced
        elif strategy == 'class_weight':
            # 由模型内部处理
            return X, y
```

## 4. 态势感知大屏

### 4.1 页面结构

```python
import streamlit as st

def main():
    st.set_page_config(page_title="IsoX-IoT 态势感知", layout="wide")

    # 顶部统计卡片
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("检测样本数", "1,234")
    with col2:
        st.metric("异常事件", "56", "+12")
    with col3:
        st.metric("检测准确率", "99.2%")
    with col4:
        st.metric("平均延迟", "45ms")

    # 主内容区
    left_col, right_col = st.columns([1, 1])

    with left_col:
        # 网络拓扑图
        st.subheader("网络拓扑")
        render_topology()

        # 时间趋势图
        st.subheader("异常趋势")
        render_trend_chart()

    with right_col:
        # 攻击类型分布
        st.subheader("攻击类型分布")
        render_attack_distribution()

        # 模型性能
        st.subheader("模型性能")
        render_model_performance()
```

### 4.2 网络拓扑可视化

```python
import networkx as nx
import plotly.graph_objects as go

def render_topology(nodes, edges, anomalies):
    """渲染网络拓扑图"""
    G = nx.Graph()
    G.add_nodes_from(nodes)
    G.add_edges_from(edges)

    pos = nx.spring_layout(G, seed=42)

    # 边 traces
    edge_x, edge_y = [], []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines'
    )

    # 节点 traces
    node_x, node_y, node_color = [], [], []
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_color.append('red' if node in anomalies else 'green')

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers',
        hoverinfo='text',
        marker=dict(
            color=node_color,
            size=10,
            line_width=2
        )
    )

    fig = go.Figure(data=[edge_trace, node_trace],
                    layout=go.Layout(showlegend=False))
    st.plotly_chart(fig, use_container_width=True)
```

### 4.3 实时数据更新

```python
import time

def auto_refresh(interval=5):
    """自动刷新机制"""
    if 'last_refresh' not in st.session_state:
        st.session_state.last_refresh = time.time()

    current_time = time.time()
    if current_time - st.session_state.last_refresh > interval:
        st.session_state.last_refresh = current_time
        st.rerun()
```

## 5. 模型评估模块

### 5.1 评估指标

```python
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report,
    roc_auc_score
)

class ModelEvaluator:
    """模型评估器"""

    def evaluate(self, y_true, y_pred, y_proba=None):
        """全面评估模型性能"""
        results = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted'),
            'recall': recall_score(y_true, y_pred, average='weighted'),
            'f1': f1_score(y_true, y_pred, average='weighted'),
            'confusion_matrix': confusion_matrix(y_true, y_pred),
            'classification_report': classification_report(y_true, y_pred)
        }

        if y_proba is not None:
            results['roc_auc'] = roc_auc_score(
                y_true, y_proba, multi_class='ovr', average='weighted'
            )

        return results

    def compare_models(self, models_results: dict):
        """对比多个模型"""
        comparison = pd.DataFrame({
            name: {
                'Accuracy': r['accuracy'],
                'Precision': r['precision'],
                'Recall': r['recall'],
                'F1': r['f1']
            }
            for name, r in models_results.items()
        }).T
        return comparison
```

## 6. 配置管理

### 6.1 配置文件结构

```yaml
# config.yaml
data:
  dataset: "wsn-ds"  # wsn-ds or n-baiot
  train_test_split: 0.2
  random_state: 42

edge:
  model: "isolation_forest"
  n_estimators: 100
  contamination: 0.05

cloud:
  model: "xgboost"  # xgboost or random_forest
  xgboost:
    max_depth: 6
    learning_rate: 0.1
    n_estimators: 200
  random_forest:
    n_estimators: 200
    class_weight: "balanced"

dashboard:
  refresh_interval: 5  # seconds
  port: 8501
```

### 6.2 配置加载器

```python
import yaml
from dataclasses import dataclass

@dataclass
class Config:
    data: dict
    edge: dict
    cloud: dict
    dashboard: dict

    @classmethod
    def load(cls, path: str = "config.yaml"):
        with open(path, 'r') as f:
            config_dict = yaml.safe_load(f)
        return cls(**config_dict)
```

## 7. 错误处理

### 7.1 异常类型

```python
class IsoXError(Exception):
    """基础异常类"""
    pass

class DatasetLoadError(IsoXError):
    """数据集加载异常"""
    pass

class ModelNotTrainedError(IsoXError):
    """模型未训练异常"""
    pass

class PredictionError(IsoXError):
    """预测异常"""
    pass
```

### 7.2 错误处理策略

- 数据加载失败：记录日志，提示用户检查文件路径
- 模型训练失败：记录日志，检查数据质量
- 预测异常：记录日志，返回默认值或上一次结果
- 可视化异常：记录日志，显示错误提示
