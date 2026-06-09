---
name: liquid-glass
description: Build Apple iOS 26-style Liquid Glass frontend pages for Streamlit dashboards. Use this skill whenever the user asks to redesign a Streamlit UI with glassmorphism, frosted glass, Apple-style glass effects, modern/minimalist dashboard styling, or wants to replace emoji icons with clean line icons. Covers the full workflow: CSS glass system, Lucide SVG icons, Material Icons integration, and consistent application across pages.
---

# Liquid Glass for Streamlit

Build Apple iOS 26-style "Liquid Glass" (果冻玻璃) dashboards in Streamlit. This skill covers the complete workflow: CSS glass system with specular highlights, Lucide SVG icon library, Material Icons integration, and consistent application across all pages.

## When to Use

- User wants a modern, Apple-style glass/frosted UI for Streamlit
- User wants to replace emoji icons with clean line icons
- User mentions "glassmorphism", "liquid glass", "frosted glass", "Apple style"
- User wants to redesign a dark dashboard with premium feel

## Overview

The approach has three layers:

1. **Liquid Glass CSS** — Multi-layered CSS with specular highlights, gradient borders, saturation boost, and glass tinting. Applied via a single `inject_glass_css()` function.
2. **Lucide SVG Icons** — Embedded SVG path data for ~14 common icons. A `glass_icon()` helper returns inline SVGs for HTML content.
3. **Material Icons** — Streamlit natively supports `:material/...:` syntax for `st.page_link`, `st.button`, `st.metric`. Use these for native widgets; use Lucide SVGs for HTML `<h3>` titles and inline content.

## Step 1: Create the Glass Module

Create a `glass.py` (or `glassmorphism.py`) module in your dashboard package. This is the single source of truth for all visual styling.

### Color Tokens

```python
# ── Color Tokens ──
C_BG_START = "#0a0a1a"
C_BG_END = "#0d1b2a"
C_GLASS = "rgba(255, 255, 255, 0.04)"
C_GLASS_HOVER = "rgba(255, 255, 255, 0.08)"
C_GLASS_BORDER = "rgba(255, 255, 255, 0.08)"
C_PRIMARY = "#00d4ff"      # Accent color — change to match your brand
C_GREEN = "#00e676"
C_RED = "#ff1744"
C_ORANGE = "#ff9100"
C_TEXT = "#e8e8e8"
C_TEXT_DIM = "#8899aa"
```

### Lucide Icon Library

Embed SVG path data directly — no CDN, no JavaScript, no external dependencies. This works in Streamlit's `unsafe_allow_html` context.

```python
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
```

### glass_icon() Helper

```python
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
    stroke_color = color if color else "currentColor"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{stroke_color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{path_data}</svg>'
    )
```

**Critical:** The `stroke` attribute must be conditional — never hardcode `stroke="currentColor"` and then append a second `stroke` attribute. SVG parsers use the first occurrence, so a duplicate `stroke="{color}"` would be silently ignored.

To add more icons, get SVG path data from [lucide.dev](https://lucide.dev) — click any icon, copy the `<path>` elements from the SVG tab.

## Step 2: The Liquid Glass CSS

The key difference from basic glassmorphism is **layered depth**. Flat glassmorphism is one translucent layer. Liquid Glass stacks multiple visual effects:

1. **Specular highlight** (`::before`) — A bright line at the top edge, simulating light hitting glass
2. **Gradient border** (`::after`) — Thicker at top, thinner at bottom, via mask-composite trick
3. **Saturation boost** (`saturate(180%)`) — Makes background colors bleed through with richness
4. **Multi-layer shadows** — Inset glow + outer depth + edge ring
5. **Glass tinting** — Subtle color in the background gradient

### The CSS (inside an f-string)

This goes in your `inject_glass_css()` function, injected via `st.markdown(unsafe_allow_html=True)`:

```python
def inject_glass_css(sidebar_active: str = "dashboard") -> None:
    import streamlit as st
    # sidebar_active logic for nav highlighting...

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* ── Reset & Base ── */
    #MainMenu, header, footer,
    div[data-testid="stToolbar"],
    div[data-testid="stDecoration"],
    div[data-testid="stStatusWidget"] {{ display: none !important; }}

    .stApp {{
        background: linear-gradient(135deg, {C_BG_START} 0%, {C_BG_END} 100%);
        color: {C_TEXT};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }}

    /* ── Liquid Glass Sidebar ── */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, rgba(13, 27, 42, 0.9), rgba(10, 10, 26, 0.95));
        backdrop-filter: blur(24px) saturate(180%);
        -webkit-backdrop-filter: blur(24px) saturate(180%);
        border-right: 1px solid rgba(255, 255, 255, 0.06);
        box-shadow: inset -1px 0 0 rgba(255, 255, 255, 0.04);
    }}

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

    /* Specular highlight — bright line at top edge */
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

    /* Gradient border — thicker at top, thinner at bottom */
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

    /* Card titles: flex layout for icon + text alignment */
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

    [data-testid="stMetric"] label {{
        color: {C_TEXT_DIM} !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
    }}

    [data-testid="stMetricValue"] {{
        color: {C_PRIMARY} !important;
        font-size: 1.4rem !important;
        font-weight: 600 !important;
    }}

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

    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {{
        display: none;
    }}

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

    /* ── Utility ── */
    h1, h2, h3 {{
        color: {C_TEXT} !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }}

    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{ background: rgba(255,255,255,0.1); border-radius: 3px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: rgba(255,255,255,0.2); }}
    </style>
    """, unsafe_allow_html=True)
```

### Key CSS Techniques Explained

**Why `saturate(180%)`?** This is the key differentiator from basic glassmorphism. It boosts the vibrancy of whatever is behind the glass — colors bleed through richer, creating the "liquid" feel. Without it, the glass looks flat and washed out.

**Why `::before` + `::after`?** The `::before` creates a specular highlight (bright line at top edge simulating light hitting glass). The `::after` creates a gradient border using the mask-composite trick — `padding: 1px` creates the border width, `-webkit-mask-composite: xor` punches out the inner area, leaving only the border visible.

**Why `position: relative`?** The pseudo-elements are `position: absolute` and need a positioned parent. Without `position: relative`, they'd escape the card.

**Why `inset 0 1px 0`?** The first `inset` shadow creates a subtle bright line at the very top of the card interior — this reinforces the "light hitting glass" effect. The second `inset 0 -1px 0` adds subtle depth at the bottom.

## Step 3: Replace Emoji Icons

### Pattern A: Streamlit Native Widgets

For `st.page_link`, `st.button`, `st.metric` — use Material Icons syntax:

```python
st.page_link("app.py", label="Home", icon=":material/home:")
st.page_link("pages/stats.py", label="Statistics", icon=":material/bar_chart:")
st.metric("Accuracy", "95.2%", icon=":material/check_circle:")
```

Common Material Icons for dashboards:
- `:material/shield:` — security/defense
- `:material/bar_chart:` — statistics/analytics
- `:material/home:` — home/dashboard
- `:material/settings:` — configuration
- `:material/check_circle:` — success/accuracy
- `:material/warning:` — alerts
- `:material/cloud:` — cloud services
- `:material/device_hub:` — IoT/devices

### Pattern B: HTML Content

For `<h3>` titles, inline text, log entries — use `glass_icon()`:

```python
# Card title with icon
st.markdown(
    f'<div class="glass-card"><h3>{glass_icon("radio")} MQTT Log</h3>',
    unsafe_allow_html=True,
)

# Sidebar logo
st.markdown(f"""
<div class="sidebar-logo">
    <h2>{glass_icon("shield", 20)} MyApp</h2>
    <p>IoT Dashboard</p>
</div>
""", unsafe_allow_html=True)

# Page heading
st.markdown(f"## {glass_icon('bar-chart-3', 24)} Analytics")

# Log entry with colored icon
st.markdown(f"{glass_icon('check', 14, '#00e676')} Node 42 classified as Normal")
```

### Pattern C: Tab Labels

Streamlit tabs don't support inline HTML/SVG. Strip emoji prefixes — text-only labels are cleaner:

```python
# Before: "📁 Dataset", "☁️ Cloud Model", "🔍 Edge Model"
# After:
tab1, tab2, tab3 = st.tabs(["Dataset", "Cloud Model", "Edge Model"])
```

## Step 4: Apply to All Pages

Every page needs the same setup:

```python
from your_package.glass import glass_icon, inject_glass_css, plotly_layout

def main():
    st.set_page_config(layout="wide", initial_sidebar_state="expanded")
    inject_glass_css(sidebar_active="dashboard")  # or "analysis"
    render_sidebar()
    # ... rest of page
```

### Sidebar (consistent across all pages)

```python
def render_sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div class="sidebar-logo">
            <h2>{glass_icon("shield", 20)} MyApp</h2>
            <p>Dashboard Description</p>
        </div>
        """, unsafe_allow_html=True)
        st.page_link("app.py", label="Main", icon=":material/home:")
        st.page_link("pages/stats.py", label="Stats", icon=":material/bar_chart:")
```

### Glass Cards

Wrap every content section:

```python
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
# ... chart, dataframe, or content ...
st.markdown("</div>", unsafe_allow_html=True)
```

For titles with icons:

```python
st.markdown(
    f'<div class="glass-card"><h3>{glass_icon("cloud")} Cloud Results</h3>',
    unsafe_allow_html=True,
)
# ... content ...
st.markdown("</div>", unsafe_allow_html=True)
```

### Plotly Charts

```python
def plotly_layout(fig, height=400, title=None):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0.1)",
        font=dict(color=C_TEXT, family="Inter, sans-serif"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", color=C_TEXT_DIM),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", color=C_TEXT_DIM),
        legend=dict(font=dict(color=C_TEXT), bgcolor="rgba(0,0,0,0)"),
        height=height,
        margin=dict(l=40, r=20, t=40 if title else 20, b=40),
    )
    if title:
        fig.update_layout(title=dict(text=title, font=dict(color=C_PRIMARY, size=14)))
    return fig
```

## Common Pitfalls

1. **Missing `unsafe_allow_html=True`.** Every `st.markdown()` call containing `glass_icon()` MUST have `unsafe_allow_html=True`. Without it, Streamlit escapes the SVG HTML and renders it as raw text (long `<svg xmlns=...` strings). This is the #1 mistake.

2. **Duplicate SVG `stroke` attributes.** The `glass_icon()` function must use a single conditional `stroke` attribute, not append a second one. SVG parsers silently ignore duplicates — the `color` parameter would never take effect.

3. **Missing `position: relative` on glass-card.** The `::before` and `::after` pseudo-elements are `position: absolute`. Without a positioned parent, they escape the card boundaries.

3. **Forgetting `{{` `}}` in f-strings.** CSS braces must be doubled inside Python f-strings. A single `{` is interpreted as a Python expression.

4. **Using emojis in `st.page_link(icon=...)`.** While emojis work, Material Icons (`:material/...:`) render more consistently and match the clean aesthetic. Reserve emojis for file paths (which are filesystem names, not UI).

5. **Tab labels with icons.** Streamlit tabs don't support HTML/SVG in labels. Strip emojis and use plain text.

6. **`unsafe_allow_html` on multi-line `st.markdown`.** When the `st.markdown()` call spans multiple lines, the `unsafe_allow_html=True` parameter is easy to miss because it's on a different line than the string content. Always verify every `st.markdown()` with `glass_icon()` has it.

## Extending the Icon Set

To add a new Lucide icon:

1. Go to [lucide.dev](https://lucide.dev)
2. Find the icon you want
3. Click it → copy the SVG path elements (everything inside `<svg>`, not the `<svg>` tag itself)
4. Add to `LUCIDE_ICONS` dict: `"icon-name": '<path d="..."/>...'`

The icon name must match exactly what Lucide uses (kebab-case). Verify with:
```python
from your_package.glass import glass_icon
print(glass_icon("my-new-icon"))  # Should print SVG string
```
