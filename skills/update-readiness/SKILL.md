---
name: update-readiness
description: >
  Full OpenClaw update lifecycle — audit available versions, assess breaking changes
  against our setup, prep the system, and execute with rollback safety. Use when AR
  says "check if we're good to update", "update openclaw", "are we good to update",
  or on the weekly Monday cron.
metadata:
  author: AR
  version: 1.0.0
  openclaw:
    emoji: "🔄"
    requires:
      bins: ["npm", "node", "openclaw", "git"]
related_skills: [healthcheck, dependency-updater, commit-work]
---

# OpenClaw Update Readiness

Full update lifecycle: audit → prep → report → wait for approval → execute → validate → report results.

---

## Triggers

| Trigger | Example |
|---------|---------|
| Check for updates | "check if we're good to update", "are we good to update" |
| Update openclaw | "update openclaw", "run the update" |
| Update readiness | "update readiness check" |

---

## Hard Rules

- **NEVER execute an update without explicit "go" approval from AR.**
- **NEVER skip the readiness report.** Even if everything looks green, post the report and wait.
- Always call existing scripts (`openclaw-update-safe`, `openclaw-local-patches`, `openclaw-update-smoke-test.sh`) — do NOT reimplement their logic.
- If any phase fails, stop and report. Do not attempt to fix and continue without approval.
- Always commit workspace changes before executing an update.
- Rollback command is always: `openclaw-update-safe --rollback-latest`

---

## Existing Infrastructure (DO NOT REBUILD)

| Script | Location | Purpose |
|--------|----------|---------|
| `openclaw-update-safe` | `~/.local/bin/openclaw-update-safe` | Full update lifecycle with backup, patch reapply, smoke check, auto-rollback, Telegram notify. Supports `--dry-run`, `--rollback-latest`, `--channel`, `--tag` |
| `openclaw-local-patches` | `~/.local/bin/openclaw-local-patches` | Monkey-patches OpenClaw dist files post-update. Idempotent. Logs to `/tmp/openclaw/local-patches.log` |
| `openclaw-config-guard` | `~/.local/bin/openclaw-config-guard` | Repairs config invariants. Triggered by systemd path watcher on openclaw.json changes |
| `openclaw-update-smoke-test.sh` | `~/.openclaw/workspace/scripts/reliability/openclaw-update-smoke-test.sh` | Post-update checks: version, health, doctor, gateway, browser pool, cron list |
| `openclaw-control-ui-session-fix` | `~/.local/bin/openclaw-control-ui-session-fix` | Patches control UI session fallback. Called by `openclaw-local-patches` |

### Systemd automation already in place

- `openclaw-local-patches.path` — watches `package.json` changes, triggers patcher
- `openclaw-config-guard.path` — watches `openclaw.json` changes, triggers config repair
- `openclaw-gateway-recycle.timer` — restarts gateway every 6 hours

---

## Workflow

### Phase 1: Version Intelligence (always run first)

Run these commands and collect results:

```bash
# Get latest available version
npm view openclaw version

# Get installed version
openclaw --version

# Check dist tags (stable vs beta)
npm view openclaw dist-tags --json
```

- If installed == latest: report "No update available — current: {version}" and **stop**.
- If a new version exists: continue to Phase 2.

### Phase 2: Changelog Audit

Fetch changelog for the new version:

1. Check npm page or GitHub releases for the version diff
2. Run `npm view openclaw readme` if available
3. Search for release notes at the OpenClaw GitHub repository

Categorize changes into:

| Category | Description |
|----------|-------------|
| **Fixes that help us** | Discord, Telegram, ACP, memory, agents — things we use heavily |
| **Breaking changes** | Anything that changes config shape, CLI flags, SDK surface, or behavior |
| **New features** | Anything useful we could adopt |
| **Things that don't affect us** | Brief list for completeness |

### Phase 3: Setup Compatibility Check

For each breaking change, verify against our actual config:

#### 3a. Config health
```bash
openclaw doctor --non-interactive
```

#### 3b. Plugin compatibility
Check if `podhi-harness` and `lossless-claw` extensions import from any changed SDK surface:
```bash
grep -r "openclaw/extension-api\|openclaw/plugin-sdk\|require.*openclaw" ~/.openclaw/extensions/
```

#### 3c. Local patches status
```bash
tail -30 /tmp/openclaw/local-patches.log
```
Report which patches are:
- `"already"` — still actively applied (may become unnecessary if upstream fixed the issue)
- `"missing"` or `"skipping"` — already no-ops (safe)
- `"patched"` — freshly applied (still needed)

#### 3d. Uncommitted workspace changes
```bash
cd ~/.openclaw/workspace && git status --short | wc -l
cd ~/.openclaw/workspace-terodhi && git status --short | wc -l
```

#### 3e. Active sessions
```bash
openclaw status --json
```

#### 3f. Cron conflicts
Check if any jobs are mid-flight or scheduled within the next 30 minutes.

### Phase 4: Produce the Readiness Report

Post a structured report to `#update-ops` Discord channel using this exact format:

```
## OpenClaw Update Readiness Report

**Current:** {installed_version}
**Available:** {npm_latest_version}
**Published:** {publish_date}

### What's In It
{categorized changelog — fixes that help us, breaking changes, new features}

### Breaking Changes Assessment
| Change | Affects Us? | Risk | Action Needed |
|--------|-------------|------|---------------|
| ... | Yes/No | None/Low/Medium/High | ... |

### Our Setup Status
- Config health: {doctor output summary}
- Plugin compatibility: {OK or issues found}
- Local patches: {N active, M no-ops}
- Uncommitted work: {workspace: N files, terodhi: M files}
- Active sessions: {count}
- Cron conflicts: {none or list}

### Pre-Update Prep Needed
{numbered list of things to do before updating, or "None — ready to go"}

### Recommendation
{GREEN LIGHT / YELLOW — proceed with caution / RED — do not update yet}
{one-sentence reason}

**Awaiting approval.** Reply "go" to execute, "hold" to defer.
```

### Phase 5: On Approval ("go")

Only execute when AR explicitly says "go":

1. **Commit uncommitted workspace changes:**
   ```bash
   cd ~/.openclaw/workspace && git add -A && git commit -m "pre-update: snapshot before $(npm view openclaw version)"
   cd ~/.openclaw/workspace-terodhi && git add -A && git commit -m "pre-update: snapshot before $(npm view openclaw version)"
   ```

2. **Run any prep actions** identified in Phase 4 (e.g., remove deprecated plugin refs).

3. **Execute the update:**
   ```bash
   openclaw-update-safe
   ```
   Do NOT pass `--dry-run`. The script handles backup, update, patch reapply, smoke check, and auto-rollback on failure.

4. **Run extended smoke test:**
   ```bash
   bash ~/.openclaw/workspace/scripts/reliability/openclaw-update-smoke-test.sh
   ```

5. **Post results** to `#update-ops`.

### Phase 6: Post-Update Validation Report

Post to `#update-ops`:

```
## OpenClaw Update Complete

**Previous:** {old_version}
**Current:** {new_version}

### Health Check
- Gateway: {active/failed}
- Telegram: {podhi OK/FAIL, terodhi OK/FAIL}
- Discord: {podhi OK/FAIL, terodhi OK/FAIL}
- Browser pool: {N/M healthy}
- Cron jobs: {count registered}

### Local Patches Status
{which patches are now active/no-op/newly needed}

### Warnings
{any new warnings from journalctl, or "None"}

### Smoke Test
{pass/fail with log location}

### Action Items
{anything that needs manual follow-up}
```

### Phase 7: Conditional — Provider Revert (setup-token fix)

**One-time migration.** When an update includes the setup-token auth fix (GitHub #19938):

1. Test direct anthropic auth:
   ```bash
   openclaw chat --model anthropic/claude-sonnet-4-6 --message "reply OK" --max-turns 1
   ```
2. If it works, replace all `claude-cli/` model refs with `anthropic/` in:
   - `~/.openclaw/openclaw.json` (25 references)
   - `~/.openclaw/cron/jobs.json` (28 fallback references)
3. Remove the `cliBackends` block from `openclaw.json`
4. Restart gateway
5. Re-validate channels
6. Report to `#update-ops`: "Provider reverted from claude-cli to anthropic. Direct API calls restored."

**Once this revert is done, remove this phase from the skill.**

---

## Rollback

If anything goes wrong at any point:
```bash
openclaw-update-safe --rollback-latest
```
This restores the npm package, service file, config, cron jobs, and restarts the gateway.

---

## What the npm Update Does NOT Touch

- `~/.openclaw/workspace/` and `~/.openclaw/workspace-terodhi/` (git repos)
- `~/.openclaw/skills/` (managed by goatedskills sync)
- `~/.openclaw/extensions/` (separate npm installs)
- `~/.openclaw/agents/` (agent state and auth profiles)
- `~/.openclaw/cron/` (cron job definitions)
- `~/.openclaw/.env` (API keys)
- `~/.local/bin/openclaw-*` (custom scripts)
- Tailscale funnel configuration
- Systemd service files (rebuilt by `openclaw gateway install --force` during update)

## What the npm Update DOES Touch

- `/home/podhi/.npm-global/lib/node_modules/openclaw/` — entire package directory replaced
- Local patches need reapply (handled automatically by `openclaw-update-safe` and systemd watchers)
- Gateway service file regenerated (handled by `openclaw gateway install --force`)
