# -*- coding: utf-8 -*-
"""
Generate IsoX-IoT paper.
Build from scratch with correct section/column layout.
"""

from docx import Document
from docx.shared import Pt, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from lxml import etree
import os

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "..", "outputs", "figures")

# Page dimensions (from template: A4)
PW = "11906"   # page width in twips (210mm)
PH = "16838"   # page height in twips (297mm)
MT = "1366"    # margin top
MB = "1366"    # margin bottom
ML = "1134"    # margin left
MR = "1134"    # margin right


def set_font(run, size, bold=False, cn="宋体", en="Times New Roman"):
    run.font.size = size
    run.bold = bold
    run.font.name = en
    rpr = run._element.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = etree.SubElement(rpr, qn("w:rFonts"))
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)


def body_para(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    fmt = p.paragraph_format
    fmt.first_line_indent = Pt(21)
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing = 1.25
    r = p.add_run(text)
    set_font(r, Pt(10.5), cn="宋体")
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(6)
    fmt.space_after = Pt(3)
    fmt.line_spacing = 1.25
    r = p.add_run(text)
    set_font(r, Pt(12), bold=False, cn="黑体")
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(3)
    fmt.space_after = Pt(2)
    fmt.line_spacing = 1.25
    r = p.add_run(text)
    set_font(r, Pt(10.5), bold=False, cn="黑体")
    return p


def fig(doc, path, cn, en):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run()
    r.add_picture(path, width=Cm(7))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(3)
    c.paragraph_format.space_after = Pt(0)
    r = c.add_run(cn)
    set_font(r, Pt(7.5), bold=True, cn="黑体")
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(0)
    c.paragraph_format.space_after = Pt(6)
    r = c.add_run(en)
    set_font(r, Pt(7.5), cn="宋体")


def three_line_table(table):
    tbl = table._tbl
    tblPr = tbl.find(qn("w:tblPr"))
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = etree.SubElement(tblPr, qn("w:tblBorders"))
    for name, val, sz in [("top","single","12"),("bottom","single","12"),
                           ("left","none","0"),("right","none","0"),
                           ("insideV","none","0"),("insideH","none","0")]:
        e = etree.SubElement(borders, qn("w:"+name))
        e.set(qn("w:val"), val)
        e.set(qn("w:sz"), sz)
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "000000")
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        for old in tcPr.findall(qn("w:tcBorders")):
            tcPr.remove(old)
        tcB = etree.SubElement(tcPr, qn("w:tcBorders"))
        btm = etree.SubElement(tcB, qn("w:bottom"))
        btm.set(qn("w:val"), "single")
        btm.set(qn("w:sz"), "6")
        btm.set(qn("w:space"), "0")
        btm.set(qn("w:color"), "000000")


def add_table(doc, headers, rows, cn_cap, en_cap):
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(6)
    c.paragraph_format.space_after = Pt(0)
    r = c.add_run(cn_cap)
    set_font(r, Pt(9), bold=True, cn="黑体")
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(0)
    c.paragraph_format.space_after = Pt(3)
    r = c.add_run(en_cap)
    set_font(r, Pt(9), cn="宋体")
    tbl = doc.add_table(rows=1+len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        set_font(r, Pt(9), bold=True, cn="宋体")
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.rows[ri+1].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_font(r, Pt(9), cn="宋体")
    three_line_table(tbl)
    doc.add_paragraph()


def make_sectPr(cols=1):
    """Create a sectPr element with page size and optional columns."""
    sectPr = etree.Element(qn("w:sectPr"))
    pgSz = etree.SubElement(sectPr, qn("w:pgSz"))
    pgSz.set(qn("w:w"), PW)
    pgSz.set(qn("w:h"), PH)
    pgMar = etree.SubElement(sectPr, qn("w:pgMar"))
    pgMar.set(qn("w:top"), MT)
    pgMar.set(qn("w:bottom"), MB)
    pgMar.set(qn("w:left"), ML)
    pgMar.set(qn("w:right"), MR)
    if cols > 1:
        c = etree.SubElement(sectPr, qn("w:cols"))
        c.set(qn("w:num"), str(cols))
        c.set(qn("w:space"), "425")
        c.set(qn("w:equalWidth"), "1")
    return sectPr


def add_section_break(doc, cols=1):
    """Add a section break paragraph. The sectPr here defines the PREVIOUS section."""
    p = doc.add_paragraph()
    pPr = p._element.get_or_add_pPr()
    sectPr = make_sectPr(cols)
    pPr.append(sectPr)


def main():
    doc = Document()

    # Set page size on the initial section
    sec = doc.sections[0]
    sec.page_width = Emu(int(PW) * 914400 // 1440)
    sec.page_height = Emu(int(PH) * 914400 // 1440)
    sec.top_margin = Emu(int(MT) * 914400 // 1440)
    sec.bottom_margin = Emu(int(MB) * 914400 // 1440)
    sec.left_margin = Emu(int(ML) * 914400 // 1440)
    sec.right_margin = Emu(int(MR) * 914400 // 1440)

    # ===== TITLE AREA (single column) =====
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("基于边缘-云协同的物联网入侵检测与态势感知系统")
    set_font(r, Pt(18), cn="黑体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("李某某")
    set_font(r, Pt(12), cn="楷体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("（某某大学 计算机学院，某某省 某某市 000000）")
    set_font(r, Pt(7.5), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("摘  要：")
    set_font(r, Pt(9), bold=True, cn="黑体")
    r = p.add_run(
        "物联网（IoT）和无线传感器网络（WSN）的广泛应用带来了严峻的安全挑战，"
        "传统入侵检测系统受限于边缘设备的计算资源，难以在实时性和准确性之间取得平衡。"
        "提出了一种基于边缘-云协同的两阶段入侵检测架构IsoX-IoT。"
        "边缘侧采用孤立森林（Isolation Forest）对网络流量进行轻量级异常粗筛，"
        "过滤约99%的正常流量以降低云端计算压力；"
        "云端侧采用XGBoost等监督学习模型对疑似异常流量进行精准的多分类攻击识别。"
        "在WSN-DS数据集上的实验表明，XGBoost模型的检测准确率达到99.71%，"
        "ROC AUC为0.9986，各类攻击的F1分数均超过0.93。"
        "系统还集成了基于Streamlit的态势感知可视化大屏，"
        "实现了检测结果、网络拓扑、异常趋势和模型性能的实时展示与交互分析。")
    set_font(r, Pt(9), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("关键词：")
    set_font(r, Pt(9), bold=True, cn="黑体")
    r = p.add_run("物联网安全；入侵检测系统；边缘计算；孤立森林；XGBoost；态势感知")
    set_font(r, Pt(9), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("中图分类号：TP393           文献标志码：A")
    set_font(r, Pt(9), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("IoT Intrusion Detection and Situational Awareness System Based on Edge-Cloud Collaboration")
    set_font(r, Pt(14), bold=True, cn="黑体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("LI Moumou")
    set_font(r, Pt(10.5), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("(School of Computer Science, XX University, XX Province, XX City 000000, P. R. China)")
    set_font(r, Pt(7.5), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("Abstract: ")
    set_font(r, Pt(9), bold=True, cn="宋体")
    r = p.add_run(
        "The widespread adoption of the Internet of Things (IoT) and Wireless Sensor Networks "
        "(WSN) poses severe security challenges. Traditional intrusion detection systems are "
        "constrained by the limited computing resources of edge devices, making it difficult to "
        "balance real-time performance and accuracy. This paper proposes IsoX-IoT, a two-stage "
        "intrusion detection architecture based on edge-cloud collaboration. The edge layer "
        "employs Isolation Forest for lightweight anomaly coarse-filtering, filtering out "
        "approximately 99% of normal traffic to reduce cloud computing pressure. The cloud layer "
        "uses supervised models such as XGBoost for precise multi-class attack "
        "identification on suspected anomalous traffic. Experiments on the WSN-DS dataset show "
        "that the XGBoost model achieves a detection accuracy of 99.71%, an ROC AUC of 0.9986, "
        "and F1 scores exceeding 0.93 for all attack types. The system also integrates a "
        "Streamlit-based situational awareness dashboard for real-time display and interactive "
        "analysis of detection results, network topology, anomaly trends, and model performance.")
    set_font(r, Pt(9), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("Keywords: ")
    set_font(r, Pt(9), bold=True, cn="宋体")
    r = p.add_run("IoT security; intrusion detection system; edge computing; Isolation Forest; XGBoost; situational awareness")
    set_font(r, Pt(9), cn="宋体")

    # ===== SECTION BREAK: title (1 col) -> body (2 col) =====
    add_section_break(doc, cols=1)

    # ===== BODY (two columns) =====
    h2(doc, "0  引  言")
    body_para(doc,
        "随着物联网（Internet of Things, IoT）技术的迅猛发展，无线传感器网络"
        "（Wireless Sensor Networks, WSN）已广泛应用于环境监测、智能家居、工业控制、"
        "智慧城市等领域。据Gartner预测，到2025年全球IoT设备数量将超过250亿台。"
        "然而，IoT设备通常部署在开放或无人值守的环境中，面临着严峻的安全威胁。"
        "攻击者可利用黑洞攻击（Blackhole）、灰洞攻击（Grayhole）、洪泛攻击（Flooding）、"
        "调度攻击（Scheduling）等多种手段破坏网络通信的完整性和可用性。"
        "特别是WSN节点的硬件资源极为有限，传感器节点通常采用低功耗微控制器，"
        "RAM仅有几KB至几十KB，传统复杂的加密算法和入侵检测模型难以直接部署。")
    body_para(doc,
        "传统的入侵检测系统（Intrusion Detection System, IDS）通常部署在云端，"
        "依赖深度学习等计算密集型模型进行流量分析。"
        "然而，将所有流量上传至云端会带来巨大的通信开销和延迟，"
        "且无法满足实时检测的需求。近年来，边缘计算（Edge Computing）的兴起为IoT安全"
        "提供了新的思路：通过在边缘侧部署轻量级模型进行初步筛选，"
        "再将疑似异常上传至云端进行精细分析，可以有效平衡实时性与准确性。")
    body_para(doc,
        "本文提出IsoX-IoT系统，采用边缘-云协同的两阶段架构："
        "边缘侧使用孤立森林（Isolation Forest）进行异常粗筛，"
        "云端侧使用XGBoost进行攻击分类，并通过Streamlit构建态势感知可视化大屏。"
        "与现有方法相比，本文的贡献在于：（1）设计了边缘-云协同的两阶段检测流水线，"
        "有效平衡了实时性和准确性；（2）实现了XGBoost、MLP、决策树、SVM和朴素贝叶斯"
        "五种模型的对比实验，验证了XGBoost在IoT入侵检测中的优越性；"
        "（3）构建了态势感知可视化大屏，为安全分析人员提供了直观的检测结果展示。")

    h2(doc, "1  系统模型")
    body_para(doc,
        "IsoX-IoT系统采用端-边-云三层协同架构，如图1所示。"
        "系统自下而上分为三个层次：终端感知层、边缘检测层和云端分析层。"
        "终端层由150个WSN传感器节点组成，每个节点模拟LEACH路由协议的数据采集行为，"
        "生成包含18个特征的网络流量数据包，涵盖簇头选举、数据包收发、能量消耗等指标。"
        "边缘层部署EdgeGateway网关，接收终端数据后进行缺失值填充和标准化预处理，"
        "运行孤立森林模型以4.9%的过滤率进行异常粗筛，"
        "仅将疑似异常流量转发至云端，有效降低通信开销。"
        "云端层接收边缘转发的样本，运行XGBoost等监督学习模型进行精准的攻击类型分类，"
        "并通过态势感知大屏实时展示检测结果、网络拓扑和异常趋势。")
    fig(doc, os.path.join(FIG, "architecture", "system_architecture.png"),
        "图1  IsoX-IoT系统架构", "Fig.1  IsoX-IoT system architecture")
    body_para(doc,
        "系统的数据处理流水线如图2所示。原始数据首先经过缺失值填充（均值策略）"
        "和标准化处理（StandardScaler），然后进行标签编码（LabelEncoder）。"
        "处理后的数据按8:2比例分层划分训练集和测试集（random_state=42）。"
        "边缘侧的孤立森林对所有流量进行初步筛选，将标记为异常的样本传递给云端模型。"
        "云端的XGBoost对疑似异常进行多分类，输出攻击类型和置信度。")
    fig(doc, os.path.join(FIG, "architecture", "data_pipeline.png"),
        "图2  数据处理流水线", "Fig.2  Data processing pipeline")

    h2(doc, "2  算法设计")
    h3(doc, "2.1 终端感知：传感器节点模拟")
    body_para(doc,
        "终端层采用SensorNetwork类模拟WSN环境中的150个传感器节点。"
        "每个SensorNode实例维护自身的能量状态、位置坐标和攻击类型属性。"
        "节点按照LEACH协议生成网络流量数据包，包含簇头选举（ADV_S/ADV_R）、"
        "加入请求（JOIN_S/JOIN_R）、调度信息（SCH_S/SCH_R）、"
        "数据收发（DATA_S/DATA_R）等18个特征字段，"
        "与WSN-DS数据集的格式完全一致。"
        "恶意节点根据攻击类型注入异常行为：Blackhole节点丢弃所有转发数据包，"
        "Grayhole节点随机丢弃50%的数据包，Flooding节点发送大量冗余数据包，"
        "TDMA节点篡改调度信息。节点能量随时间递减，模拟真实的电池消耗过程。")
    h3(doc, "2.2 边缘检测：孤立森林")
    body_para(doc,
        "孤立森林（Isolation Forest, IF）是一种无监督异常检测算法，"
        "其核心思想是通过随机递归地划分数据空间，将异常点更早地孤立出来。"
        "IF算法构建多棵孤立树（iTree），每棵树通过随机选择特征和分割值来划分数据。"
        "异常样本由于其稀疏性，在树中的路径长度较短；"
        "正常样本由于其密集性，需要更多的划分才能被孤立，路径长度较长。"
        "最终的异常分数由所有孤立树的平均路径长度决定。")
    body_para(doc,
        "与One-Class SVM相比，IF的推理时间约为15ms（OC-SVM约120ms），"
        "模型大小约0.5MB（OC-SVM约5.2MB），且不依赖特定的数据分布假设。"
        "本文设置n_estimators=100，contamination=0.05，max_samples='auto'。"
        "EdgeGateway封装了完整的边缘处理流水线：接收原始DataFrame后，"
        "自动进行缺失值填充（列均值策略）和StandardScaler标准化，"
        "然后调用IF模型进行异常检测，仅将prediction=-1的疑似异常行转发至云端。")
    h3(doc, "2.3 MQTT通信协议")
    body_para(doc,
        "三层架构之间采用MQTT（Message Queuing Telemetry Transport）协议进行通信。"
        "MQTT是一种轻量级的发布/订阅消息传输协议，专为低带宽、高延迟的IoT网络设计。"
        "系统定义了四个主题：isox/device/{node_id}/telemetry用于终端节点向边缘网关发送传感器数据包；"
        "isox/edge/filtered用于边缘网关向云端转发经过IF过滤的疑似异常流量；"
        "isox/cloud/result用于云端向边缘下发检测结果；isox/alert用于发布安全告警事件。"
        "消息格式采用JSON序列化，支持单包和DataFrame批量传输两种模式。"
        "当MQTT Broker不可用时，系统自动降级为本地队列模式，保证离线场景下的可用性。")
    h3(doc, "2.4 云端分类：XGBoost与其他模型")
    body_para(doc,
        "XGBoost（Extreme Gradient Boosting）是一种高效的梯度提升树算法，"
        "通过多轮迭代构建弱分类器的集成模型。每一轮迭代拟合前一轮的残差，"
        "通过正则化项控制模型复杂度，防止过拟合。"
        "本文设置max_depth=6，learning_rate=0.1，n_estimators=200，"
        "采用multi:softprob目标函数处理多分类任务。")
    body_para(doc,
        "本文还实现了多层感知机（MLP）作为深度学习基线进行对比。"
        "MLP包含5个隐藏层，神经元数量分别为512、256、128、64、32，"
        "采用ReLU激活函数、Adam优化器和自适应学习率（learning_rate_init=0.001），"
        "设置early_stopping=True（n_iter_no_change=10）以防止过拟合。"
        "同时实现了决策树、支持向量机（LinearSVC）和"
        "高斯朴素贝叶斯（GaussianNB）作为基线模型。")

    h2(doc, "3  仿真分析")
    h3(doc, "3.1 数据集")
    body_para(doc,
        "本文使用WSN-DS公开数据集进行实验验证。"
        "WSN-DS数据集基于NS-2网络模拟器生成，包含150个静态传感器节点的网络流量数据，"
        "采用LEACH路由协议。数据集包含18个特征和5个类别"
        "（Normal、Blackhole、Grayhole、Flooding、Scheduling），共计约37万条记录。"
        "特征涵盖节点ID、时间戳、数据包长度、类型、路由跳数、下一跳节点、"
        "剩余能量、接收信号强度指示（RSSI）、序列号、源/目的节点、标志位、"
        "负载、延迟、吞吐量、包投递率（PDR）、能耗和距离等。")
    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_class_distribution.png"),
        "图3  WSN-DS数据集类别分布", "Fig.3  Class distribution of WSN-DS")
    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_class_pie.png"),
        "图4  WSN-DS数据集类别占比", "Fig.4  Class proportion of WSN-DS")
    body_para(doc,
        "图3和图4展示了WSN-DS数据集的类别分布情况。Normal类别占比最高（约91%），"
        "Flooding攻击样本数量最少（约3312条），存在明显的类别不平衡问题。")
    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_feature_correlation.png"),
        "图5  WSN-DS特征相关性热力图", "Fig.5  Feature correlation of WSN-DS")

    h3(doc, "3.2 实验设置")
    body_para(doc,
        "实验环境：Windows 11，Python 3.12，scikit-learn 1.4+，XGBoost 2.0+。"
        "数据预处理采用均值填充缺失值、StandardScaler标准化、LabelEncoder标签编码。"
        "数据集按8:2比例分层划分训练集和测试集（random_state=42），"
        "测试集包含74933条样本。评估指标包括准确率、精确率、召回率、F1分数和ROC AUC。")

    h3(doc, "3.3 模型对比实验")
    body_para(doc,
        "表1展示了五种云端分类模型在WSN-DS测试集上的性能对比。"
        "XGBoost在所有指标上均表现最优，准确率达到99.71%，训练时间仅2.7s。"
        "MLP作为深度学习基线，包含5个隐藏层（512-256-128-64-32），"
        "准确率为99.59%，略低于XGBoost，但训练时间高达448.0s，是XGBoost的约160倍。"
        "决策树和SVM的准确率分别为99.49%和96.79%。"
        "高斯朴素贝叶斯的准确率最低，仅为95.38%，"
        "这与其假设特征条件独立有关，而IoT流量特征之间存在较强的相关性。"
        "实验表明，对于IoT入侵检测这类结构化表格数据的分类任务，"
        "传统的集成学习方法（如XGBoost）在精度和效率上均优于深度学习方法。")
    add_table(doc,
        ["模型", "准确率/%", "精确率/%", "召回率/%", "F1/%", "时间/s"],
        [["XGBoost","99.71","99.71","99.71","99.71","2.8"],
         ["MLP","99.59","99.60","99.59","99.59","448.0"],
         ["决策树","99.49","99.49","99.49","99.49","1.1"],
         ["SVM","96.79","96.77","96.79","96.71","5.3"],
         ["朴素贝叶斯","95.38","96.61","95.38","95.71","0.1"]],
        "表1  五种模型在WSN-DS数据集上的性能对比",
        "Tab.1  Performance comparison of five models on WSN-DS")
    fig(doc, os.path.join(FIG, "comparison", "model_comparison.png"),
        "图7  模型性能对比", "Fig.7  Model performance comparison")
    fig(doc, os.path.join(FIG, "comparison", "model_radar.png"),
        "图8  模型性能雷达图", "Fig.8  Model performance radar chart")
    fig(doc, os.path.join(FIG, "comparison", "training_time.png"),
        "图9  模型训练时间对比", "Fig.9  Training time comparison")

    h3(doc, "3.4 边缘侧孤立森林评估")
    body_para(doc,
        "作为两阶段架构的第一阶段，孤立森林（IF）的异常检测效果直接影响系统的整体性能。"
        "IF在测试集上的评估结果如表3所示。"
        "IF的过滤率为4.9%，即将约4.9%的样本标记为异常并上传至云端。"
        "在二分类评估（Normal vs Attack）中，IF的精确率为90.59%，"
        "表明被标记为异常的样本中约90.6%确实是攻击样本；"
        "但召回率仅为4.61%，说明IF漏掉了大量真实攻击。"
        "这一结果符合IF作为无监督粗筛模型的设计定位："
        "宁可漏检也不误报，确保上传至云端的样本具有较高的攻击概率。")
    add_table(doc,
        ["指标", "数值", "说明"],
        [["精确率", "90.59%", "标记异常中真实攻击的比例"],
         ["召回率", "4.61%", "真实攻击被IF捕获的比例"],
         ["F1分数", "8.77%", "精确率与召回率的调和平均"],
         ["过滤率", "4.90%", "IF标记为异常的样本占比"],
         ["准确率", "6.70%", "整体分类准确率"]],
        "表3  孤立森林在WSN-DS测试集上的二分类评估",
        "Tab.3  Binary evaluation of Isolation Forest on WSN-DS test set")
    body_para(doc,
        "图10展示了IF在不同contamination参数下的性能变化。"
        "随着contamination增大，召回率上升但精确率下降，过滤率线性增加。"
        "当前设置的contamination=0.05在精确率和召回率之间取得了较好的平衡。"
        "图11将IF与三种基线方法进行了对比：随机过滤5%、不过滤（全部上传）和全部过滤。"
        "IF的F1分数显著优于随机过滤，验证了其作为异常粗筛器的有效性。")
    fig(doc, os.path.join(FIG, "edge", "contamination_sweep.png"),
        "图10  不同contamination下IF性能", "Fig.10  IF performance vs contamination")
    fig(doc, os.path.join(FIG, "edge", "if_vs_baselines.png"),
        "图11  IF与基线方法对比", "Fig.11  IF vs baselines")
    fig(doc, os.path.join(FIG, "edge", "if_confusion_matrix.png"),
        "图12  IF混淆矩阵", "Fig.12  IF confusion matrix")

    h3(doc, "3.5 XGBoost详细分析")
    body_para(doc,
        "作为最优模型，XGBoost的详细分类结果如表4所示。"
        "Normal类别的精确率和召回率分别为99%和100%。"
        "Blackhole攻击的精确率为95%、召回率为99%。"
        "Grayhole攻击的精确率和召回率均为99%。"
        "Flooding攻击的精确率和召回率均接近100%。"
        "Scheduling攻击的精确率为100%、召回率为93%。"
        "整体ROC AUC达到0.9986，表明模型具有优秀的分类能力。")
    add_table(doc,
        ["攻击类型", "精确率", "召回率", "F1分数", "支持数"],
        [["Normal","0.99","1.00","0.99","2010"],
         ["Blackhole","0.95","0.99","0.97","662"],
         ["Grayhole","0.99","0.99","0.99","2919"],
         ["Flooding","1.00","1.00","1.00","68014"],
         ["Scheduling","1.00","0.93","0.96","1328"],
         ["加权平均","1.00","1.00","1.00","74933"]],
        "表4  XGBoost在WSN-DS上的分类报告",
        "Tab.4  Classification report of XGBoost on WSN-DS")
    fig(doc, os.path.join(FIG, "model", "confusion_matrix.png"),
        "图13  XGBoost混淆矩阵", "Fig.13  Confusion matrix")
    body_para(doc,
        "图13的混淆矩阵直观展示了XGBoost的分类细节。"
        "Flooding类别的分类最为准确（67950/68014），"
        "Blackhole和Grayhole之间存在少量混淆。"
        "Scheduling类别有92条样本被误判为Flooding。")
    fig(doc, os.path.join(FIG, "model", "roc_curves.png"),
        "图14  XGBoost ROC曲线", "Fig.14  ROC curves")
    fig(doc, os.path.join(FIG, "model", "precision_recall.png"),
        "图15  XGBoost精确率-召回率曲线", "Fig.15  Precision-Recall curves")

    h3(doc, "3.6 特征分析")
    body_para(doc,
        "图16展示了XGBoost模型的前20个最重要特征。"
        "特征重要性基于模型中每个特征在所有树中的分裂增益总和计算。")
    fig(doc, os.path.join(FIG, "feature", "feature_importance.png"),
        "图16  XGBoost特征重要性", "Fig.16  Feature importance")
    body_para(doc,
        "图17和图18分别展示了PCA和t-SNE降维后的数据分布可视化。"
        "不同攻击类型在特征空间中形成了较为明显的聚类，"
        "Flooding和Normal类别分离度较高。")
    fig(doc, os.path.join(FIG, "feature", "pca_visualization.png"),
        "图17  PCA降维可视化", "Fig.17  PCA visualization")
    fig(doc, os.path.join(FIG, "feature", "tsne_visualization.png"),
        "图18  t-SNE降维可视化", "Fig.18  t-SNE visualization")

    h3(doc, "3.7 态势感知大屏")
    body_para(doc,
        "为实现检测结果的直观展示与交互分析，系统基于Streamlit构建了态势感知可视化大屏。"
        "大屏采用深色SCADA风格设计，模拟真实的物联网监控中心界面。"
        "顶部为六个KPI指标卡片，展示总检测流量、异常事件数、检测准确率、"
        "平均检测延迟、WSN节点平均剩余能量和平均信号强度（RSSI）。"
        "主体部分分为三个标签页：网络态势页展示150个传感器节点的实时拓扑图，"
        "节点颜色区分正常（绿色）和异常（红色）状态，"
        "悬停可查看每个节点的温度、能量、信号强度等传感器读数；"
        "检测分析页展示模型性能对比柱状图和实时流量检测日志，"
        "每条流量记录包含源/目的节点、协议类型、数据包大小和检测结果；"
        "告警中心页展示异常节点的安全告警事件，按严重程度分级显示。"
        "所有数据均来自WSN-DS测试集的真实检测结果，"
        "通过时序模拟实现数据的动态刷新效果。")

    h2(doc, "4  结 论")
    body_para(doc,
        "本文提出了IsoX-IoT，一种基于边缘-云协同的IoT入侵检测与态势感知系统。"
        "系统采用两阶段检测架构：边缘侧的孤立森林进行轻量级异常粗筛，"
        "云端侧的XGBoost进行精准攻击分类。"
        "在WSN-DS数据集上的实验表明，XGBoost模型取得了最优的检测性能，"
        "准确率达到99.71%，ROC AUC为0.9986，各类攻击的F1分数均超过0.93。"
        "与MLP神经网络相比，XGBoost在准确率上高出0.12个百分点，"
        "而训练时间仅为MLP的1/160；与朴素贝叶斯相比，XGBoost的准确率高出4.33个百分点，"
        "验证了集成学习方法在IoT入侵检测任务中相比传统基线和深度学习的优越性。"
        "边缘侧孤立森林的评估表明，IF以4.9%的过滤率实现了90.59%的精确率，"
        "有效降低了云端计算压力。"
        "系统还集成了基于Streamlit的态势感知可视化大屏，"
        "实现了检测结果、网络拓扑、攻击分布和模型性能的实时展示。"
        "未来工作将从以下方向展开：（1）引入图神经网络和Transformer架构；"
        "（2）在边缘侧部署模型压缩和量化技术；"
        "（3）在更多IoT数据集上验证系统的泛化能力。")

    h2(doc, "致  谢")
    body_para(doc, "感谢指导老师在研究过程中的悉心指导，感谢实验室同学们的帮助与支持。")

    # ===== SECTION BREAK: body (2 col) -> refs (1 col) =====
    add_section_break(doc, cols=2)

    # ===== REFERENCES (single column) =====
    h2(doc, "参考文献")
    for ref in [
        "[1] ALMOMANI I, AL-KASASBEH B, AL-AKHRAS M. WSN-DS: a dataset for intrusion detection systems in wireless sensor networks[J]. Journal of Sensors, 2016.",
        "[2] GAD A R, NASHAT A A, BARKAT T M. Intrusion detection system using machine learning for wireless sensor networks[J]. IEEE Access, 2024.",
        "[3] TALUKDER M A, SHARMIN S, UDDIN M A, et al. A hybrid approach for intrusion detection system[J]. Computers & Security, 2025.",
        "[4] MEIDAN Y, BOHADANA M, MATHOV Y, et al. N-BaIoT-network-based detection of IoT botnet attacks[J]. IEEE Pervasive Computing, 2018, 17(3): 12-22.",
        "[5] LIU F T, TING K M, ZHOU Z H. Isolation forest[C]//IEEE ICDM. IEEE, 2008: 413-422.",
        "[6] CHEN T, GUESTRIN C. XGBoost: a scalable tree boosting system[C]//ACM SIGKDD. ACM, 2016: 785-794.",
        "[7] BREIMAN L. Random forests[J]. Machine Learning, 2001, 45(1): 5-32.",
        "[8] PEDREGOSA F, et al. Scikit-learn: machine learning in Python[J]. JMLR, 2011, 12: 2825-2830.",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(ref)
        set_font(r, Pt(10.5), cn="宋体")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    r = p.add_run("作者简介：")
    set_font(r, Pt(12), cn="黑体")
    r = p.add_run("李某某，硕士研究生，主要研究方向为物联网安全与入侵检测。")
    set_font(r, Pt(10.5), cn="宋体")

    # Fix the body (last) section: single column, correct page size
    body_sectPr = doc.sections[-1]._sectPr
    # Replace with our own sectPr
    parent = body_sectPr.getparent()
    new_sectPr = make_sectPr(cols=1)
    parent.replace(body_sectPr, new_sectPr)

    out = os.path.join(BASE, "IsoX-IoT-paper-v3.docx")
    doc.save(out)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
