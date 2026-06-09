# Liquid Glass + Lucide Icons Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace all emoji icons with Lucide line icons and upgrade the flat frosted-glass CSS to Apple iOS 26-style Liquid Glass.

**Architecture:** Pure frontend refactor across 3 files. `glass.py` gains an embedded SVG icon library and `glass_icon()` helper, plus a full CSS overhaul for Liquid Glass. `app.py` and the stats page replace emoji strings with Material Icons (for `st.page_link`/`st.button`/`st.metric`) and inline Lucide SVGs (for HTML `<h3>` titles).

**Tech Stack:** Python, Streamlit, CSS (backdrop-filter, pseudo-elements, box-shadow), inline SVG, Material Icons (`:material/...:` syntax)

---

## File Structure

| File | Responsibility |
|------|---------------|
| `src/isox_iot/dashboard/glass.py` | Design system: color tokens, Liquid Glass CSS, `glass_icon()` helper with embedded Lucide SVG paths, `inject_glass_css()`, `plotly_layout()` |
| `src/isox_iot/dashboard/app.py` | Main dashboard page — uses `glass_icon()` for all icon rendering |
| `src/isox_iot/dashboard/pages/1_📊_数据统计分析.py` | Statistics page — uses `glass_icon()` for card titles, strips emojis from tabs |

---

### Task 1: Add Lucide SVG icon library and `glass_icon()` helper to glass.py

**Files:**
- Modify: `src/isox_iot/dashboard/glass.py:1-30`

- [ ] **Step 1: Add the `LUCIDE_ICONS` dictionary and `glass_icon()` function**

Add this code at the top of `glass.py`, after the imports and before the color tokens (after line 8, before line 10). This embeds the SVG path data for every Lucide icon the dashboard needs, and provides a helper to render them as inline SVGs.

```python
# ── Lucide Icon SVG Library ──
# Embedded SVG path data from Lucide (https://lucide.dev) — no CDN needed.
# Each value is the inner content of an <svg> element (paths only).

LUCIDE_ICONS: dict[str, str] = {
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "bar-chart-3": '<path d="M18 20V10"/><path d="M12 20V4"/><path d="M6 20v-6"/>',
    "radio": '<path d="M4.9 19.1C1 15.2 1 8.8 4.9 4.9"/><path d="M7.8 16.2c-2.3-2.3-2.3-6.1 0-8.4"/><circle cx="12" cy="12" r="2"/><path d="M16.2 7.8c2.3 2.3 2.3 6.1 0 8.4"/><path d="M19.1 4.9C23 8.8 23 15.1 19.1 19"/>',
    "scan-eye": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="1"/><path d="M5 12s2.5-5 7-5 7 5 7 5-2.5 5-7 5-7-5-7-5"/>',
    "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "network": '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "shield-check": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "server": '<rect width="20" height="8" x="2" y="2" rx="2" ry="2"/><rect width="20" height="8" x="2" y="14" rx="2" ry="2"/><line x1="6" x2="6.01" y1="6" y2="6"/><line x1="6" x2="6.01" y1="18" y2="18"/>',
    "filter": '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
}


def glass_icon(name: str, size: int = 16, color: str | None = None) -> str:
    """Return an inline SVG string for a Lucide icon.

    Args:
        name: Lucide icon name (must be in LUCIDE_ICONS).
        size: Icon width/height in pixels.
        color: SVG stroke color. Defaults to currentColor.
    """
    path_data = LUCIDE_ICONS.get(name, "")
    if not path_data:
        return ""
    stroke = f' stroke="{color}"' if color else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round"{stroke}>{path_data}</svg>'
    )
```

- [ ] **Step 2: Verify the helper works**

Run: `cd "D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT" && python -c "from isox_iot.dashboard.glass import glass_icon; print(glass_icon('shield'))"`

Expected: An SVG string starting with `<svg xmlns=...`

- [ ] **Step 3: Commit**

```bash
git add src/isox_iot/dashboard/glass.py
git commit -m "feat(glass): add embedded Lucide SVG icon library and glass_icon() helper"
```

---

### Task 2: Upgrade Liquid Glass CSS in glass.py

**Files:**
- Modify: `src/isox_iot/dashboard/glass.py` — `inject_glass_css()` function (lines 32-321)

- [ ] **Step 1: Replace the `.glass-card` CSS block**

In `inject_glass_css()`, find and replace the `.glass-card` CSS section. The current code (lines 130-152):

```css
    .glass-card {{
        background: {C_GLASS};
        backdrop-filter: blur(20px);
        ...
    }}
```

Replace with the Liquid Glass version. The full replacement for the `.glass-card` section:

```css
    /* ── Liquid Glass Card ── */
    .glass-card {{
        position: relative;
        background: linear-gradient(135deg, rgba(0, 180, 255, 0.03), rgba(255, 255, 255, 0.06));
        backdrop-filter: blur(24px) saturate(180%);
        -webkit-backdrop-filter: blur(24px) saturate(180%);
        border: 1px solid transparent;
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.08),
            inset 0 -1px 0 rgba(0, 0, 0, 0.1),
            0 8px 32px rgba(0, 0, 0, 0.3),
            0 0 0 1px rgba(255, 255, 255, 0.05);
        transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }}

    .glass-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 20%; right: 20%;
        height: 1px;
        background: linear-gradient(90deg,
            transparent 0%,
            rgba(255, 255, 255, 0.15) 20%,
            rgba(255, 255, 255, 0.3) 50%,
            rgba(255, 255, 255, 0.15) 80%,
            transparent 100%);
        border-radius: 16px 16px 0 0;
        pointer-events: none;
        z-index: 1;
    }}

    .glass-card::after {{
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 16px;
        padding: 1px;
        background: linear-gradient(180deg,
            rgba(255, 255, 255, 0.12) 0%,
            rgba(255, 255, 255, 0.04) 100%);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
        z-index: 1;
    }}

    .glass-card:hover {{
        transform: translateY(-2px) scale(1.005);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.12),
            inset 0 -1px 0 rgba(0, 0, 0, 0.15),
            0 12px 40px rgba(0, 0, 0, 0.4),
            0 0 0 1px rgba(255, 255, 255, 0.08);
    }}

    .glass-card h3 {{
        color: {C_PRIMARY} !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        margin: 0 0 1rem 0 !important;
        display: flex;
        align-items: center;
        gap: 8px;
    }}

    .glass-card h3 svg {{
        flex-shrink: 0;
        stroke: {C_PRIMARY};
    }}
```

- [ ] **Step 2: Replace the KPI metric CSS block**

Find the `[data-testid="stMetric"]` section (lines 154-185) and replace with:

```css
    /* ── Liquid Glass KPI Cards ── */
    [data-testid="stMetric"] {{
        position: relative;
        background: linear-gradient(135deg, rgba(0, 180, 255, 0.03), rgba(255, 255, 255, 0.06));
        backdrop-filter: blur(24px) saturate(180%);
        -webkit-backdrop-filter: blur(24px) saturate(180%);
        border: 1px solid transparent;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.08),
            inset 0 -1px 0 rgba(0, 0, 0, 0.1),
            0 8px 32px rgba(0, 0, 0, 0.3),
            0 0 0 1px rgba(255, 255, 255, 0.05);
        transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }}

    [data-testid="stMetric"]::before {{
        content: '';
        position: absolute;
        top: 0; left: 15%; right: 15%;
        height: 1px;
        background: linear-gradient(90deg,
            transparent 0%,
            rgba(255, 255, 255, 0.15) 20%,
            rgba(255, 255, 255, 0.3) 50%,
            rgba(255, 255, 255, 0.15) 80%,
            transparent 100%);
        border-radius: 14px 14px 0 0;
        pointer-events: none;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-2px) scale(1.005);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.12),
            inset 0 -1px 0 rgba(0, 0, 0, 0.15),
            0 12px 40px rgba(0, 0, 0, 0.4),
            0 0 0 1px rgba(255, 255, 255, 0.08);
    }}
```

- [ ] **Step 3: Replace the tabs CSS block**

Find the `.stTabs` section (lines 187-225) and replace with:

```css
    /* ── Liquid Glass Tabs ── */
    .stTabs [data-baseweb="tab-list"] {{
        position: relative;
        background: linear-gradient(135deg, rgba(0, 180, 255, 0.03), rgba(255, 255, 255, 0.06));
        backdrop-filter: blur(24px) saturate(180%);
        -webkit-backdrop-filter: blur(24px) saturate(180%);
        border: 1px solid transparent;
        border-radius: 12px;
        padding: 4px;
        gap: 4px;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.08),
            0 4px 16px rgba(0, 0, 0, 0.2),
            0 0 0 1px rgba(255, 255, 255, 0.05);
    }}

    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        color: {C_TEXT_DIM};
        border-radius: 10px;
        padding: 8px 16px;
        font-weight: 500;
        border: none;
        transition: all 0.2s ease;
    }}

    .stTabs [data-baseweb="tab"]:hover {{
        background: rgba(255, 255, 255, 0.06);
        color: {C_TEXT};
    }}

    .stTabs [aria-selected="true"] {{
        background: rgba(0, 212, 255, 0.12) !important;
        color: {C_PRIMARY} !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08), 0 2px 8px rgba(0, 0, 0, 0.2);
    }}
```

- [ ] **Step 4: Replace the sidebar CSS block**

Find the `[data-testid="stSidebar"]` section (lines 66-76) and replace with:

```css
    /* ── Liquid Glass Sidebar ── */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, rgba(13, 27, 42, 0.9), rgba(10, 10, 26, 0.95));
        backdrop-filter: blur(24px) saturate(180%);
        -webkit-backdrop-filter: blur(24px) saturate(180%);
        border-right: 1px solid rgba(255, 255, 255, 0.06);
        box-shadow: inset -1px 0 0 rgba(255, 255, 255, 0.04);
    }}
```

- [ ] **Step 5: Replace the button CSS block**

Find the `.stButton > button` section (lines 227-255) and replace with:

```css
    /* ── Liquid Glass Buttons ── */
    .stButton > button {{
        position: relative;
        background: linear-gradient(135deg, rgba(0, 180, 255, 0.08), rgba(0, 212, 255, 0.12));
        color: {C_PRIMARY};
        border: 1px solid rgba(0, 212, 255, 0.2);
        border-radius: 12px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.08),
            0 4px 16px rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }}

    .stButton > button:hover {{
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15), rgba(0, 212, 255, 0.2));
        transform: translateY(-1px);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.12),
            0 6px 20px rgba(0, 212, 255, 0.25);
    }}

    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {{
        background: linear-gradient(135deg, {C_PRIMARY}, #0088cc);
        color: #000;
        border: none;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.2),
            0 4px 20px rgba(0, 212, 255, 0.3);
    }}

    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {{
        background: linear-gradient(135deg, #00e5ff, {C_PRIMARY});
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.25),
            0 6px 24px rgba(0, 212, 255, 0.45);
    }}
```

- [ ] **Step 6: Add a `.glass-icon` utility class**

Add this at the end of the CSS block, before the closing `</style>`:

```css
    /* ── Glass Icon Utility ── */
    .glass-icon {{
        display: inline-flex;
        align-items: center;
        justify-content: center;
        vertical-align: middle;
        stroke: currentColor;
        flex-shrink: 0;
    }}
```

- [ ] **Step 7: Verify the CSS loads without errors**

Run: `cd "D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT" && python -c "from isox_iot.dashboard.glass import inject_glass_css; print('OK')"`

Expected: `OK`

- [ ] **Step 8: Commit**

```bash
git add src/isox_iot/dashboard/glass.py
git commit -m "feat(glass): upgrade to Liquid Glass CSS with specular highlights and glass tinting"
```

---

### Task 3: Update app.py — replace all emoji icons with Lucide

**Files:**
- Modify: `src/isox_iot/dashboard/app.py`

- [ ] **Step 1: Update imports**

Change the import from glass.py to include `glass_icon`:

```python
from isox_iot.dashboard.glass import (
    C_GREEN, C_ORANGE, C_PRIMARY, C_RED, C_TEXT,
    glass_icon, inject_glass_css, plotly_layout,
)
```

- [ ] **Step 2: Update sidebar icons**

In `render_sidebar()` (lines 23-32), replace the emoji `st.page_link` calls. Use Material Icons syntax (`:material/...:`) for Streamlit's native icon parameter, and `glass_icon()` for the HTML logo:

```python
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
```

- [ ] **Step 3: Update page heading**

In `render_header()` (line 58), replace the emoji:

```python
def render_header() -> None:
    st.markdown(f"## {glass_icon('shield', 24)} 态势感知系统")
    st.caption("Device → MQTT → Edge(Isolation Forest) → MQTT → Cloud(XGBoost)")
```

- [ ] **Step 4: Update MQTT source icons**

In `render_mqtt_log()` (lines 122-132), replace the emoji dict and rendering:

```python
def render_mqtt_log(state: SimulationState) -> None:
    if not state.mqtt_log:
        st.info("尚未运行仿真，点击「运行一轮」开始")
        return

    src_icon = {"device": "radio", "edge": "scan-eye", "cloud": "cloud"}
    src_color = {"device": C_GREEN, "edge": C_ORANGE, "cloud": C_PRIMARY}

    for msg in state.mqtt_log[-20:]:
        icon_name = src_icon.get(msg.source, "activity")
        color = src_color.get(msg.source, C_TEXT)
        arrow = "→" if msg.direction == "PUB" else "←"
        st.markdown(
            f"{glass_icon(icon_name, 14, color)} `{msg.source.upper()}` {arrow} `{msg.topic}` "
            f"[{msg.size_bytes}B] — **{msg.summary}**"
        )
```

- [ ] **Step 5: Update cloud result indicators**

In `render_cloud_results()` (lines 186-193), replace `✓`/`✗`:

```python
def render_cloud_results(state: SimulationState) -> None:
    if not state.cloud_results:
        st.info("本轮无异常流量到达云端")
        return

    for r in state.cloud_results:
        correct = r["prediction"] == r["true_label"]
        icon_html = glass_icon("check", 14, C_GREEN) if correct else glass_icon("x", 14, C_RED)
        st.markdown(
            f"{icon_html} **Node {r['node_id']}** | "
            f"真实: {r['true_label']} → 预测: **{r['prediction']}** | "
            f"置信度: {r['confidence']:.1%}"
        )
```

- [ ] **Step 6: Update glass-card HTML titles**

In `main()`, replace the four glass-card `<h3>` titles (lines 275, 280, 285, 291):

Line 275:
```python
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("radio")} MQTT 通信日志</h3>', unsafe_allow_html=True)
```

Line 280:
```python
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("network")} 终端拓扑</h3>', unsafe_allow_html=True)
```

Line 285:
```python
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("cloud")} 云端检测结果</h3>', unsafe_allow_html=True)
```

Line 291:
```python
        st.markdown(f'<div class="glass-card"><h3>{glass_icon("bar-chart-3")} 累计统计</h3>', unsafe_allow_html=True)
```

- [ ] **Step 7: Verify app.py has no syntax errors**

Run: `cd "D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT" && python -c "import ast; ast.parse(open('src/isox_iot/dashboard/app.py').read()); print('OK')"`

Expected: `OK`

- [ ] **Step 8: Commit**

```bash
git add src/isox_iot/dashboard/app.py
git commit -m "feat(dashboard): replace emoji icons with Lucide SVGs in main dashboard"
```

---

### Task 4: Update stats page — replace emoji icons with Lucide

**Files:**
- Modify: `src/isox_iot/dashboard/pages/1_📊_数据统计分析.py`

- [ ] **Step 1: Update imports**

Change the import from glass.py to include `glass_icon`:

```python
from isox_iot.dashboard.glass import (
    ATTACK_COLORS, C_GREEN, C_ORANGE, C_PRIMARY, C_RED,
    C_TEXT, C_TEXT_DIM, MODEL_COLORS,
    glass_icon, inject_glass_css, plotly_layout,
)
```

- [ ] **Step 2: Update sidebar icons**

In `render_sidebar()` (lines 27-36), replace the emoji `st.page_link` calls. Use Material Icons syntax for Streamlit's native icon parameter:

```python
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
```

- [ ] **Step 3: Update page heading**

In `main()` (line 491), replace the emoji:

```python
    st.markdown(f"## {glass_icon('bar-chart-3', 24)} 数据统计分析")
```

- [ ] **Step 4: Strip emojis from tab labels**

In `main()` (lines 507-510), remove all emoji prefixes from tab names:

```python
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "数据集分析", "云端模型", "边缘模型",
        "特征分析", "模型对比", "系统架构",
    ])
```

- [ ] **Step 5: Verify stats page has no syntax errors**

Run: `cd "D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT" && python -c "import ast; ast.parse(open('src/isox_iot/dashboard/pages/1_📊_数据统计分析.py', encoding='utf-8').read()); print('OK')"`

Expected: `OK`

- [ ] **Step 6: Commit**

```bash
git add "src/isox_iot/dashboard/pages/1_📊_数据统计分析.py"
git commit -m "feat(dashboard): replace emoji icons with Lucide SVGs in stats page"
```

---

### Task 5: End-to-end visual verification

**Files:** None (manual testing)

- [ ] **Step 1: Launch the dashboard**

Run: `cd "D:\CodeWorksapce\VSCodeWorkspace\IsoX-IoT" && python -m streamlit run src/isox_iot/dashboard/app.py --server.headless true`

Expected: Dashboard starts without errors, opens in browser.

- [ ] **Step 2: Verify main page**

Check visually in the browser:
- Sidebar shows Lucide `shield` icon next to "IsoX-IoT" logo
- Sidebar nav items show Lucide icons (shield, bar-chart-3) instead of emojis
- Page heading shows Lucide shield icon instead of 🛡️
- All glass-cards have the Liquid Glass effect: visible specular highlight at top, gradient border, inner glow, glass tinting
- KPI cards have the same Liquid Glass treatment
- MQTT log entries show Lucide SVGs (radio, scan-eye, cloud) instead of emojis
- Cloud results show check/x SVGs instead of ✓/✗
- Hover on glass-cards shows smooth lift + enhanced shadow

- [ ] **Step 3: Verify stats page**

Navigate to the stats page and check:
- Page heading shows Lucide bar-chart-3 icon instead of 📊
- Tab labels are text-only (no emojis)
- All glass-cards have the Liquid Glass effect
- Sidebar icons match the main page

- [ ] **Step 4: Final commit with all changes**

```bash
git add -A
git status
```

Verify no uncommitted changes remain. If clean, done.
