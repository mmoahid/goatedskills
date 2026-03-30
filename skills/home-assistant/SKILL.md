---
name: home-assistant
description: >
  Control and query Home Assistant — lights, switches, thermostats, sensors, automations,
  scenes, and scripts. Use when the user asks to control smart home devices, check sensor
  readings, run automations, list entities, or interact with any HA entity. Also use when
  the user says "turn on/off the lights", "set the thermostat", "check if garage is open",
  "run the morning automation", "what's the temperature", or "is anyone home". Supports
  the native HA MCP server (primary) and REST API helper scripts (fallback).
  Config: ~/.openclaw/workspace/integrations/home-assistant/config.json.
  For mcporter setup snippet see integrations/home-assistant/mcporter-snippet.json.
metadata:
  author: podhi
  version: 1.0.0
related_skills: [browser-automation, mcp-builder]
---

# Home Assistant

Control your smart home via Home Assistant.

**Two modes** — the skill uses whichever is configured:

| Mode | When to use | How |
|------|-------------|-----|
| **MCP Server** (preferred) | HA 2025.2+ with MCP Server integration enabled | `mcporter call homeassistant ...` — 97 native tools |
| **REST Scripts** (fallback) | No MCP, or quick debugging | Bash scripts via `curl` + `jq` |

---

## Setup

### 1. Get a Long-Lived Access Token

1. Open your Home Assistant instance
2. Profile icon → **Security** tab
3. Under **Long-Lived Access Tokens** → create a new token
4. Copy it (you won't see it again)

### 2. Save Config

Edit `~/.openclaw/workspace/integrations/home-assistant/config.json`:

```json
{
  "ha_url": "http://homeassistant.local:8123",
  "ha_token": "YOUR_LONG_LIVED_ACCESS_TOKEN_HERE",
  "verify_ssl": false
}
```

Use your real HA URL — local LAN, Tailscale, Nabu Casa cloud, etc.

### 3a. (Preferred) Register Native MCP Server in mcporter

HA 2025.2+ ships a built-in MCP server at `/api/mcp`. Enable it first:

> HA → Settings → Devices & Services → Add Integration → **Model Context Protocol Server**

Then add to `/home/podhi/.mcporter/mcporter.json` under `mcpServers`:

```json
"homeassistant": {
  "description": "Home Assistant MCP — control entities via HA Assist API",
  "baseUrl": "http://homeassistant.local:8123/api/mcp",
  "headers": {
    "Authorization": "Bearer YOUR_LONG_LIVED_ACCESS_TOKEN_HERE"
  }
}
```

See `~/.openclaw/workspace/integrations/home-assistant/mcporter-snippet.json` for a ready-to-copy template.

Verify with: `mcporter list homeassistant`

### 3b. (Fallback) Test REST Scripts

```bash
bash ~/.openclaw/workspace/scripts/home-assistant/status.sh
```

---

## Using the MCP Server (Preferred)

Once registered in mcporter, use natural language — the agent calls HA tools directly.

**Example prompts:**
- "Turn on the living room lights"
- "Set the thermostat to 22°C"
- "List all motion sensors and their states"
- "Create an automation that turns on the porch light at sunset"
- "What's the temperature in the bedroom?"
- "Add a weather card to my Lovelace dashboard"

### Key MCP Tool Categories

| Category | Tools |
|----------|-------|
| Search | `ha_search_entities`, `ha_get_overview`, `ha_get_state` |
| Control | `ha_call_service`, `ha_bulk_control`, `ha_list_services` |
| Automations | `ha_config_get_automation`, `ha_config_set_automation` |
| Scripts | `ha_config_get_script`, `ha_config_set_script` |
| Dashboards | `ha_config_get_dashboard`, `ha_config_set_dashboard` |
| System | `ha_get_system_info`, `ha_check_config`, `ha_restart` |

Full tool list: https://github.com/homeassistant-ai/ha-mcp

---

## Using REST Scripts (Fallback)

### Check Connection + List Entities

```bash
bash scripts/home-assistant/status.sh
# Lists all entities grouped by domain

bash scripts/home-assistant/status.sh light
# Filters to light entities only
```

### Query Entity State

```bash
bash scripts/home-assistant/query.sh light.living_room
# Returns state + all attributes

bash scripts/home-assistant/query.sh sensor.bedroom_temperature climate.main_thermostat
# Multiple entities in one call
```

### Control Entities

```bash
# Basic on/off/toggle
bash scripts/home-assistant/control.sh on  light.living_room
bash scripts/home-assistant/control.sh off switch.garage_door
bash scripts/home-assistant/control.sh toggle light.kitchen

# Lights — brightness (0–255) and color temperature (mireds)
bash scripts/home-assistant/control.sh brightness light.living_room 180
bash scripts/home-assistant/control.sh color_temp light.living_room 300

# Climate
bash scripts/home-assistant/control.sh temperature climate.main_thermostat 22
bash scripts/home-assistant/control.sh hvac_mode   climate.main_thermostat heat

# Automations, scenes, scripts
bash scripts/home-assistant/control.sh trigger automation.good_morning
bash scripts/home-assistant/control.sh scene  scene.movie_mode

# Escape hatch — any service call
bash scripts/home-assistant/control.sh service light/turn_on '{"entity_id":"light.living_room","brightness":200,"color_temp":350}'
```

---

## Common Entity Domains

| Domain | Example ID | Common Actions |
|--------|-----------|----------------|
| `light` | `light.living_room` | on, off, toggle, brightness, color_temp |
| `switch` | `switch.garage_door` | on, off, toggle |
| `climate` | `climate.thermostat` | temperature, hvac_mode |
| `sensor` | `sensor.bedroom_temp` | query only (read-only) |
| `binary_sensor` | `binary_sensor.front_door` | query only |
| `automation` | `automation.good_morning` | trigger, on, off |
| `scene` | `scene.movie_mode` | turn_on |
| `script` | `script.evening_routine` | turn_on |
| `cover` | `cover.garage` | on (open), off (close) |
| `media_player` | `media_player.living_room_tv` | on, off, service |

---

## Examples

### Scenario: Check all lights before bed
```bash
bash scripts/home-assistant/status.sh light | grep ' on'
# Shows only lights that are currently on
```

### Scenario: Morning routine
```bash
bash scripts/home-assistant/control.sh trigger automation.good_morning
```

### Scenario: Create vacation mode automation (via MCP)
"Create an automation called Vacation Mode that randomly turns lights on and off between 7pm and 11pm"

### Scenario: Get all sensor readings
```bash
bash scripts/home-assistant/status.sh sensor
```

---

## Troubleshooting

### `curl: Connection refused` / `Failed to connect`
- **Cause:** HA unreachable at the configured URL
- **Fix:** Verify `ha_url` in config.json; confirm HA is running; try `ping homeassistant.local`

### `401 Unauthorized`
- **Cause:** Token is wrong, expired, or pasted with whitespace
- **Fix:** Generate a fresh long-lived token from HA Profile → Security; update config.json

### `404 Not Found` on entity
- **Cause:** Entity ID doesn't exist or is misspelled
- **Fix:** Run `status.sh` to list all entity IDs; entity IDs are case-sensitive

### SSL errors (`certificate verify failed`)
- **Cause:** Self-signed cert on local HA instance
- **Fix:** Set `"verify_ssl": false` in config.json — scripts use `curl -k` automatically

### MCP server not connecting
- **Cause:** HA MCP Server integration not enabled, or HA version < 2025.2
- **Fix:** HA → Settings → Devices & Services → Add Integration → "Model Context Protocol Server"
- **Alt:** Fall back to REST scripts

### mcporter shows no tools for homeassistant
- **Cause:** baseUrl or Authorization header incorrect in mcporter.json
- **Fix:** Test directly: `curl -H "Authorization: Bearer <token>" http://<ha_url>/api/` — should return version info

---

## Related Skills
- **mcporter**: Configuring and managing MCP servers including HA
- **browser-automation**: Logging into HA web UI programmatically
