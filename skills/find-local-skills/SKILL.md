---
name: find-local-skills
description: >
  Lightweight preflight skill router. For simple cases (user names a skill
  directly, or task obviously maps to one skill), routes immediately. For
  complex or ambiguous routing, delegates to skill-oracle which queries the
  goatedskills knowledge graph. This skill exists for backward compatibility
  and fast-path routing — skill-oracle is the full-powered discovery engine.
related_skills: [skill-oracle, find-skills, skill-creator]
---

# find-local-skills — Lightweight Preflight Router

## Purpose

Fast-path routing for obvious skill matches. For anything non-trivial,
delegates to `skill-oracle` which queries the knowledge graph.

**This is NOT `find-skills`.** That one discovers and installs NEW skills
from skills.sh. This one routes tasks to skills you ALREADY HAVE.

## When This Runs

Every non-trivial inbound task, as a preflight check.

**Skip for:**
- Simple conversational replies ("hey", "thanks", "ok")
- Direct follow-ups to already-running work (skill already loaded)

## Fast-Path Routing

### 1. Explicit name match
If the task names a skill directly (`use codex to...` → `codex`), route
immediately without querying the graph.

### 2. Obvious keyword match
If the task clearly maps to one well-known skill:
- "write a cold email" → `cold-email`
- "review this code" → `code-review`
- "build a landing page" → `landing-page-architecture`

Route immediately.

### 3. Everything else → skill-oracle
For ambiguous tasks, multi-domain tasks, or when you're not sure which
skill is best, delegate to `skill-oracle`:

```
skill-oracle "the task description here"
```

Skill-oracle queries the goatedskills knowledge graph, finds the
highest-impact skills, installs any that are missing, and returns
the matched SKILL.md paths.

## Output Format

```text
SKILL_MATCH: cold-email (~/.claude/skills/cold-email/SKILL.md)
MATCH_TYPE: direct
```

Or for graph-routed results:

```text
SKILL_MATCH: cold-email (~/.claude/skills/cold-email/SKILL.md)
MATCH_TYPE: graph_routed (via skill-oracle)
SKILL_MATCH: email-sequence (~/.claude/skills/email-sequence/SKILL.md)
MATCH_TYPE: neighbor
```

## Relationship to skill-oracle

| | find-local-skills (this) | skill-oracle |
|---|---|---|
| **Speed** | Instant (no graph query) | ~2s (reads graph.json) |
| **Accuracy** | High for obvious matches | High for all matches |
| **Discovery** | Known skills only | Full graph traversal + neighbors |
| **Install** | No | Yes (copies from goatedskills repo) |

**Rule of thumb:** If you can name the skill in under 2 seconds, use
find-local-skills. If you need to think about it, use skill-oracle.

## Index Location

The skill index at `find-local-skills/skill-index.json` is maintained by
`scripts/build-index.py` for backward compatibility. The primary routing
source is now `goatedskills/graphify-out/graph.json`.
