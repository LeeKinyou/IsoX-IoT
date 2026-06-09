# Dashboard Glassmorphism Redesign

**Date:** 2026-06-08
**Scope:** Main dashboard (app.py) + Statistics analysis page (pages/1_📊_数据统计分析.py)

## Goal

Transform the IsoX-IoT dashboard from flat dark panels to Apple-style minimalist design with dark glassmorphism (frosted glass) aesthetic, including sidebar navigation, card-based layout, and micro-interactions.

## Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Color scheme | Dark glassmorphism | Tech/monitoring feel, suits dashboard use case |
| Layout | Redesign with card grid | Better information hierarchy |
| Navigation | Sidebar | macOS Settings-like, supports multi-page |
| Glassmorphism | Pure CSS with backdrop-filter | Full control over frosted glass effect |
| Micro-interactions | Hover lift + shadow | Adds depth without distraction |
| Scope | Both pages | Consistent visual language |

## Color Tokens

```
--bg-gradient-start: #0a0a1a
--bg-gradient-end: #0d1b2a
--glass-bg: rgba(255, 255, 255, 0.04)
--glass-border: rgba(255, 255, 255, 0.08)
--glass-hover: rgba(255, 255, 255, 0.08)
--primary: #00d4ff
--success: #00e676
--danger: #ff1744
--warning: #ff9100
--text: #e8e8e8
--text-dim: #8899aa
--radius: 16px
--blur: 20px
```

## Layout: Main Page (app.py)

```
Sidebar (240px, glass)     Main Content
┌──────────────────┐  ┌─────────────────────────────┐
│  LOGO            │  │  Header: Title + Controls    │
│  IsoX-IoT        │  ├─────────────────────────────┤
│                  │  │  KPI Row (6 glass cards)     │
│  ──────────────  │  ├─────────────────────────────┤
│  ● 态势感知      │  │  Sankey Flow (glass card)    │
│    数据分析       │  ├─────────────────────────────┤
│                  │  │  3-Column Grid:              │
│                  │  │  ┌────────┐┌────────┐┌─────┐│
│                  │  │  │MQTT Log ││Topology││Cloud││
│                  │  │  └────────┘└────────┘└─────┘│
│                  │  ├─────────────────────────────┤
│                  │  │  Stats Trend (glass card)    │
└──────────────────┘  └─────────────────────────────┘
```

- Remove Streamlit tabs, use card grid instead
- Each section is a glass card with `backdrop-filter: blur(20px)`
- KPI cards: compact, icon + value + label
- MQTT log: scrollable glass card with max-height
- Topology + Cloud results + Layer stats: 3-column grid

## Layout: Statistics Page

```
Sidebar (shared)           Main Content
┌──────────────────┐  ┌─────────────────────────────┐
│  (same as main)   │  │  Header                     │
│                  │  ├─────────────────────────────┤
│                  │  │  Tab Bar (glass style)       │
│                  │  ├─────────────────────────────┤
│                  │  │  Content Area                │
│                  │  │  (each chart in glass card)  │
│                  │  │  ┌──────────┐┌──────────┐   │
│                  │  │  │ Chart 1   ││ Chart 2   │   │
│                  │  │  └──────────┘└──────────┘   │
└──────────────────┘  └─────────────────────────────┘
```

- Keep tabs but restyle as glass tabs
- Each chart wrapped in individual glass card
- Two-column grid for related charts (bar+pie, PCA+t-SNE)
- Plotly charts: transparent paper_bgcolor

## Micro-interactions

- Glass cards: `transition: transform 0.2s, box-shadow 0.2s`
- Card hover: `translateY(-2px)` + `box-shadow: 0 8px 32px rgba(0,0,0,0.3)`
- Buttons: background brightness increase on hover
- Tab indicator: sliding underline transition

## CSS Implementation

All glassmorphism via `st.markdown` with `<style>` block:
- `.glass-card` class for all content containers
- CSS variables for consistent theming
- Override Streamlit's default metric/tab/container styles
- Sidebar: `st.sidebar` with custom glass background

## Plotly Integration

All charts:
- `paper_bgcolor="rgba(0,0,0,0)"` (transparent, shows glass behind)
- `plot_bgcolor="rgba(0,0,0,0.1)"`
- Grid lines: `rgba(255,255,255,0.05)`
- Font colors match theme

## File Changes

| File | Action |
|------|--------|
| `src/isox_iot/dashboard/app.py` | Rewrite with glassmorphism CSS + new layout |
| `src/isox_iot/dashboard/pages/1_📊_数据统计分析.py` | Rewrite with glassmorphism CSS + new layout |

No new files. No backend changes. Pure frontend refactor.
