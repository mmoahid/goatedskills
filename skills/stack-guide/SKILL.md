---
name: stack-guide
description: "Interactive guide to the OpenClaw + gstack + everything-claude-code skill stack. Teaches users how to use each layer, run common workflows, and combine skills effectively."
related_skills:
  - configure-ecc
  - verification-loop
  - dmux-workflows
  - codebase-onboarding
---

# Stack Guide

Interactive guide to your Claude Code skill stack. Covers the three layers (OpenClaw, gstack, ECC), how they work together, and how to run real workflows.

## When to Use

- You're new to this setup and want to learn what's available
- You want to understand which skill to use for a specific task
- You need a walkthrough of a specific workflow (shipping, QA, planning, etc.)
- You want to teach someone else how to use this stack

## How to Use This Skill

When invoked, AskUserQuestion with:

"What would you like to learn about?

1. **Overview** -- What is this stack and how do the pieces fit together?
2. **Workflows** -- Walk me through a specific workflow (plan, build, review, QA, ship, deploy)
3. **Skill Finder** -- I have a task, help me find the right skill
4. **Agents** -- How do agents work and when should I use them?
5. **Commands** -- What slash commands are available?
6. **Safety** -- How do I use guard rails, freeze, and careful mode?
7. **Customization** -- How do I create my own skills, agents, and commands?
8. **Full Catalog** -- Show me everything that's installed"

Then follow the relevant section below based on their answer.

---

## 1. Overview: The Three Layers

This stack has three independent but complementary layers:

### Layer 1: OpenClaw Skills (~240 skills)

Your home-grown skill library at `~/.openclaw/skills/`. These are the foundation -- covering everything from frontend/backend development to marketing, design systems, Hormozi frameworks, and specialized tools. They're synced via `goatedskills` repo.

**Key skills to know:**
- `/build` -- End-to-end execution pipeline (plan -> implement -> review -> QA -> ship)
- `/plan` and `/phase-plan` -- Structured planning with phase documents
- `/execute` -- Execute an existing phase plan
- `/terminus-maximus` -- Relentless execution loop that won't stop until the plan is done
- `/skill-oracle` -- "Do we have a skill for X?" -- searches the catalog
- `/find-local-skills` -- Mandatory preflight router that matches tasks to skills

### Layer 2: gstack (Garry Tan / YC) -- 30 skills, prefixed as `gstack-*`

A sprint-workflow system that simulates a full engineering team with specialized roles. Built around a headless browser (`browse`) for real QA testing. All skills use the `gstack-` prefix.

**The sprint flow:**
```
/gstack-office-hours     -- Startup diagnostic (YC-style)
        |
/gstack-plan-ceo-review  -- Challenge the idea (CEO mode)
/gstack-plan-design-review -- Design audit (Designer mode)
/gstack-plan-eng-review  -- Lock the execution plan (Eng Manager mode)
/gstack-autoplan         -- Run all three reviews sequentially
        |
   [implement]
        |
/gstack-review           -- PR review (SQL safety, trust boundaries)
/gstack-cso              -- Security audit (OWASP + STRIDE)
/gstack-design-review    -- Visual QA + fix loop
        |
/gstack-qa               -- Systematic QA + fix bugs found
/gstack-qa-only          -- Report-only QA (no fixes)
/gstack-benchmark        -- Performance regression detection
        |
/gstack-ship             -- Ship workflow (test, review, version, PR)
/gstack-land-and-deploy  -- Merge -> deploy -> canary verify
/gstack-canary           -- Post-deploy monitoring
/gstack-document-release -- Update docs post-ship
/gstack-retro            -- Weekly engineering retrospective
```

**Safety tools:**
- `/gstack-careful` -- Warns before destructive commands (rm -rf, DROP TABLE, force-push)
- `/gstack-freeze` / `/gstack-unfreeze` -- Lock edits to one directory
- `/gstack-guard` -- Both careful + freeze combined

**Browser:**
- `/gstack-browse` -- Headless Playwright browser for navigating, screenshotting, interacting with pages

### Layer 3: everything-claude-code (ECC) -- 135+ skills, 30 agents, 60 commands

A comprehensive plugin system covering coding standards, testing patterns, language-specific workflows, and multi-agent orchestration.

**Agents (30 specialized subagents):**
These run on Sonnet for speed and have restricted tool sets. They live at `~/.claude/agents/` and are spawned automatically by the Agent tool when matched.

- `architect` -- System design and architecture decisions
- `planner` -- Implementation planning
- `code-reviewer` -- Quality + security review
- `security-reviewer` -- Dedicated security analysis
- `tdd-guide` -- Test-driven development coaching
- `typescript-reviewer`, `python-reviewer`, `go-reviewer`, `rust-reviewer`, etc. -- Language-specific review
- `build-error-resolver` -- Diagnose and fix build failures

**Key commands:**
- `/tdd` -- Test-driven development workflow
- `/e2e` -- Generate and run E2E tests
- `/code-review` -- Security + quality review
- `/build-fix` -- Fix build errors
- `/verify` -- Full verification loop
- `/quality-gate` -- Pre-merge quality checks
- `/orchestrate` -- Multi-agent task orchestration
- `/save-session` / `/resume-session` -- Session persistence
- `/context-budget` -- Monitor context window usage

---

## 2. Workflows: Step-by-Step Guides

### Workflow: Plan Something New

**Best for:** Starting a new feature, project, or initiative.

```
Step 1: Define the goal
  /phase-plan "Build a user authentication system with OAuth"

Step 2: Review the plan (pick one or all three)
  /gstack-plan-ceo-review    -- "Is this the right thing to build?"
  /gstack-plan-design-review  -- "Will it look and feel right?"
  /gstack-plan-eng-review     -- "Can we actually build this?"

  OR run all three:
  /gstack-autoplan

Step 3: Execute the plan
  /execute                   -- Follow the phase plan step by step
  OR
  /terminus-maximus          -- Autonomous execution until done
```

### Workflow: Build a Feature

**Best for:** Implementing code after you have a plan.

```
Step 1: Start building
  /build                     -- Full pipeline (plan -> implement -> review -> QA -> ship)

  OR manually:
  Write code, then...

Step 2: Review your work
  /code-review               -- Quick security + quality review
  /gstack-review             -- Deep PR review against base branch

Step 3: Test
  /tdd                       -- Test-driven development loop
  /e2e                       -- Generate E2E tests
  /verify                    -- Full verification loop (lint, test, security)
  /quality-gate              -- Pre-merge checks

Step 4: QA in the browser
  /gstack-qa                 -- Full QA with fixes
  /gstack-browse goto https://localhost:3000  -- Manual browser inspection
```

### Workflow: Review a PR

**Best for:** Reviewing code before merge.

```
Step 1: Deep review
  /gstack-review             -- Analyzes full diff against base branch
                                Checks: SQL safety, LLM trust boundaries,
                                conditional side effects, error handling

Step 2: Security audit (for sensitive changes)
  /gstack-cso                -- OWASP Top 10 + STRIDE threat model

Step 3: Visual review (for UI changes)
  /gstack-design-review      -- Screenshots, spacing, hierarchy, AI slop detection

Step 4: Performance check
  /gstack-benchmark          -- Page load, Core Web Vitals, regressions
```

### Workflow: Ship to Production

**Best for:** Getting code merged, deployed, and verified.

```
Step 1: Ship workflow
  /gstack-ship               -- Tests, reviews diff, bumps version,
                                writes changelog, creates PR

Step 2: Land and deploy
  /gstack-land-and-deploy    -- Merges PR, waits for CI, deploys,
                                runs canary checks

Step 3: Monitor
  /gstack-canary             -- Watches for console errors, performance
                                regressions, page failures

Step 4: Document
  /gstack-document-release   -- Updates README, ARCHITECTURE, CONTRIBUTING

Step 5: Retro
  /gstack-retro              -- Weekly engineering retrospective
```

### Workflow: Debug a Production Issue

**Best for:** Something broke in prod.

```
Step 1: Investigate
  /gstack-investigate        -- Systematic 4-phase debugging:
                                investigate -> analyze -> hypothesize -> implement
                                Iron Law: no fix without root cause

Step 2: If you have Sentry
  /sentry-debugger           -- Pull live issues, correlate to code

Step 3: Fix + verify
  Write the fix, then...
  /gstack-qa                 -- QA the fix
  /gstack-ship               -- Ship the fix
```

### Workflow: Security Audit

**Best for:** Pre-launch, compliance review, or after a scare.

```
/gstack-cso                  -- Full audit: secrets archaeology,
                                dependency supply chain, CI/CD pipeline,
                                OWASP Top 10, STRIDE threat model
```

---

## 3. Skill Finder

When the user describes a task, use this decision tree:

**"I need to plan something"**
- High-level strategy: `/gstack-office-hours`
- Feature plan: `/phase-plan` or `/plan`
- Review a plan: `/gstack-autoplan` (all 3 reviews) or individual review skills

**"I need to write code"**
- Full pipeline: `/build`
- Autonomous execution: `/terminus-maximus`
- Frontend-specific: `/frontend-coding-agent` or `/frontend-design`
- Backend-specific: `/backend-coding-agent` or `/backend-development`
- React: `/react-dev`
- Python: `/python-development`

**"I need to test"**
- TDD: `/tdd`
- E2E tests: `/e2e`
- Browser QA: `/gstack-qa` or `/gstack-qa-only`
- Performance: `/gstack-benchmark`
- Verification: `/verify`

**"I need to review code"**
- Quick review: `/code-review`
- Deep PR review: `/gstack-review`
- Security: `/gstack-cso`
- Visual/design: `/gstack-design-review`

**"I need to ship"**
- Create PR: `/gstack-ship`
- Merge + deploy: `/gstack-land-and-deploy`
- Monitor: `/gstack-canary`

**"I need to debug"**
- Root cause: `/gstack-investigate`
- Build errors: `/build-fix`
- Sentry: `/sentry-debugger`

**"I need to design"**
- Design system: `/gstack-design-consultation`
- Multiple variants: `/gstack-design-shotgun`
- Design review: `/gstack-design-review`

**"I need help with content/marketing"**
- Copywriting: `/copywriting`
- SEO: `/seo-audit` or `/ai-seo`
- Landing pages: `/landing-page-architecture`
- Social media: `/social-content`
- Email sequences: `/email-sequence`

**"I don't know what skill to use"**
- `/skill-oracle` -- Searches the full catalog by description
- `/find-local-skills` -- Matches your task to installed skills

---

## 4. Agents Guide

### What Are Agents?

Agents are specialized subprocesses that Claude spawns for focused tasks. Unlike skills (which are knowledge/workflows Claude reads), agents are **isolated workers** with:
- A specific **model** (usually Sonnet for speed)
- Restricted **tools** (e.g., only Read + Grep, no Bash)
- A focused **system prompt** (e.g., "you are a security reviewer")

### Your 30 Installed Agents

Agents are auto-matched by the Agent tool. You don't invoke them directly -- Claude spawns them when the task matches. But you can reference them:

```
"Use the security-reviewer agent to check this code"
"Have the architect agent design the data model"
"Spawn the typescript-reviewer to check my React components"
```

### When Agents vs Skills?

| Use Agent when... | Use Skill when... |
|---|---|
| Task is well-scoped (review this file) | Task is a multi-step workflow |
| You want parallel execution | You want Claude to follow a specific procedure |
| Speed matters (Sonnet is faster) | Depth matters (Opus has more reasoning) |
| You want tool restrictions (no accidental edits) | You want full tool access |

---

## 5. Commands Quick Reference

### OpenClaw Commands (in `~/.claude/commands/`)
| Command | What it does |
|---------|-------------|
| `/build` | Full pipeline: plan -> implement -> review -> QA -> ship |
| `/phase-plan` | Generate structured phase plan |

### gstack Commands (30 skills, all prefixed `gstack-`)
| Command | What it does |
|---------|-------------|
| `/gstack-office-hours` | YC-style startup diagnostic |
| `/gstack-plan-ceo-review` | Challenge the idea |
| `/gstack-plan-design-review` | Design audit |
| `/gstack-plan-eng-review` | Engineering review |
| `/gstack-autoplan` | All 3 reviews sequentially |
| `/gstack-review` | Deep PR review |
| `/gstack-cso` | Security audit |
| `/gstack-qa` | QA + fix loop |
| `/gstack-qa-only` | QA report only |
| `/gstack-browse` | Headless browser |
| `/gstack-benchmark` | Performance testing |
| `/gstack-ship` | Ship workflow |
| `/gstack-land-and-deploy` | Merge + deploy + verify |
| `/gstack-canary` | Post-deploy monitoring |
| `/gstack-investigate` | Root cause debugging |
| `/gstack-design-review` | Visual QA |
| `/gstack-design-consultation` | Design system creation |
| `/gstack-design-shotgun` | Multi-variant exploration |
| `/gstack-careful` | Destructive command warnings |
| `/gstack-freeze` | Directory-scoped edit lock |
| `/gstack-guard` | careful + freeze combined |
| `/gstack-retro` | Engineering retrospective |
| `/gstack-learn` | Manage project learnings |
| `/gstack-document-release` | Post-ship docs |
| `/gstack-setup-deploy` | Configure deploy platform |
| `/gstack-connect-chrome` | Real Chrome + side panel |
| `/gstack-upgrade` | Self-update gstack |

### ECC Commands (60 commands)
| Command | What it does |
|---------|-------------|
| `/tdd` | Test-driven development |
| `/plan` | Implementation planning |
| `/e2e` | E2E test generation |
| `/code-review` | Quality + security review |
| `/build-fix` | Fix build errors |
| `/verify` | Full verification loop |
| `/quality-gate` | Pre-merge checks |
| `/orchestrate` | Multi-agent orchestration |
| `/devfleet` | Parallel agent dispatch |
| `/save-session` | Save progress |
| `/resume-session` | Resume from save |
| `/context-budget` | Monitor context usage |
| `/refactor-clean` | Refactor + cleanup |
| `/learn` | Extract session patterns |
| `/skill-create` | Generate new skills |

Language-specific: `/go-review`, `/go-test`, `/go-build`, `/rust-review`, `/rust-test`, `/rust-build`, `/python-review`, `/cpp-review`, `/cpp-test`, `/cpp-build`, `/kotlin-review`, `/kotlin-test`, `/kotlin-build`

---

## 6. Safety Guide

### Level 1: Warnings Only
```
/gstack-careful
```
Warns before: `rm -rf`, `DROP TABLE`, `git push --force`, `git reset --hard`, `kubectl delete`, and other destructive commands. Does NOT block -- just warns.

### Level 2: Directory Lock
```
/gstack-freeze
```
Restricts all file edits to a single directory. Useful when debugging -- prevents accidental changes to unrelated code. Remove with `/gstack-unfreeze`.

### Level 3: Full Guard
```
/gstack-guard
```
Combines careful (warnings) + freeze (directory lock). Maximum safety for working in production or sensitive code.

### ECC Security Hooks (Optional)
If enabled in settings.json, these run automatically:
- **block-no-verify** -- Prevents `--no-verify` flag on git commits
- **commit-quality** -- Lint, message format, secret detection before every commit

---

## 7. Customization Guide

### Create a New Skill
```
/skill-creator
```
Interactive wizard that creates a SKILL.md with proper frontmatter, sections, and examples. Saves to `~/.openclaw/skills/<name>/SKILL.md`.

### Create a New Command
```
/command-creator
```
Creates a slash command in `~/.claude/commands/`.

### Create a New Agent
Create a markdown file in `~/.claude/agents/` with this format:
```yaml
---
name: my-agent
description: What this agent does
tools: ["Read", "Grep", "Glob", "Bash"]
model: sonnet
---

You are a specialist in [domain]. When invoked:
1. [Step 1]
2. [Step 2]
...
```

### Push Changes to the Repo
```
/push-skills
```
Syncs your local skills to the goatedskills GitHub repo and pushes.

### Pull Latest Skills
```
/pull-skills
```
Pulls latest from goatedskills and distributes to all local consumers.

---

## 8. Full Catalog

To see everything installed:

```bash
# All skills (sorted)
ls ~/.openclaw/skills/ | sort

# gstack skills only
ls ~/.openclaw/skills/ | grep "^gstack-"

# ECC skills
ls ~/.openclaw/skills/everything-claude-code/skills/

# Agents
ls ~/.claude/agents/

# Commands
ls ~/.claude/commands/

# Rules
ls ~/.claude/rules/ 2>/dev/null

# Skill count
echo "Total skills: $(ls ~/.openclaw/skills/ | wc -l)"
echo "Agents: $(ls ~/.claude/agents/ 2>/dev/null | wc -l)"
```

Or use `/skill-oracle` to search by description: "Do we have a skill for database design?"

---

## Quick Start Cheat Sheet

| I want to... | Run this |
|---|---|
| Plan a feature | `/phase-plan "description"` |
| Get CEO-level feedback | `/gstack-plan-ceo-review` |
| Build end-to-end | `/build` |
| Run tests | `/tdd` or `/verify` |
| QA in browser | `/gstack-qa` |
| Review my PR | `/gstack-review` |
| Security check | `/gstack-cso` |
| Ship it | `/gstack-ship` |
| Deploy it | `/gstack-land-and-deploy` |
| Debug something | `/gstack-investigate` |
| Find a skill | `/skill-oracle` |
| Learn this stack | `/stack-guide` (you're here!) |
