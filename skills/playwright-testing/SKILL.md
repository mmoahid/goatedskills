---
name: playwright-testing
description: Test any web tool, dashboard, or page we build using Playwright MCP via mcporter. Use when verifying UI, API endpoints, screenshots, form flows, or end-to-end behavior after building or modifying a web app.
related_skills: [live-env-playwright, webapp-testing, browse-qa, browser-automation, qa-regression]
---

# Playwright Testing (via MCP)

Use `mcporter call playwright.*` to test web tools after building them. No standalone test runner needed — Playwright MCP is always available.

## When to Use
- After building/modifying any web UI (Mission Control, dashboards, landing pages)
- After adding API routes
- Before marking any web-facing phase as "done"
- When AR or Mo asks to "test this" or "verify this works"

## Available Profiles
- `playwright` — standard local Chromium (default, use this)
- `playwright_ext` — extension mode
- `playwright_profile` — persistent profile + unrestricted file access

## Core Commands

### Navigate & Inspect
```bash
mcporter call playwright.browser_navigate url=http://localhost:4000
mcporter call playwright.browser_snapshot                          # DOM tree
mcporter call playwright.browser_take_screenshot type=png filename=/tmp/test.png
mcporter call playwright.browser_take_screenshot type=png fullPage=true filename=/tmp/full.png
```

### Interact
```bash
mcporter call playwright.browser_click ref=e12                    # click element by ref
mcporter call playwright.browser_type ref=e31 text="hello"        # type into input
mcporter call playwright.browser_fill_form fields='[{"ref":"e31","value":"test"}]'
mcporter call playwright.browser_press_key key=Enter
mcporter call playwright.browser_select_option ref=e5 values='["option1"]'
```

### Evaluate & Assert
```bash
mcporter call playwright.browser_evaluate function="() => document.title"
mcporter call playwright.browser_evaluate function="() => fetch('/api/status').then(r => r.json())"
mcporter call playwright.browser_console_messages level=error      # check for JS errors
mcporter call playwright.browser_network_requests includeStatic=false  # check API calls
```

### Run Custom Playwright Code
```bash
mcporter call playwright.browser_run_code code="async (page) => {
  await page.goto('http://localhost:4000');
  const title = await page.title();
  const status = await page.evaluate(() => fetch('/api/openclaw/status').then(r=>r.json()));
  return { title, connected: status.connected };
}"
```

### Tabs & Cleanup
```bash
mcporter call playwright.browser_tabs action=list
mcporter call playwright.browser_tabs action=new
mcporter call playwright.browser_close
```

## Standard Test Flow (after building something)

1. **Navigate** to the page/endpoint
2. **Snapshot** to verify DOM structure rendered correctly
3. **Screenshot** for visual proof
4. **Check console** for JS errors (`browser_console_messages level=error`)
5. **Check network** for failed requests (`browser_network_requests`)
6. **Evaluate** key assertions (API responses, DOM content)
7. **Interact** if testing forms/buttons (click, type, fill)
8. **Screenshot again** after interaction to verify state change

## Integration Rules
- **Always test after building web UI** — don't mark a phase done without at least a navigate + snapshot + screenshot
- **Save screenshots** to `/tmp/` with descriptive names for proof
- **Report failures** with console errors + network requests + screenshot
- **Use `browser_run_code`** for complex multi-step test scenarios
- **Default profile:** `playwright` (standard Chromium)
