# 数据分析与可视化模块设计

## 概述

为 IsoX-IoT 论文创建模块化的数据分析和可视化系统，生成学术论文风格的图表。

## 需求

- **图表类别**: 数据集分析、模型性能、特征分析、模型对比、系统架构
- **视觉风格**: 学术论文风格（黑白灰为主，简洁素雅）
- **数据集**: WSN-DS（分类任务）+ N-BaIoT（异常检测）
- **输出格式**: PNG 300dpi

## 架构

### 目录结构

```
src/isox_iot/analysis/
├── __init__.py
├── base.py            # 基础样式配置
├── dataset.py         # 数据集分析图表
├── model.py           # 模型性能图表
├── feature.py         # 特征分析图表
├── comparison.py      # 模型对比图表
├── architecture.py    # 系统架构图
└── run.py             # 一键生成入口
```

### 输出目录

```
outputs/figures/
├── dataset/
│   ├── wsn_ds_class_distribution.png
│   ├── wsn_ds_feature_correlation.png
│   ├── wsn_ds_feature_boxplot.png
│   └── nbaiot_feature_distribution.png
├── model/
│   ├── confusion_matrix.png
│   ├── roc_curves.png
│   └── precision_recall.png
├── feature/
│   ├── feature_importance.png
│   └── pca_visualization.png
├── comparison/
│   ├── model_comparison_bar.png
│   └── model_radar.png
└── architecture/
    ├── system_architecture.png
    └── data_pipeline.png
```

## 模块设计

### base.py - 基础样式

- 全局 matplotlib 样式配置（字体、颜色、图例样式）
- 学术论文风格预设：黑白灰配色、清晰线条、无多余装饰
- 通用保存函数（300dpi PNG）

### dataset.py - 数据集分析

| 图表 | 说明 |
|------|------|
| 类别分布柱状图 | WSN-DS 5类攻击的数量分布 |
| 类别分布饼图 | 各类别占比 |
| 特征相关性热力图 | 18个特征的皮尔逊相关系数矩阵 |
| 特征分布箱线图 | 各特征的分布和异常值 |
| N-BaIoT特征分布 | 115维特征的统计分布 |

### model.py - 模型性能

| 图表 | 说明 |
|------|------|
| 混淆矩阵 | 分类结果的热力图 |
| ROC曲线 | 每类攻击的ROC曲线+AUC值 |
| Precision-Recall曲线 | 各类别的PR曲线 |
| 分类报告热力图 | precision/recall/f1的可视化 |

### feature.py - 特征分析

| 图表 | 说明 |
|------|------|
| 特征重要性排序 | XGBoost特征重要性Top20 |
| PCA降维可视化 | 2D散度图展示类别可分性 |
| t-SNE可视化 | 高维数据的非线性降维 |

### comparison.py - 模型对比

| 图表 | 说明 |
|------|------|
| 多指标柱状图 | XGBoost vs RF 的 accuracy/precision/recall/f1 |
| 雷达图 | 多维度性能对比 |
| 训练时间对比 | 两个模型的训练耗时 |

### architecture.py - 系统架构

| 图表 | 说明 |
|------|------|
| 系统架构图 | 边缘-云协同架构示意图 |
| 数据处理流程图 | 数据加载→预处理→训练→评估的流程 |

## 实现要点

1. **base.py** 定义统一的 `save_fig()` 函数，确保所有图表输出一致
2. 每个模块提供 `generate_all()` 函数，返回生成的文件路径列表
3. **run.py** 调用所有模块的 `generate_all()`，一键生成全部图表
4. 使用 matplotlib + seaborn，不依赖 plotly（论文不需要交互式图表）
5. 图表标题和标签使用中文（符合论文要求）

## 依赖

- matplotlib (已安装)
- seaborn (已安装)
- scikit-learn (已安装，用于PCA/t-SNE)
- numpy (已安装)

## 使用方式

```bash
# 一键生成所有图表
python -m isox_iot.analysis.run

# 或单独生成某类图表
python -m isox_iot.analysis.dataset
python -m isox_iot.analysis.model
```
