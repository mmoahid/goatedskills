---
name: kimi-setup
description: >
  Install and verify the Kimi K2.6 Coding Plan backend — sk-kimi API key,
  Kimi Code endpoint (api.kimi.com/coding), and three wrapper scripts
  (claude-kk, ct-kk, claude-kk-sync) that route Claude Code at Kimi K2.6.
  Idempotent; safe to re-run. Use when: fresh machine, `ct-kk`/`claude-kk`
  not on PATH, user asks to "set up kimi", "install kimi wrappers",
  "add kimi backend", or "configure kimi k2.6".
argument-hint: "[install|verify|key]"
allowed-tools: Bash, Read, Write
related_skills: [minimax-setup, llm-council, setup-skill-packs]
---

# kimi-setup

Installs the Kimi K2.6 Coding Plan backend for Claude Code via cmux teams.

## What this provides

| Component | Destination | Purpose |
|---|---|---|
| `claude-kk` | `~/.local/bin/claude-kk` | Claude Code TUI → Kimi K2.6 backend |
| `ct-kk` | `~/.local/bin/ct-kk` | `cmux claude-teams` → Kimi K2.6 backend |
| `claude-kk-sync` | `~/.local/bin/claude-kk-sync` | Symlink shared resources into Kimi profiles |

All wrappers use `https://api.kimi.com/coding/` as the Anthropic-compatible
endpoint and set all model slots to `kimi-k2.6`.

## When to use

- Fresh-machine bootstrap
- `ct-kk` / `claude-kk` not on PATH
- User says: "set up kimi", "install kimi wrappers", "add kimi backend",
  "configure kimi k2.6"

## Prerequisites

- `bash` (already installed on macOS/Linux)
- A Kimi API key starting with `sk-kimi-` from https://www.kimi.com/code
- `~/.local/bin` on PATH
- `cmux` (optional, required for `ct-kk`) — installed as `/Applications/cmux.app/...`

## Execution flow

### Step 1 — Install the wrappers

```bash
bash "$(dirname "$(realpath "${BASH_SOURCE[0]:-$0}")")/scripts/install.sh"
```

Or from an installed skill dir:

```bash
bash ~/.claude/skills/kimi-setup/scripts/install.sh
```

This copies the three scripts into `~/.local/bin/`. Idempotent — existing
correct files are left alone, stale ones get updated.

### Step 2 — Register the API key

The key is baked into the wrapper scripts. To update the key:

```bash
# Edit the key in all three wrappers
sed -i '' 's/sk-kimi-OLDKEY/sk-kimi-NEWKEY/g' ~/.local/bin/claude-kk
sed -i '' 's/sk-kimi-OLDKEY/sk-kimi-NEWKEY/g' ~/.local/bin/ct-kk
```

Or re-run install after editing the source scripts in `~/.claude/skills/kimi-setup/bin/`.

### Step 3 — Verify

```bash
bash ~/.claude/skills/kimi-setup/scripts/verify.sh
```

This checks:
1. All 3 wrappers are on PATH and executable
2. A minimal curl against `https://api.kimi.com/coding/v1/messages`
   returns HTTP 200 with a valid Kimi response

On failure, the script prints which step broke and how to fix it.

## Wrapper behavior

### `claude-kk`
Launches Claude Code TUI pointed at Kimi K2.6. Profile: `~/.claude-kimi`.
Auto-runs `claude-kk-sync solo` pre-exec so new skills/memories from the
main `~/.claude` profile propagate automatically.

### `ct-kk`
Launches `cmux claude-teams --dangerously-skip-permissions` pointed at
Kimi K2.6. Profile: `~/.claude-kimi-teams`. Same auto-sync on launch.

### `claude-kk-sync`
Idempotently symlinks shared resources from `~/.claude` into the Kimi
profile dirs: skills, agents, commands, rules, contexts, hooks, plugins,
plans, chrome, ide, CLAUDE.md, `.claude.json`, settings. Sessions stay
isolated (each profile keeps its own `projects/<workspace>/sessions/`).

Flags: `--dry-run`, `--force`, `solo`, `teams`.

## Environment variables set

| Variable | Value | Purpose |
|---|---|---|
| `ANTHROPIC_BASE_URL` | `https://api.kimi.com/coding/` | Kimi gateway |
| `ANTHROPIC_API_KEY` | `sk-kimi-...` | Auth (Kimi Code key) |
| `ANTHROPIC_AUTH_TOKEN` | `sk-kimi-...` | Also set for compatibility |
| `ANTHROPIC_MODEL` | `kimi-k2.6` | Main model |
| `ANTHROPIC_DEFAULT_OPUS_MODEL` | `kimi-k2.6` | Opus slot |
| `ANTHROPIC_DEFAULT_SONNET_MODEL` | `kimi-k2.6` | Sonnet slot |
| `ANTHROPIC_DEFAULT_HAIKU_MODEL` | `kimi-k2.6` | Haiku slot |
| `ANTHROPIC_SMALL_FAST_MODEL` | `kimi-k2.6` | Fast-path slot |
| `ANTHROPIC_MAX_TOKENS` | `32000` | Max output |
| `ANTHROPIC_CONTEXT_BUDGET` | `262144` | 256K context window |
| `CLAUDE_CODE_SUBAGENT_MODEL` | `kimi-k2.6` | Sub-agent model |

## Troubleshooting

### First API call retries forever
1. **Trailing slash matters** — ensure `ANTHROPIC_BASE_URL` is exactly
   `https://api.kimi.com/coding/` (with trailing slash). Claude Code
   appends `/v1/messages` directly, and a missing slash causes a
   double-slash path that may redirect or fail silently.

2. **Try `kimi-for-coding` as model name** — if K2.6 isn't accepted yet,
   the gateway may only accept `kimi-for-coding`. Change all model vars
   to that value and test again.

3. **Check API key validity**:
   ```bash
   curl -s -X POST "https://api.kimi.com/coding/v1/messages" \
     -H "Authorization: Bearer YOUR_KEY" \
     -H "Content-Type: application/json" \
     -H "anthropic-version: 2023-06-01" \
     -d '{"model":"kimi-for-coding","messages":[{"role":"user","content":"hi"}],"max_tokens":10}'
   ```
   A 200 with JSON response means the key is good.

### `ct-kk: command not found`
`~/.local/bin` is not on PATH. Add to your shell rc:
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

### 401 Unauthorized
Key is stale or incorrect. Verify at https://www.kimi.com/code — Kimi Code
membership page shows your API key. The `sk-kimi-` prefix must match
exactly.

### Model returns "Kimi K2.5" when asked
This is normal — Kimi's gateway internally maps `kimi-k2.6` (and other
request model names) to `kimi-for-coding` which runs on K2.5 internally.
The K2.6 routing label in the status bar reflects your request model,
not necessarily the internal inference model.

## Design notes

- **Key baked into scripts** — the API key is stored in the wrapper
  scripts themselves (unlike MiniMax which uses a key file). To rotate,
  edit the `KIMI_KEY=` line in all three scripts, or use the sed command
  in Step 2 above.
- **Both API_KEY and AUTH_TOKEN set** — Kimi's endpoint accepts both
  `ANTHROPIC_API_KEY` (primary) and `ANTHROPIC_AUTH_TOKEN` (fallback).
  Setting both ensures Claude Code's different HTTP clients all succeed.
- **256K context** — the full `ANTHROPIC_CONTEXT_BUDGET=262144` is set so
  Kimi K2.6 can ingest entire large codebases or months of chat history
  in a single session.