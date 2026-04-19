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
| Agents | ECC | 30 specialized subagents |
| Commands | ECC | 60 slash commands |
| Rules | ECC | 14 language-specific rule sets |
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
  else curl -LsSf https://astral.sh/uv/install.sh | sh; fi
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

### Phase 13: Code Intelligence (GitNexus + Graphify)

Install the dual code graph stack. Both power deep-sweep and deep-build structural awareness.

**GitNexus (code graph — AST, impact analysis, MCP tools):**

```bash
npm install -g gitnexus 2>&1 | tail -3
gitnexus --version

# Setup (auto-detects all editors, installs MCP + skills + hooks)
gitnexus setup

# Fix MCP command to use global binary (npx caching breaks)
claude mcp remove gitnexus -s user 2>/dev/null
claude mcp add -s user gitnexus -- gitnexus mcp

# Index current repo (if in a git repo)
if [ -d ".git" ]; then
  gitnexus analyze --embeddings --skills 2>&1 | tail -5
fi
```

**Graphify (knowledge graph — code + docs + images, multimodal):**

```bash
# Install (pipx available from Phase 2)
PYTHON=$(python3.13 -c "print('ok')" 2>/dev/null && echo "python3.13" || echo "python3")
pipx install graphifyy --python "$PYTHON" 2>&1 | tail -3

# Install MCP dependency
pipx inject graphifyy mcp 2>&1 | tail -3

# Install skill + hooks + always-on
graphify install                    # skill file
graphify hook install               # git post-commit + post-checkout
graphify claude install             # CLAUDE.md + PreToolUse hook

# Register MCP server
GRAPHIFY_PYTHON="$(pipx environment --value PIPX_LOCAL_VENVS 2>/dev/null || echo "$HOME/.local/pipx/venvs")/graphifyy/bin/python"
claude mcp remove graphify -s user 2>/dev/null
claude mcp add -s user graphify -- "$GRAPHIFY_PYTHON" -m graphify.serve
```

AskUserQuestion: "Configure graphify for other platforms? Options: codex, claw, opencode, droid, all, none"

**Verify both:**

```bash
echo "=== GitNexus ===" && gitnexus --version && (gitnexus status 2>/dev/null || echo "No index yet")
echo "=== Graphify ===" && graphify --help 2>&1 | head -1 && ([ -f graphify-out/graph.json ] && echo "Graph: exists" || echo "Graph: not built yet")
echo "=== MCP ===" && claude mcp list 2>/dev/null | grep -iE "gitnexus|graphify"
```

---

### Phase 15: Get Shit Done (GSD)

Install the GSD multi-agent meta-prompting framework. GSD solves context rot via fresh 200K-token context windows per wave and 21 specialized agents. Deeply integrated with your MiniMax-M2.7 setup.

**Clone GSD:**
```bash
GSD_DIR="$HOME/get-shit-done"

if [ -d "$GSD_DIR/.git" ]; then
  cd "$GSD_DIR" && git pull origin main
else
  rm -rf "$GSD_DIR"
  git clone --depth 1 https://github.com/gsd-build/get-shit-done.git "$GSD_DIR"
fi
```

**Install commands (slash commands for every GSD operation):**
```bash
mkdir -p "$HOME/.claude/commands"
for cmd in "$GSD_DIR"/commands/*.md; do
  [ -f "$cmd" ] || continue
  name="gsd-$(basename "$cmd" .md)"
  ln -sf "$cmd" "$HOME/.claude/commands/$name"
done
echo "GSD commands: $(ls "$HOME/.claude/commands/"gsd-* 2>/dev/null | wc -l | tr -d ' ') installed"
```

**Install agents (21 specialized subagents):**
```bash
mkdir -p "$HOME/.claude/agents"
for agent in "$GSD_DIR"/agents/*.md; do
  [ -f "$agent" ] || continue
  name="gsd-$(basename "$agent" .md)"
  ln -sf "$agent" "$HOME/.claude/agents/$name.md"
done
echo "GSD agents: $(ls "$HOME/.claude/agents/"gsd-* 2>/dev/null | wc -l | tr -d ' ') installed"
```

**Install workflows (78 phase-oriented workflows):**
```bash
mkdir -p "$HOME/.claude/workflows"
for wf in "$GSD_DIR"/workflows/*.md; do
  [ -f "$wf" ] || continue
  name="gsd-$(basename "$wf" .md)"
  ln -sf "$wf" "$HOME/.claude/workflows/$name.md"
done
echo "GSD workflows: $(ls "$HOME/.claude/workflows/"gsd-* 2>/dev/null | wc -l | tr -d ' ') installed"
```

**Install references (agent system documentation):**
```bash
mkdir -p "$HOME/.claude/references"
for ref in "$GSD_DIR"/references/*.md; do
  [ -f "$ref" ] || continue
  name="gsd-$(basename "$ref" .md)"
  ln -sf "$ref" "$HOME/.claude/references/$name.md"
done
```

**Install hooks (10 GSD hooks):**
```bash
mkdir -p "$HOME/.claude/hooks/gsd"
for hook in "$GSD_DIR"/hooks/*.js; do
  [ -f "$hook" ] || continue
  cp "$hook" "$HOME/.claude/hooks/gsd/"
done
echo "GSD hooks: $(ls "$HOME/.claude/hooks/gsd/" 2>/dev/null | wc -l | tr -d ' ') installed"
```

**Register GSD hooks in settings.json** (append to existing hooks array):

```bash
node -e "
const fs = require('fs');
const settings = process.env.HOME + '/.claude/settings.json';
const data = JSON.parse(fs.readFileSync(settings, 'utf8'));

// GSD hooks to add
const gsdHooks = [
  {
    matcher: 'Bash',
    hooks: [{
      type: 'command',
      command: 'node ~/.claude/hooks/gsd/gsd-context-monitor.js',
      timeout: 10,
      statusMessage: 'Checking GSD context budget...'
    }]
  },
  {
    matcher: 'Bash',
    hooks: [{
      type: 'command',
      command: 'node ~/.claude/hooks/gsd/gsd-prompt-guard.js',
      timeout: 5,
      statusMessage: 'Validating GSD prompt structure...'
    }]
  }
];

// Merge into existing hooks
if (!data.hooks) data.hooks = {};
if (!data.hooks.PreToolUse) data.hooks.PreToolUse = [];
if (!data.hooks.PostToolUse) data.hooks.PostToolUse = [];

data.hooks.PreToolUse.push(...gsdHooks);
data.hooks.PostToolUse.push({
  matcher: 'Bash',
  hooks: [{
    type: 'command',
    command: 'node ~/.claude/hooks/gsd/gsd-statusline.js',
    timeout: 5,
    async: true
  }]
});

fs.writeFileSync(settings, JSON.stringify(data, null, 2));
console.log('GSD hooks registered in settings.json');
"
```

**Create GSD quickstart guide:**
```bash
mkdir -p "$HOME/Desktop/Codespace/goatedskills/docs"
cat > "$HOME/Desktop/Codespace/goatedskills/docs/GSD-QUICKSTART.md" << 'GSDEOF'
# GSD — Get Shit Done

> Multi-agent framework solving context rot via fresh 200K-token context windows + 21 specialized agents.

## 21 Agents
- Research: project-researcher, phase-researcher, ui-researcher, assumptions-analyzer, advisor-researcher, research-synthesizer
- Planning: gsd-planner, gsd-roadmapper, plan-checker, integration-checker, ui-checker
- Execution: gsd-executor, gsd-verifier, nyquist-auditor, ui-auditor, security-auditor, codebase-mapper
- Meta: gsd-debugger, user-profiler, doc-writer, doc-verifier

## Core Commands
| Command | Use When |
|---------|----------|
| /gsd-new-project | Starting from scratch |
| /gsd-map-codebase | Understanding existing project |
| /gsd-discuss-phase | Exploring a phase |
| /gsd-plan-phase | Creating phase plan |
| /gsd-execute-phase | Running a phase |
| /gsd-verify-work | Checking output |
| /gsd-quick | One-shot task |
| /gsd-ship | Final review + merge |

## Wave Model
Wave 0 (Research) → Wave 1 (Planning) → Wave 2 (Execution) → Wave 3 (Ship)
Each wave = fresh context window. No context rot.

## Your MiniMax Setup
All GSD agent teams use model: "MiniMax-M2.7" via the Agent tool's model parameter.
GSD_MODEL_PROFILE=balanced (default: balanced/quality/budget/inherit)
GSDEOF
echo "GSD quickstart guide created"
```

**Verify GSD installation:**
```bash
echo "=== GSD Installation ==="
echo "GSD repo:    $([ -d "$GSD_DIR/.git" ] && echo 'OK' || echo 'MISSING')"
echo "Commands:    $(ls "$HOME/.claude/commands/"gsd-* 2>/dev/null | wc -l | tr -d ' ') (expected ~20)"
echo "Agents:      $(ls "$HOME/.claude/agents/"gsd-* 2>/dev/null | wc -l | tr -d ' ') (expected ~21)"
echo "Workflows:   $(ls "$HOME/.claude/workflows/"gsd-* 2>/dev/null | wc -l | tr -d ' ') (expected ~78)"
echo "Hooks:       $(ls "$HOME/.claude/hooks/gsd/ 2>/dev/null | wc -l | tr -d ' ') (expected ~10)"
echo "Quickstart:  $([ -f "$HOME/Desktop/Codespace/goatedskills/docs/GSD-QUICKSTART.md" ] && echo 'OK' || echo 'MISSING')"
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
| 13 | Code Intelligence | pipx (2), MCP (12) | Recommended |
| 14 | Final Verification | all above | No |
| 15 | Get Shit Done (GSD) | git | No |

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
