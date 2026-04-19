# GSD — Get Shit Done

> Get Shit Done is a meta-prompting + multi-agent framework that solves **context rot** — the steady quality degradation that happens in long sessions — by giving each agent a **fresh 200K-token context window**, then coordinating them via wave-based parallel execution.

## Core Philosophy

| Problem | GSD Solution |
|---------|--------------|
| Context rot degrades quality over time | Fresh context per agent per wave |
| Single agent becomes blind to its own gaps | 21 specialized agents with strict scopes |
| Planning vs executing blur together | Separate planner + executor roles |
| Architecture decisions drift mid-implementation | nyquist-auditor reviews at every phase boundary |

---

## The 21 Agents

### Research Layer (Wave 0 — always first)
| Agent | Role |
|-------|------|
| `project-researcher` | Discovers context, README, issues, PRs |
| `phase-researcher` | Deep-dives the current phase's domain |
| `ui-researcher` | UI/UX patterns, design systems, component examples |
| `assumptions-analyzer` | Surfacing hidden assumptions before they bite |
| `advisor-researcher` | Lessons from similar projects |
| `research-synthesizer` | Merges all research into a single brief |

### Planning Layer (Wave 1 — after research)
| Agent | Role |
|-------|------|
| `gsd-planner` | Creates XML-structured plans with reachability checks |
| `gsd-roadmapper` | Maps phases, timelines, milestones |
| `plan-checker` | Validates plan correctness |
| `integration-checker` | Checks how pieces fit together |
| `ui-checker` | Validates UI approach |

### Execution Layer (Wave 2 — building)
| Agent | Role |
|-------|------|
| `gsd-executor` | Writes all the code |
| `gsd-verifier` | Validates against the brief |
| `nyquist-auditor` | Full-spectrum review (quality + safety + performance) |
| `ui-auditor` | UI/UX review |
| `security-auditor` | Security review |
| `codebase-mapper` | Maps existing code structure |

### Meta Layer (any wave)
| Agent | Role |
|-------|------|
| `gsd-debugger` | Fixes failing tests/builds |
| `user-profiler` | Builds model of user preferences |
| `doc-writer` | Writes/updates documentation |
| `doc-verifier` | Validates docs are accurate |

---

## Key Commands

| Command | Use When |
|---------|----------|
| `/gsd-new-project` | Starting something from scratch |
| `/gsd-map-codebase` | Adding to or understanding an existing project |
| `/gsd-discuss-phase` | Exploring what a phase should accomplish |
| `/gsd-plan-phase` | Generating a detailed phase plan |
| `/gsd-execute-phase` | Running a planned phase |
| `/gsd-verify-work` | Checking what was built |
| `/gsd-quick` | One-shot task (research + execute in one wave) |
| `/gsd-ship` | Final review + merge |
| `/gsd-upgrade` | Update GSD to latest |

### GSD Status Commands
```bash
gsd status           # What phase + wave am I in?
gsd phases           # Show all phases for this project
gsd context          # How much context used?
gsd switch <phase>   # Jump to a different phase
gsd agent <name>     # Spawn a specific agent
```

---

## Wave Execution Model

```
Wave 0 (Research) ─────────────────────────────────────────────┐
  project-researcher  ─┐                                        │
  phase-researcher   ─┤                                        │
  ui-researcher      ─┼── research-synthesizer                 │
  assumptions-analyzer│                                        │
  advisor-researcher ─┘                                        │
                                                              ↓
Wave 1 (Planning) ─────────────────────────────────────────────┐
  gsd-planner  ──→  plan-checker ──→ integration-checker       │
                                   └── ui-checker              │
                                                              ↓
Wave 2 (Execution) ────────────────────────────────────────────┐
  gsd-executor ──→ gsd-verifier ──→ nyquist-auditor           │
                   └── ui-auditor ──→ security-auditor        │
                                                              ↓
Wave 3 (Ship) ─────────────────────────────────────────────────
  doc-writer ──→ doc-verifier ──→ gsd-ship
```

Each wave is a **fresh context window**. No accumulation of context rot.

---

## Phase Structure

GSD organizes work into **phases** stored in `.planning/`:

```
.planning/
  config.json          # Project config (name, repo, phases)
  phases.md            # Phase definitions
  phase-01-research/   # Per-phase working directory
    brief.md           # Research synthesis (output of Wave 0)
    plan.md            # Phase plan (output of Wave 1)
    status.md         # Current state (running/done/blocked)
    artifacts/        # Code, docs, generated files
```

---

## Using GSD for Your Project

### Step 1 — Map an existing project
```bash
cd /path/to/your/project
/gsd-map-codebase
```
This runs `codebase-mapper` + `project-researcher` to understand what you're working with. Results go into `.planning/`.

### Step 2 — Plan a new phase
```bash
/gsd-discuss-phase
# Or for a specific phase number:
/gsd-discuss-phase 3
```

### Step 3 — Execute
```bash
/gsd-execute-phase
```
This runs the full wave sequence (research → plan → execute → verify → audit).

### Step 4 — Ship
```bash
/gsd-ship
```

---

## Quick Command Reference

```bash
# New project
/gsd-new-project

# Map existing project
/gsd-map-codebase

# Phase workflow
/gsd-discuss-phase      # What should this phase do?
/gsd-plan-phase         # Create detailed plan
/gsd-execute-phase      # Run it

# Verification
/gsd-verify-work        # Check what was built
/gsd-quick              # Research + execute in one shot

# Ship
/gsd-ship               # Final review + merge

# Status
gsd status              # Current phase + wave
gsd phases              # All phases
```

---

## Model Configuration

GSD supports model profiles for cost/quality tradeoffs:

| Profile | Models | Use When |
|---------|--------|----------|
| `quality` | Opus (all agents) | Critical features, architecture decisions |
| `balanced` (default) | Opus for planning, Sonnet+ for execution | Most work |
| `budget` | Sonnet+ for planning, Haiku for execution | Well-understood tasks |
| `inherit` | Use current session's model | Ad-hoc exploration |

To set model profile:
```bash
export GSD_MODEL_PROFILE=balanced  # or quality, budget, inherit
```

Note: GSD agent teams use whatever model you specify when spawning them. Your MiniMax setup (claude-mm/ct-mm wrappers) already handles model routing — all subagents inherit MiniMax-M2.7 via env vars automatically.

---

## GSD + Z2A Integration

Z2A already has:
- GitNexus for code graph intelligence
- Graphify for knowledge graph
- GSD for structured multi-agent execution

**Recommended workflow:**
1. Use `/gsd-map-codebase` to understand the Z2A codebase
2. Use `/gsd-plan-phase` to plan features in `.planning/phase-N/`
3. Use GSD's parallel wave execution for complex features
4. Use GitNexus `impact()` before making architectural changes
5. Use Graphify `/graphify` for documentation queries

---

## Troubleshooting

**"No planning directory found"** — Run `/gsd-map-codebase` first to initialize `.planning/`

**"Agent team failed"** — GSD's agent teams use `model: "MiniMax-M2.7"` when spawning subagents. Ensure your MiniMax endpoint is configured at `https://api.minimax.io/anthropic`.

**Context getting full** — Use `/gsd-verify-work` to checkpoint, then continue. Each wave is fresh-context by design.

**Phase feels stuck** — Run `gsd status` to see wave + agent state, or `/gsd-execute-phase --resume` to continue from where you left off.
