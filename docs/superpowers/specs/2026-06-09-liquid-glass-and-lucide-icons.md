# Liquid Glass + Lucide Icons Redesign

**Date:** 2026-06-09
**Scope:** Dashboard glass effect + icon system (app.py, stats page, glass.py)

## Goal

Replace all emoji icons with Lucide line icons and upgrade the flat frosted-glass CSS to Apple iOS 26-style Liquid Glass — luminous, layered, with specular highlights and glass tinting.

## Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Icon system | Lucide icons | Built into Streamlit natively, clean line style, no extra deps |
| Glass style | Liquid Glass (CSS-only) | Multiple box-shadows + pseudo-elements + saturation boost |
| Color palette | Keep cyan-blue (#00d4ff), add glass tinting | Familiar identity, enhanced depth |
| Implementation | Pure CSS in glass.py + icon mapping in page files | No new files, no backend changes |

## Icon Mapping

| Emoji | Lucide Icon | Usage |
|-------|-------------|-------|
| 🛡️ | `shield` | Sidebar nav, page heading |
| 📊 | `bar-chart-3` | Sidebar nav, card title |
| 📡 | `radio` | MQTT source, card title |
| 🔍 | `scan-eye` | Edge source icon |
| ☁️ | `cloud` | Cloud source icon, card title |
| 🌐 | `network` | Topology card title |

Tab labels (`📁`, `🧪`, `⚖️`, `🏗️`) become text-only — no icon replacement needed.

### Icon Delivery

- **`st.page_link`**: Use native `icon` parameter with Lucide name string
- **`st.metric`**: Use native `icon` parameter
- **HTML `<h3>` titles**: Inline SVG via `glass_icon(name, size)` helper function that fetches from Lucide CDN or uses cached SVG paths
- **MQTT log entries**: Inline SVG via same helper
- **Tab labels**: Text-only without icons (Streamlit tabs don't support inline HTML/SVG). The emoji is simply removed — the tab text alone is sufficient.

### Icon Delivery Method

The `glass_icon(name, size=18)` helper returns inline `<svg>` markup. We embed the SVG path data directly in `glass.py` for the ~10 icons we need — no CDN dependency, no JavaScript, works in Streamlit's `unsafe_allow_html` context.

No `<script>` tags needed.

## Liquid Glass CSS

### Current State (flat frosted)

```css
.glass-card {
    background: rgba(255,255,255, 0.04);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255, 0.08);
    border-radius: 16px;
}
```

### New Liquid Glass

**1. Enhanced backdrop-filter:**
```css
backdrop-filter: blur(24px) saturate(180%);
-webkit-backdrop-filter: blur(24px) saturate(180%);
```
`saturate(180%)` is key — it makes background colors bleed through with richness.

**2. Specular highlight via `::before`:**
```css
.glass-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg,
        transparent 0%,
        rgba(255,255,255,0.15) 20%,
        rgba(255,255,255,0.25) 50%,
        rgba(255,255,255,0.15) 80%,
        transparent 100%);
    border-radius: 16px 16px 0 0;
    pointer-events: none;
}
```

**3. Multi-layer box-shadows:**
```css
box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.08),   /* top inner glow */
    inset 0 -1px 0 rgba(0,0,0,0.1),          /* bottom inner shadow */
    0 8px 32px rgba(0,0,0,0.3),              /* outer depth */
    0 0 0 1px rgba(255,255,255,0.05);        /* edge definition */
```

**4. Gradient border:**
Replace solid `border` with gradient using `border-image` or wrapper approach:
```css
border: 1px solid transparent;
background-clip: padding-box;
/* Border gradient via outline or wrapper */
```
Practical approach: use a `::after` pseudo-element as the gradient border:
```css
.glass-card::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 16px;
    padding: 1px;
    background: linear-gradient(180deg,
        rgba(255,255,255,0.12) 0%,
        rgba(255,255,255,0.04) 100%);
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
}
```

**5. Glass tinting:**
```css
background: linear-gradient(135deg,
    rgba(0, 180, 255, 0.03),
    rgba(255,255,255, 0.06));
```

**6. Enhanced hover:**
```css
.glass-card:hover {
    transform: translateY(-2px) scale(1.005);
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,0.12),
        inset 0 -1px 0 rgba(0,0,0,0.15),
        0 12px 40px rgba(0,0,0,0.4),
        0 0 0 1px rgba(255,255,255,0.08);
}
```

### Applied To

All glass surfaces get the same treatment:
- `.glass-card` — main content cards
- `[data-testid="stMetric"]` — KPI cards
- `.stTabs [data-baseweb="tab-list"]` — tab bar
- Sidebar — enhanced with saturation boost
- Buttons — glass outline with inner glow

## Component Changes

### Sidebar
- Add Lucide `shield` icon to logo area
- `st.page_link` uses `icon="shield"` and `icon="bar-chart-3"`

### KPI Cards
- Add Lucide icons: `activity` (rounds), `shield-check` (detection), `zap` (attacks), etc.
- Liquid Glass background via CSS

### Glass Card Titles
- `<h3>📡 MQTT 通信日志</h3>` → `<h3>{glass_icon('radio')} MQTT 通信日志</h3>`

### MQTT Source Icons
- `{"device": "📡", "edge": "🔍", "cloud": "☁️"}` → `{"device": "radio", "edge": "scan-eye", "cloud": "cloud"}`
- Rendered as inline SVGs

### Tab Labels
- Current: `"📁 数据集分析"`, `"☁️ 云端模型"`, etc.
- New: `"数据集分析"`, `"云端模型"`, etc. (emoji stripped, text only)

### Correct/Incorrect Indicators
- `✓` / `✗` → Lucide `check` / `x` SVGs

## File Changes

| File | Changes |
|------|---------|
| `src/isox_iot/dashboard/glass.py` | New Liquid Glass CSS, add `glass_icon()` helper with embedded SVG paths, add Lucide icon SVG data, update color tokens if needed |
| `src/isox_iot/dashboard/app.py` | Replace all emoji strings with `glass_icon()` calls, update `src_icon` dict, update card title HTML |
| `src/isox_iot/dashboard/pages/1_📊_数据统计分析.py` | Replace all emoji strings with `glass_icon()` calls, update tab labels, update card title HTML |

No new files. No backend changes. Pure CSS + icon refactor.

## Out of Scope

- JavaScript-based glass effects (Streamlit doesn't support custom JS well)
- SVG light-refraction overlays (too much code per card)
- Plotly chart icon changes (Plotly has its own text system)
- New pages or features
