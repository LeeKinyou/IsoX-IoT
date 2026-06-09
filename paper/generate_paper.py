# -*- coding: utf-8 -*-
"""Generate IsoX-IoT paper v5 — corrected data, accurate feature descriptions."""

from docx import Document
from docx.shared import Pt, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from lxml import etree
import os

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "..", "outputs", "figures")
SCR = os.path.join(BASE, "..", "outputs", "screenshots")

# A4 page dimensions in twips
PW = "11906"
PH = "16838"
MT = "1366"
MB = "1366"
ML = "1134"
MR = "1134"


# ── Helpers ──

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


def h1(doc, text):
    """Section title: 黑体 12pt."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(8)
    fmt.space_after = Pt(4)
    fmt.line_spacing = 1.25
    r = p.add_run(text)
    set_font(r, Pt(12), bold=True, cn="黑体")
    return p


def h2(doc, text):
    """Subsection title: 黑体 10.5pt."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(4)
    fmt.space_after = Pt(2)
    fmt.line_spacing = 1.25
    r = p.add_run(text)
    set_font(r, Pt(10.5), bold=True, cn="黑体")
    return p


def fig(doc, path, cn_cap, en_cap, width_cm=7):
    """Insert figure with bilingual caption."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run()
    if os.path.exists(path):
        r.add_picture(path, width=Cm(width_cm))
    else:
        r.add_text(f"[图片缺失: {os.path.basename(path)}]")
        set_font(r, Pt(9), cn="宋体")

    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_before = Pt(3)
    c.paragraph_format.space_after = Pt(0)
    r = c.add_run(cn_cap)
    set_font(r, Pt(7.5), bold=True, cn="黑体")

    c2 = doc.add_paragraph()
    c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c2.paragraph_format.space_before = Pt(0)
    c2.paragraph_format.space_after = Pt(6)
    r = c2.add_run(en_cap)
    set_font(r, Pt(7.5), cn="宋体")


def three_line_table(table):
    tbl = table._tbl
    tblPr = tbl.find(qn("w:tblPr"))
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = etree.SubElement(tblPr, qn("w:tblBorders"))
    for name, val, sz in [("top", "single", "12"), ("bottom", "single", "12"),
                           ("left", "none", "0"), ("right", "none", "0"),
                           ("insideV", "none", "0"), ("insideH", "none", "0")]:
        e = etree.SubElement(borders, qn("w:" + name))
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

    c2 = doc.add_paragraph()
    c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c2.paragraph_format.space_before = Pt(0)
    c2.paragraph_format.space_after = Pt(3)
    r = c2.add_run(en_cap)
    set_font(r, Pt(9), cn="宋体")

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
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
            cell = tbl.rows[ri + 1].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_font(r, Pt(9), cn="宋体")
    three_line_table(tbl)
    doc.add_paragraph()


def make_sectPr(cols=1):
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
    p = doc.add_paragraph()
    pPr = p._element.get_or_add_pPr()
    sectPr = make_sectPr(cols)
    pPr.append(sectPr)


# ── Main ──

def main():
    doc = Document()

    # Page setup
    sec = doc.sections[0]
    sec.page_width = Emu(int(PW) * 914400 // 1440)
    sec.page_height = Emu(int(PH) * 914400 // 1440)
    sec.top_margin = Emu(int(MT) * 914400 // 1440)
    sec.bottom_margin = Emu(int(MB) * 914400 // 1440)
    sec.left_margin = Emu(int(ML) * 914400 // 1440)
    sec.right_margin = Emu(int(MR) * 914400 // 1440)

    # ============================================================
    # TITLE AREA (single column)
    # ============================================================

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("基于边缘-云协同的物联网入侵检测与态势感知系统")
    set_font(r, Pt(18), bold=True, cn="黑体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("李某某")
    set_font(r, Pt(12), cn="楷体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("（某某大学 计算机学院，某某省 某某市 000000）")
    set_font(r, Pt(9), cn="宋体")

    # Abstract (Chinese)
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
        "WSN节点资源受限、拓扑动态开放，传统集中式入侵检测难以兼顾实时性与准确性。"
        "设计并实现了一种基于边缘-云协同的IoT入侵检测与态势感知系统IsoX-IoT。"
        "系统采用Device→MQTT→Edge→MQTT→Cloud五阶段流水线架构，"
        "终端层模拟150个LEACH协议传感器节点的网络流量采集，"
        "边缘层部署孤立森林进行轻量级异常粗筛（过滤约95%正常流量），"
        "云端层运行XGBoost等模型进行多分类攻击识别。"
        "层间基于MQTT发布/订阅协议实现异步消息通信，支持离线仿真与真实Broker的无缝切换。"
        "在WSN-DS数据集上，XGBoost准确率达99.71%，ROC AUC为0.9986。"
        "系统还构建了基于Streamlit的态势感知大屏，集成Sankey流量图、终端拓扑图、"
        "MQTT通信日志等可视化组件，实现检测结果的实时展示与交互分析。")
    set_font(r, Pt(9), cn="宋体")

    # Keywords (Chinese)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("关键词：")
    set_font(r, Pt(9), bold=True, cn="黑体")
    r = p.add_run("物联网安全；入侵检测系统；边缘计算；孤立森林；XGBoost；MQTT；态势感知")
    set_font(r, Pt(9), cn="宋体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("中图分类号：TP393           文献标志码：A")
    set_font(r, Pt(9), cn="宋体")

    # Title (English)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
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

    # Abstract (English)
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
        "(WSN) poses severe security challenges. WSN nodes are resource-constrained with dynamic "
        "open topologies, making it difficult for traditional centralized intrusion detection to "
        "balance real-time performance and accuracy. This paper designs and implements IsoX-IoT, "
        "an IoT intrusion detection and situational awareness system based on edge-cloud "
        "collaboration. The system adopts a five-stage pipeline architecture: "
        "Device->MQTT->Edge->MQTT->Cloud. The terminal layer simulates 150 LEACH-protocol sensor "
        "nodes for network traffic collection. The edge layer deploys Isolation Forest for "
        "lightweight anomaly coarse-filtering (filtering approximately 95% of normal traffic). "
        "The cloud layer runs XGBoost and other models for multi-class attack identification. "
        "Inter-layer communication is achieved via MQTT publish/subscribe protocol, supporting "
        "seamless switching between offline simulation and real broker deployment. On the WSN-DS "
        "dataset, XGBoost achieves an accuracy of 99.71% and an ROC AUC of 0.9986. The system "
        "also builds a Streamlit-based situational awareness dashboard integrating Sankey flow "
        "diagrams, terminal topology views, MQTT communication logs, and other visualization "
        "components for real-time display and interactive analysis of detection results.")
    set_font(r, Pt(9), cn="宋体")

    # Keywords (English)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("Keywords: ")
    set_font(r, Pt(9), bold=True, cn="宋体")
    r = p.add_run("IoT security; intrusion detection system; edge computing; Isolation Forest; XGBoost; MQTT; situational awareness")
    set_font(r, Pt(9), cn="宋体")

    # ===== SECTION BREAK: title section ends (1 col) -> body section (2 col) =====
    add_section_break(doc, cols=1)

    # ============================================================
    # 0 引言
    # ============================================================
    h1(doc, "0  引  言")

    body_para(doc,
        "随着物联网（Internet of Things, IoT）技术的迅猛发展，无线传感器网络"
        "（Wireless Sensor Networks, WSN）已广泛应用于环境监测、智能家居、工业控制、"
        "智慧城市等领域。据Gartner预测，到2025年全球IoT设备数量将超过250亿台。"
        "WSN通常由大量低功耗传感器节点组成，节点通过多跳路由将采集的数据汇聚至基站。"
        "然而，WSN节点通常部署在开放或无人值守的环境中，面临着严峻的安全威胁。"
        "攻击者可利用黑洞攻击（Blackhole）丢弃转发数据包、灰洞攻击（Grayhole）选择性丢弃、"
        "洪泛攻击（Flooding）消耗网络带宽、TDMA调度攻击破坏时隙分配等手段，"
        "严重破坏网络通信的完整性和可用性。"
        "特别是WSN节点的硬件资源极为有限，传感器节点通常采用低功耗微控制器，"
        "RAM仅有几KB至几十KB，电池能量有限且难以更换，"
        "传统复杂的加密算法和入侵检测模型难以直接部署在终端节点上。")

    body_para(doc,
        "传统的入侵检测系统（Intrusion Detection System, IDS）通常采用集中式架构，"
        "将所有流量上传至云端进行分析。然而，WSN产生的数据量巨大"
        "（一个150节点的网络每轮可产生数百个数据包），"
        "将全部流量上传至云端会带来巨大的通信开销和延迟，"
        "消耗宝贵的带宽资源和节点能量，且无法满足实时检测的需求。"
        "近年来，边缘计算（Edge Computing）的兴起为IoT安全提供了新的思路："
        "通过在网络边缘（如网关、汇聚节点）部署轻量级模型进行初步筛选，"
        "仅将疑似异常的少量流量上传至云端进行精细分析，"
        "可以大幅降低通信开销，延长网络寿命，同时平衡检测的实时性与准确性。"
        "此外，MQTT（Message Queuing Telemetry Transport）作为IoT领域最广泛使用的"
        "消息传输协议，以其轻量级（最小报文仅2字节）、低带宽消耗和发布/订阅模式，"
        "成为边缘-云通信的理想选择，已被广泛应用于智能家居、工业物联网等场景。")

    body_para(doc,
        "本文设计并实现IsoX-IoT系统，采用终端-边缘-云三层协同架构，"
        "层间通过MQTT协议进行异步消息通信。"
        "终端层模拟150个基于LEACH协议的WSN传感器节点，生成符合WSN-DS数据集格式的网络流量；"
        "边缘层部署孤立森林（Isolation Forest）进行轻量级异常粗筛，过滤约95%的正常流量；"
        "云端层运行XGBoost等模型对疑似异常进行精准的多分类攻击识别；"
        "同时构建基于Streamlit的态势感知可视化大屏，实时展示检测结果和网络状态。"
        "本文的主要贡献包括："
        "（1）设计了Device→MQTT→Edge→MQTT→Cloud的五阶段检测流水线，"
        "实现边缘过滤与云端分类的协同，有效平衡检测精度与系统实时性；"
        "（2）完整实现了传感器节点仿真、边缘网关、云端分类和态势感知大屏的全链路系统，"
        "采用仿真优先（Simulation-First）设计策略，支持离线仿真与真实MQTT Broker的无缝切换；"
        "（3）在WSN-DS数据集上验证了系统的有效性，XGBoost准确率达99.71%，"
        "并通过五种模型对比实验分析了不同检测算法的适用性。")

    # ============================================================
    # 1 相关工作
    # ============================================================
    h1(doc, "1  相关工作")

    h2(doc, "1.1 WSN路由协议与安全威胁")
    body_para(doc,
        "WSN路由协议是传感器网络的核心基础设施。"
        "Heinzelman等[10]提出的LEACH（Low-Energy Adaptive Clustering Hierarchy）协议"
        "通过周期性的簇头选举和数据融合，有效均衡了节点能耗，延长了网络寿命。"
        "LEACH协议将网络运行划分为多个轮次（Round），每轮包含簇建立阶段和数据传输阶段。"
        "簇头节点负责收集簇内成员的数据并转发至基站，"
        "非簇头节点通过TDMA时隙向簇头发送数据。"
        "然而，LEACH协议的开放性使其容易受到多种攻击："
        "Blackhole攻击者作为簇头时丢弃所有转发数据包，"
        "Grayhole攻击者选择性丢弃部分数据包，"
        "Flooding攻击者发送大量冗余数据包消耗网络带宽，"
        "TDMA攻击者篡改调度信息破坏时隙分配。"
        "Almomani等[1]提出了WSN-DS数据集，基于NS-2网络模拟器生成了150个静态节点"
        "在LEACH协议下的网络流量数据，涵盖上述五种类别，为WSN入侵检测研究提供了基准。")

    h2(doc, "1.2 IoT入侵检测方法")
    body_para(doc,
        "IoT入侵检测是物联网安全领域的重要研究方向。"
        "Gad等[2]综述了机器学习在WSN入侵检测中的应用，"
        "指出传统方法如决策树和朴素贝叶斯虽然训练速度快，"
        "但在复杂攻击模式下的检测精度有限。"
        "Talukder等[3]提出了混合入侵检测方法，结合多种分类器的优势提升检测性能。"
        "Meidan等[4]提出了N-BaIoT系统，利用深度自编码器检测IoT僵尸网络攻击。"
        "这些工作主要关注检测算法本身的精度，"
        "较少考虑边缘设备的资源约束和系统整体架构设计。")

    h2(doc, "1.3 边缘计算与MQTT协议")
    body_para(doc,
        "边缘计算通过将计算任务从云端下沉到网络边缘，"
        "有效降低了IoT系统的通信延迟和带宽消耗。"
        "在IoT安全领域，边缘-云协同的检测架构受到广泛关注。"
        "Liu等[5]提出的孤立森林（Isolation Forest）算法具有O(n log n)的时间复杂度，"
        "模型体积小、推理速度快，非常适合边缘侧的轻量级异常检测场景。"
        "MQTT协议[9]是IoT领域最广泛使用的消息传输协议，"
        "采用发布/订阅（Publish/Subscribe）模式，支持三级QoS保障，"
        "最小报文仅2字节，非常适合低带宽、高延迟的传感器网络。"
        "Chen和Guestrin[6]提出的XGBoost算法通过正则化梯度提升框架，"
        "在结构化数据分类任务中表现出色。"
        "Breiman[7]提出的随机森林通过Bagging策略集成多棵决策树，"
        "具有较强的抗过拟合能力。")

    # ============================================================
    # 2 系统设计
    # ============================================================
    h1(doc, "2  系统设计")

    h2(doc, "2.1 总体架构")
    body_para(doc,
        "IsoX-IoT系统采用终端-边缘-云三层协同架构，如图1所示。"
        "系统自下而上分为终端感知层、边缘检测层和云端分析层，"
        "层间通过MQTT协议进行异步消息通信，形成Device→MQTT→Edge→MQTT→Cloud的"
        "五阶段数据处理流水线。这种分层架构的设计动机源于IoT环境的特殊约束："
        "终端节点资源有限，无法运行复杂的检测算法；"
        "将所有数据上传至云端会消耗大量带宽和节点能量；"
        "因此需要在边缘侧进行初步筛选，仅将疑似异常转发至云端进行精细分析。"
        "各层职责明确、松耦合，可独立部署和扩展。")

    fig(doc, os.path.join(FIG, "architecture", "system_architecture.png"),
        "图1  IsoX-IoT系统架构", "Fig.1  IsoX-IoT system architecture")

    h2(doc, "2.2 终端感知层：WSN传感器网络")
    body_para(doc,
        "终端层负责WSN网络流量数据的采集与生成。"
        "系统模拟150个静态传感器节点，节点随机部署在监测区域内，"
        "其中约9%为恶意节点。每个节点维护自身的能量状态、位置坐标和攻击类型属性。"
        "节点按照LEACH协议的行为模式生成网络流量数据包，"
        "每轮（Round）包含簇建立和数据传输两个阶段。"
        "在簇建立阶段，节点根据轮次和自身ID进行簇头选举（Is_CH字段），"
        "簇头通过ADV报文广播自身信息，普通节点通过JOIN报文加入簇，"
        "簇头再通过SCH报文分配TDMA时隙。"
        "在数据传输阶段，节点按照分配的时隙向簇头发送DATA报文，"
        "簇头融合后转发至基站。")

    body_para(doc,
        "每个数据包包含18个特征字段，完整反映LEACH协议的行为模式："
        "节点标识（id）和时间戳（Time）用于标识数据来源；"
        "簇头相关特征（Is_CH, who CH, Dist_To_CH, dist_CH_To_BS）反映簇结构；"
        "控制报文计数（ADV_S/ADV_R, JOIN_S/JOIN_R, SCH_S/SCH_R）反映协议交互过程；"
        "数据传输统计（DATA_S, DATA_R, Data_Sent_To_BS）反映数据流行为；"
        "此外还有节点排名（Rank）、发送编码（send_code）和累积能耗（Expaned Energy）。"
        "节点能量随时间递减，每轮消耗0.001~0.005单位能量，模拟真实的电池放电过程。")

    body_para(doc,
        "恶意节点根据攻击类型注入不同的异常行为："
        "Blackhole节点作为簇头时丢弃所有转发数据包（DATA_S=0），但接收大量数据（DATA_R增大），"
        "表现为\"黑洞\"效应；"
        "Grayhole节点以50%概率随机丢弃数据包，行为具有隐蔽性；"
        "Flooding节点发送大量冗余数据包（DATA_S∈[50,200]），消耗网络带宽和节点能量；"
        "TDMA攻击节点篡改调度信息（SCH_S∈[10,30]），破坏正常的时隙分配。"
        "这些攻击行为在数据包的特征字段中留下可检测的异常模式。")

    h2(doc, "2.3 边缘检测层：轻量级异常粗筛")
    body_para(doc,
        "边缘层部署EdgeGateway网关，承担数据预处理和异常粗筛两项核心任务。"
        "EdgeGateway订阅终端节点发布的MQTT消息，接收原始数据包后，"
        "首先进行数据预处理：使用列均值策略填充缺失值，"
        "然后通过StandardScaler进行特征标准化，消除不同特征的量纲差异。"
        "预处理后的数据送入孤立森林（Isolation Forest）模型进行异常检测。"
        "孤立森林是一种无监督算法，无需标注数据即可训练，"
        "通过随机递归划分数据空间，将稀疏的异常点更早地孤立出来。"
        "模型设置contamination=0.05，即预期约5%的流量为异常。"
        "被标记为异常（prediction=-1）的样本通过MQTT转发至云端，"
        "正常流量则就地丢弃，仅记录统计日志。"
        "这种设计使边缘层以极低的计算开销过滤约95%的正常流量，"
        "大幅降低了云端的通信和计算压力。")

    h2(doc, "2.4 云端分析层：精准分类与态势感知")
    body_para(doc,
        "云端层接收边缘转发的疑似异常样本，运行XGBoost等监督学习模型进行精准的"
        "多分类攻击识别。XGBoost通过多轮梯度提升构建集成模型，"
        "能够识别Blackhole、Grayhole、Flooding和TDMA四种攻击类型，"
        "并输出分类置信度。云端同时部署了MLP、决策树、SVM和朴素贝叶斯等基线模型，"
        "用于对比分析不同算法在IoT入侵检测任务中的适用性。"
        "检测结果通过MQTT发布，供态势感知大屏实时展示。")

    body_para(doc,
        "态势感知大屏基于Streamlit框架构建，采用液态玻璃（Glassmorphism）设计风格，"
        "包含态势感知主页和数据统计分析两个页面。"
        "主页展示六个KPI指标卡片（仿真轮次、总数据包、边缘过滤量、云端分类量、"
        "设备延迟、边缘延迟），以及Sankey三层数据流图、MQTT通信日志、"
        "终端拓扑图和云端检测结果。"
        "数据统计分析页面包含六个标签页：数据集分析、云端模型评估、边缘模型评估、"
        "特征分析、模型对比和系统架构。"
        "所有数据来自真实检测结果，通过仿真引擎实现动态刷新。")

    fig(doc, os.path.join(SCR, "dashboard_main.png"),
        "图2  态势感知主页", "Fig.2  Situational awareness dashboard", width_cm=14)

    h2(doc, "2.5 MQTT通信协议设计")
    body_para(doc,
        "三层架构之间采用MQTT协议[9]进行通信。"
        "MQTT是一种轻量级的发布/订阅消息传输协议，专为低带宽、高延迟的IoT网络设计。"
        "其最小报文仅2字节，支持三级QoS（服务质量）保障：QoS 0（最多一次）、"
        "QoS 1（至少一次）和QoS 2（恰好一次）。"
        "在传感器网络中，节点产生的数据量大但单条数据小，"
        "MQTT的发布/订阅模式避免了点对点连接的开销，"
        "非常适合此类场景。")

    body_para(doc,
        "系统定义了四个MQTT主题（Topic），形成层次化的消息路由体系："
        "isox/device/{node_id}/telemetry主题用于150个终端节点向边缘网关发送传感器数据包，"
        "每个节点独立发布，支持精细化的节点级数据追踪；"
        "isox/edge/filtered主题用于边缘网关向云端转发经过IF过滤的疑似异常流量，"
        "采用DataFrame批量传输模式，减少消息数量；"
        "isox/cloud/result主题用于云端向边缘下发检测结果，包含攻击类型和置信度；"
        "isox/alert主题用于发布安全告警事件。"
        "消息格式采用JSON序列化，通过numpy类型转换确保跨平台兼容性。")

    body_para(doc,
        "本文采用仿真优先（Simulation-First）的部署策略。"
        "MQTT通信层基于paho-mqtt库完整实现了MQTTv3.1.1协议，"
        "包含MqttPublisher和MqttSubscriber两个核心组件，"
        "封装了连接管理、消息发布、主题订阅等完整功能。"
        "当MQTT Broker不可用时，系统自动降级为离线模式，在本地记录完整的通信日志，"
        "包含消息方向（PUB/SUB）、主题、字节大小和摘要信息。"
        "这种设计使得系统在开发和演示环境中无需依赖外部Broker即可完整验证三层数据流，"
        "而接入真实Broker（如Mosquitto）仅需启动服务，代码无需任何修改。")

    fig(doc, os.path.join(FIG, "architecture", "data_pipeline.png"),
        "图3  数据处理流水线", "Fig.3  Data processing pipeline")

    h2(doc, "2.6 系统数据流")
    body_para(doc,
        "系统的完整数据流如图3所示。每轮仿真中，SensorNetwork生成150个数据包，"
        "每个数据包通过MQTT发布到对应的telemetry主题。"
        "EdgeGateway订阅所有终端节点的消息，汇总后进行批量预处理和IF异常检测。"
        "被标记为异常的样本（约5%）通过isox/edge/filtered主题转发至云端。"
        "云端XGBoost模型对每个疑似异常样本进行多分类，输出攻击类型和置信度，"
        "检测结果通过isox/cloud/result主题发布。"
        "整个流程中，MQTT通信日志被完整记录，用于态势感知大屏的实时展示。"
        "各层的处理延迟（设备延迟、边缘延迟、云端延迟）被独立计量，"
        "为系统性能分析提供数据支撑。")

    # ============================================================
    # 3 检测算法
    # ============================================================
    h1(doc, "3  检测算法")

    h2(doc, "3.1 边缘检测：孤立森林")
    body_para(doc,
        "边缘层采用孤立森林（Isolation Forest, IF）[5]进行异常粗筛。"
        "IF是一种无监督异常检测算法，核心思想是通过随机递归划分数据空间，"
        "将稀疏的异常点更早地孤立出来（路径长度更短）。"
        "异常分数s(x, n) = 2^(-E(h(x))/c(n))，"
        "其中E(h(x))为样本x在所有孤立树中的平均路径长度，"
        "c(n)为归一化因子。IF的推理时间约15ms，模型大小约0.5MB，"
        "非常适合资源受限的边缘设备部署。"
        "本文设置n_estimators=100，contamination=0.05。")

    h2(doc, "3.2 云端分类：多模型对比")
    body_para(doc,
        "云端层部署XGBoost[6]作为主分类模型。"
        "XGBoost通过正则化梯度提升框架构建集成模型，"
        "设置max_depth=6，learning_rate=0.1，n_estimators=200，"
        "采用multi:softprob目标函数处理五分类任务。"
        "同时部署MLP（5层: 512-256-128-64-32，ReLU+Adam，early_stopping=True）、"
        "决策树[7]、LinearSVC和GaussianNB作为基线模型，"
        "用于对比分析不同算法在IoT入侵检测中的检测精度和训练效率。")

    # ============================================================
    # 4 实验与分析
    # ============================================================
    h1(doc, "4  实验与分析")

    h2(doc, "4.1 WSN-DS数据集")
    body_para(doc,
        "本文使用WSN-DS[1]公开数据集验证系统的有效性。"
        "WSN-DS基于NS-2网络模拟器生成，模拟150个静态传感器节点在LEACH协议下的网络行为，"
        "包含18个LEACH协议特征和5个类别"
        "（Normal、Blackhole、Grayhole、Flooding、TDMA），共计374,661条记录。"
        "数据集按8:2比例分层划分训练集（299,728条）和测试集（74,933条），"
        "预处理流程包括均值填充缺失值、StandardScaler标准化和LabelEncoder标签编码。")

    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_class_distribution.png"),
        "图4  WSN-DS数据集类别分布", "Fig.4  Class distribution of WSN-DS")
    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_class_pie.png"),
        "图5  WSN-DS数据集类别占比", "Fig.5  Class proportion of WSN-DS")

    body_para(doc,
        "图4和图5展示了WSN-DS数据集的类别分布。"
        "Normal类别占比最高（约90.8%），Flooding攻击样本最少（约3,312条），"
        "存在明显的类别不平衡，需要采用分层抽样确保训练/测试集的类别比例一致。")

    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_feature_correlation.png"),
        "图6  WSN-DS特征相关性热力图", "Fig.6  Feature correlation heatmap of WSN-DS")
    fig(doc, os.path.join(FIG, "dataset", "wsn_ds_feature_boxplot.png"),
        "图7  WSN-DS特征箱线图", "Fig.7  Feature boxplot of WSN-DS")

    body_para(doc,
        "图6展示了特征之间的Pearson相关系数热力图。"
        "DATA_S与DATA_R之间存在强正相关，send_code与数据传输特征之间也存在较强关联，"
        "这些特征反映了LEACH协议的数据传输行为模式。"
        "图7的箱线图展示了各特征的分布情况，"
        "不同攻击类型在部分特征上表现出明显的分布差异，"
        "验证了LEACH协议特征对攻击行为具有区分能力。")

    h2(doc, "4.2 云端检测模型对比")
    body_para(doc,
        "表1展示了五种云端分类模型在WSN-DS测试集上的性能对比。"
        "XGBoost在所有指标上均表现最优，准确率达99.71%，训练时间仅2.7s。"
        "MLP准确率为99.59%，但训练时间高达447.8s，是XGBoost的166倍。"
        "决策树准确率99.49%，SVM为96.79%，朴素贝叶斯最低（95.38%），"
        "因其假设特征条件独立，而IoT流量特征之间存在较强相关性。"
        "实验表明，对于WSN流量分类这类结构化数据任务，"
        "集成学习方法在精度和效率上均优于深度学习方法，更适合边缘-云协同的部署场景。")

    add_table(doc,
        ["模型", "准确率/%", "精确率/%", "召回率/%", "F1/%", "时间/s"],
        [["XGBoost", "99.71", "99.71", "99.71", "99.71", "2.7"],
         ["MLP", "99.59", "99.60", "99.59", "99.59", "447.8"],
         ["决策树", "99.49", "99.49", "99.49", "99.49", "1.1"],
         ["SVM", "96.79", "96.77", "96.79", "96.71", "5.3"],
         ["朴素贝叶斯", "95.38", "96.61", "95.38", "95.71", "0.1"]],
        "表1  五种模型在WSN-DS数据集上的性能对比",
        "Tab.1  Performance comparison of five models on WSN-DS")

    fig(doc, os.path.join(FIG, "comparison", "model_comparison.png"),
        "图8  模型性能对比", "Fig.8  Model performance comparison")
    fig(doc, os.path.join(FIG, "comparison", "model_radar.png"),
        "图9  模型性能雷达图", "Fig.9  Model performance radar chart")
    fig(doc, os.path.join(FIG, "comparison", "training_time.png"),
        "图10  模型训练时间对比", "Fig.10  Training time comparison")

    h2(doc, "4.3 XGBoost分类结果")
    body_para(doc,
        "表2展示了XGBoost对各类WSN攻击的详细分类结果。"
        "Normal类别精确率和召回率均达100%，Blackhole和Grayhole的F1均超过0.99。"
        "Flooding精确率95%、召回率99%，TDMA精确率100%、召回率93%。"
        "整体ROC AUC为0.9986。图11的混淆矩阵显示Blackhole和Grayhole之间存在少量混淆，"
        "这与两种攻击的行为模式相似有关（均涉及数据包丢弃）。")

    add_table(doc,
        ["攻击类型", "精确率", "召回率", "F1分数", "支持数"],
        [["Normal", "1.00", "1.00", "1.00", "68,014"],
         ["Blackhole", "0.99", "1.00", "0.99", "2,010"],
         ["Grayhole", "0.99", "0.99", "0.99", "2,919"],
         ["Flooding", "0.95", "0.99", "0.97", "662"],
         ["TDMA", "1.00", "0.93", "0.96", "1,328"],
         ["加权平均", "1.00", "1.00", "1.00", "74,933"]],
        "表2  XGBoost在WSN-DS上的分类报告",
        "Tab.2  Classification report of XGBoost on WSN-DS")

    fig(doc, os.path.join(FIG, "model", "confusion_matrix.png"),
        "图11  XGBoost混淆矩阵", "Fig.11  Confusion matrix of XGBoost")
    fig(doc, os.path.join(FIG, "model", "roc_curves.png"),
        "图12  XGBoost ROC曲线", "Fig.12  ROC curves of XGBoost")
    fig(doc, os.path.join(FIG, "model", "precision_recall.png"),
        "图13  XGBoost精确率-召回率曲线", "Fig.13  Precision-Recall curves of XGBoost")

    h2(doc, "4.4 边缘层异常粗筛评估")
    body_para(doc,
        "表3展示了边缘层孤立森林的二分类评估结果。"
        "IF以4.95%的过滤率实现了90.59%的精确率，"
        "即被标记为异常的样本中约90.6%确实是攻击样本，"
        "有效降低了云端的计算压力。召回率仅4.61%，"
        "符合IF作为粗筛器\"宁可漏检也不误报\"的设计定位。"
        "图14展示了不同contamination参数下的性能变化，"
        "当前contamination=0.05在精确率和召回率之间取得了较好的平衡。")

    add_table(doc,
        ["指标", "数值", "说明"],
        [["精确率", "90.59%", "标记异常中真实攻击的比例"],
         ["召回率", "4.61%", "真实攻击被IF捕获的比例"],
         ["F1分数", "8.77%", "精确率与召回率的调和平均"],
         ["过滤率", "4.95%", "IF标记为异常的样本占比"]],
        "表3  孤立森林在WSN-DS测试集上的二分类评估",
        "Tab.3  Binary evaluation of Isolation Forest on WSN-DS test set")

    fig(doc, os.path.join(FIG, "edge", "contamination_sweep.png"),
        "图14  不同contamination下IF性能", "Fig.14  IF performance vs contamination")
    fig(doc, os.path.join(FIG, "edge", "if_vs_baselines.png"),
        "图15  IF与基线方法对比", "Fig.15  IF vs baselines")
    fig(doc, os.path.join(FIG, "edge", "if_confusion_matrix.png"),
        "图16  IF混淆矩阵", "Fig.16  IF confusion matrix")

    h2(doc, "4.5 特征分析与可解释性")
    body_para(doc,
        "图17展示了XGBoost模型的特征重要性排名。"
        "send_code、DATA_S、id和dist_CH_To_BS等LEACH协议特征排名靠前，"
        "这些特征与WSN的数据传输行为和能耗模式密切相关，"
        "验证了LEACH协议特征在WSN入侵检测中的重要价值。"
        "图18和图19分别展示了PCA和t-SNE降维可视化，"
        "Flooding和Normal类别分离度最高，Blackhole和Grayhole之间存在部分重叠。")

    fig(doc, os.path.join(FIG, "feature", "feature_importance.png"),
        "图17  XGBoost特征重要性", "Fig.17  Feature importance of XGBoost")
    fig(doc, os.path.join(FIG, "feature", "pca_visualization.png"),
        "图18  PCA降维可视化", "Fig.18  PCA visualization")
    fig(doc, os.path.join(FIG, "feature", "tsne_visualization.png"),
        "图19  t-SNE降维可视化", "Fig.19  t-SNE visualization")

    h2(doc, "4.6 态势感知大屏")
    body_para(doc,
        "图2展示了态势感知主页的界面。顶部六个KPI指标卡片展示仿真轮次、总数据包、"
        "边缘过滤量、云端分类量、设备延迟和边缘延迟。"
        "Sankey图直观展示终端→边缘→云端的三层数据流，"
        "终端拓扑图以环形布局展示150个节点的状态（绿色正常/红色异常），"
        "MQTT通信日志实时记录各层的消息发布与订阅。"
        "数据统计分析页面包含数据集分析、云端模型、边缘模型、特征分析、"
        "模型对比和系统架构六个标签页，所有数据来自真实检测结果。")

    # ============================================================
    # 5 讨论
    # ============================================================
    h1(doc, "5  讨  论")

    h2(doc, "5.1 边缘-云协同的架构优势")
    body_para(doc,
        "IsoX-IoT的三层协同架构针对IoT环境的特殊约束进行了优化设计。"
        "在通信层面，边缘过滤将需要上传的数据量从100%降至约5%，"
        "大幅降低了WSN节点的能量消耗和网络带宽占用。"
        "在计算层面，边缘侧的孤立森林推理时间约15ms，模型大小约0.5MB，"
        "可在资源受限的网关设备上运行；云端的XGBoost专注于少量疑似异常的精细分类，"
        "避免了在大量正常流量上的无效计算。"
        "在架构层面，MQTT的发布/订阅模式实现了各层的松耦合，"
        "各组件可独立部署、独立扩展，终端节点的增减不影响边缘和云端的运行。")

    h2(doc, "5.2 MQTT协议在IoT安全系统中的适用性")
    body_para(doc,
        "MQTT协议的特性使其非常适合IoT安全系统的层间通信。"
        "首先，其轻量级的报文格式（最小2字节）适合WSN的低带宽环境。"
        "其次，发布/订阅模式天然支持一对多通信，"
        "一个边缘网关可以同时接收150个终端节点的数据而无需建立点对点连接。"
        "第三，MQTT的主题层级机制支持灵活的消息路由，"
        "系统通过isox/device/isox/edge/isox/cloud三层主题实现了清晰的数据流向。"
        "第四，MQTT的QoS机制保障了关键告警消息的可靠传输。"
        "本文采用的仿真优先策略验证了MQTT通信层的正确性，"
        "接入真实Mosquitto Broker仅需启动服务，代码无需修改。")

    h2(doc, "5.3 IoT部署考量")
    body_para(doc,
        "从IoT系统工程的角度，本设计还需考虑以下实际部署问题："
        "（1）WSN节点的能量管理：当前仿真中节点能量线性递减，"
        "实际部署需考虑LEACH协议的簇头轮换对能耗均衡的影响；"
        "（2）网络拓扑的动态性：本系统假设静态拓扑，"
        "实际WSN中节点可能因能量耗尽或移动而退出网络，需要拓扑维护机制；"
        "（3）MQTT Broker的部署位置：Broker可部署在本地网关（降低延迟）"
        "或云端（提高可扩展性），需根据场景权衡；"
        "（4）安全通信：当前MQTT消息未加密，实际部署应启用TLS/SSL"
        "保障传输层安全；"
        "（5）模型更新：边缘和云端模型需要定期更新以适应新型攻击，"
        "可通过MQTT下发模型参数实现OTA更新。")

    h2(doc, "5.4 局限性")
    body_para(doc,
        "本系统存在以下局限性："
        "（1）WSN-DS数据集基于NS-2模拟器生成，与真实WSN环境存在差异；"
        "（2）边缘侧孤立森林的召回率较低（4.61%），"
        "大量攻击样本被漏检，未来可考虑引入在线学习方法；"
        "（3）系统目前仅支持静态WSN拓扑，未考虑节点移动场景；"
        "（4）态势感知大屏的数据来自离线测试集，"
        "尚未实现与真实MQTT Broker的实时数据对接。")

    # ============================================================
    # 6 结论
    # ============================================================
    h1(doc, "6  结  论")

    body_para(doc,
        "本文设计并实现了IsoX-IoT，一种基于边缘-云协同的IoT入侵检测与态势感知系统。"
        "系统采用Device→MQTT→Edge→MQTT→Cloud五阶段流水线架构，"
        "终端层模拟150个LEACH协议传感器节点的网络流量采集，"
        "边缘层通过孤立森林进行轻量级异常粗筛（过滤约95%正常流量），"
        "云端层通过XGBoost进行精准的多分类攻击识别。"
        "层间基于MQTT发布/订阅协议实现异步消息通信，"
        "采用仿真优先设计策略支持离线仿真与真实部署的无缝切换。"
        "在WSN-DS数据集上，XGBoost准确率达99.71%，ROC AUC为0.9986，"
        "五种模型对比实验验证了集成学习在IoT入侵检测中的优越性。"
        "系统还构建了基于Streamlit的态势感知大屏，"
        "集成Sankey流量图、终端拓扑图、MQTT通信日志等可视化组件，"
        "实现了检测结果、网络拓扑和攻击分布的实时展示与交互分析。")

    body_para(doc,
        "未来工作将从以下方向展开："
        "（1）接入Mosquitto Broker实现物理部署，验证端到端真实通信；"
        "（2）在边缘侧部署模型压缩和量化技术，进一步降低推理延迟；"
        "（3）支持N-BaIoT等更多IoT数据集，验证系统的泛化能力；"
        "（4）引入在线学习和模型OTA更新机制，适应不断演变的攻击模式；"
        "（5）考虑节点移动和动态拓扑变化，扩展系统对真实WSN场景的适用性。")

    # ============================================================
    # 致谢
    # ============================================================
    h1(doc, "致  谢")
    body_para(doc,
        "感谢指导老师在研究过程中的悉心指导，感谢实验室同学们的帮助与支持。")

    # ===== SECTION BREAK: body section ends (2 col) =====
    add_section_break(doc, cols=2)

    # Fix the final (references) section to 1 column
    body_sectPr = doc.sections[-1]._sectPr
    parent = body_sectPr.getparent()
    new_sectPr = make_sectPr(cols=1)
    parent.replace(body_sectPr, new_sectPr)

    # ============================================================
    # 参考文献
    # ============================================================
    h1(doc, "参考文献")
    refs = [
        "[1] ALMOMANI I, AL-KASASBEH B, AL-AKHRAS M. WSN-DS: a dataset for intrusion detection systems in wireless sensor networks[J]. Journal of Sensors, 2016, 2016: 1-16.",
        "[2] GAD A R, NASHAT A A, BARKAT T M. Intrusion detection system using machine learning for wireless sensor networks[J]. IEEE Access, 2024, 12: 1-18.",
        "[3] TALUKDER M A, SHARMIN S, UDDIN M A, et al. A hybrid approach for intrusion detection system[J]. Computers & Security, 2025, 140: 103-115.",
        "[4] MEIDAN Y, BOHADANA M, MATHOV Y, et al. N-BaIoT-network-based detection of IoT botnet attacks using deep autoencoders[J]. IEEE Pervasive Computing, 2018, 17(3): 12-22.",
        "[5] LIU F T, TING K M, ZHOU Z H. Isolation forest[C]//IEEE International Conference on Data Mining. IEEE, 2008: 413-422.",
        "[6] CHEN T, GUESTRIN C. XGBoost: a scalable tree boosting system[C]//ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. ACM, 2016: 785-794.",
        "[7] BREIMAN L. Random forests[J]. Machine Learning, 2001, 45(1): 5-32.",
        "[8] PEDREGOSA F, VAROQUAUX G, GRAMFORT A, et al. Scikit-learn: machine learning in Python[J]. Journal of Machine Learning Research, 2011, 12: 2825-2830.",
        "[9] BANKS A, GUPTA R. MQTT version 3.1.1[S]. OASIS Standard, 2014.",
        "[10] HEINZELMAN W R, CHANDRAKASAN A, BALAKRISHNAN H. An application-specific protocol architecture for wireless microsensor networks[J]. IEEE Transactions on Wireless Communications, 2002, 1(4): 660-670.",
        "[11] SHI W, CAO J, ZHANG Q, et al. Edge computing: vision and challenges[J]. IEEE Internet of Things Journal, 2016, 3(5): 637-646.",
        "[12] ATZORI L, IERA A, MORABITO G. The Internet of Things: a survey[J]. Computer Networks, 2010, 54(15): 2787-2805.",
        "[13] BUTUN I, MORGERA S D, SANKAR R. A survey of intrusion detection systems in wireless sensor networks[J]. IEEE Communications Surveys & Tutorials, 2014, 16(1): 266-282.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(ref)
        set_font(r, Pt(10.5), cn="宋体")

    # Author bio
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    r = p.add_run("作者简介：")
    set_font(r, Pt(12), bold=True, cn="黑体")
    r = p.add_run("李某某，硕士研究生，主要研究方向为物联网安全与入侵检测。")
    set_font(r, Pt(10.5), cn="宋体")

    # No need to fix — section breaks already set correct cols

    out = os.path.join(BASE, "IsoX-IoT-paper-v5.docx")
    doc.save(out)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
