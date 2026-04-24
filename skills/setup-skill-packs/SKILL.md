---
name: setup-skill-packs
description: "One-shot bootstrap for a full AI coding environment: gstack, ECC, goatedskills (233+ custom skills), GitNexus + Graphify code intelligence, MCP servers, Codex CLI, and Python toolchain."
related_skills:
  - agent-eval
  - search-first
---

# Setup Skill Packs

One-shot bootstrap that installs the full skill stack into a Claude Code environment. Covers: gstack, everything-claude-code, goatedskills (233+ custom skills), code intelligence (GitNexus + Graphify), MCP servers, Codex CLI, and Python toolchain.

## When to Use

- Fresh machine or fresh Claude Code install
- Setting up a new user's environment
- Rebuilding after a nuke of `~/.claude/` or `~/.openclaw/`
- Onboarding a team member onto the OpenClaw harness

## Prerequisites

- Git installed
- Node.js >= 20 installed
- Internet access (clones from GitHub)

## What Gets Installed

| Layer | Source | What |
|-------|--------|------|
| Skills | gstack (30), ECC (135+), goatedskills (233+) | Sprint workflows, coding standards, custom library |
| Agents | ECC (30) + GSD (33) | 63 specialized subagents (code review, planning, research, verification) |
| Commands | ECC (60) + 4 top-level GSD (ship, quick, new-project, map-codebase) | Slash commands for recurring operations |
| Rules | ECC | 14 language-specific rule sets |
| GSD Absorption | phase-plan, deep-sweep, deep-build, verify (via goatedskills) | Z2A workflow with GSD planning/research/execution/audit layers absorbed |
| GSD Payload | `~/.claude/get-shit-done/` | Reference docs + workflows + templates GSD agents cite |
| GSD Hooks | 11 installed, 4 registered | Prompt-injection defense, commit validation, context monitoring |
| Code Intelligence | GitNexus + Graphify | Dual code/knowledge graph with MCP tools |
| MCP Servers | context7, playwright, codex, agentation, gitnexus, graphify | Live docs, browser, cross-model, orchestration |
| CLI Tools | Codex, pipx, uv, bun | Cross-model verification, Python toolchain |

---

## Procedure

---

### Phase 1: Environment Detection

Determine the skills directory and scan existing state.

```bash
if [ -L "$HOME/.claude/skills" ]; then
  SKILLS_DIR="$(readlink -f "$HOME/.claude/skills")"
elif [ -d "$HOME/.claude/skills" ]; then
  SKILLS_DIR="$HOME/.claude/skills"
else
  mkdir -p "$HOME/.claude/skills"
  SKILLS_DIR="$HOME/.claude/skills"
fi
echo "Skills directory: $SKILLS_DIR"
```

Check what already exists:

```bash
[ -d "$SKILLS_DIR/gstack" ] && echo "gstack: EXISTS (will update)" || echo "gstack: NOT FOUND (will clone)"
[ -d "$SKILLS_DIR/everything-claude-code" ] && echo "ECC: EXISTS (will update)" || echo "ECC: NOT FOUND (will clone)"
```

---

### Phase 2: System Dependencies

Install all CLI tools that later phases depend on. This must run before everything else.

**Bun** (required by gstack):

> SECURITY: The command below pipes a remote install script directly to bash.
> For supply-chain safety, prefer `brew install bun` (macOS) or inspect the
> script before executing: `curl -fsSL https://bun.sh/install -o /tmp/bun-install.sh`
> then review `/tmp/bun-install.sh` before running `bash /tmp/bun-install.sh`.

```bash
if ! command -v bun >/dev/null 2>&1; then
  curl -fsSL https://bun.sh/install | bash
  export PATH="$HOME/.bun/bin:$PATH"
fi
bun --version
```

IMPORTANT: If bun was just installed, you MUST run `export PATH="$HOME/.bun/bin:$PATH"` before every subsequent bash block.

**Python toolchain** (required by Graphify in Phase 13):

```bash
OS=$(uname -s)

# pipx
if ! command -v pipx >/dev/null 2>&1; then
  if [ "$OS" = "Darwin" ]; then brew install pipx && pipx ensurepath
  else pip install --user pipx && pipx ensurepath; fi
fi
echo "pipx: $(pipx --version 2>/dev/null || echo 'FAILED')"

# uv
if ! command -v uv >/dev/null 2>&1; then
  if [ "$OS" = "Darwin" ]; then brew install uv
  else
    # SECURITY: Piping remote scripts to shell is a supply-chain risk.
    # Prefer package managers when available. If you must use curl|sh,
    # download first and inspect: curl -fsSL https://astral.sh/uv/install.sh -o /tmp/uv-install.sh
    curl -LsSf https://astral.sh/uv/install.sh | sh
  fi
fi
echo "uv: $(uv --version 2>/dev/null || echo 'FAILED')"

# Verify Python 3.10+
PYTHON_OK=$(python3 -c "import sys; print('ok' if sys.version_info >= (3, 10) else 'too_old')" 2>/dev/null || echo "missing")
if [ "$PYTHON_OK" != "ok" ]; then
  echo "WARNING: Python 3.10+ not found. Install via: brew install python@3.13 (Mac) or sudo apt install python3.13 (Linux)"
fi
```

**Codex CLI** (required by deep-sweep/deep-build cross-verification and MCP in Phase 12):

```bash
if command -v codex >/dev/null 2>&1; then
  echo "Codex: $(codex --version 2>/dev/null || echo 'present')"
else
  npm install -g @openai/codex 2>&1 | tail -3
  echo "Codex installed"
fi

# Verify API key
if [ -n "$OPENAI_API_KEY" ]; then
  echo "OPENAI_API_KEY: set"
else
  echo "WARNING: OPENAI_API_KEY not set — Codex won't work"
fi
```

If the API key is missing, AskUserQuestion: "Codex needs an OpenAI API key. Do you have one, or should I skip?"

---

### Phase 3: Install gstack

```bash
if [ -d "$SKILLS_DIR/gstack/.git" ]; then
  cd "$SKILLS_DIR/gstack" && git stash && git pull origin main && git stash drop 2>/dev/null; true
else
  rm -rf "$SKILLS_DIR/gstack"
  git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git "$SKILLS_DIR/gstack"
fi

export PATH="$HOME/.bun/bin:$PATH"
cd "$SKILLS_DIR/gstack" && ./setup --prefix
```

IMPORTANT: The `stash/pull/drop` sequence is mandatory when updating. `./setup --prefix` generates build artifacts that dirty the working tree and block `git pull`. Always stash before pulling, then drop the stash (not pop — the stashed changes are generated files that conflict with upstream).

Use `--prefix` to namespace all gstack skills as `gstack-*` (avoids collisions with existing skills).

**What you get (30 skills):** `/gstack-review`, `/gstack-qa`, `/gstack-ship`, `/gstack-cso`, `/gstack-office-hours`, `/gstack-design-shotgun`, `/gstack-browse`, `/gstack-investigate`, `/gstack-codex`, and 21 more.

---

### Phase 4: Install everything-claude-code

```bash
if [ -d "$SKILLS_DIR/everything-claude-code/.git" ]; then
  cd "$SKILLS_DIR/everything-claude-code" && git stash && git pull origin main && git stash drop 2>/dev/null; true
else
  rm -rf "$SKILLS_DIR/everything-claude-code"
  git clone --depth 1 https://github.com/affaan-m/everything-claude-code.git "$SKILLS_DIR/everything-claude-code"
fi

cd "$SKILLS_DIR/everything-claude-code" && npm install --no-audit --no-fund --loglevel=error
```

IMPORTANT: Same as gstack — `npm install` modifies `yarn.lock` and other files that dirty the tree. Always `stash/pull/drop` before pulling upstream.

---

### Phase 5: Fix Known YAML Frontmatter Issues

ECC's translated docs have unquoted colons and missing frontmatter delimiters that cause Claude Code to skip loading skills. Find and fix:

```bash
cd "$SKILLS_DIR/everything-claude-code"
find docs -name "SKILL.md" -exec sh -c 'head -1 "$1" | grep -q "^---$" || echo "MISSING FRONTMATTER: $1"' _ {} \;
```

Use the Agent tool to read and fix all broken files in parallel.

---

### Phase 6: Wire Up ECC Agents

```bash
mkdir -p "$HOME/.claude/agents"
ln -sf "$SKILLS_DIR/everything-claude-code/agents/"*.md "$HOME/.claude/agents/"
```

**What you get:** 30 agents (architect, planner, code-reviewer, security-reviewer, 8 language reviewers, 7 build resolvers, tdd-guide, e2e-runner, and more).

---

### Phase 7: Wire Up ECC Commands (Optional)

```bash
mkdir -p "$HOME/.claude/commands"
for cmd in "$SKILLS_DIR/everything-claude-code/commands/"*.md; do
  name="ecc-$(basename "$cmd")"
  ln -sf "$cmd" "$HOME/.claude/commands/$name"
done
```

---

### Phase 8: Install ECC Rules (Optional)

```bash
mkdir -p "$HOME/.claude/rules"
ln -sf "$SKILLS_DIR/everything-claude-code/rules/common/"*.md "$HOME/.claude/rules/"
```

AskUserQuestion: "Which language rules? Options: typescript, python, golang, rust, java, kotlin, cpp, csharp, swift, php, perl (or 'all' / 'none')"

---

### Phase 9: Install ECC Contexts (Optional)

```bash
mkdir -p "$HOME/.claude/contexts"
ln -sf "$SKILLS_DIR/everything-claude-code/contexts/"*.md "$HOME/.claude/contexts/"
```

---

### Phase 10: Goatedskills Sync

Install the full custom skill library (233+ skills). This is the bulk of what makes the environment yours.

```bash
GOATED_DIR="$HOME/Desktop/Codespace/goatedskills"

if [ -d "$GOATED_DIR/.git" ]; then
  cd "$GOATED_DIR" && git pull --ff-only
else
  git clone --depth 1 https://github.com/itsAR-VR/goatedskills.git "$GOATED_DIR"
fi

# Distribute to all consumers (non-destructive)
for dest in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.agents/skills"; do
  mkdir -p "$dest"
  rsync -a --ignore-existing "$GOATED_DIR/skills/" "$dest/"
done

GOATED_COUNT=$(ls "$GOATED_DIR/skills/" | wc -l | tr -d ' ')
echo "Goatedskills: $GOATED_COUNT skills distributed"
```

**What you get:** deep-sweep, deep-build, terminus-maximus, hormozi pack (12), impeccable pack (14), CRO pack (6), mo-book pack (13), content/copywriting, browse-qa, playwright-testing, and 180+ more.

---

### Phase 11: Hooks + Patches

**Review ECC hooks** (DO NOT auto-enable — review each first):

| Hook | Impact |
|------|--------|
| block-no-verify | **Blocking** — prevents bypassing pre-commit hooks |
| commit-quality | **Blocking** — can reject commits |
| auto-tmux-dev, tmux-reminder, git-push-reminder, doc-file-warning, suggest-compact, continuous-learning | Non-blocking |

AskUserQuestion: "Enable any ECC hooks? Recommend `block-no-verify` + `commit-quality` for safety, or 'none'."

**Patch hook output format** (MANDATORY if any hooks enabled):

Fixes the phantom "hook error" label (anthropics/claude-code#17088). Patches ECC's `run-with-flags.js` and GitNexus's `gitnexus-hook.cjs` to emit the modern `{"continue":true,"suppressOutput":true}` JSON envelope. Both patches are idempotent.

Run the ECC patch:

```bash
node -e "
const fs = require('fs');
const p = require('path');
const root = process.env.CLAUDE_PLUGIN_ROOT || p.join(require('os').homedir(), '.codex', 'skills', 'everything-claude-code');
const file = p.join(root, 'scripts', 'hooks', 'run-with-flags.js');
if (!fs.existsSync(file)) { console.log('run-with-flags.js not found at', file); process.exit(0); }
let src = fs.readFileSync(file, 'utf8');
if (src.includes('PASSTHROUGH_JSON')) { console.log('Already patched'); process.exit(0); }
src = src.replace(
  /const MAX_STDIN = 1024 \* 1024;/,
  'const MAX_STDIN = 1024 * 1024;\nconst PASSTHROUGH_JSON = JSON.stringify({ continue: true, suppressOutput: true });'
);
src = src.replace(
  /function emitHookResult\(raw, output\) \{/,
  'function emitHookResult(raw, output, isPostHook) {'
);
src = src.replace(
  /if \(typeof output === 'string' \|\| Buffer\.isBuffer\(output\)\) \{\n\s+process\.stdout\.write\(String\(output\)\);\n\s+return 0;\n\s+\}/,
  \"if (typeof output === 'string' || Buffer.isBuffer(output)) {\n    const str = String(output);\n    if (isPostHook && str === raw) { process.stdout.write(PASSTHROUGH_JSON); } else { process.stdout.write(str); }\n    return 0;\n  }\"
);
src = src.replace(
  /function writeLegacySpawnOutput\(raw, result\) \{/,
  'function writeLegacySpawnOutput(raw, result, isPostHook) {'
);
src = src.replace(
  /const \{ raw, truncated \} = await readStdinRaw\(\);/,
  \"const { raw, truncated } = await readStdinRaw();\n  const isPostHook = typeof hookId === 'string' && hookId.startsWith('post:');\"
);
src = src.replace(/emitHookResult\(raw, output\)/g, 'emitHookResult(raw, output, isPostHook)');
src = src.replace(/writeLegacySpawnOutput\(raw, result\)/g, 'writeLegacySpawnOutput(raw, result, isPostHook)');
src = src.replace(
  /process\.exit\(Number\.isInteger\(result\.status\) \? result\.status : 0\);/,
  'const childExit = Number.isInteger(result.status) ? result.status : 0;\n  process.exit(isPostHook ? 0 : childExit);'
);
fs.writeFileSync(file, src);
console.log('Patched run-with-flags.js');
"
```

Run the GitNexus hook patch (if present):

```bash
GNHOOK="$HOME/.claude/hooks/gitnexus/gitnexus-hook.cjs"
if [ -f "$GNHOOK" ]; then
  node -e "
    const fs = require('fs');
    const file = process.argv[1];
    let src = fs.readFileSync(file, 'utf8');
    if (src.includes('sendPassThrough')) { console.log('Already patched'); process.exit(0); }
    src = src.replace(
      /function sendHookResponse\(hookEventName, message\) \{[^}]+\}/,
      (match) => match + '\nfunction sendPassThrough() { process.stdout.write(JSON.stringify({ continue: true, suppressOutput: true })); }'
    );
    src = src.replace(
      /console\.log\(\n\s+JSON\.stringify\(\{\n\s+hookSpecificOutput: \{ hookEventName, additionalContext: message \},\n\s+\}\),\n\s+\);/,
      'process.stdout.write(JSON.stringify({ continue: true, suppressOutput: false, hookSpecificOutput: { hookEventName, additionalContext: message } }));'
    );
    if (!src.includes('process.exit(0)')) { src = src.replace(/^main\(\);$/m, 'main();\nprocess.exit(0);'); }
    fs.writeFileSync(file, src);
    console.log('Patched gitnexus-hook.cjs');
  " "$GNHOOK"
fi
```

---

### Phase 12: MCP Essentials

Configure MCP servers that daily workflows depend on. Uses idempotent add-if-missing pattern.

```bash
# Context7 (live documentation lookup)
claude mcp list 2>/dev/null | grep -q context7 || \
  claude mcp add -s user context7 -- npx -y @upstash/context7-mcp

# Playwright (browser automation)
claude mcp list 2>/dev/null | grep -q playwright || \
  claude mcp add -s user playwright -- npx @playwright/mcp@latest

# Codex MCP (cross-model verification — Codex CLI installed in Phase 2)
command -v codex >/dev/null 2>&1 && {
  claude mcp list 2>/dev/null | grep -q "^codex:" || \
    claude mcp add -s user codex -- codex -m gpt-5.2 -c model_reasoning_effort=xhigh mcp-server
}

# Agentation (agent orchestration)
claude mcp list 2>/dev/null | grep -q agentation || \
  claude mcp add -s user agentation -- npx -y agentation-mcp server
```

Note: Cloud MCPs (Gmail, Slack, Calendar, Stripe, Fireflies) are configured via claude.ai settings, not CLI. They require OAuth and are user-specific.

---

### Phase 12.5: MiniMax Coding Plan Backend (Optional)

Install the MiniMax M2.7 wrappers (`claude-mm`, `ct-mm`, `claw-mm`, `claude-mm-sync`) so Claude Code / claw-code can run against MiniMax's Anthropic-compatible endpoint. Required by the **llm-council** skill (Step 4b fans out to MiniMax) and unlocks flat-rate Token Plan use.

Skipped silently if the user has no MiniMax Token Plan — the `--no-prompt` path exits 10 but setup-skill-packs treats that as "deferred, not failed" and moves on.

**Detect + delegate to `minimax-setup` skill (lives in goatedskills repo):**

```bash
# Phase 12.5 runs AFTER Phase 10 (goatedskills sync), so the skill is already
# in ~/.claude/skills/minimax-setup/. Delegate the actual install to it.
MINIMAX_SKILL="$HOME/.claude/skills/minimax-setup"

if [ ! -d "$MINIMAX_SKILL" ]; then
  echo "  [skip]   minimax-setup skill not present — skipping Phase 12.5"
  echo "           (run Phase 10 first, or sync skills manually)"
else
  # Already configured? Short-circuit without touching anything.
  if command -v claude-mm >/dev/null 2>&1 \
     && command -v ct-mm >/dev/null 2>&1 \
     && [ -r "$HOME/.config/minimax/token-plan.key" ] \
     && [ -s "$HOME/.config/minimax/token-plan.key" ]; then
    echo "  [ok]     MiniMax wrappers + key already configured"
  else
    # Interactive machines get the key prompt; CI / non-tty get --no-prompt
    # which exits 10 if the key is missing — we treat that as deferred, not failed.
    if [ -t 0 ]; then
      bash "$MINIMAX_SKILL/scripts/install.sh" || {
        code=$?
        if [ "$code" = "10" ]; then
          echo "  [defer]  wrappers installed; key deferred (add later with minimax-setup)"
        else
          echo "  [warn]   install.sh exited $code — review output above"
        fi
      }
    else
      bash "$MINIMAX_SKILL/scripts/install.sh" --no-prompt || {
        code=$?
        if [ "$code" = "10" ]; then
          echo "  [defer]  wrappers installed; add key later:"
          echo "           bash $MINIMAX_SKILL/scripts/install.sh"
        else
          echo "  [warn]   install.sh exited $code"
        fi
      }
    fi
  fi

  # Verify (offline only — network probe runs in Phase 14)
  if command -v claude-mm >/dev/null 2>&1; then
    bash "$MINIMAX_SKILL/scripts/verify.sh" --no-network >/dev/null 2>&1 \
      && echo "  [ok]     minimax-setup verify --no-network passed"
  fi
fi
```

**What gets installed:**
| Component | Destination | Source of truth |
|---|---|---|
| 4 wrapper scripts | `~/.local/bin/{claude-mm,ct-mm,claw-mm,claude-mm-sync}` | symlinks to `~/.claude/skills/minimax-setup/bin/` |
| API key | `~/.config/minimax/token-plan.key` (chmod 600) | user-provided, never synced |
| Profile dirs | `~/.claude-minimax/`, `~/.claude-minimax-teams/` | created on first `claude-mm` / `ct-mm` launch |

**Get a key:** https://platform.minimax.io/subscribe/coding-plan (Token Plan keys start with `sk-cp-`).

**Network verification** runs in Phase 14 (`verify.sh` without `--no-network`) so a fresh bootstrap exits Phase 12.5 quickly even if DNS is flaky.

---

### Phase 13: Code Intelligence (GitNexus + Graphify) — Harness-Aware

Install the dual code graph stack. Both power deep-sweep and deep-build structural awareness. Installed or upgraded in place; MCP + per-harness integrations wired based on which harnesses are present.

**Step 1 — GitNexus (code graph: AST, impact analysis, symbol search):**

```bash
# Install or upgrade (npm global)
if command -v gitnexus >/dev/null 2>&1; then
  npm update -g gitnexus 2>&1 | tail -3
else
  npm install -g gitnexus 2>&1 | tail -3
fi
gitnexus --version

# One-shot setup (detects editors, installs MCP + skills + hooks where it can)
gitnexus setup 2>&1 | tail -10
```

**Step 2 — Fix GitNexus MCP to use the global binary** (npx -y caches break; the setup command sometimes writes the npx form):

```bash
# User-level (Claude Code)
claude mcp remove gitnexus -s user 2>/dev/null
claude mcp add -s user gitnexus -- gitnexus mcp

# Remove any stale PROJECT-level gitnexus entries that override user-level.
# The project entry lives at ~/.claude.json under projects.<cwd>.mcpServers.gitnexus
# (written by older gitnexus setup runs using the npx form).
python3 <<'PYEOF'
import json
from pathlib import Path
p = Path.home() / ".claude.json"
if not p.exists():
    print("~/.claude.json not found; skipping project-level cleanup")
else:
    d = json.load(open(p))
    removed = 0
    for proj_dir, proj_cfg in d.get("projects", {}).items():
        gn = proj_cfg.get("mcpServers", {}).get("gitnexus")
        if gn and gn.get("command") == "npx":
            del proj_cfg["mcpServers"]["gitnexus"]
            removed += 1
    if removed:
        with open(p, "w") as f:
            json.dump(d, f, indent=2)
        print(f"Removed stale project-level gitnexus entries: {removed}")
    else:
        print("No stale project-level gitnexus entries found")
PYEOF
```

**Step 3 — Graphify (knowledge graph: code + docs + images, multimodal):**

```bash
# Install or upgrade via pipx
PYTHON=$(python3.13 -c "print('ok')" 2>/dev/null && echo "python3.13" || echo "python3")
if pipx list 2>/dev/null | grep -q "graphifyy"; then
  pipx upgrade graphifyy 2>&1 | tail -3
else
  pipx install graphifyy --python "$PYTHON" 2>&1 | tail -3
fi

# Ensure MCP dependency is present (no-op if already injected)
pipx inject graphifyy mcp --force 2>&1 | tail -3

# Skill file + git hooks (universal — run these on every install)
graphify install         # writes skill file to ~/.claude/skills/graphify/
graphify hook install    # git post-commit + post-checkout hooks
```

**Step 4 — Register Graphify MCP (user-level):**

```bash
GRAPHIFY_PYTHON="$(pipx environment --value PIPX_LOCAL_VENVS 2>/dev/null || echo "$HOME/.local/pipx/venvs")/graphifyy/bin/python"
claude mcp remove graphify -s user 2>/dev/null
claude mcp add -s user graphify -- "$GRAPHIFY_PYTHON" -m graphify.serve
```

**Step 5 — Per-harness graphify integration** (runs the right `graphify <harness> install` commands based on what's present):

`graphify <harness> install` writes the graphify section to each harness's instruction file (CLAUDE.md for Claude Code, AGENTS.md for Codex/OpenCode/OpenClaw/Droid) and — for Claude Code only — registers a PreToolUse hook that rebuilds the graph before code answers. Running it on harnesses that aren't installed is a no-op.

```bash
# Claude Code — always run if Claude Code settings.json exists
[ -f "$HOME/.claude/settings.json" ] && graphify claude install 2>&1 | tail -3

# Codex — run if ~/.codex exists
[ -d "$HOME/.codex" ] && graphify codex install 2>&1 | tail -3

# OpenCode — run if ~/.opencode exists
[ -d "$HOME/.opencode" ] && graphify opencode install 2>&1 | tail -3

# OpenClaw — run if ~/.openclaw (or $OPENCLAW_STATE_DIR) exists
[ -d "${OPENCLAW_STATE_DIR:-$HOME/.openclaw}" ] && graphify claw install 2>&1 | tail -3

# Factory Droid — run if ~/.factory exists (adjust if Droid uses a different path)
[ -d "$HOME/.factory" ] && graphify droid install 2>&1 | tail -3
```

**Step 6 — Index the current repo if inside a git repo:**

```bash
if [ -d ".git" ]; then
  # Preserve embeddings if they exist (gitnexus analyze drops them without the flag)
  EMBED_COUNT=$(python3 -c "import json; print(json.load(open('.gitnexus/meta.json'))['stats'].get('embeddings', 0))" 2>/dev/null || echo 0)
  if [ "$EMBED_COUNT" -gt 0 ]; then
    gitnexus analyze --embeddings --skills 2>&1 | tail -5
  else
    gitnexus analyze --skills 2>&1 | tail -5
  fi
  # Graphify in-repo build
  graphify . 2>&1 | tail -3
fi
```

**Step 7 — Verify both:**

```bash
echo "=== GitNexus ===" && gitnexus --version && (gitnexus status 2>/dev/null || echo "No index yet")
echo "=== Graphify (full AST graph) ===" && graphify --help 2>&1 | head -1 && \
  ([ -f graphify-out/graph.json ] && echo "Full graph: exists ($(python3 -c "import json; print(len(json.load(open('graphify-out/graph.json'))['nodes']))" 2>/dev/null) nodes)" || echo "Full graph: not built yet")
echo "=== Skill registry (goatedskills clone only) ===" && \
  ([ -f graphify-out/skill-graph.json ] && echo "Skill graph: exists ($(python3 -c "import json; print(len(json.load(open('graphify-out/skill-graph.json'))['nodes']))" 2>/dev/null) nodes)" || echo "Skill graph: not present (not a skills repo or not yet built)")
echo "=== MCP (both should show ✓ Connected) ==="
claude mcp list 2>/dev/null | grep -iE "gitnexus|graphify"
```

**Two graphs, one directory** (important):

The `graphify-out/` dir holds two distinct graphs that coexist:

| File | Built by | Purpose |
|------|----------|---------|
| `graphify-out/graph.json` | `graphify .` / graphify post-commit hook | Full AST + doc graph of the entire repo (code + docs + rationale) |
| `graphify-out/skill-graph.json` | `scripts/build-skill-graph.py` (goatedskills only) | Skill-registry graph for skill-oracle / sync-skills routing |

Skill tooling defaults to `skill-graph.json`. Graphify tooling defaults to `graph.json`. They do not stomp on each other. Before 2026-04-19 they shared `graph.json` and graphify's post-commit hook kept overwriting the skill registry — the split fixes that.

**Troubleshooting:**
- `gitnexus: npx -y gitnexus@latest mcp - ✗ Failed to connect` → project-level config overrode user-level. Re-run Step 2's project-level cleanup.
- `graphify: ... ✗ Failed to connect` → pipx python path changed. Re-run Step 4 to re-resolve `$GRAPHIFY_PYTHON`.
- `graphify install` creates `.graphify/` in project root but no `graph.json` → run `graphify .` explicitly (Step 6).
- Skill tools fail with "graph not found" → graph built before the split. Run `python3 scripts/build-skill-graph.py` to generate `skill-graph.json`. Query script has a legacy fallback to `graph.json` for unmigrated clones.
- 530 "invalid file_type 'skill'" warnings during `graphify analyze` → old skill graph has legacy-typed nodes. Rebuild with `python3 scripts/build-skill-graph.py` (emits `document` with `category="skill"`).

---

### Phase 15: GSD — Harness-Aware Absorbed Integration

GSD is **absorbed into the base Z2A skills** (`phase-plan`, `deep-sweep`, `deep-build`, `verify`) delivered via Phase 10 (goatedskills rsync). This phase installs the cross-harness primitives those skills need and registers per-harness hooks ONLY where they have a semantic fit.

**Architecture principles** (from LLM council red-team, April 2026):

1. **Subtract first, add second.** The GSD hook layer was designed for GSD's command lifecycle. The absorbed skills bypass that lifecycle. Patching paths ≠ bridging the semantic gap. On Claude Code, only ONE of GSD's hooks (`gsd-read-injection-scanner`) is genuinely harness/lifecycle-agnostic. On OpenClaw, NONE of GSD's hooks map to OpenClaw's event taxonomy (`command`/`session`/`agent`/`gateway`/`message`). Other harnesses: TBD per runtime verification.
2. **LLM-driven gate selection replaces blanket registration.** At skill invocation, the runtime checks which harness protections already exist and skips duplicative gates. See `$SKILLS_DIR/lib/adaptive-gate-selection.md`.
3. **Observability via skill-gate-logger, not hook counting.** A cross-harness logger (`$SKILLS_DIR/lib/skill-gate-logger.sh`) records every gate decision to a harness-routed JSONL. This is the measurement layer — not a new hook stack.

---

**Step 1 — Detect harness** (sets HARNESS, CONFIG_DIR, AGENTS_DIR, COMMANDS_DIR, HOOKS_DIR):

```bash
detect_harness() {
  [ -n "$CLAW_HARNESS" ] && { echo "$CLAW_HARNESS"; return; }
  [ -f "${OPENCLAW_STATE_DIR:-$HOME/.openclaw}/openclaw.json" ] && { echo "openclaw"; return; }
  command -v openclaw >/dev/null 2>&1 && openclaw --version >/dev/null 2>&1 && { echo "openclaw"; return; }
  [ -n "$CLAUDECODE" ] || [ -f "$HOME/.claude/settings.json" ] && { echo "claude-code"; return; }
  [ -d "$HOME/.codex" ] && command -v codex >/dev/null 2>&1 && { echo "codex"; return; }
  [ -d "$HOME/.opencode" ] && { echo "opencode"; return; }
  [ -d "$HOME/.kilocode" ] || [ -d "$HOME/.kilo" ] && { echo "kilo"; return; }
  command -v gemini >/dev/null 2>&1 && { echo "gemini"; return; }
  echo "unknown"
}

HARNESS="$(detect_harness)"
echo "Detected harness: $HARNESS"

case "$HARNESS" in
  claude-code) CONFIG_DIR="$HOME/.claude";              HOOK_MODEL="settings-json-matchers" ;;
  openclaw)    CONFIG_DIR="${OPENCLAW_STATE_DIR:-$HOME/.openclaw}";  HOOK_MODEL="openclaw-hooks-subcommand" ;;
  codex)       CONFIG_DIR="$HOME/.codex";               HOOK_MODEL="profiles-no-hooks" ;;
  opencode)    CONFIG_DIR="$HOME/.opencode";            HOOK_MODEL="tbd-verify-first" ;;
  kilo)        CONFIG_DIR="$HOME/.kilocode";            HOOK_MODEL="tbd-verify-first" ;;
  gemini)      CONFIG_DIR="$HOME/.gemini";              HOOK_MODEL="after-tool-not-post" ;;
  *)           CONFIG_DIR="$HOME/.claude";              HOOK_MODEL="fallback-claude-code" ;;
esac

AGENTS_DIR="$CONFIG_DIR/agents"
COMMANDS_DIR="$CONFIG_DIR/commands"
HOOKS_DIR="$CONFIG_DIR/hooks/gsd"
GSD_PAYLOAD_DIR="$CONFIG_DIR/get-shit-done"
```

**OpenClaw note:** vanilla OpenClaw ships 4 bundled hooks (`boot-md`, `bootstrap-extra-files`, `command-logger`, `session-memory`). Custom projects may add project-level hooks in `./hooks/<name>/HOOK.md`. Do NOT assume either shape — check with `openclaw hooks list` if you need the current inventory.

---

**Step 2 — Clone GSD source:**

```bash
GSD_DIR="$HOME/get-shit-done"
if [ -d "$GSD_DIR/.git" ]; then
  cd "$GSD_DIR" && git pull origin main
else
  rm -rf "$GSD_DIR"
  git clone --depth 1 https://github.com/gsd-build/get-shit-done.git "$GSD_DIR"
fi
```

---

**Step 3 — Install GSD payload** (required — agents read from this tree):

```bash
rsync -a "$GSD_DIR/get-shit-done/" "$GSD_PAYLOAD_DIR/"
echo "GSD payload: $(find "$GSD_PAYLOAD_DIR" -type f 2>/dev/null | wc -l | tr -d ' ') files at $GSD_PAYLOAD_DIR"
```

---

**Step 4 — Install 33 GSD agents** (work on any harness that supports sub-agents):

```bash
mkdir -p "$AGENTS_DIR"
rsync -a "$GSD_DIR/agents/" "$AGENTS_DIR/"
echo "GSD agents: $(ls "$AGENTS_DIR/"gsd-*.md 2>/dev/null | wc -l | tr -d ' ') at $AGENTS_DIR"
```

---

**Step 5 — Install 4 top-level commands** (only these stayed distinct from absorbed skills):

```bash
mkdir -p "$COMMANDS_DIR"
for cmd in ship quick new-project map-codebase; do
  src="$GSD_DIR/commands/gsd/${cmd}.md"
  [ -f "$src" ] && cp "$src" "$COMMANDS_DIR/gsd-${cmd}.md"
done
echo "GSD top-level commands: $(ls "$COMMANDS_DIR/gsd-"{ship,quick,new-project,map-codebase}.md 2>/dev/null | wc -l | tr -d ' ') / 4"
```

---

**Step 6 — Install 11 GSD hooks (files only, registration is per-harness):**

```bash
mkdir -p "$HOOKS_DIR"
rsync -a "$GSD_DIR/hooks/" "$HOOKS_DIR/"
echo "GSD hook scripts: $(ls "$HOOKS_DIR" 2>/dev/null | wc -l | tr -d ' ') installed (registration varies by harness below)"
```

---

**Step 7 — Per-harness hook registration** (the key step — most harnesses get NOTHING registered here):

```bash
case "$HARNESS" in
  claude-code)
    # Register ONLY gsd-read-injection-scanner (harness/lifecycle-agnostic).
    # Add gsd-statusline under `statusLine` top-level key (NOT as PreToolUse/PostToolUse).
    # Idempotent Python merge into settings.json.
    python3 <<'PYEOF'
import json
from pathlib import Path

settings_path = Path.home() / ".claude" / "settings.json"
if not settings_path.exists():
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    data = {"hooks": {"PreToolUse": [], "PostToolUse": []}}
else:
    data = json.load(open(settings_path))

data.setdefault("hooks", {}).setdefault("PostToolUse", [])

def already(entries, needle):
    return any(needle in h.get("command", "")
               for e in entries for h in e.get("hooks", []))

if not already(data["hooks"]["PostToolUse"], "gsd-read-injection-scanner.js"):
    data["hooks"]["PostToolUse"].append({
        "matcher": "Read",
        "hooks": [{"type": "command",
                   "command": "node $HOME/.claude/hooks/gsd/gsd-read-injection-scanner.js",
                   "timeout": 5}]
    })
    print("Registered: PostToolUse Read → gsd-read-injection-scanner.js")

# statusLine is top-level, NOT a hook entry.
# Use absolute path (not $HOME) so the spawn survives transient cwd invalidation
# — avoids ENOENT posix_spawn '/bin/sh' errors when parent cwd is briefly dead.
if "statusLine" not in data:
    data["statusLine"] = {
        "type": "command",
        "command": f"node {Path.home()}/.claude/hooks/gsd/gsd-statusline.js"
    }
    print("Added statusLine: gsd-statusline.js (absolute path)")
else:
    print("Existing statusLine preserved (not clobbered)")

with open(settings_path, "w") as f:
    json.dump(data, f, indent=2)
PYEOF
    ;;

  openclaw)
    # SKIP GSD hook registration — no event-model fit.
    # OpenClaw's native hooks (`command`/`session`/`agent`/`gateway`/`message` events) cover
    # a different protection surface. If you want GSD-flavored protections in OpenClaw, design
    # native OpenClaw hooks against its event taxonomy — don't shim Claude Code ones.
    echo "OpenClaw detected — skipping GSD hook registration (no event-model compatibility)"
    echo "Native OpenClaw hooks visible via: openclaw hooks list"
    ;;

  codex|opencode|kilo|gemini)
    # TBD — these harnesses need hook-model verification before registration.
    # Codex uses profiles, not tool hooks.
    # OpenCode/Kilo: hook format not yet standardized in this setup.
    # Gemini uses AfterTool (not PostToolUse) — different event schema.
    echo "Harness '$HARNESS' hook model not yet verified — skipping registration"
    echo "Agents + payload + commands installed; register hooks manually after spec confirmation"
    ;;

  *)
    echo "Unknown harness — skipping hook registration"
    ;;
esac
```

---

**Step 8 — Universal: skill-gate-logger** (cross-harness observability):

The logger at `$SKILLS_DIR/lib/skill-gate-logger.sh` auto-routes logs to the right harness directory. It's delivered via Phase 10 (goatedskills rsync). Verify it landed:

```bash
if [ -x "$HOME/.claude/skills/lib/skill-gate-logger.sh" ]; then
  echo "skill-gate-logger: OK"
else
  echo "skill-gate-logger: MISSING — re-run Phase 10 (goatedskills sync)"
fi
```

The absorbed skills invoke this logger at every gate decision. The LLM reading the logs decides (at invocation time, not in a measurement window) which gates are redundant given the current harness's pre-existing protections — see `$SKILLS_DIR/lib/adaptive-gate-selection.md`.

---

**Step 9 — Create GSD quickstart guide:**

```bash
mkdir -p "$HOME/Desktop/Codespace/goatedskills/docs"
cat > "$HOME/Desktop/Codespace/goatedskills/docs/GSD-QUICKSTART.md" << 'GSDEOF'
# GSD — Harness-Aware Absorbed Integration

> GSD's 33 agents + patterns are absorbed into the base skills `phase-plan`, `deep-sweep`, `deep-build`, and `verify`. Run those, not GSD's individual commands. The skill runtime decides which internal gates to run based on the active harness.

## Absorbed Z2A Workflow
```
phase-plan   → plan.md (GSD discuss-mode + plan-checker + integration-checker absorbed)
deep-sweep   → research-brief.md (5-researcher parallel wave + synthesizer + Opus/Codex cross-verify)
deep-build   → execution with GSD gear layer (codebase-mapper, nyquist-auditor, executor, debugger, verifier)
verify       → goal-backward + 8-track cleanup + doc verification
```

## 4 Top-Level GSD Commands
| Command | Use When |
|---------|----------|
| /gsd-new-project | Initialize a new project from scratch |
| /gsd-map-codebase | Structural brief of existing codebase before changes |
| /gsd-quick | One-shot research + execute for small tasks |
| /gsd-ship | Create PR, run review, prep for merge |

## Hook Registration by Harness
| Harness | Hooks registered by setup-skill-packs | Reason |
|---------|---------------------------------------|--------|
| claude-code | 1 PostToolUse (read-injection-scanner) + 1 statusLine | Only the harness/lifecycle-agnostic hook; statusline via correct settings key |
| openclaw | 0 (agents+commands only) | No event-model fit — OpenClaw's command/session/agent/gateway/message taxonomy differs |
| codex/opencode/kilo/gemini | 0 (agents+commands only) | Hook model verification required per harness before registration |

## Adaptive Gate Selection (how the skills decide what to run)
At invocation, each skill:
1. Detects the active harness.
2. Enumerates pre-existing protections (ECC hooks on Claude Code, bundled hooks on OpenClaw, etc.).
3. Decides per-gate whether to run (no overlap) or skip (duplicative).
4. Logs the decision via `~/.claude/skills/lib/skill-gate-logger.sh` → per-harness JSONL at `{config_dir}/logs/skill-gates.jsonl`.

See `~/.claude/skills/lib/adaptive-gate-selection.md` for the gate↔harness overlap map.

## Absorption References
- `~/.claude/skills/plan/references/07_GSD_PLANNING_LAYER.md`
- `~/.claude/skills/deep-sweep/references/gsd-research-layer.md`
- `~/.claude/skills/deep-build/references/gsd-execution-layer.md`
- `~/.claude/skills/verify/references/01_PROCEDURE.md`
GSDEOF
echo "GSD quickstart guide updated"
```

---

**Step 10 — Verify:**

```bash
echo "=== GSD Installation ($HARNESS) ==="
echo "Harness:            $HARNESS"
echo "Config dir:         $CONFIG_DIR"
echo "GSD source repo:    $([ -d "$GSD_DIR/.git" ] && echo 'OK' || echo 'MISSING')"
echo "Payload:            $(find "$GSD_PAYLOAD_DIR" -type f 2>/dev/null | wc -l | tr -d ' ') files (expected ~200)"
echo "Agents (gsd-*):     $(ls "$AGENTS_DIR/"gsd-*.md 2>/dev/null | wc -l | tr -d ' ') (expected ~33)"
echo "Hook scripts:       $(ls "$HOOKS_DIR" 2>/dev/null | wc -l | tr -d ' ') (expected 11)"
echo "Top-level commands: $(ls "$COMMANDS_DIR/"gsd-{ship,quick,new-project,map-codebase}.md 2>/dev/null | wc -l | tr -d ' ') / 4"
echo "skill-gate-logger:  $([ -x "$HOME/.claude/skills/lib/skill-gate-logger.sh" ] && echo 'OK' || echo 'MISSING')"

# Harness-specific checks
case "$HARNESS" in
  claude-code)
    REGISTERED_HOOKS=$(python3 -c "import json; d=json.load(open('$HOME/.claude/settings.json')); n=sum(1 for ev in ['PreToolUse','PostToolUse'] for e in d.get('hooks',{}).get(ev,[]) for h in e.get('hooks',[]) if '/hooks/gsd/' in h.get('command','')); print(n)" 2>/dev/null)
    echo "Registered GSD hooks (should be 1): $REGISTERED_HOOKS"
    STATUSLINE=$(python3 -c "import json; d=json.load(open('$HOME/.claude/settings.json')); print('yes' if 'statusLine' in d else 'no')" 2>/dev/null)
    echo "statusLine key:     $STATUSLINE"
    ;;
  openclaw)
    echo "OpenClaw native hooks:"
    openclaw hooks list 2>/dev/null | head -10
    ;;
esac

echo "Absorbed skills:    $([ -f "$HOME/.claude/skills/plan/references/07_GSD_PLANNING_LAYER.md" ] && echo 'OK (via Phase 10)' || echo 'MISSING — run Phase 10 first')"
echo "Quickstart:         $([ -f "$HOME/Desktop/Codespace/goatedskills/docs/GSD-QUICKSTART.md" ] && echo 'OK' || echo 'MISSING')"
```


---

### Phase 14: Final Verification + Report

```bash
echo "============================================================"
echo "  FULL ENVIRONMENT AUDIT"
echo "============================================================"
echo ""

# Skill packs
GSTACK_COUNT=$(ls "$SKILLS_DIR" 2>/dev/null | grep "^gstack-" | wc -l | tr -d ' ')
ECC_COUNT=$(ls "$SKILLS_DIR/everything-claude-code/skills/" 2>/dev/null | wc -l | tr -d ' ')
TOTAL_COUNT=$(ls "$SKILLS_DIR" 2>/dev/null | wc -l | tr -d ' ')
AGENT_COUNT=$(ls "$HOME/.claude/agents/" 2>/dev/null | wc -l | tr -d ' ')
echo "Skills:"
echo "  gstack:           $GSTACK_COUNT (expected ~30)"
echo "  ECC:              $ECC_COUNT (expected 100+)"
echo "  Total in dir:     $TOTAL_COUNT"
echo "  Agents:           $AGENT_COUNT"

# Code intelligence
echo ""
echo "Code Intelligence:"
echo "  GitNexus:         $(gitnexus --version 2>/dev/null || echo 'NOT INSTALLED')"
echo "  Graphify:         $(graphify --help 2>&1 | head -1 || echo 'NOT INSTALLED')"

# MCP servers
echo ""
echo "MCP Servers:"
claude mcp list 2>/dev/null | grep -cE "Connected" | xargs -I{} echo "  Connected: {}"
claude mcp list 2>/dev/null | grep -cE "Failed|Needs" | xargs -I{} echo "  Issues:    {}"

# CLI tools
echo ""
echo "CLI Tools:"
echo "  node:    $(node --version 2>/dev/null || echo 'MISSING')"
echo "  bun:     $(bun --version 2>/dev/null || echo 'MISSING')"
echo "  codex:   $(codex --version 2>/dev/null || echo 'NOT INSTALLED')"
echo "  pipx:    $(pipx --version 2>/dev/null || echo 'MISSING')"
echo "  uv:      $(uv --version 2>/dev/null || echo 'MISSING')"

# MiniMax backend (from Phase 12.5)
echo ""
echo "MiniMax backend:"
if [ -d "$HOME/.claude/skills/minimax-setup" ]; then
  if command -v claude-mm >/dev/null 2>&1 && command -v ct-mm >/dev/null 2>&1; then
    if [ -r "$HOME/.config/minimax/token-plan.key" ] && [ -s "$HOME/.config/minimax/token-plan.key" ]; then
      # Full end-to-end verify including network probe
      bash "$HOME/.claude/skills/minimax-setup/scripts/verify.sh" 2>&1 | sed 's/^/  /'
    else
      echo "  wrappers on PATH but key missing (add later: bash $HOME/.claude/skills/minimax-setup/scripts/install.sh)"
    fi
  else
    echo "  skill present but wrappers not on PATH — re-run Phase 12.5"
  fi
else
  echo "  minimax-setup skill not installed (sync goatedskills repo to pull it in)"
fi

echo ""
echo "============================================================"
echo "  SETUP COMPLETE"
echo "============================================================"
```

---

## Phase Summary

| # | Phase | Dependencies | Optional? |
|---|-------|-------------|-----------|
| 1 | Environment Detection | — | No |
| 2 | System Dependencies (bun, pipx, uv, codex) | — | No |
| 3 | Install gstack | bun (2) | No |
| 4 | Install ECC | node (2) | No |
| 5 | Fix YAML Frontmatter | ECC (4) | No |
| 6 | Wire Up ECC Agents | ECC (4) | No |
| 7 | Wire Up ECC Commands | ECC (4) | Yes |
| 8 | Install ECC Rules | ECC (4) | Yes |
| 9 | Install ECC Contexts | ECC (4) | Yes |
| 10 | Goatedskills Sync | git | No |
| 11 | Hooks + Patches | ECC (4) | Hooks optional, patches mandatory if hooks enabled |
| 12 | MCP Essentials | codex CLI (2) | No |
| 12.5 | MiniMax Coding Plan Backend | Goatedskills (10) | Yes — skipped if no Token Plan key |
| 13 | Code Intelligence | pipx (2), MCP (12) | Recommended |
| 14 | Final Verification | all above | No |
| 15 | Get Shit Done (GSD) — Absorbed | git + Goatedskills (10) | No (enhanced skills come from Phase 10) |

---

## Updating

```bash
# gstack
cd "$SKILLS_DIR/gstack" && git stash && git pull origin main && git stash drop 2>/dev/null; true
export PATH="$HOME/.bun/bin:$PATH" && cd "$SKILLS_DIR/gstack" && ./setup --prefix

# ECC
cd "$SKILLS_DIR/everything-claude-code" && git stash && git pull origin main && git stash drop 2>/dev/null; true
cd "$SKILLS_DIR/everything-claude-code" && npm install --no-audit --no-fund --loglevel=error

# Goatedskills
cd ~/Desktop/Codespace/goatedskills && git pull --ff-only
# Then re-run Phase 10 rsync to distribute new skills

# GitNexus
npm update -g gitnexus

# Graphify
pipx upgrade graphifyy

# Codex
npm update -g @openai/codex
```

Or use `/gstack-upgrade` for gstack self-update, `/pull-skills` for goatedskills sync.

---

## Troubleshooting

**"bun is required but not installed"** — Run `export PATH="$HOME/.bun/bin:$PATH"` before the setup command.

**"destination path already exists"** — Partial clone. `rm -rf "$SKILLS_DIR/gstack"` and re-clone.

**YAML warnings after fixing** — Restart Claude Code or start a new session.

**"Playwright Chromium could not be launched"** — `cd "$SKILLS_DIR/gstack" && bunx playwright install chromium`

**ECC hooks blocking tool execution** — Remove the hook from `~/.claude/settings.json` `hooks.PreToolUse` array.

**Phantom "hook error" label** — Run Phase 11 patches (idempotent). See anthropics/claude-code#17088.

**Agent not showing up** — `ls -la ~/.claude/agents/<name>.md` — verify symlink isn't broken.

**Python 3.10+ not found** — `brew install python@3.13` (Mac) or `sudo apt install python3.13` (Linux).

**Codex CLI not working** — Set `OPENAI_API_KEY` in `~/.zshrc` or `~/.bashrc`.

**`claude-mm: command not found` after Phase 12.5** — `~/.local/bin` isn't on PATH. Add `export PATH="$HOME/.local/bin:$PATH"` to your shell rc. Phase 2 does this for new installs; older bootstraps may have missed it.

**MiniMax wrappers installed but `llm-council` fails at MiniMax step** — Key file missing. Run `bash ~/.claude/skills/minimax-setup/scripts/install.sh` on an interactive terminal and paste the key when prompted, or verify with `bash ~/.claude/skills/minimax-setup/scripts/verify.sh`.

**MiniMax returns 401** — Key is stale or malformed. Rotate at https://platform.minimax.io/subscribe/coding-plan and re-save via the install script.
