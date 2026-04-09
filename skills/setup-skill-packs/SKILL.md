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

### Phase 11: Patch Hook Output Format (MANDATORY if any hooks enabled)

Claude Code has a confirmed UI bug (anthropics/claude-code#17088) where hooks that exit 0 successfully still display "PostToolUse:Bash hook error" or "PreToolUse:Bash hook error". The root cause: Claude Code expects the **modern `hookSpecificOutput` JSON envelope** from hook stdout. Hooks that write raw stdin pass-through or nothing to stdout trigger the phantom error label.

This phase patches the ECC hook runner (`run-with-flags.js`) so ALL hooks routed through it emit the correct format. It also patches the GitNexus hook if present.

**The modern format:**

```json
// Silent pass-through (hook has nothing to report):
{"continue": true, "suppressOutput": true}

// Hook has context to add:
{"continue": true, "suppressOutput": false, "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "..."}}
```

**Patch ECC `run-with-flags.js`:**

Run this Node.js script to apply the patch. It is idempotent (safe to run multiple times):

```bash
node -e "
const fs = require('fs');
const p = require('path');
const root = process.env.CLAUDE_PLUGIN_ROOT || p.join(require('os').homedir(), '.codex', 'skills', 'everything-claude-code');
const file = p.join(root, 'scripts', 'hooks', 'run-with-flags.js');
if (!fs.existsSync(file)) { console.log('run-with-flags.js not found at', file); process.exit(0); }
let src = fs.readFileSync(file, 'utf8');

// Skip if already patched
if (src.includes('PASSTHROUGH_JSON')) { console.log('Already patched'); process.exit(0); }

// 1. Add PASSTHROUGH_JSON constant after MAX_STDIN
src = src.replace(
  /const MAX_STDIN = 1024 \* 1024;/,
  'const MAX_STDIN = 1024 * 1024;\n\n/**\n * Modern hook pass-through output (CC 2.1.x+).\n * Avoids phantom \"hook error\" label — see anthropics/claude-code#17088.\n */\nconst PASSTHROUGH_JSON = JSON.stringify({ continue: true, suppressOutput: true });'
);

// 2. Patch emitHookResult to accept isPostHook
src = src.replace(
  /function emitHookResult\(raw, output\) \{/,
  'function emitHookResult(raw, output, isPostHook) {'
);
// Replace raw pass-through with modern format for PostToolUse
src = src.replace(
  /if \(typeof output === 'string' \|\| Buffer\.isBuffer\(output\)\) \{\n\s+process\.stdout\.write\(String\(output\)\);\n\s+return 0;\n\s+\}/,
  \"if (typeof output === 'string' || Buffer.isBuffer(output)) {\n    const str = String(output);\n    if (isPostHook && str === raw) {\n      process.stdout.write(PASSTHROUGH_JSON);\n    } else {\n      process.stdout.write(str);\n    }\n    return 0;\n  }\"
);

// 3. Patch writeLegacySpawnOutput to accept isPostHook
src = src.replace(
  /function writeLegacySpawnOutput\(raw, result\) \{/,
  'function writeLegacySpawnOutput(raw, result, isPostHook) {'
);

// 4. In main(), detect post: hooks and pass isPostHook flag
// Add isPostHook detection after readStdinRaw
src = src.replace(
  /const \{ raw, truncated \} = await readStdinRaw\(\);/,
  \"const { raw, truncated } = await readStdinRaw();\n  const isPostHook = typeof hookId === 'string' && hookId.startsWith('post:');\"
);

// 5. Replace emitHookResult calls to pass isPostHook
src = src.replace(/emitHookResult\(raw, output\)/g, 'emitHookResult(raw, output, isPostHook)');

// 6. Replace writeLegacySpawnOutput calls to pass isPostHook
src = src.replace(/writeLegacySpawnOutput\(raw, result\)/g, 'writeLegacySpawnOutput(raw, result, isPostHook)');

// 7. Force PostToolUse hooks to exit 0 (they are observers, not blockers)
src = src.replace(
  /process\.exit\(Number\.isInteger\(result\.status\) \? result\.status : 0\);/,
  'const childExit = Number.isInteger(result.status) ? result.status : 0;\n  process.exit(isPostHook ? 0 : childExit);'
);

fs.writeFileSync(file, src);
console.log('Patched run-with-flags.js — modern hook output format applied');
"
```

**Patch GitNexus hook (if present):**

The GitNexus hook (`~/.claude/hooks/gitnexus/gitnexus-hook.cjs`) has the same issue — it writes nothing to stdout in the common case. This patch makes it always emit the modern format:

```bash
GNHOOK="$HOME/.claude/hooks/gitnexus/gitnexus-hook.cjs"
if [ -f "$GNHOOK" ]; then
  node -e "
    const fs = require('fs');
    const file = process.argv[1];
    let src = fs.readFileSync(file, 'utf8');
    if (src.includes('sendPassThrough')) { console.log('GitNexus hook already patched'); process.exit(0); }

    // Add sendPassThrough function after sendHookResponse
    src = src.replace(
      /function sendHookResponse\(hookEventName, message\) \{[^}]+\}/,
      (match) => match + \"\n\n\" +
        \"/**\n\" +
        \" * Emit a silent pass-through response (no context to add).\n\" +
        \" * Required to avoid the phantom 'hook error' label.\n\" +
        \" */\n\" +
        \"function sendPassThrough() {\n\" +
        \"  process.stdout.write(\n\" +
        \"    JSON.stringify({ continue: true, suppressOutput: true }),\n\" +
        \"  );\n\" +
        \"}\"
    );

    // Update sendHookResponse to use process.stdout.write + modern format
    src = src.replace(
      /console\.log\(\n\s+JSON\.stringify\(\{\n\s+hookSpecificOutput: \{ hookEventName, additionalContext: message \},\n\s+\}\),\n\s+\);/,
      'process.stdout.write(\n    JSON.stringify({\n      continue: true,\n      suppressOutput: false,\n      hookSpecificOutput: { hookEventName, additionalContext: message },\n    }),\n  );'
    );

    // Make handlers return boolean
    src = src.replace(/^function handlePreToolUse\(input\) \{/m, 'function handlePreToolUse(input) {\n  // Returns true if output was emitted');
    src = src.replace(/^function handlePostToolUse\(input\) \{/m, 'function handlePostToolUse(input) {\n  // Returns true if output was emitted');

    // Make main() always emit valid output
    if (src.includes('if (handler) handler(input);')) {
      src = src.replace(
        'if (handler) handler(input);',
        'if (handler) { handler(parsed); }'
      );
    }

    // Ensure process.exit(0) at end of main
    if (!src.includes('process.exit(0)')) {
      src = src.replace(
        /^main\(\);$/m,
        'main();\nprocess.exit(0);'
      );
    }

    fs.writeFileSync(file, src);
    console.log('Patched gitnexus-hook.cjs — modern hook output format applied');
  " "$GNHOOK"
else
  echo "GitNexus hook not found (skip — will be patched during Phase 14 if installed)"
fi
```

**Verify the patches:**

```bash
# Test ECC runner outputs modern format for PostToolUse
echo '{"tool_name":"Edit","tool_input":{"file_path":"/tmp/test.ts"}}' | \
  node "$SKILLS_DIR/everything-claude-code/scripts/hooks/run-with-flags.js" \
    "post:edit:format" "scripts/hooks/post-edit-format.js" "strict" 2>/dev/null

# Expected: {"continue":true,"suppressOutput":true}

# Test GitNexus hook outputs modern format
if [ -f "$HOME/.claude/hooks/gitnexus/gitnexus-hook.cjs" ]; then
  echo '{"hook_event_name":"PostToolUse","tool_name":"Bash","tool_input":{"command":"echo hi"}}' | \
    node "$HOME/.claude/hooks/gitnexus/gitnexus-hook.cjs" 2>/dev/null
  # Expected: {"continue":true,"suppressOutput":true}
fi
```

Both outputs must be `{"continue":true,"suppressOutput":true}`. If either still outputs raw JSON pass-through or empty string, the patch didn't apply — check the file manually.

### Phase 12: Review ECC MCP Configs (Optional)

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

### Phase 13: Verify Installation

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

### Phase 14: Report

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

### Phase 15: Code Intelligence (GitNexus + Graphify)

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

# Install MCP dependency (required for graphify MCP server)
pipx inject graphifyy mcp 2>&1 | tail -3

# Install skill + hooks + always-on
graphify install                    # skill file
graphify hook install               # git post-commit + post-checkout
graphify claude install             # CLAUDE.md + PreToolUse hook

# Register MCP server (agents can query the graph every session)
GRAPHIFY_PYTHON="$(pipx environment --value PIPX_LOCAL_VENVS 2>/dev/null || echo "$HOME/.local/pipx/venvs")/graphifyy/bin/python"
claude mcp remove graphify -s user 2>/dev/null
claude mcp add -s user graphify -- "$GRAPHIFY_PYTHON" -m graphify.serve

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
echo "=== MCP ===" && claude mcp list 2>/dev/null | grep -iE "gitnexus|graphify"
```

**What you get:**

| Tool | What it provides | Cost |
|------|-----------------|------|
| GitNexus | `impact`, `context`, `detect_changes`, `rename` — code-level precision via MCP | Free (AST) |
| Graphify | `query_graph`, `get_neighbors`, `shortest_path`, `god_nodes` — concept-level knowledge via MCP | Free (AST) / LLM (semantic) |
| Both in deep-sweep | Phase 0 preflight + Phase 1 agent context + Phase 5 cross-comparison | Wired into skill |
| Both in deep-build | Gear 0 preflight + Gear 2 eng review + Gear 3b sync + Gear 4 review | Wired into skill |

### Phase 16: Goatedskills Sync

Install your full custom skill library (233+ skills) from the goatedskills repo. This is the bulk of what makes your environment yours — deep-sweep, deep-build, hormozi pack, impeccable pack, CRO pack, terminus-maximus, and everything else.

```bash
GOATED_DIR="$HOME/Desktop/Codespace/goatedskills"

# Clone or update
if [ -d "$GOATED_DIR/.git" ]; then
  cd "$GOATED_DIR" && git pull --ff-only
else
  git clone --depth 1 https://github.com/itsAR-VR/goatedskills.git "$GOATED_DIR"
fi
```

Distribute to all skill consumers:

```bash
# rsync goatedskills → all consumer directories (non-destructive, preserves existing)
for dest in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.agents/skills"; do
  mkdir -p "$dest"
  rsync -a --ignore-existing "$GOATED_DIR/skills/" "$dest/"
done

# Count what we distributed
GOATED_COUNT=$(ls "$GOATED_DIR/skills/" | wc -l | tr -d ' ')
echo "Goatedskills: $GOATED_COUNT skills distributed to claude/codex/agents"
```

**What you get:** Your full custom library including:

| Pack | Skills | Purpose |
|------|--------|---------|
| Deep workflow | deep-sweep, deep-build, build, execute, terminus-maximus, plan, phase-gaps, phase-review, commit-work | Multi-model analysis + execution pipeline |
| Hormozi | 12 skills (offers, leads, pricing, retention, proof, etc.) | Sales/marketing frameworks |
| Impeccable | 14 skills (critique, polish, animate, simplify, etc.) | Design QA and refinement |
| CRO | form-cro, page-cro, signup-flow-cro, onboarding-cro, popup-cro, paywall-upgrade-cro | Conversion optimization |
| Mo-book | 13 skills (email lifecycle, deliverability, segmentation, etc.) | E-commerce email marketing |
| Content | copywriting, content-strategy, social-content, cold-email, email-sequence, etc. | Content creation |
| Code tools | code-review, browse-qa, playwright-testing, live-env-playwright, etc. | Development workflow |

### Phase 17: MCP Essentials

Configure the MCP servers that deep-sweep, deep-build, and daily workflows depend on.

**Context7 (live documentation lookup):**

```bash
claude mcp list 2>/dev/null | grep -q context7 || \
  claude mcp add -s user context7 -- npx -y @upstash/context7-mcp
```

**Playwright (browser automation):**

```bash
claude mcp list 2>/dev/null | grep -q playwright || \
  claude mcp add -s user playwright -- npx @playwright/mcp@latest
```

**Codex MCP (cross-model verification for deep-sweep/deep-build):**

```bash
if command -v codex >/dev/null 2>&1; then
  claude mcp list 2>/dev/null | grep -q "^codex:" || \
    claude mcp add -s user codex -- codex -m gpt-5.2 -c model_reasoning_effort=xhigh mcp-server
  echo "Codex MCP: configured"
else
  echo "Codex CLI not found — will install in Phase 18"
fi
```

**Agentation (agent orchestration):**

```bash
claude mcp list 2>/dev/null | grep -q agentation || \
  claude mcp add -s user agentation -- npx -y agentation-mcp server
```

**Verify:**

```bash
echo "MCP servers configured:"
claude mcp list 2>/dev/null | grep -E "context7|playwright|codex|agentation|gitnexus|graphify" | while read line; do
  echo "  ✓ $line"
done
```

Note: Cloud MCPs (Gmail, Slack, Calendar, Stripe, Fireflies) are configured via claude.ai settings, not CLI. They require OAuth and are user-specific — don't automate these.

### Phase 18: Codex CLI

OpenAI's Codex is required by deep-sweep (Phase 2: cross-verification) and deep-build (Gear 2-4: diff verification). Install it.

```bash
if command -v codex >/dev/null 2>&1; then
  echo "Codex already installed: $(codex --version 2>/dev/null || echo 'present')"
else
  npm install -g @openai/codex 2>&1 | tail -3
  echo "Codex installed: $(codex --version 2>/dev/null || echo 'done')"
fi
```

**Verify Codex has an API key:**

```bash
if [ -n "$OPENAI_API_KEY" ]; then
  echo "OPENAI_API_KEY: set"
else
  echo "WARNING: OPENAI_API_KEY not set. Codex CLI won't work."
  echo "Add to ~/.zshrc or ~/.bashrc: export OPENAI_API_KEY='sk-...'"
fi
```

If the API key is missing, AskUserQuestion: "Codex needs an OpenAI API key. Do you have one to set, or should I skip Codex setup?"

### Phase 19: Python Toolchain

Graphify and other Python-based tools need `pipx` (isolated installs) and `uv` (fast package management). Ensure both exist.

```bash
# Detect OS
OS=$(uname -s)

# pipx
if command -v pipx >/dev/null 2>&1; then
  echo "pipx: $(pipx --version)"
else
  if [ "$OS" = "Darwin" ]; then
    brew install pipx && pipx ensurepath
  else
    pip install --user pipx && pipx ensurepath
  fi
  echo "pipx installed: $(pipx --version)"
fi

# uv (fast Python package management)
if command -v uv >/dev/null 2>&1; then
  echo "uv: $(uv --version)"
else
  if [ "$OS" = "Darwin" ]; then
    brew install uv
  else
    curl -LsSf https://astral.sh/uv/install.sh | sh
  fi
  echo "uv installed: $(uv --version)"
fi

# Verify Python 3.10+ exists (required by graphify)
PYTHON_OK=$(python3 -c "import sys; print('ok' if sys.version_info >= (3, 10) else 'too_old')" 2>/dev/null || echo "missing")
if [ "$PYTHON_OK" != "ok" ]; then
  echo "WARNING: Python 3.10+ not found. Graphify won't work."
  echo "Install via: brew install python@3.13 (Mac) or sudo apt install python3.13 (Linux)"
fi
```

### Phase 20: Final Verification + Report

```bash
echo "============================================================"
echo "  FULL ENVIRONMENT AUDIT"
echo "============================================================"
echo ""

# Skill packs
GSTACK_COUNT=$(ls "$SKILLS_DIR" 2>/dev/null | grep "^gstack-" | wc -l | tr -d ' ')
ECC_COUNT=$(ls "$SKILLS_DIR/everything-claude-code/skills/" 2>/dev/null | wc -l | tr -d ' ')
GOATED_COUNT=$(ls "$SKILLS_DIR" 2>/dev/null | wc -l | tr -d ' ')
echo "Skills:"
echo "  gstack:           $GSTACK_COUNT (expected ~30)"
echo "  ECC:              $ECC_COUNT (expected 100+)"
echo "  Total in dir:     $GOATED_COUNT"

# Agents
AGENT_COUNT=$(ls "$HOME/.claude/agents/" 2>/dev/null | wc -l | tr -d ' ')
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
# Goatedskills
cd ~/Desktop/Codespace/goatedskills && git pull --ff-only
# Then re-run Phase 16 rsync to distribute new skills

# GitNexus
npm update -g gitnexus

# Graphify
pipx upgrade graphifyy

# Codex
npm update -g @openai/codex
```

## Troubleshooting

**"bun is required but not installed"** -- Bun was installed but not in PATH. Run `export PATH="$HOME/.bun/bin:$PATH"` before the setup command.

**"destination path already exists and is not an empty directory"** -- Partial clone from a previous attempt. Remove it: `rm -rf "$SKILLS_DIR/gstack"` and re-clone.

**YAML warnings after fixing** -- Stale from previous session load. Restart Claude Code or start a new session.

**"Playwright Chromium could not be launched"** -- Run `cd "$SKILLS_DIR/gstack" && bunx playwright install chromium` manually.

**ECC hooks blocking tool execution** -- Disable the offending hook in `~/.claude/settings.json` by removing it from the `hooks.PreToolUse` array. All ECC hooks are designed to `exit 0` on non-critical errors, but `block-no-verify` and `commit-quality` are intentionally blocking.

**Phantom "hook error" label on every tool call** -- This is a confirmed Claude Code UI bug (anthropics/claude-code#17088). Hooks that exit 0 successfully still show "PostToolUse:Bash hook error" or similar labels. The fix is Phase 11 (Patch Hook Output Format) — all hooks must emit the modern `{"continue":true,"suppressOutput":true}` JSON envelope instead of raw stdin pass-through. Run the Phase 11 patch scripts to fix. If you see this after a fresh `git pull` of ECC, re-run the patch (it's idempotent).

**Agent not showing up** -- Check `ls -la ~/.claude/agents/<name>.md` to verify the symlink isn't broken. The source must exist at `$SKILLS_DIR/everything-claude-code/agents/<name>.md`.
