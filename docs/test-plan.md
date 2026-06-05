# IsoX-IoT 测试计划

## 1. 测试策略

### 1.1 测试层次

| 层次 | 范围 | 工具 | 覆盖率目标 |
|------|------|------|-----------|
| 单元测试 | 各模块核心函数 | pytest | > 70% |
| 集成测试 | 模块间交互 | pytest | 关键路径100% |
| 系统测试 | 端到端流程 | pytest + 手动 | 主流程100% |
| 性能测试 | 延迟、吞吐量 | pytest-benchmark | 达标 |
| UI测试 | 态势大屏 | 手动测试 | 主功能100% |

### 1.2 测试环境

- Python 3.9+
- pytest 7.0+
- 测试数据集：WSN-DS、N-BaIoT子集

## 2. 单元测试

### 2.1 数据管理模块

```python
# tests/test_data.py

class TestDatasetLoader:
    def test_load_wsn_ds(self):
        """测试WSN-DS数据集加载"""
        loader = WSNDSDatasetLoader()
        data = loader.load("data/raw/WSN-DS.csv")
        assert data is not None
        assert len(data) > 0
        assert 'attack_type' in data.columns

    def test_load_n_baiot(self):
        """测试N-BaIoT数据集加载"""
        loader = NBaIoTDatasetLoader(device_id=1)
        data = loader.load("data/raw/N-BaIoT/")
        assert data is not None

    def test_train_test_split(self):
        """测试数据分割"""
        X, y = np.random.rand(100, 10), np.random.randint(0, 2, 100)
        X_train, X_test, y_train, y_test = split_data(X, y, test_size=0.2)
        assert len(X_train) == 80
        assert len(X_test) == 20

class TestPreprocessor:
    def test_standardization(self):
        """测试数据标准化"""
        preprocessor = DataPreprocessor()
        X = np.random.rand(100, 5)
        X_scaled = preprocessor.fit_transform(X)
        assert abs(X_scaled.mean()) < 0.1
        assert abs(X_scaled.std() - 1.0) < 0.1

    def test_missing_value_handling(self):
        """测试缺失值处理"""
        pass
```

### 2.2 边缘检测模块

```python
# tests/test_edge.py

class TestIsolationForestDetector:
    def test_train(self):
        """测试模型训练"""
        detector = IsolationForestDetector()
        X_train = np.random.rand(1000, 10)
        detector.train(X_train)
        assert detector.is_trained

    def test_predict(self):
        """测试预测"""
        detector = IsolationForestDetector()
        X_train = np.random.rand(1000, 10)
        detector.train(X_train)
        X_test = np.random.rand(100, 10)
        predictions = detector.predict(X_test)
        assert len(predictions) == 100
        assert set(predictions).issubset({-1, 1})

    def test_score(self):
        """测试异常评分"""
        detector = IsolationForestDetector()
        X_train = np.random.rand(1000, 10)
        detector.train(X_train)
        scores = detector.score(X_train)
        assert len(scores) == 1000

    def test_filter_anomalies(self):
        """测试异常过滤"""
        detector = IsolationForestDetector()
        X_train = np.random.rand(1000, 10)
        detector.train(X_train)
        anomalies, scores = detector.filter_anomalies(X_train)
        assert len(anomalies) < len(X_train)  # 应该过滤掉部分数据

    def test_predict_before_train_raises(self):
        """测试未训练时预测抛出异常"""
        detector = IsolationForestDetector()
        with pytest.raises(AssertionError):
            detector.predict(np.random.rand(10, 10))
```

### 2.3 云端分类模块

```python
# tests/test_cloud.py

class TestXGBoostClassifier:
    def test_train(self):
        """测试XGB模型训练"""
        clf = XGBoostAttackClassifier()
        X_train = np.random.rand(1000, 10)
        y_train = np.random.randint(0, 5, 1000)
        clf.train(X_train, y_train)

    def test_predict(self):
        """测试XGB预测"""
        clf = XGBoostAttackClassifier()
        X_train = np.random.rand(1000, 10)
        y_train = np.random.randint(0, 5, 1000)
        clf.train(X_train, y_train)
        predictions = clf.predict(X_train[:10])
        assert len(predictions) == 10

    def test_predict_proba(self):
        """测试XGB概率预测"""
        clf = XGBoostAttackClassifier()
        X_train = np.random.rand(1000, 10)
        y_train = np.random.randint(0, 5, 1000)
        clf.train(X_train, y_train)
        proba = clf.predict_proba(X_train[:10])
        assert proba.shape == (10, 5)
        assert all(abs(proba.sum(axis=1) - 1.0) < 0.01)

    def test_feature_importance(self):
        """测试特征重要性"""
        clf = XGBoostAttackClassifier()
        X_train = np.random.rand(1000, 10)
        y_train = np.random.randint(0, 5, 1000)
        feature_names = [f'feature_{i}' for i in range(10)]
        clf.train(X_train, y_train)
        importance = clf.get_feature_importance(feature_names)
        assert len(importance) == 10
        assert importance.sum() > 0

class TestRandomForestClassifier:
    def test_train_and_predict(self):
        """测试RF训练和预测"""
        clf = RandomForestAttackClassifier()
        X_train = np.random.rand(1000, 10)
        y_train = np.random.randint(0, 5, 1000)
        clf.train(X_train, y_train)
        predictions = clf.predict(X_train[:10])
        assert len(predictions) == 10
```

### 2.4 模型评估模块

```python
# tests/test_evaluator.py

class TestModelEvaluator:
    def test_evaluate(self):
        """测试模型评估"""
        evaluator = ModelEvaluator()
        y_true = np.array([0, 1, 2, 0, 1, 2])
        y_pred = np.array([0, 1, 2, 0, 1, 1])
        results = evaluator.evaluate(y_true, y_pred)
        assert 'accuracy' in results
        assert 'precision' in results
        assert 'recall' in results
        assert 'f1' in results
        assert 0 <= results['accuracy'] <= 1

    def test_compare_models(self):
        """测试模型对比"""
        evaluator = ModelEvaluator()
        results1 = {'accuracy': 0.95, 'precision': 0.94, 'recall': 0.93, 'f1': 0.94}
        results2 = {'accuracy': 0.97, 'precision': 0.96, 'recall': 0.95, 'f1': 0.96}
        comparison = evaluator.compare_models({
            'model1': results1,
            'model2': results2
        })
        assert len(comparison) == 2
```

## 3. 集成测试

```python
# tests/test_integration.py

class TestEndToEnd:
    def test_full_pipeline(self):
        """测试完整检测流程"""
        # 1. 加载数据
        loader = WSNDSDatasetLoader()
        data = loader.load("data/raw/WSN-DS.csv")

        # 2. 预处理
        preprocessor = DataPreprocessor()
        X, y = preprocessor.fit_transform(data.drop('attack_type', axis=1), data['attack_type'])

        # 3. 分割数据
        X_train, X_test, y_train, y_test = split_data(X, y)

        # 4. 边缘检测
        detector = IsolationForestDetector()
        detector.train(X_train)
        anomalies, scores = detector.filter_anomalies(X_test)

        # 5. 云端分类
        clf = XGBoostAttackClassifier()
        clf.train(X_train, y_train)
        predictions = clf.predict(anomalies)

        # 6. 评估
        evaluator = ModelEvaluator()
        results = evaluator.evaluate(y_test[:len(predictions)], predictions)

        assert results['accuracy'] > 0.9  # 至少90%准确率
```

## 4. 性能测试

```python
# tests/test_performance.py

import time

class TestPerformance:
    def test_edge_detection_latency(self):
        """测试边缘检测延迟"""
        detector = IsolationForestDetector()
        X_train = np.random.rand(10000, 19)
        detector.train(X_train)

        X_single = np.random.rand(1, 19)
        start = time.time()
        for _ in range(100):
            detector.predict(X_single)
        elapsed = (time.time() - start) / 100

        assert elapsed < 0.1  # < 100ms

    def test_cloud_classification_latency(self):
        """测试云端分类延迟"""
        clf = XGBoostAttackClassifier()
        X_train = np.random.rand(10000, 19)
        y_train = np.random.randint(0, 5, 10000)
        clf.train(X_train, y_train)

        X_single = np.random.rand(1, 19)
        start = time.time()
        for _ in range(100):
            clf.predict(X_single)
        elapsed = (time.time() - start) / 100

        assert elapsed < 0.5  # < 500ms
```

## 5. UI测试（手动）

### 5.1 态势大屏测试用例

| 编号 | 测试项 | 测试步骤 | 预期结果 |
|------|--------|---------|---------|
| UI-01 | 页面加载 | 访问 http://localhost:8501 | 页面正常加载，无报错 |
| UI-02 | 统计卡片 | 查看顶部统计区域 | 显示检测样本数、异常事件、检测率、延迟 |
| UI-03 | 网络拓扑图 | 查看左侧拓扑区域 | 节点和连接正常显示，异常节点红色高亮 |
| UI-04 | 时间趋势图 | 查看趋势图区域 | 曲线正常渲染，支持时间范围选择 |
| UI-05 | 攻击分布图 | 查看右侧分布区域 | 饼图正常显示各攻击类型占比 |
| UI-06 | 模型性能 | 查看性能面板 | 显示准确率、精确率、召回率、F1 |
| UI-07 | 自动刷新 | 等待5秒 | 页面数据自动更新 |
| UI-08 | 响应式布局 | 调整浏览器窗口大小 | 布局自适应调整 |

## 6. 测试数据

### 6.1 测试数据集

- WSN-DS完整数据集（约100万条记录）
- N-BaIoT数据集（选择1-2个设备子集）
- 合成测试数据（用于单元测试）

### 6.2 测试数据生成

```python
def generate_test_data(n_samples=1000, n_features=19, n_classes=5):
    """生成测试数据"""
    X = np.random.rand(n_samples, n_features)
    y = np.random.randint(0, n_classes, n_samples)
    return X, y
```

## 7. 测试执行计划

| 阶段 | 测试内容 | 执行方式 | 通过标准 |
|------|---------|---------|---------|
| M1 | 数据管理 + 边缘检测单元测试 | pytest | 全部通过 |
| M2 | 云端分类 + 评估单元测试 | pytest | 全部通过 |
| M3 | 集成测试 + UI测试 | pytest + 手动 | 全部通过 |
| M4 | 性能测试 + 系统测试 | pytest + 手动 | 性能达标 |

## 8. 缺陷管理

### 8.1 缺陷等级

| 等级 | 描述 | 修复时限 |
|------|------|---------|
| P0 | 阻塞性缺陷，系统无法运行 | 立即 |
| P1 | 严重缺陷，核心功能不可用 | 24小时 |
| P2 | 一般缺陷，功能异常但有绕过方案 | 3天 |
| P3 | 轻微缺陷，UI问题或体验问题 | 1周 |

### 8.2 缺陷流程

```
新建 → 确认 → 修复中 → 已修复 → 验证 → 关闭
                                ↓
                              重新打开
```
