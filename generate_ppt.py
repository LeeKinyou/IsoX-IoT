"""Generate IsoX-IoT PPT — academic glassmorphism style."""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

# ── Paths ──
ROOT = Path(__file__).parent
SCREENSHOTS = ROOT / "outputs" / "screenshots"
OUTPUT = ROOT / "outputs" / "IsoX-IoT-PPT.pptx"

# ── Color palette ──
BG_DEEP = RGBColor(0x08, 0x0C, 0x18)
BG_MID = RGBColor(0x0E, 0x14, 0x24)
BG_CARD = RGBColor(0x14, 0x1C, 0x30)
BG_CARD_HOVER = RGBColor(0x1A, 0x24, 0x3A)
CYAN = RGBColor(0x00, 0xD4, 0xFF)
CYAN_DIM = RGBColor(0x00, 0x8A, 0xAA)
GREEN = RGBColor(0x00, 0xE6, 0x76)
ORANGE = RGBColor(0xFF, 0x91, 0x00)
RED = RGBColor(0xFF, 0x17, 0x44)
PURPLE = RGBColor(0xD5, 0x00, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xE0, 0xE8, 0xF0)
GRAY = RGBColor(0x7A, 0x85, 0x9B)
GRAY_DIM = RGBColor(0x4A, 0x55, 0x6B)


# ── Primitives ──

def set_slide_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.gradient()
    fill.gradient_stops[0].color.rgb = BG_DEEP
    fill.gradient_stops[0].position = 0.0
    fill.gradient_stops[1].color.rgb = BG_MID
    fill.gradient_stops[1].position = 1.0
    fill.gradient_angle = 135  # diagonal


def add_top_accent(slide, color=CYAN):
    """Thin accent line at top of slide."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
        Inches(13.333), Inches(0.04)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.rotation = 0.0


def add_bottom_bar(slide, slide_num, total):
    """Footer bar with slide number and project name."""
    # Thin separator line
    sep = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(7.0),
        Inches(11.733), Inches(0.01)
    )
    sep.fill.solid()
    sep.fill.fore_color.rgb = GRAY_DIM
    sep.line.fill.background()

    # Slide number (right)
    add_text_box(slide, 11.0, 7.05, 1.5, 0.3,
                 f"{slide_num} / {total}", font_size=10, color=GRAY_DIM,
                 alignment=PP_ALIGN.RIGHT)
    # Project name (left)
    add_text_box(slide, 0.8, 7.05, 4, 0.3,
                 "IsoX-IoT  |  物联网传感器网络态势感知系统",
                 font_size=10, color=GRAY_DIM)


def add_text_box(slide, left, top, width, height, text, font_size=18,
                 color=WHITE, bold=False, alignment=PP_ALIGN.LEFT,
                 font_name="Microsoft YaHei"):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_rich_text(slide, left, top, width, height, segments,
                  alignment=PP_ALIGN.LEFT, line_spacing=1.2):
    """Add text box with mixed formatting. segments = [(text, size, color, bold), ...]"""
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for text, size, color, bold in segments:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.text = text
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.bold = bold
        p.font.name = "Microsoft YaHei"
        p.alignment = alignment
        p.space_after = Pt(4)
    return txBox


def add_bullet_list(slide, left, top, width, height, items, font_size=15,
                    color=LIGHT, font_name="Microsoft YaHei", spacing=8):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if item == "":
            p.space_before = Pt(6)
            p.space_after = Pt(6)
            continue
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = font_name
        p.space_after = Pt(spacing)
    return txBox


def add_section_header(slide, number, title, subtitle=""):
    """Academic section header with number + accent bar."""
    # Section number
    add_text_box(slide, 0.8, 0.35, 0.6, 0.5,
                 f"{number:02d}", font_size=14, color=CYAN_DIM, bold=True)
    # Vertical accent bar
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(1.3), Inches(0.38),
        Inches(0.03), Inches(0.45)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()
    # Title
    add_text_box(slide, 1.5, 0.3, 8, 0.6,
                 title, font_size=28, color=WHITE, bold=True)
    if subtitle:
        add_text_box(slide, 1.5, 0.85, 8, 0.4,
                     subtitle, font_size=14, color=GRAY)
    # Separator line
    sep = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.25),
        Inches(11.733), Inches(0.008)
    )
    sep.fill.solid()
    sep.fill.fore_color.rgb = GRAY_DIM
    sep.line.fill.background()


def add_card(slide, left, top, width, height, accent_color=None):
    """Glass card with optional left accent bar."""
    # Main card body
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
        Inches(width), Inches(height)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = RGBColor(0x20, 0x2A, 0x40)
    card.line.width = Pt(0.5)
    card.shadow.inherit = False

    # Left accent bar
    if accent_color:
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.15),
            Inches(0.04), Inches(height - 0.3)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_color
        bar.line.fill.background()

    return card


def add_metric_card(slide, left, top, label, value, color, width=2.8, height=1.5):
    """A single KPI metric card."""
    add_card(slide, left, top, width, height, accent_color=color)
    add_text_box(slide, left + 0.15, top + 0.15, width - 0.3, 0.35,
                 label, font_size=12, color=GRAY)
    add_text_box(slide, left + 0.15, top + 0.5, width - 0.3, 0.8,
                 value, font_size=32, color=color, bold=True)


def add_image_safe(slide, path, left, top, width=None, height=None):
    p = SCREENSHOTS / path
    if p.exists():
        kwargs = {"left": Inches(left), "top": Inches(top)}
        if width:
            kwargs["width"] = Inches(width)
        if height:
            kwargs["height"] = Inches(height)
        pic = slide.shapes.add_picture(str(p), **kwargs)
        # Add subtle border
        sp = pic._element
        spPr = sp.find(qn('p:spPr'))
        if spPr is None:
            spPr = sp.makeelement(qn('p:spPr'), {})
            sp.append(spPr)
        ln = spPr.makeelement(qn('a:ln'), {'w': '12700'})
        solidFill = ln.makeelement(qn('a:solidFill'), {})
        srgbClr = solidFill.makeelement(qn('a:srgbClr'), {'val': '202A40'})
        solidFill.append(srgbClr)
        ln.append(solidFill)
        spPr.append(ln)
    else:
        add_text_box(slide, left, top, 4, 0.5, f"[图片缺失: {path}]", color=RED, font_size=12)


# ── Slide builders ──

TOTAL_SLIDES = 14


def slide_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)

    # Decorative geometric elements
    hex1 = slide.shapes.add_shape(
        MSO_SHAPE.HEXAGON, Inches(9.5), Inches(0.8), Inches(3.5), Inches(3.5)
    )
    hex1.fill.solid()
    hex1.fill.fore_color.rgb = RGBColor(0x0A, 0x12, 0x22)
    hex1.line.color.rgb = RGBColor(0x15, 0x20, 0x38)
    hex1.line.width = Pt(1)
    hex1.rotation = 15

    hex2 = slide.shapes.add_shape(
        MSO_SHAPE.HEXAGON, Inches(10.2), Inches(1.5), Inches(2.0), Inches(2.0)
    )
    hex2.fill.solid()
    hex2.fill.fore_color.rgb = RGBColor(0x0C, 0x15, 0x28)
    hex2.line.color.rgb = CYAN_DIM
    hex2.line.width = Pt(0.5)
    hex2.rotation = 30

    # Main title
    add_text_box(slide, 0.8, 2.0, 9, 0.9,
                 "IsoX-IoT", font_size=56, color=CYAN, bold=True)
    # Chinese title
    add_text_box(slide, 0.8, 3.0, 9, 0.8,
                 "物联网传感器网络态势感知与时空异常检测系统",
                 font_size=26, color=WHITE, bold=True)
    # Subtitle
    add_text_box(slide, 0.8, 3.8, 9, 0.5,
                 "基于三层边缘-云协同架构的入侵检测方案",
                 font_size=16, color=GRAY)
    # Accent line under title
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(4.4),
        Inches(2.5), Inches(0.04)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = CYAN
    accent.line.fill.background()

    # Tags
    tags = ["IoT  ", "  WSN  ", "  Edge Computing  ", "  MQTT  ", "  XGBoost  ", "  Anomaly Detection"]
    add_text_box(slide, 0.8, 4.8, 9, 0.4,
                 "  ".join(tags), font_size=13, color=CYAN_DIM)

    # Bottom info
    add_text_box(slide, 0.8, 6.5, 5, 0.3,
                 "Course Design Project", font_size=11, color=GRAY_DIM)
    add_text_box(slide, 8, 6.5, 4.5, 0.3,
                 "2026", font_size=11, color=GRAY_DIM, alignment=PP_ALIGN.RIGHT)


def slide_background(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "研究背景与问题", "IoT 安全问题不同于传统网络安全")

    # Left column
    add_card(slide, 0.8, 1.5, 5.6, 2.3, accent_color=CYAN)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "WSN 安全挑战", font_size=16, color=CYAN, bold=True)
    items = [
        "IoT 设备爆发式增长，攻击面持续扩大",
        "节点资源受限：计算、存储、能量均有限",
        "无线信道开放，易被窃听与篡改",
        "动态拓扑结构，节点可能被俘获",
        "传统安全机制难以直接适用",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.6, items, font_size=14, spacing=6)

    # Attack types card
    add_card(slide, 0.8, 4.0, 5.6, 2.7, accent_color=RED)
    add_text_box(slide, 1.0, 4.1, 5.2, 0.35, "四种典型 WSN 攻击", font_size=16, color=RED, bold=True)
    attacks = [
        "Blackhole  黑洞攻击 — 接收但不转发数据",
        "Grayhole  灰洞攻击 — 选择性丢弃数据包",
        "Flooding  洪泛攻击 — 发送冗余数据耗尽资源",
        "TDMA  时隙调度攻击 — 破坏时分复用机制",
    ]
    add_bullet_list(slide, 1.0, 4.5, 5.2, 2.0, attacks, font_size=13, spacing=8)

    # Right: dataset chart
    add_image_safe(slide, "analysis_dataset.png", 6.8, 1.5, width=5.7, height=5.2)
    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_design_goals(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "设计目标与约束", "精度、实时性、资源效率的三角平衡")

    # Three KPI cards
    metrics = [
        ("检测精度", "≥ 98%", CYAN),
        ("边缘延迟", "< 100ms", GREEN),
        ("云端延迟", "< 500ms", ORANGE),
    ]
    for i, (label, value, color) in enumerate(metrics):
        x = 0.8 + i * 4.0
        add_metric_card(slide, x, 1.5, label, value, color, width=3.5, height=1.4)

    # Design philosophy card
    add_card(slide, 0.8, 3.2, 11.733, 3.5, accent_color=CYAN)
    add_text_box(slide, 1.0, 3.3, 11.3, 0.4, "设计哲学", font_size=18, color=CYAN, bold=True)

    # Two sub-cards inside
    add_card(slide, 1.1, 3.9, 5.3, 2.5)
    add_text_box(slide, 1.3, 4.0, 5.0, 0.35, "问题", font_size=15, color=ORANGE, bold=True)
    problems = [
        "设备端算力不足，无法运行深度学习",
        "全部上传云端 → 带宽瓶颈、延迟不可控",
        "需要平衡检测精度与资源消耗",
    ]
    add_bullet_list(slide, 1.3, 4.4, 5.0, 1.8, problems, font_size=14, spacing=8)

    add_card(slide, 6.8, 3.9, 5.3, 2.5)
    add_text_box(slide, 7.0, 4.0, 5.0, 0.35, "解决方案", font_size=15, color=GREEN, bold=True)
    solutions = [
        "边缘-云协同分层检测架构",
        "边缘层：轻量级无监督过滤 (Isolation Forest)",
        "云端层：精准多分类 (XGBoost)",
    ]
    add_bullet_list(slide, 7.0, 4.4, 5.0, 1.8, solutions, font_size=14, spacing=8)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_architecture(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "三层系统架构", "Device → MQTT → Edge → MQTT → Cloud")

    # Architecture description cards (stacked vertically on left)
    layers = [
        ("Cloud Layer", "XGBoost 多分类 (5类攻击识别) + 置信度评估", CYAN, 1.5),
        ("↕  MQTT", "isox/edge/filtered", GRAY_DIM, 2.5),
        ("Edge Layer", "Isolation Forest 二分类粗过滤，过滤 ~95% 正常流量", GREEN, 3.2),
        ("↕  MQTT", "isox/device/{id}/telemetry", GRAY_DIM, 4.2),
        ("Device Layer", "150 个 WSN 传感器节点，LEACH 协议簇头轮转", ORANGE, 4.9),
    ]
    for label, desc, color, y in layers:
        add_card(slide, 0.8, y, 5.6, 0.8, accent_color=color)
        add_text_box(slide, 1.0, y + 0.05, 2.0, 0.35, label, font_size=13, color=color, bold=True)
        add_text_box(slide, 3.0, y + 0.05, 3.2, 0.35, desc, font_size=12, color=LIGHT)

    # Right: screenshots
    add_image_safe(slide, "dashboard_main.png", 6.8, 1.5, width=5.7, height=2.8)
    add_image_safe(slide, "analysis_architecture.png", 6.8, 4.5, width=5.7, height=2.2)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_mqtt(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "IoT 通信层 — MQTT 协议", "轻量级发布/订阅消息传输，IoT 场景的理想选择")

    # Why MQTT card
    add_card(slide, 0.8, 1.5, 5.6, 2.2, accent_color=CYAN)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "MQTT 协议优势", font_size=16, color=CYAN, bold=True)
    reasons = [
        "轻量级：最小报文仅 2 字节",
        "发布/订阅模式：解耦生产者与消费者",
        "QoS 支持：适应不稳定网络环境",
        "低带宽占用：适合传感器网络",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.5, reasons, font_size=14, spacing=6)

    # Topic hierarchy card
    add_card(slide, 0.8, 3.9, 5.6, 2.8, accent_color=GREEN)
    add_text_box(slide, 1.0, 4.0, 5.2, 0.35, "Topic 层级设计", font_size=16, color=GREEN, bold=True)
    topics = [
        "isox/device/{node_id}/telemetry",
        "  ↑ 150 节点逐个上报传感器数据",
        "isox/edge/filtered",
        "  ↑ 边缘过滤后批量转发异常流量",
        "isox/cloud/result",
        "  ↑ 云端发布检测结果",
        "isox/alert",
        "  ↑ 告警事件通知",
    ]
    add_bullet_list(slide, 1.0, 4.4, 5.2, 2.2, topics, font_size=12, spacing=4)

    # Right: dashboard
    add_image_safe(slide, "dashboard_main.png", 6.8, 1.5, width=5.7, height=5.2)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_dataset(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "数据集与 IoT 流量特征", "WSN-DS: 基于 LEACH 协议的 WSN 流量数据")

    # Feature mapping card
    add_card(slide, 0.8, 1.5, 5.6, 2.5, accent_color=ORANGE)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "18 个特征 → IoT 协议行为映射", font_size=15, color=ORANGE, bold=True)
    features = [
        "簇头选举: Is_CH, who CH, Rank",
        "广播/加入: ADV_S/R, JOIN_S/R",
        "时隙调度: SCH_S/R",
        "数据传输: DATA_S/R, Data_Sent_To_BS",
        "能耗距离: Expaned Energy, dist_CH_To_BS",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.8, features, font_size=13, spacing=5)

    # Dataset stats card
    add_card(slide, 0.8, 4.2, 5.6, 2.5, accent_color=CYAN)
    add_text_box(slide, 1.0, 4.3, 5.2, 0.35, "数据集概况", font_size=15, color=CYAN, bold=True)
    stats = [
        "数据规模: 374,661 样本",
        "特征维度: 18 个",
        "类别数量: 5 类 (Normal + 4 种攻击)",
        "正常流量占比: 90.8%",
        "数据划分: 80% 训练 / 20% 测试",
    ]
    add_bullet_list(slide, 1.0, 4.7, 5.2, 1.8, stats, font_size=13, spacing=5)

    # Right: dataset charts
    add_image_safe(slide, "analysis_dataset.png", 6.8, 1.5, width=5.7, height=5.2)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_edge(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "边缘检测 — Isolation Forest", "轻量、快速、无监督的边缘异常过滤")

    # Algorithm intro
    add_card(slide, 0.8, 1.5, 5.6, 1.8, accent_color=GREEN)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "算法选型理由", font_size=15, color=GREEN, bold=True)
    edge_items = [
        "无监督学习：无需标注数据，适合边缘场景",
        "低计算复杂度：O(n log n)，适合资源受限设备",
        "参数: n_estimators=100, contamination=0.05",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.1, edge_items, font_size=13, spacing=5)

    # Detection flow
    add_card(slide, 0.8, 3.5, 5.6, 3.2, accent_color=CYAN)
    add_text_box(slide, 1.0, 3.6, 5.2, 0.35, "检测流程", font_size=15, color=CYAN, bold=True)
    flow = [
        "① 原始数据输入 (18 维特征向量)",
        "② 缺失值填充 (均值策略)",
        "③ 标准化 (StandardScaler)",
        "④ Isolation Forest 二分类",
        "⑤ 正常流量 → 丢弃",
        "⑥ 异常流量 → 转发至云端",
        "",
        "核心价值：过滤 ~95% 正常流量",
    ]
    add_bullet_list(slide, 1.0, 4.0, 5.2, 2.5, flow, font_size=13, spacing=4)

    add_image_safe(slide, "analysis_edge_model.png", 6.8, 1.5, width=5.7, height=5.2)
    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_cloud(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "云端分类 — XGBoost", "精准、多分类、可解释的云端智能分析")

    # XGBoost advantages
    add_card(slide, 0.8, 1.5, 5.6, 2.0, accent_color=CYAN)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "XGBoost 优势", font_size=15, color=CYAN, bold=True)
    xgb_items = [
        "梯度提升树，高精度多分类",
        "支持 GPU 加速 (CUDA)",
        "特征重要性可解释",
        "参数: max_depth=6, lr=0.1, n_estimators=200",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.3, xgb_items, font_size=13, spacing=5)

    # Attack classes
    add_card(slide, 0.8, 3.7, 5.6, 3.0, accent_color=RED)
    add_text_box(slide, 1.0, 3.8, 5.2, 0.35, "5 类精细分类", font_size=15, color=RED, bold=True)
    classes = [
        "Normal — 正常流量",
        "Blackhole — 黑洞攻击",
        "Grayhole — 灰洞攻击",
        "Flooding — 洪泛攻击",
        "TDMA — 时隙调度攻击",
        "",
        "输出: 预测类别 + 置信度 + 各类概率",
    ]
    add_bullet_list(slide, 1.0, 4.2, 5.2, 2.3, classes, font_size=13, spacing=4)

    add_image_safe(slide, "analysis_cloud_model.png", 6.8, 1.5, width=5.7, height=5.2)
    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_comparison(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "多模型对比实验", "7 种模型横向评估")

    # Models list
    add_card(slide, 0.8, 1.5, 5.6, 2.0, accent_color=PURPLE)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "评估模型", font_size=15, color=PURPLE, bold=True)
    models = [
        "XGBoost / Random Forest / Decision Tree",
        "SVM (LinearSVC) / MLP / Naive Bayes",
        "Isolation Forest (边缘层)",
        "评估指标: Accuracy / Precision / Recall / F1",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.3, models, font_size=13, spacing=5)

    # Key conclusions
    add_card(slide, 0.8, 3.7, 5.6, 3.0, accent_color=GREEN)
    add_text_box(slide, 1.0, 3.8, 5.2, 0.35, "关键结论", font_size=15, color=GREEN, bold=True)
    conclusions = [
        "XGBoost 综合最优 (准确率 99.71%)",
        "MLP 次之但训练时间显著更长",
        "IF 边缘过滤有效降低云端计算负载",
        "边缘-云协同实现精度与效率的最佳平衡",
        "轻量模型 (DT/NB) 精度不足",
        "重模型 (MLP) 训练成本过高",
    ]
    add_bullet_list(slide, 1.0, 4.2, 5.2, 2.3, conclusions, font_size=13, spacing=5)

    add_image_safe(slide, "analysis_comparison.png", 6.8, 1.5, width=5.7, height=5.2)
    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_features(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "特征工程与可解释性", "数据驱动的 IoT 特征理解")

    # Feature importance
    add_card(slide, 0.8, 1.5, 5.6, 1.8, accent_color=ORANGE)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "Top 特征 (XGBoost Gain)", font_size=15, color=ORANGE, bold=True)
    feat_items = [
        "send_code, DATA_S, id, dist_CH_To_BS",
        "与 WSN 协议行为强相关",
        "体现数据传输模式与能耗特征",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 1.1, feat_items, font_size=13, spacing=5)

    # Dimensionality reduction
    add_card(slide, 0.8, 3.5, 5.6, 3.2, accent_color=CYAN)
    add_text_box(slide, 1.0, 3.6, 5.2, 0.35, "降维可视化分析", font_size=15, color=CYAN, bold=True)
    dim_items = [
        "PCA 线性降维",
        "  解释方差: 46.6%，可见类间分离趋势",
        "t-SNE 非线性降维",
        "  5 类攻击形成明显聚类",
        "  验证特征空间的可分性",
        "",
        "结论: 特征具有良好的区分能力",
    ]
    add_bullet_list(slide, 1.0, 4.0, 5.2, 2.5, dim_items, font_size=13, spacing=4)

    add_image_safe(slide, "analysis_feature.png", 6.8, 1.5, width=5.7, height=5.2)
    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_dashboard(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "态势感知系统", "IoT 实时监控与可视化平台")

    # Features list
    add_card(slide, 0.8, 1.5, 5.6, 5.2, accent_color=CYAN)
    add_text_box(slide, 1.0, 1.6, 5.2, 0.35, "系统功能", font_size=16, color=CYAN, bold=True)
    features = [
        "实时仿真引擎",
        "  150 节点 × N 轮仿真，完整三层数据流",
        "Sankey 流量图",
        "  三层数据流可视化，直观展示过滤效果",
        "MQTT 通信日志",
        "  实时消息追踪，显示 Topic/大小/摘要",
        "终端拓扑图",
        "  150 节点状态一目了然 (正常/异常)",
        "云端检测结果",
        "  逐节点预测 + 置信度 + 正误标记",
        "累计统计趋势",
        "  长期运行监控，边缘 vs 云端数据量",
    ]
    add_bullet_list(slide, 1.0, 2.0, 5.2, 4.5, features, font_size=12, spacing=3)

    add_image_safe(slide, "dashboard_main.png", 6.8, 1.5, width=5.7, height=5.2)
    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_iot_summary(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "总结：IoT 特征体现", "")

    rows = [
        ("资源受限", "边缘 IF 轻量过滤，减少 95% 上云流量", CYAN),
        ("大规模设备", "150 节点 WSN 仿真，支持动态拓扑", GREEN),
        ("轻量通信", "MQTT 发布/订阅，Topic 层级管理", CYAN),
        ("边缘计算", "Edge 层独立完成粗过滤，降低云端负载", GREEN),
        ("云边协同", "IF 粗筛 + XGBoost 精分类，分层检测", CYAN),
        ("实时性", "< 100ms 边缘延迟，满足实时需求", GREEN),
        ("协议特征", "LEACH 簇头选举、时隙调度、能耗管理", CYAN),
        ("安全威胁", "Blackhole / Grayhole / Flooding / TDMA", GREEN),
    ]

    for i, (feature, desc, color) in enumerate(rows):
        y = 1.5 + i * 0.65
        add_card(slide, 0.8, y, 2.8, 0.52, accent_color=color)
        add_text_box(slide, 1.0, y + 0.08, 2.4, 0.35, feature, font_size=14, color=color, bold=True)
        add_card(slide, 3.8, y, 8.733, 0.52)
        add_text_box(slide, 4.0, y + 0.08, 8.3, 0.35, desc, font_size=14, color=LIGHT)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_mqtt_deploy(prs, num):
    """MQTT deployment strategy — reframe offline mode as design choice."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "MQTT 通信与部署策略", "仿真优先设计，无缝切换真实部署")

    # Design strategy card
    add_card(slide, 0.8, 1.5, 11.733, 2.2, accent_color=CYAN)
    add_text_box(slide, 1.0, 1.6, 11.3, 0.35, "仿真优先 (Simulation-First) 设计策略", font_size=16, color=CYAN, bold=True)
    strategy = [
        "MQTT 通信层基于 paho-mqtt 完整实现，支持 MQTTv311 协议",
        "当 Broker 不可用时，系统自动降级为离线模式，在本地记录完整通信日志",
        "仿真结果与真实部署行为一致，确保开发环境可完整验证三层数据流",
        "接入真实 Broker (如 Mosquitto) 仅需启动服务，代码无需修改",
    ]
    add_bullet_list(slide, 1.0, 2.0, 11.3, 1.5, strategy, font_size=14, spacing=6)

    # Three deployment cards
    cards = [
        ("离线仿真模式", "无需外部依赖\n本地日志记录完整通信\n适合开发与演示", CYAN, 0.8),
        ("单机部署模式", "启动 Mosquitto Broker\n同一主机运行全部组件\n适合课设与原型验证", GREEN, 4.8),
        ("分布式部署", "设备/边缘/云分别部署\n通过 MQTT Broker 中转\n适合生产环境扩展", ORANGE, 8.8),
    ]
    for title, desc, color, x in cards:
        add_card(slide, x, 4.0, 3.5, 2.7, accent_color=color)
        add_text_box(slide, x + 0.15, 4.1, 3.2, 0.35, title, font_size=14, color=color, bold=True)
        lines = desc.split("\n")
        add_bullet_list(slide, x + 0.15, 4.5, 3.2, 2.0, lines, font_size=12, spacing=6)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_future(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)
    add_section_header(slide, num, "未来工作", "")

    items = [
        ("接入 Mosquitto Broker", "实现物理部署，验证端到端真实通信", CYAN),
        ("支持更多数据集", "N-BaIoT 等 IoT 数据集扩展", GREEN),
        ("模型在线更新", "增量学习，适应新型攻击模式", CYAN),
        ("联邦学习", "保护边缘数据隐私，分布式训练", GREEN),
        ("告警联动", "自动响应机制，与安全设备联动", CYAN),
    ]
    for i, (title, desc, color) in enumerate(items):
        y = 1.5 + i * 1.05
        add_card(slide, 0.8, y, 11.733, 0.9, accent_color=color)
        add_text_box(slide, 1.0, y + 0.08, 3.5, 0.35, title, font_size=15, color=color, bold=True)
        add_text_box(slide, 4.5, y + 0.08, 7.8, 0.35, desc, font_size=14, color=LIGHT)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


def slide_thanks(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_top_accent(slide)

    # Decorative hexagons (matching cover)
    hex1 = slide.shapes.add_shape(
        MSO_SHAPE.HEXAGON, Inches(1.0), Inches(1.0), Inches(2.5), Inches(2.5)
    )
    hex1.fill.solid()
    hex1.fill.fore_color.rgb = RGBColor(0x0A, 0x12, 0x22)
    hex1.line.color.rgb = RGBColor(0x15, 0x20, 0x38)
    hex1.line.width = Pt(1)
    hex1.rotation = 15

    add_text_box(slide, 0.8, 2.8, 11.733, 1.0,
                 "Thank You", font_size=52, color=CYAN, bold=True, alignment=PP_ALIGN.CENTER)

    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(5.5), Inches(4.0),
        Inches(2.333), Inches(0.04)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = CYAN
    accent.line.fill.background()

    add_text_box(slide, 0.8, 4.3, 11.733, 0.5,
                 "IsoX-IoT — 物联网传感器网络态势感知与时空异常检测系统",
                 font_size=16, color=GRAY, alignment=PP_ALIGN.CENTER)

    add_bottom_bar(slide, num, TOTAL_SLIDES)


# ── Main ──

def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide_cover(prs)            # 1
    slide_background(prs, 2)    # 2
    slide_design_goals(prs, 3)  # 3
    slide_architecture(prs, 4)  # 4
    slide_mqtt(prs, 5)          # 5
    slide_dataset(prs, 6)       # 6
    slide_edge(prs, 7)          # 7
    slide_cloud(prs, 8)         # 8
    slide_comparison(prs, 9)    # 9
    slide_features(prs, 10)     # 10
    slide_dashboard(prs, 11)    # 11
    slide_iot_summary(prs, 12)  # 12
    slide_mqtt_deploy(prs, 13)  # 13
    slide_future(prs, 14)       # 14
    slide_thanks(prs, 15)       # 15

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT))
    print(f"PPT saved to: {OUTPUT}")
    print(f"Total slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
