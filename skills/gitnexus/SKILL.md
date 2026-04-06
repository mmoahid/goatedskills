---
name: gitnexus
description: >
  Self-bootstrapping codebase knowledge graph. Installs GitNexus, configures MCP for
  Claude Code + Codex, indexes the current repo, and exposes graph intelligence (call
  chains, blast radius, execution flows, clusters) to all agents. Use when: "map this
  repo", "repo graph", "index codebase", "gitnexus", "what depends on X", "blast radius",
  "show me the call chain". Auto-activates on unfamiliar codebases and before deep-sweep.
metadata:
  author: AR180
  version: 1.0.0
---

# GitNexus — Codebase Knowledge Graph

Self-bootstrapping skill that installs, configures, and leverages GitNexus to give
every agent full architectural awareness of any repository. Handles setup on any new
device automatically — check, install, configure, index, verify.

**Core value:** Pre-computed relational intelligence. Instead of agents iteratively
discovering dependencies by reading files, GitNexus builds the complete graph once
and agents query it instantly via MCP tools.

## When to Activate

| Signal | Example |
|--------|---------|
| Explicit invocation | "map this repo", "index codebase", "/gitnexus" |
| Unfamiliar codebase | First time working in a project |
| Pre-analysis | Before deep-sweep or deep-build |
| Impact questions | "What depends on X?", "What will this change break?" |
| Architecture questions | "How does data flow from A to B?" |
| Refactoring | "Rename this safely", "What's the blast radius?" |
| New device setup | First run after cloning goatedskills |

## Composition

| Subroutine | Purpose | Phase |
|------------|---------|-------|
| Setup protocol | Install GitNexus, configure MCP | 1 |
| Tool patterns | Guide agent on which MCP tool to use | 3 |
| `$deep-sweep` | Can invoke gitnexus for pre-analysis | consumer |
| `$deep-build` | Can invoke gitnexus for impact checks | consumer |

## Procedure

> Detailed setup steps in `references/setup-protocol.md`.
> MCP tool usage patterns in `references/tool-patterns.md`.
> Design rationale in `references/intent.md`.

---

### Phase 0 — Environment Check

Run these checks **in parallel**:

```bash
# 1. Node.js version (>=20.0.0 required)
node --version

# 2. GitNexus installed?
which gitnexus || npx gitnexus --version 2>/dev/null

# 3. Current repo indexed?
ls .gitnexus/meta.json 2>/dev/null

# 4. MCP configured for current editor?
# Claude Code:
claude mcp list 2>/dev/null | grep -i gitnexus
# Codex:
grep -i gitnexus ~/.codex/config.toml 2>/dev/null
```

**Decision tree:**

```
Node.js < 20?
  → STOP. Tell user to upgrade Node.js.

GitNexus not installed?
  → Phase 1: Bootstrap

GitNexus installed but repo not indexed?
  → Phase 2: Index

GitNexus installed, repo indexed, MCP not configured?
  → Phase 1b: Configure MCP only

Everything ready?
  → Phase 3: Leverage
```

---

### Phase 1 — Bootstrap

#### 1a. Install GitNexus

```bash
npm install -g gitnexus
```

If npm global install fails (permissions):
```bash
npx gitnexus --version  # Verify npx fallback works
```

#### 1b. Configure MCP

**Claude Code:**
```bash
claude mcp add gitnexus -- npx -y gitnexus@latest mcp
```

**Codex** — add to `~/.codex/config.toml`:
```toml
[mcp_servers.gitnexus]
command = "npx"
args = ["-y", "gitnexus@latest", "mcp"]
```

**Auto-setup** (detects all installed editors):
```bash
gitnexus setup
```

#### 1c. Verify Installation

```bash
gitnexus --version
claude mcp list 2>/dev/null | grep -i gitnexus
```

**Gate:** GitNexus installed AND MCP configured for at least one editor.

---

### Phase 2 — Index Current Repository

```bash
# Standard index (fast, no embeddings)
gitnexus analyze

# With embeddings (slower, enables semantic search)
gitnexus analyze --embeddings

# With per-cluster skill generation
gitnexus analyze --skills
```

**Recommended for first index:** `gitnexus analyze --embeddings --skills`

This creates:
- `.gitnexus/` directory with the graph database
- `.gitnexus/meta.json` with index metadata
- `AGENTS.md` updates (if not `--skip-agents-md`)
- `.claude/skills/generated/` per-cluster skills (if `--skills`)

**Staleness check:**
```bash
gitnexus status
```

If stale (commits since last index):
```bash
gitnexus analyze  # Re-index
```

**Gate:** `.gitnexus/meta.json` exists AND `gitnexus status` shows current.

---

### Phase 3 — Leverage the Graph

Once indexed, agents use GitNexus MCP tools. The tools are exposed as:

| Tool | Purpose | When to Use |
|------|---------|-------------|
| `mcp__gitnexus__list_repos` | List all indexed repos | First query, orientation |
| `mcp__gitnexus__query` | Search execution flows by keyword | "How does login work?" |
| `mcp__gitnexus__context` | 360-degree view of any symbol | "What calls this function?" |
| `mcp__gitnexus__impact` | Blast radius analysis | "What breaks if I change X?" |
| `mcp__gitnexus__detect_changes` | Map git diff to affected symbols | Pre-commit, PR review |
| `mcp__gitnexus__rename` | Dry-run rename with all affected files | Safe refactoring |
| `mcp__gitnexus__cypher` | Raw graph queries (Cypher language) | Advanced analysis |
| `mcp__gitnexus__group_query` | Cross-repo execution flows | Multi-repo projects |

**MCP Resources** (read-only context):

| Resource | Content |
|----------|---------|
| `gitnexus://repos` | All indexed repositories |
| `gitnexus://repo/{name}/context` | Repo stats, staleness, available tools |
| `gitnexus://repo/{name}/clusters` | Functional clusters with cohesion scores |
| `gitnexus://repo/{name}/processes` | All execution flows |
| `gitnexus://repo/{name}/schema` | Graph schema for Cypher queries |

> See `references/tool-patterns.md` for detailed usage patterns and examples.

---

### Phase 4 — Integration with Other Skills

**With deep-sweep:**
- Run `gitnexus analyze` before Phase 1 (Opus Deep Analysis)
- Agents use `mcp__gitnexus__context` to understand symbol relationships
- Cross-comparison pair uses `mcp__gitnexus__impact` to find interaction effects

**With deep-build:**
- Gear 3 (Implement) agents use `mcp__gitnexus__impact` before modifying code
- Gear 4 (Review) uses `mcp__gitnexus__detect_changes` on each diff
- Gear 5 (QA) uses execution flow data to verify all affected paths tested

**With any coding task:**
- Before modifying code: `impact` to understand blast radius
- Before refactoring: `rename` for dry-run preview
- Before PR review: `detect_changes` to map affected symbols
- Exploring new codebase: `query` + `context` for orientation

---

## Supported Languages

TypeScript, JavaScript, Python, Java, Kotlin, C#, Go, Rust, PHP, Ruby, Swift,
C, C++, Dart — 14 languages with full AST parsing via Tree-sitter.

---

## Hard Rules

1. **Always check before installing.** Never reinstall if already present.
2. **Prefer global install.** `npm install -g gitnexus` over npx for speed.
3. **Index with embeddings on first run.** `--embeddings` enables semantic search.
4. **Re-index on staleness.** Check `gitnexus status` before relying on graph data.
5. **Never skip MCP configuration.** The graph is useless without MCP exposure.
6. **Impact before modify.** Always run impact analysis before changing shared code.
7. **.gitnexus/ is gitignored.** Index is local, not committed. Each device re-indexes.
8. **Respect .gitnexusignore.** Add patterns for generated files, vendor dirs, etc.
9. **Multi-repo aware.** Single MCP server serves all indexed repos via global registry.
10. **Verify after setup.** Always run a test query to confirm the pipeline works end-to-end.

---

## Quick Start (for humans)

```bash
# One-time setup (any new device)
npm install -g gitnexus
gitnexus setup

# Per-repo (first time in a project)
cd /path/to/project
gitnexus analyze --embeddings --skills

# Verify
gitnexus status
```

Then just use Claude Code or Codex normally — GitNexus MCP tools are available
automatically. Agents can query the graph without any explicit invocation.
