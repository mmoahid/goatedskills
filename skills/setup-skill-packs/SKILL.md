---
name: setup-skill-packs
description: "Bootstrap a fresh Claude Code environment with gstack (Garry Tan) + everything-claude-code (Affaan Mustafa) skill packs: installs skills, agents, commands, rules, contexts, and optionally hooks/MCP configs."
---

# Setup Skill Packs

One-shot bootstrap that installs **gstack** and **everything-claude-code** into a Claude Code environment. Covers the full stack: skills, agents, commands, rules, contexts, YAML fixes, and optional hooks/MCP integration.

## When to Use

- Fresh machine or fresh Claude Code install
- Setting up a new user's environment
- Rebuilding after a nuke of `~/.claude/` or `~/.openclaw/`
- Onboarding a team member onto the OpenClaw harness

## Prerequisites

- Git installed
- Node.js >= 18 installed
- Internet access (clones from GitHub)

## What Gets Installed

| Layer | gstack (garrytan/gstack) | ECC (affaan-m/everything-claude-code) |
|-------|--------------------------|---------------------------------------|
| Skills | 30 sprint-workflow skills (review, ship, QA, CSO, design, etc.) | 135+ coding standards, patterns, frameworks |
| Agents | 0 (roles encoded in skill prompts) | 30 specialized subagents with tool restrictions |
| Commands | 0 (skills act as slash commands) | 60 slash commands (/tdd, /plan, /e2e, /code-review, etc.) |
| Rules | 0 | 14 language-specific rule sets (common, TS, Python, Go, Rust, Java, etc.) |
| Contexts | 0 | 3 mode contexts (dev, review, research) |
| Hooks | 0 | 8 PreToolUse hooks (security, quality, tmux, compaction) |
| MCP Configs | 0 | 22 server templates (GitHub, Supabase, Vercel, Playwright, etc.) |
| Binaries | browse (Playwright headless browser), design (GPT Image API) | 0 |

---

## Procedure

### Phase 1: Environment Detection

Determine the skills directory. The canonical layout is:
- Skills live at `~/.openclaw/skills/` symlinked as `~/.claude/skills`
- If `~/.claude/skills` is a real directory (not a symlink), use it directly
- If neither exists, create `~/.claude/skills/`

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

Check what already exists to decide clone vs update:

```bash
[ -d "$SKILLS_DIR/gstack" ] && echo "gstack: EXISTS (will update)" || echo "gstack: NOT FOUND (will clone)"
[ -d "$SKILLS_DIR/everything-claude-code" ] && echo "ECC: EXISTS (will update)" || echo "ECC: NOT FOUND (will clone)"
```

### Phase 2: Install Dependencies

**Bun** (required by gstack for building the browse binary):

```bash
if ! command -v bun >/dev/null 2>&1; then
  curl -fsSL https://bun.sh/install | bash
  export PATH="$HOME/.bun/bin:$PATH"
fi
bun --version
```

IMPORTANT: If bun was just installed, you MUST run `export PATH="$HOME/.bun/bin:$PATH"` before every subsequent bash block. The PATH does not persist between bash invocations.

### Phase 3: Install gstack

**Clone or update:**

```bash
if [ -d "$SKILLS_DIR/gstack/.git" ]; then
  cd "$SKILLS_DIR/gstack" && git pull origin main
else
  rm -rf "$SKILLS_DIR/gstack"  # clean up partial clones
  git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git "$SKILLS_DIR/gstack"
fi
```

**Run setup with --prefix:**

Use `--prefix` to namespace all gstack skills as `gstack-*`. This avoids collisions with existing skills (e.g., your existing `/review` skill won't be shadowed by gstack's `/review`).

```bash
export PATH="$HOME/.bun/bin:$PATH"
cd "$SKILLS_DIR/gstack" && ./setup --prefix
```

The setup script will:
1. `bun install` -- install Playwright, Anthropic SDK, diff
2. `bun run build` -- generate SKILL.md from .tmpl templates, compile browse binary, compile design binary
3. Ensure Playwright Chromium is installed (downloads ~150MB on first run)
4. Create `~/.gstack/` global state directory
5. Symlink each skill subdirectory into the parent as `gstack-<name>` -> `gstack/<name>`

Expected output ends with: `gstack ready (claude).`

**What you get (30 skills):**

Planning:
- `/gstack-office-hours` -- YC-style startup diagnostic
- `/gstack-plan-ceo-review` -- CEO/founder-mode plan challenge
- `/gstack-plan-design-review` -- designer's eye plan audit
- `/gstack-plan-eng-review` -- eng manager execution review
- `/gstack-autoplan` -- sequential CEO -> design -> eng pipeline

Building:
- `/gstack-design-consultation` -- design system from scratch
- `/gstack-design-review` -- visual QA + fix loop
- `/gstack-design-shotgun` -- multiple AI design variants
- `/gstack-connect-chrome` -- real Chrome with side panel

Review & Analysis:
- `/gstack-review` -- pre-landing PR review (SQL safety, LLM trust boundaries)
- `/gstack-investigate` -- systematic root-cause debugging
- `/gstack-codex` -- OpenAI Codex second opinion
- `/gstack-cso` -- OWASP Top 10 + STRIDE security audit

QA & Testing:
- `/gstack-qa` -- full QA + fix loop
- `/gstack-qa-only` -- report-only QA (no fixes)
- `/gstack-browse` -- headless browser navigation and screenshots
- `/gstack-benchmark` -- performance regression detection
- `/gstack-canary` -- post-deploy monitoring

Deployment:
- `/gstack-ship` -- full ship workflow (test, review, version, changelog, PR)
- `/gstack-land-and-deploy` -- merge -> deploy -> canary verify
- `/gstack-setup-deploy` -- one-time deploy platform config
- `/gstack-document-release` -- post-ship doc updates

Safety:
- `/gstack-careful` -- warns before destructive commands
- `/gstack-freeze` / `/gstack-unfreeze` -- directory-scoped edit locks
- `/gstack-guard` -- careful + freeze combined

Utility:
- `/gstack-retro` -- weekly engineering retrospective
- `/gstack-learn` -- manage project learnings across sessions
- `/gstack-setup-browser-cookies` -- import cookies from real Chrome
- `/gstack-upgrade` -- self-update

### Phase 4: Install everything-claude-code

**Clone or update:**

```bash
if [ -d "$SKILLS_DIR/everything-claude-code/.git" ]; then
  cd "$SKILLS_DIR/everything-claude-code" && git pull origin main
else
  rm -rf "$SKILLS_DIR/everything-claude-code"
  git clone --depth 1 https://github.com/affaan-m/everything-claude-code.git "$SKILLS_DIR/everything-claude-code"
fi
```

**Install npm dependencies:**

```bash
cd "$SKILLS_DIR/everything-claude-code" && npm install --no-audit --no-fund --loglevel=error
```

### Phase 5: Fix Known YAML Frontmatter Issues

ECC's translated docs (`docs/ja-JP/`, `docs/zh-CN/`, `docs/zh-TW/`, `docs/tr/`) have two recurring bugs that cause Claude Code to skip loading those skills:

**Bug 1: Unquoted colons in `description:`**

YAML interprets colons in unquoted strings as mapping separators. Example:
```yaml
# BROKEN:
description: Verification loop for Spring Boot projects: build, tests, scans
# FIXED:
description: "Verification loop for Spring Boot projects: build, tests, scans"
```

Some zh-CN files also have `license: Apache-2.0` concatenated onto the end of the description line. Split it onto its own line.

**Bug 2: Missing `---` frontmatter delimiters**

Some translated skills lack frontmatter entirely. Add:
```yaml
---
name: <directory-name>
description: "<brief English description>"
---
```

**Affected locales:** ja-JP (~4 files), zh-CN (~10 files), zh-TW (~2 files), tr (~1 file).

Use the Agent tool to read and fix all broken files in parallel. To find them:

```bash
cd "$SKILLS_DIR/everything-claude-code"
find docs -name "SKILL.md" -exec sh -c 'head -1 "$1" | grep -q "^---$" || echo "MISSING FRONTMATTER: $1"' _ {} \;
```

### Phase 6: Wire Up ECC Agents

ECC ships 30 specialized agents as markdown files with YAML frontmatter (name, description, tools, model). Symlink them into `~/.claude/agents/`:

```bash
mkdir -p "$HOME/.claude/agents"
ln -sf "$SKILLS_DIR/everything-claude-code/agents/"*.md "$HOME/.claude/agents/"
```

**What you get (30 agents):**

| Category | Agents | Model | Tools |
|----------|--------|-------|-------|
| Architecture | architect | sonnet | Read, Grep, Glob, Bash |
| Planning | planner, chief-of-staff | sonnet | Read, Grep, Glob, Bash |
| Code Review | code-reviewer, security-reviewer | sonnet | Read, Grep, Glob, Bash |
| Language Reviewers | typescript-reviewer, python-reviewer, go-reviewer, rust-reviewer, java-reviewer, kotlin-reviewer, cpp-reviewer, flutter-reviewer | sonnet | Read, Grep, Glob, Bash |
| Domain Reviewers | database-reviewer, healthcare-reviewer | sonnet | Read, Grep, Glob, Bash |
| Build Resolvers | build-error-resolver, go-build-resolver, rust-build-resolver, java-build-resolver, kotlin-build-resolver, cpp-build-resolver, pytorch-build-resolver | sonnet | Read, Grep, Glob, Bash |
| Workflow | tdd-guide, e2e-runner, doc-updater, docs-lookup, refactor-cleaner, performance-optimizer, harness-optimizer, loop-operator | sonnet | Read, Grep, Glob, Bash |

Agents run on **Sonnet by default** for speed. To change a specific agent's model, edit the `model:` field in `~/.claude/agents/<name>.md`.

### Phase 7: Wire Up ECC Commands (Optional)

ECC's 60 slash commands live at `everything-claude-code/commands/`. They are auto-discovered as skills since ECC is under the skills directory. If you want them additionally available as `~/.claude/commands/`:

```bash
mkdir -p "$HOME/.claude/commands"
for cmd in "$SKILLS_DIR/everything-claude-code/commands/"*.md; do
  name="ecc-$(basename "$cmd")"
  ln -sf "$cmd" "$HOME/.claude/commands/$name"
done
```

**Key commands:**

| Command | Purpose |
|---------|---------|
| `/tdd` | Test-driven development workflow |
| `/plan` | Implementation planning |
| `/e2e` | Generate and run E2E tests |
| `/code-review` | Security + quality review |
| `/build-fix` | Fix build errors |
| `/verify` | Run full verification loop |
| `/quality-gate` | Pre-merge quality checks |
| `/refactor-clean` | Refactor + cleanup pass |
| `/learn` | Extract patterns from session |
| `/skill-create` | Generate skills from git history |
| `/orchestrate` | Multi-agent task orchestration |
| `/devfleet` | Parallel agent dispatch |
| `/save-session` / `/resume-session` | Session persistence |
| `/context-budget` | Monitor context usage |
| `/prompt-optimize` | Optimize prompt efficiency |
| `/checkpoint` | Save progress checkpoint |

Language-specific: `/go-review`, `/go-test`, `/go-build`, `/rust-review`, `/rust-test`, `/rust-build`, `/python-review`, `/cpp-review`, `/cpp-test`, `/cpp-build`, `/kotlin-review`, `/kotlin-test`, `/kotlin-build`, `/gradle-build`

NOTE: Prefix with `ecc-` to avoid collisions with existing commands (e.g., your existing `build.md` and `phase-plan.md`). Skip this step if you don't want command-level access -- the skills are already discoverable.

### Phase 8: Install ECC Rules (Optional)

ECC ships language-specific coding rules. Install the ones relevant to your stack:

```bash
mkdir -p "$HOME/.claude/rules"

# Always install common rules (security, git workflow, testing, coding style)
ln -sf "$SKILLS_DIR/everything-claude-code/rules/common/"*.md "$HOME/.claude/rules/"

# Install language-specific rules (pick what you use):
# ln -sf "$SKILLS_DIR/everything-claude-code/rules/typescript/"*.md "$HOME/.claude/rules/"
# ln -sf "$SKILLS_DIR/everything-claude-code/rules/python/"*.md "$HOME/.claude/rules/"
# ln -sf "$SKILLS_DIR/everything-claude-code/rules/golang/"*.md "$HOME/.claude/rules/"
# ln -sf "$SKILLS_DIR/everything-claude-code/rules/rust/"*.md "$HOME/.claude/rules/"
# ln -sf "$SKILLS_DIR/everything-claude-code/rules/java/"*.md "$HOME/.claude/rules/"
```

**Common rules include:** `security.md` (OWASP checklist), `git-workflow.md` (conventional commits), `testing.md` (coverage requirements), `coding-style.md` (naming, formatting), `code-review.md` (review standards), `patterns.md` (design patterns), `performance.md` (optimization rules), `agents.md` (agent usage guidelines), `hooks.md` (hook development rules), `development-workflow.md` (workflow standards).

**Language rules available for:** TypeScript, Python, Go, Rust, Java, Kotlin, C++, C#, Swift, PHP, Perl.

AskUserQuestion: "Which language rules should I install? Options: typescript, python, golang, rust, java, kotlin, cpp, csharp, swift, php, perl (or 'all' / 'none')"

### Phase 9: Install ECC Contexts (Optional)

ECC provides 3 mode contexts that shape Claude's behavior:

- **dev.md** -- "Write code first, explain after. Prefer working solutions over perfect."
- **review.md** -- Review mode behavior guidelines
- **research.md** -- Research mode behavior guidelines

```bash
mkdir -p "$HOME/.claude/contexts"
ln -sf "$SKILLS_DIR/everything-claude-code/contexts/"*.md "$HOME/.claude/contexts/"
```

### Phase 10: Review ECC Hooks (Optional -- DO NOT auto-enable)

ECC ships 8 PreToolUse hooks that enforce quality and security. **Do NOT blindly enable these** -- review each one first, as they can block tool execution.

| Hook | What it does | Impact |
|------|-------------|--------|
| block-no-verify | Blocks `--no-verify` flag on git commits | **Blocking** -- prevents bypassing pre-commit hooks |
| auto-tmux-dev | Auto-starts dev servers in tmux | Non-blocking |
| tmux-reminder | Reminds to use tmux for long commands | Non-blocking |
| git-push-reminder | Reminds to review before git push | Non-blocking |
| commit-quality | Pre-commit lint, message format, secret detection | **Blocking** -- can reject commits |
| doc-file-warning | Warns about non-standard doc files | Non-blocking (warn only) |
| suggest-compact | Suggests manual compaction at intervals | Non-blocking |
| continuous-learning | Observes tool usage patterns | Non-blocking |

To enable hooks, merge the relevant entries from `everything-claude-code/hooks/hooks.json` into your `~/.claude/settings.json` under the `hooks` key. The hooks reference scripts via `${CLAUDE_PLUGIN_ROOT}` which resolves to the ECC install path.

AskUserQuestion: "Would you like to enable any ECC hooks? I recommend starting with `block-no-verify` and `commit-quality` for safety, or 'none' to skip."

### Phase 11: Review ECC MCP Configs (Optional)

ECC provides 22 MCP server templates at `everything-claude-code/mcp-configs/mcp-servers.json`. These are **templates with placeholder values** -- do NOT copy blindly.

Useful ones to consider:
- `github` -- GitHub operations (needs PAT)
- `playwright` -- Browser automation
- `context7` -- Live documentation lookup
- `vercel` -- Vercel deployments (HTTP, no auth needed)
- `cloudflare-docs` -- Cloudflare docs search (HTTP, no auth needed)
- `magic` -- Magic UI components

Check what MCP servers the user already has configured:

```bash
cat "$HOME/.claude/settings.json" | grep -A1 '"mcpServers"'
```

Only add servers that don't conflict with existing config. For HTTP servers (no secrets needed), add directly. For servers requiring API keys, AskUserQuestion for each key.

### Phase 12: Verify Installation

```bash
# gstack skills linked
GSTACK_COUNT=$(ls "$SKILLS_DIR" | grep "^gstack-" | wc -l)
echo "gstack skills: $GSTACK_COUNT (expected ~30)"

# ECC skills
ECC_SKILL_COUNT=$(ls "$SKILLS_DIR/everything-claude-code/skills/" 2>/dev/null | wc -l)
echo "ECC skills: $ECC_SKILL_COUNT (expected 100+)"

# ECC agents
AGENT_COUNT=$(ls "$HOME/.claude/agents/" 2>/dev/null | wc -l)
echo "Agents wired: $AGENT_COUNT (expected 30)"

# ECC commands (if installed)
CMD_COUNT=$(ls "$HOME/.claude/commands/" 2>/dev/null | wc -l)
echo "Commands: $CMD_COUNT"

# Rules (if installed)
RULE_COUNT=$(ls "$HOME/.claude/rules/" 2>/dev/null | wc -l)
echo "Rules: $RULE_COUNT"

# Browse binary
[ -x "$SKILLS_DIR/gstack/browse/dist/browse" ] && echo "Browse binary: OK" || echo "Browse binary: MISSING"

# Settings intact
echo "Settings check:"
cat "$HOME/.claude/settings.json" | head -3
```

### Phase 13: Report

```
============================================================
  SETUP COMPLETE
============================================================

  gstack (garrytan/gstack)
    Skills:     <N> linked (gstack-* prefixed)
    Browse:     <path to binary>
    Bun:        <version>

  everything-claude-code (affaan-m/everything-claude-code)
    Skills:     <N> discoverable
    Agents:     <N> wired to ~/.claude/agents/
    Commands:   <N> (if installed)
    Rules:      <N> (if installed)
    Contexts:   <N> (if installed)
    Hooks:      <status>
    YAML fixes: <N> files patched

  Quick test:
    /gstack-review    -- PR review
    /gstack-qa        -- QA test + fix
    /gstack-ship      -- ship workflow
    /gstack-cso       -- security audit

============================================================
```

### Phase 14: Code Intelligence (GitNexus + Graphify)

Install the dual code graph stack. Both are optional but strongly recommended — they power deep-sweep and deep-build's structural awareness.

**GitNexus (code graph — AST, impact analysis, MCP tools):**

```bash
# Install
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
# Install (requires Python 3.10+)
PYTHON=$(python3.13 -c "print('ok')" 2>/dev/null && echo "python3.13" || echo "python3")
pipx install graphifyy --python "$PYTHON" 2>&1 | tail -3

# Install skill + hooks + always-on
graphify install                    # skill file
graphify hook install               # git post-commit + post-checkout
graphify claude install             # CLAUDE.md + PreToolUse hook

# Platform-specific always-on (pick your platforms):
# graphify codex install            # AGENTS.md for Codex
# graphify claw install             # AGENTS.md for OpenClaw
# graphify opencode install         # AGENTS.md for OpenCode
# graphify droid install            # AGENTS.md for Factory Droid
```

AskUserQuestion: "Which platforms should I configure graphify for? Options: claude (already done), codex, claw, opencode, droid, all, none"

**Build the initial knowledge graph (optional, uses LLM tokens):**

```bash
# Only if the user wants the full multimodal graph now:
# /graphify .
```

**Verify both:**

```bash
echo "=== GitNexus ===" && gitnexus --version && (gitnexus status 2>/dev/null || echo "No index yet")
echo "=== Graphify ===" && graphify --help 2>&1 | head -1 && ([ -f graphify-out/graph.json ] && echo "Graph: exists" || echo "Graph: not built yet")
echo "=== MCP ===" && claude mcp list 2>/dev/null | grep -i gitnexus
```

**What you get:**

| Tool | What it provides | Cost |
|------|-----------------|------|
| GitNexus | `impact`, `context`, `detect_changes`, `rename` — code-level precision via MCP | Free (AST) |
| Graphify | God nodes, communities, cross-doc connections — multimodal knowledge graph | Free (AST) / LLM (semantic) |
| Both in deep-sweep | Phase 0 preflight + Phase 1 agent context + Phase 5 cross-comparison | Wired into skill |
| Both in deep-build | Gear 0 preflight + Gear 2 eng review + Gear 3b sync + Gear 4 review | Wired into skill |

## Updating

To update either pack later:

```bash
# gstack
cd "$SKILLS_DIR/gstack" && git pull origin main && export PATH="$HOME/.bun/bin:$PATH" && ./setup --prefix

# everything-claude-code
cd "$SKILLS_DIR/everything-claude-code" && git pull origin main && npm install --no-audit --no-fund --loglevel=error
```

Or use `/gstack-upgrade` for gstack self-update.

```bash
# GitNexus
npm update -g gitnexus

# Graphify
pipx upgrade graphifyy
```

## Troubleshooting

**"bun is required but not installed"** -- Bun was installed but not in PATH. Run `export PATH="$HOME/.bun/bin:$PATH"` before the setup command.

**"destination path already exists and is not an empty directory"** -- Partial clone from a previous attempt. Remove it: `rm -rf "$SKILLS_DIR/gstack"` and re-clone.

**YAML warnings after fixing** -- Stale from previous session load. Restart Claude Code or start a new session.

**"Playwright Chromium could not be launched"** -- Run `cd "$SKILLS_DIR/gstack" && bunx playwright install chromium` manually.

**ECC hooks blocking tool execution** -- Disable the offending hook in `~/.claude/settings.json` by removing it from the `hooks.PreToolUse` array. All ECC hooks are designed to `exit 0` on non-critical errors, but `block-no-verify` and `commit-quality` are intentionally blocking.

**Agent not showing up** -- Check `ls -la ~/.claude/agents/<name>.md` to verify the symlink isn't broken. The source must exist at `$SKILLS_DIR/everything-claude-code/agents/<name>.md`.
