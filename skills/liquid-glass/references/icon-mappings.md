# Common Icon Mappings

Quick reference for replacing emoji icons with Lucide/Material Icons.

## Emoji → Lucide Icon Name

| Emoji | Lucide Name | Material Icon | Common Use |
|-------|-------------|---------------|------------|
| 🛡️ | `shield` | `:material/shield:` | Security, defense |
| 📊 | `bar-chart-3` | `:material/bar_chart:` | Statistics, analytics |
| 📡 | `radio` | `:material/cell_tower:` | MQTT, communication, IoT |
| 🔍 | `scan-eye` | `:material/search:` | Edge detection, scanning |
| ☁️ | `cloud` | `:material/cloud:` | Cloud services |
| 🌐 | `network` | `:material/device_hub:` | Network, topology |
| 📁 | (strip emoji) | `:material/folder_open:` | Files, datasets |
| 🧪 | (strip emoji) | `:material/science:` | Testing, experiments |
| ⚖️ | (strip emoji) | `:material/balance:` | Comparison |
| 🏗️ | (strip emoji) | `:material/construction:` | Architecture |
| ✓ | `check` | `:material/check:` | Correct, success |
| ✗ | `x` | `:material/close:` | Incorrect, failure |
| ⚡ | `zap` | `:material/bolt:` | Speed, performance |
| 🏠 | (strip emoji) | `:material/home:` | Home, dashboard |
| ⚙️ | (strip emoji) | `:material/settings:` | Configuration |
| 📈 | `trending-up` | `:material/trending_up:` | Growth, metrics |
| 🔔 | `bell` | `:material/notifications:` | Alerts, notifications |
| 🔄 | `refresh-cw` | `:material/refresh:` | Sync, refresh |
| 🗑️ | `trash-2` | `:material/delete:` | Delete, remove |
| ✏️ | `pencil` | `:material/edit:` | Edit, modify |

## When to Use Which

**Material Icons** (`:material/...:`) — for Streamlit native widgets:
- `st.page_link(icon=...)`
- `st.button(icon=...)`
- `st.metric(icon=...)`

**Lucide SVGs** (`glass_icon()`) — for HTML content:
- `<h3>` titles in glass cards
- Inline text with icons
- Log entries
- Sidebar logo

**Strip emoji** — for `st.tabs()` labels (no icon support)
