---
name: browser-automation
description: >
  Use when the task involves browser automation with Playwright or Chromium,
  including login flows, scraping, session profiles, anti-bot handling, and
  repeatable browser recipes. Also use when the user says "open a browser,"
  "scrape this site," "automate this page," or "log into this service."
metadata:
  author: community
  version: 1.1.0
related_skills: [playwright-testing, browse-qa, live-env-playwright, webapp-testing, course-certification-pipeline]
routing:
  domain_keywords:
    - browser
    - automate
    - scrape
    - crawl
    - navigate
    - click
    - fill
    - submit
    - login
    - form
    - page
    - element
  intent_patterns:
    - "(?:automate|scrape|crawl|navigate)\\s+(?:the\\s+)?(?:browser|page|site|web)"
    - "(?:log\\s*in|fill|submit|click|interact)\\s+(?:on\\s+|with\\s+)?(?:the\\s+)?"
  lane: codex-worker
  task_type: browser-automation
---

# 🌐 Browser Automation Skill

> **THE definitive reference** for all browser automation within OpenClaw. Covers setup, profiles, agent tool usage, login patterns, anti-bot bypass, and ready-to-use recipes.

---

## Table of Contents

1. [Configuration & Setup](#1-configuration--setup)
2. [Browser Profiles](#2-browser-profiles)
3. [CLI Commands](#3-cli-commands)
4. [Agent Tool Reference](#4-agent-tool-reference)
5. [Playwright Requirement](#5-playwright-requirement)
6. [Login Best Practices](#6-login-best-practices)
7. [Anti-Bot Bypass](#7-anti-bot-bypass)
8. [Common Patterns & Recipes](#8-common-patterns--recipes)
9. [Linux Troubleshooting](#9-linux-troubleshooting)
10. [Podhi-Specific Config](#10-podhi-specific-config)

---

## 1. Configuration & Setup

Config lives at `~/.openclaw/openclaw.json` under the `browser` key.

```json
{
  "browser": {
    "enabled": true,
    "executablePath": "/home/podhi/.local/bin/chromium",
    "headless": false,
    "noSandbox": true,
    "defaultProfile": "openclaw",
    "profiles": {
      "openclaw": {
        "cdpPort": 18800,
        "color": "#FF4500"
      }
    }
  }
}
```

| Key | Description |
|-----|-------------|
| `enabled` | Master switch — set `true` to enable browser features |
| `executablePath` | Path to Chrome/Chromium binary. Leave unset for auto-detect |
| `headless` | `false` = visible window (recommended). `true` = headless (more detectable) |
| `noSandbox` | **Required `true` on most Linux** — bypasses Chrome sandbox restrictions |
| `defaultProfile` | Profile used when no profile is specified |
| `profiles` | Map of named profiles with their CDP ports and UI colors |

> ⚠️ **On Linux**: Always set `noSandbox: true`. Without it, Chrome will fail to launch.

> ⚠️ **Avoid Snap Chromium**: Snap-packaged Chromium has filesystem sandbox issues that break CDP. Use Chrome `.deb` or a custom Chromium binary.

---

## 2. Browser Profiles

OpenClaw supports multiple named browser profiles, each with its own isolated user data directory and CDP port.

### Built-in Profiles

#### `openclaw` — Managed Isolated Browser ✅ (Recommended)
- **What it is**: Agent-controlled, sandboxed Chromium instance
- **User data dir**: `~/.openclaw/browser/openclaw/user-data`
- **CDP port**: 18800 (configurable)
- **Best for**: All agent-driven automation tasks
- **Advantage**: Cookies and sessions persist across restarts; no Chrome extension needed

#### `chrome` — Extension Relay to System Browser
- **What it is**: Bridges the agent to the user's existing Chrome/Chromium via the OpenClaw Browser Relay extension
- **How it works**: User installs the extension, clicks the relay toolbar button on a tab (badge turns ON), agent attaches to that tab
- **Best for**: When the user wants the agent to control their normal browser session
- **Limitation**: Requires an active attached tab. If no tab connected → switch to `openclaw`

### Custom Profiles

Add any named profile with a unique CDP port:

```json
"profiles": {
  "openclaw": { "cdpPort": 18800, "color": "#FF4500" },
  "research": { "cdpPort": 18801, "color": "#4287f5" },
  "social":   { "cdpPort": 18802, "color": "#42f56f" }
}
```

Each profile gets its own isolated user data at `~/.openclaw/browser/<profileName>/user-data`.

---

## 3. CLI Commands

Use these from the terminal or via `exec` tool calls.

```bash
# Profile lifecycle
openclaw browser --browser-profile openclaw status
openclaw browser --browser-profile openclaw start
openclaw browser --browser-profile openclaw stop

# Navigation & interaction
openclaw browser open <url>
openclaw browser tabs
openclaw browser snapshot
openclaw browser screenshot
```

---

## 4. Agent Tool Reference

All `browser()` tool calls accept a `profile` parameter (defaults to `defaultProfile` in config).

### Lifecycle

```python
# Start the browser
browser(action="start", profile="openclaw")

# Stop the browser
browser(action="stop", profile="openclaw")

# Check status
browser(action="status", profile="openclaw")

# List open tabs
browser(action="tabs", profile="openclaw")
```

### Navigation

```python
# Navigate to a URL
browser(action="navigate", profile="openclaw", targetUrl="https://example.com")

# Open URL in a new tab
browser(action="open", profile="openclaw", targetUrl="https://example.com")
```

### Inspection

```python
# Full DOM snapshot with element refs (for clicking/typing)
browser(action="snapshot", profile="openclaw")

# Compact snapshot (less verbose, good for reading page structure)
browser(action="snapshot", profile="openclaw", compact=True)

# ARIA snapshot (stable refs across calls — use refs="aria")
browser(action="snapshot", profile="openclaw", refs="aria")

# Screenshot
browser(action="screenshot", profile="openclaw", type="png")

# Check browser console logs
browser(action="console", profile="openclaw")
```

### Interaction via `act`

All user interactions go through `browser(action="act", request={...})`.

```python
# Click an element
browser(action="act", profile="openclaw", request={"kind": "click", "ref": "e5"})

# Type text into a field
browser(action="act", profile="openclaw", request={"kind": "type", "ref": "e10", "text": "hello world"})

# Fill a field (clears first, then types — more reliable than type)
browser(action="act", profile="openclaw", request={"kind": "fill", "ref": "e10", "text": "hello world"})

# Press a key
browser(action="act", profile="openclaw", request={"kind": "press", "ref": "e10", "key": "Enter"})

# Hover over element
browser(action="act", profile="openclaw", request={"kind": "hover", "ref": "e5"})

# Select dropdown option
browser(action="act", profile="openclaw", request={"kind": "select", "ref": "e12", "values": ["option1"]})

# Run arbitrary JavaScript
browser(action="act", profile="openclaw", request={"kind": "evaluate", "fn": "() => document.title"})

# Wait for text to disappear (e.g., loading spinner)
browser(action="act", profile="openclaw", request={"kind": "wait", "textGone": "Loading..."})

# Close a tab
browser(action="act", profile="openclaw", request={"kind": "close", "targetId": "ABC123"})
```

### Refs: Role-based vs ARIA

| Ref Type | How to use | Stability |
|----------|-----------|-----------|
| `refs="role"` (default) | `e5`, `e10`, etc. — assigned per snapshot | Per-snapshot only |
| `refs="aria"` | Playwright aria-ref IDs — stable across calls | More stable across calls |

**Best practice**: Use `refs="aria"` when you need to reference the same element across multiple tool calls.

---

## 5. Playwright Requirement

Some browser actions require the full `playwright` npm package (not just `playwright-core`):

| Feature | Requires Playwright |
|---------|-------------------|
| `navigate` | ✅ Yes |
| `act` (click, type, fill, etc.) | ✅ Yes |
| AI-powered snapshot | ✅ Yes |
| PDF generation | ✅ Yes |
| Element-level screenshots | ✅ Yes |
| ARIA snapshot | ❌ No |
| Basic full-page screenshot | ❌ No |

### Install Playwright

```bash
npm install -g playwright
npx playwright install chromium
```

> ⚠️ Install the **full** `playwright` package globally, not just `playwright-core`.

---

## 6. Login Best Practices

### ⚠️ CRITICAL: Prefer Manual Login

**Do NOT automate Google OAuth, GitHub OAuth, or similar SSO flows.** These trigger:
- Anti-bot detection (Cloudflare, Arkose)
- Rate limits and IP bans (Clerk: ~15-30 min IP cooldown)
- Account locks or security challenges

**The Golden Flow:**

```
1. browser(action="start", profile="openclaw")
2. browser(action="navigate", targetUrl="https://service.com/login")
3. → Tell AR/Mo: "Browser is open at the login page. Please log in manually."
4. → Human logs in
5. Verify login by snapshot (look for profile avatar, account name, dashboard elements)
6. ✅ Cookies persist — agent can use the site from now on
```

### Session Persistence

OpenClaw's managed browser stores everything in the user data dir:

| Persisted Data | Location |
|----------------|----------|
| Cookies | `~/.openclaw/browser/openclaw/user-data/Default/Cookies` |
| localStorage | Inside the profile's LevelDB |
| sessionStorage | Survives tab close but not profile restart |
| IndexedDB | Inside the profile's IndexedDB dir |

**Typical session lifetimes:**
- Most sites: weeks to months
- Clerk-based apps (e.g., Higgsfield): ~30 days
- Google: 2 weeks without activity, months with regular use

### Checking Login Status

After starting the browser, navigate to the site and snapshot. Look for:
- Avatar / profile picture element
- Username or display name
- Dashboard or "My Account" link
- Absence of "Sign In" or "Log In" buttons

```python
browser(action="navigate", targetUrl="https://service.com/dashboard")
browser(action="snapshot", compact=True)
# If you see login form → not logged in
# If you see dashboard content → logged in ✅
```

### If Automated Login Is Unavoidable

Use **email + password forms**, not OAuth popups.

```
1. Handle cookie banners first (see recipe below)
2. Navigate to /login
3. Fill email field (kind: "fill")
4. Fill password field (kind: "fill")
5. Click submit
6. Wait for navigation or success indicator
7. Check for CAPTCHA or rate-limit messages before proceeding
```

**Rate limit recovery (Clerk):**
- Wait 15-30 minutes (IP-based cooldown)
- Do NOT retry immediately — it extends the cooldown
- Consider switching IP or waiting longer

---

## 7. Anti-Bot Bypass

### What Anti-Bot Systems Detect

#### Passive Detection (HTTP-level)
| Signal | What bots leak |
|--------|----------------|
| HTTP headers | Missing `Accept-Language`, weird `User-Agent` |
| IP reputation | Datacenter IPs, known VPN/proxy ranges |
| Request rate | Too many requests too fast, perfect intervals |
| TLS fingerprint | JA3/JA4 hash differs in headless Chrome |

#### Active Detection (JavaScript challenges)
| Signal | What bots leak |
|--------|----------------|
| `navigator.webdriver` | `true` in automated Chromium |
| User-Agent string | `HeadlessChrome` substring |
| WebRTC leaks | Real IP revealed behind proxy |
| Canvas fingerprint | Automated browsers render differently |
| Mouse patterns | Straight lines, inhuman speed |
| Timing patterns | Too consistent, zero jitter |
| JS environment | Missing plugins, wrong property order |
| Hardware specs | Reported hardware doesn't match profile |

### Mitigation Strategies

#### ✅ Already Handled by OpenClaw
1. **Real Chrome, not headless** — `headless: false` in config (critical!)
2. **Real user data dir** — persistent cookies, real browsing history
3. **noSandbox** — required for Linux, doesn't affect detection

#### ✅ Do These in Your Automation
4. **Human-like delays** — add 1-3 second pauses between actions
5. **Don't loop endpoints** — don't hit the same URL 50 times in a row
6. **Handle cookie banners first** — clear overlays before interacting
7. **Let humans do OAuth** — ride the cookies after one manual login
8. **Respect rate limits** — if blocked, wait 15-30 min, don't retry immediately

#### 🔧 Advanced Tools (for stubborn sites)
| Tool | Language | What it does |
|------|----------|--------------|
| `puppeteer-extra-plugin-stealth` | Node.js | Patches `navigator.webdriver`, UA, etc. |
| `playwright-extra` + stealth | Node.js | Same for Playwright |
| `nodriver` (Python) | Python | Undetectable Chrome automation |

> **OpenClaw's managed browser is already significantly better than raw headless Chrome.** In most cases, `headless: false` + real user profile is enough.

### Human-Like Delay Snippet

```javascript
// In evaluate action — use when you need JS-level delays
() => new Promise(resolve => setTimeout(resolve, Math.random() * 2000 + 1000))
```

Or use `wait` kind:

```python
browser(action="act", request={"kind": "wait", "timeMs": 2000})
```

---

## 8. Common Patterns & Recipes

### Pattern 1: Navigate → Snapshot → Click

The bread-and-butter of browser automation.

```python
# 1. Navigate
browser(action="navigate", targetUrl="https://example.com")

# 2. Snapshot to see the DOM and grab refs
browser(action="snapshot", compact=True)
# → Read the output, find the ref for the element you want (e.g., "e7")

# 3. Click it
browser(action="act", request={"kind": "click", "ref": "e7"})
```

### Pattern 2: Fill and Submit a Form

```python
# Click the email field
browser(action="act", request={"kind": "click", "ref": "e5"})

# Fill email (fill clears the field first)
browser(action="act", request={"kind": "fill", "ref": "e5", "text": "user@example.com"})

# Fill password
browser(action="act", request={"kind": "fill", "ref": "e8", "text": "mypassword"})

# Submit
browser(action="act", request={"kind": "click", "ref": "e12"})

# Wait for redirect
browser(action="act", request={"kind": "wait", "textGone": "Sign In"})
```

### Pattern 3: Remove Cookie Banners / Overlays

Run this before interacting with any site that has a cookie consent popup:

```python
browser(action="act", request={
  "kind": "evaluate",
  "fn": """() => {
    document.querySelectorAll(
      '[id*=cookie],[class*=cookie],[class*=consent],[id*=gdpr],[class*=gdpr],[id*=banner],[class*=banner]'
    ).forEach(el => el.remove());
    return 'cleared';
  }"""
})
```

### Pattern 4: Wait for Dynamic Content

```python
# Wait until a loading spinner disappears
browser(action="act", request={"kind": "wait", "textGone": "Loading..."})

# Wait until specific text appears
browser(action="act", request={"kind": "wait", "text": "Welcome back"})

# Wait a fixed time (ms)
browser(action="act", request={"kind": "wait", "timeMs": 2500})
```

### Pattern 5: Screenshot for Verification

Use after taking actions to verify the result visually.

```python
browser(action="screenshot", type="png")
```

### Pattern 6: Extract Text / Data via JavaScript

```python
result = browser(action="act", request={
  "kind": "evaluate",
  "fn": "() => document.querySelector('h1').innerText"
})
```

### Pattern 7: Scroll to Bottom (for infinite scroll pages)

```python
browser(action="act", request={
  "kind": "evaluate",
  "fn": """() => {
    window.scrollTo(0, document.body.scrollHeight);
    return 'scrolled';
  }"""
})
```

### Pattern 8: Handle Dialog/Alert

```python
# Accept a dialog
browser(action="dialog", accept=True)

# Dismiss a dialog
browser(action="dialog", accept=False)
```

### Pattern 9: Upload a File

```python
browser(action="upload", selector="input[type=file]", paths=["/path/to/file.pdf"])
```

### Pattern 10: Check Login Status Before Proceeding

```python
browser(action="navigate", targetUrl="https://service.com/dashboard")
snap = browser(action="snapshot", compact=True)
# Check snap output:
# - Contains "Sign In" or "Login" → NOT logged in
# - Contains dashboard/profile elements → ✅ logged in
```

---

## 9. Linux Troubleshooting

### "Failed to start Chrome CDP on port 18800"
- **Cause**: Wrong `executablePath` or binary not found
- **Fix**: Verify path: `ls -la /home/podhi/.local/bin/chromium`
- **Fix**: Try auto-detect by removing `executablePath` from config
- **Fix**: Install Chrome via `.deb`: `wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb && sudo dpkg -i google-chrome-stable_current_amd64.deb`

### "Chrome extension relay running but no tab connected"
- **Cause**: Using `profile="chrome"` without an attached Chrome tab
- **Fix**: Switch to `profile="openclaw"` (no extension needed)
- **Fix**: If you want `chrome` profile → install the OpenClaw Browser Relay extension, navigate to a tab, click the toolbar button (badge ON)

### Snap Chromium doesn't work
- **Cause**: Snap's filesystem sandbox blocks CDP communication
- **Fix**: Remove snap chromium: `sudo snap remove chromium`
- **Fix**: Install Chrome stable `.deb` (see above) or use custom binary

### "NoSandbox required" / Chrome crashes immediately
- **Cause**: Linux kernel security settings block Chrome's sandbox
- **Fix**: Set `"noSandbox": true` in `openclaw.json` under `browser`

### Playwright actions fail (navigate, act, etc.)
- **Cause**: Only `playwright-core` installed, not full `playwright`
- **Fix**:
  ```bash
  npm install -g playwright
  npx playwright install chromium
  ```

### Port already in use
- **Cause**: Previous Chrome process didn't exit cleanly
- **Fix**:
  ```bash
  openclaw browser --browser-profile openclaw stop
  # If that fails:
  fuser -k 18800/tcp
  # Then restart:
  openclaw browser --browser-profile openclaw start
  ```

### Browser opens but pages are blank / SSL errors
- **Cause**: Clock skew, or missing CA certs
- **Fix**: Check system time: `date`
- **Fix**: Update CA certs: `sudo update-ca-certificates`

---

## 10. Podhi-Specific Config

> Reference section for Podhi's specific setup on Pop!_OS. Update as things change.

### Current Environment

| Setting | Value |
|---------|-------|
| OS | Pop!_OS Linux (kernel 6.x) |
| Browser binary | `/home/podhi/.local/bin/chromium` |
| Browser version | Chrome for Testing v145.0.7632.6 |
| Profile | `openclaw` |
| CDP port | 18800 |
| User data dir | `~/.openclaw/browser/openclaw/user-data` |
| Gateway | `http://127.0.0.1:18791/` |
| Config flags | `noSandbox: true`, `headless: false`, `defaultProfile: "openclaw"` |

### Active `openclaw.json` Browser Block

```json
{
  "browser": {
    "enabled": true,
    "executablePath": "/home/podhi/.local/bin/chromium",
    "headless": false,
    "noSandbox": true,
    "defaultProfile": "openclaw",
    "profiles": {
      "openclaw": {
        "cdpPort": 18800,
        "color": "#FF4500"
      }
    }
  }
}
```

### Logged-In Services

> Update this list whenever a new service is logged into via the browser profile.

| Service | Account | Auth Method | Status | Notes |
|---------|---------|-------------|--------|-------|
| X / Twitter | @openpodhi | Email+Password | ✅ Active | |
| Higgsfield AI | (Clerk/email) | Manual login | ✅ Active | Clerk session, ~30 day expiry |

### Workflow for New Service Login

```
1. browser(action="start", profile="openclaw")
2. browser(action="navigate", targetUrl="https://service.com/login")
3. Tell AR: "Browser is open at login. Please log in manually — I'll take over once you're in."
4. Wait for AR confirmation
5. browser(action="snapshot", compact=True) → verify logged-in state
6. Add service to the Logged-In Services table above ↑
```

---

## Quick Reference Card

```
START:      browser(action="start", profile="openclaw")
NAVIGATE:   browser(action="navigate", targetUrl="https://...")
SNAPSHOT:   browser(action="snapshot", compact=True)
CLICK:      browser(action="act", request={"kind":"click","ref":"eN"})
FILL:       browser(action="act", request={"kind":"fill","ref":"eN","text":"..."})
PRESS:      browser(action="act", request={"kind":"press","ref":"eN","key":"Enter"})
WAIT:       browser(action="act", request={"kind":"wait","textGone":"Loading..."})
EVALUATE:   browser(action="act", request={"kind":"evaluate","fn":"() => ..."})
SCREENSHOT: browser(action="screenshot", type="png")
STOP:       browser(action="stop", profile="openclaw")
```

---

## Notes & Lessons Learned

- **Snapshot first, act second** — never try to guess refs; always snapshot before clicking
- **`fill` > `type`** — `fill` clears the field before typing; `type` appends
- **Cookie banners are traps** — clear them via JS evaluate before ANY interaction on new sites
- **OAuth = manual** — never automate Google/GitHub OAuth; one manual login + cookie persistence is far more reliable
- **Take screenshots after sensitive actions** — they're cheap and invaluable for debugging
- **Clerk rate limits are IP-based** — waiting on a different network is the only real fix
- **ARIA refs are stickier** — use `refs="aria"` for multi-step flows where refs need to survive across snapshot calls
- **`headless: false` is not optional** — on most modern anti-bot setups, headless is detected and blocked

---

*Last updated: 2026-02-21 | Maintained by: Podhi agent*
