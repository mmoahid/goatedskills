---
name: find-local-skills
description: >
  Mandatory preflight skill router. Matches inbound tasks to already-installed local skills by searching the enriched skill index. Returns 0-3 best-match skill names and SKILL.md paths for on-demand loading. Uses routing signals from observed skill outcomes to break close ties and flag weak skills instead of blindly reselecting them.
related_skills: [find-skills, skill-oracle, skill-judge, skill-creator]
---

# find-local-skills — Local Skill Router

## Purpose

Instead of loading all installed skills into every agent's context, this skill acts as a lightweight routing gate. Given a task, it searches the local skill index and returns only the relevant installed skill(s) to load.

**This is NOT `find-skills` (Vercel).** That one discovers and installs NEW skills from skills.sh. This one routes tasks to skills you ALREADY HAVE.

## When This Runs

**Every non-trivial inbound task.** This is a mandatory preflight before executing work that could benefit from specialized skill knowledge.

**Skip for:**
- Simple conversational replies ("hey", "thanks", "ok")
- Direct follow-ups to already-running work (skill already loaded)
- System operations (heartbeat, cron acknowledgments)

## How It Works

### Step 1: Load the skill index

Read `/home/podhi/.openclaw/workspace/orchestration/skill-index.json`

Each skill entry includes:

```json
{
  "name": "github",
  "description": "GitHub operations via gh CLI...",
  "location": "/home/podhi/.openclaw/skills/github/SKILL.md",
  "observations": {
    "status": "healthy",
    "successRate": 0.87,
    "topFailureReasons": [],
    "routingNote": "Strong recent signal..."
  }
}
```

### Step 2: Match task to skills

Given the inbound task description, find skills whose `description` best matches the task intent.

**Matching strategy (priority order):**
1. **Explicit match:** Task names a tool/skill directly (`use codex to...` → `codex`)
2. **Keyword match:** Task mentions a skill's domain (`write a cold email` → `cold-email`)
3. **Intent match:** Task goal aligns with a skill's purpose (`check the PR` → `github` + `code-review`)
4. **Observed outcome tie-breaker:** If multiple skills are similarly relevant, prefer the healthier one

### Step 3: Use observation signals correctly

Observation signals are a **tie-breaker and warning layer**, not a replacement for semantic fit.

- **healthy** → prefer when two skills are close
- **mixed** → usable, but inspect `topFailureReasons` first
- **warning** → only return as primary if it is clearly the most specific fit, and annotate the risk
- **early-signal / unknown** → no trust signal yet, route on semantics alone

Do **not** reject an explicitly requested skill just because it has warnings. Instead, surface the warning so the agent can compensate.

### Step 2.5: Related-skills chaining

After selecting the primary matches, inspect each matched skill's `related_skills` field from the skill index.

- Evaluate whether any of those related skills are also meaningfully applicable to the current task using the same semantic, keyword, and intent signals
- Expand the final result set with applicable related skills, but keep the total cap at 5 skills combined
- Annotate each returned skill as either a `primary_match` or a `related_match` so the caller knows why it was included
- Do not auto-include unrelated companions just because they are linked. Relevance still matters

### Step 4: Return results

Return **0-5 skills** ranked by relevance, including related expansions when justified:

```text
SKILL_MATCH: github (/home/podhi/.openclaw/skills/github/SKILL.md)
MATCH_TYPE: primary_match
ROUTING_NOTE: healthy, successRate=0.87
SKILL_MATCH: code-review (/home/podhi/.openclaw/skills/code-review/SKILL.md)
MATCH_TYPE: related_match
ROUTING_NOTE: mixed, check recent failure reasons before using as primary
```

Or if nothing matches:

```text
no_skill_required
```

### Step 5: Agent loads matched skills

The agent reads only the returned `SKILL.md` file(s) and follows their instructions for the task.

## Rules

1. **Max 5 skills per task.** Count both primary matches and related-skill expansions toward the cap. If more than 5 match, keep the most specific set.
2. **Prefer specific over general.** `cold-email` beats `copywriting` for outreach email work.
3. **Do not match unrelated skills.** Coding task? Do not return `weather`.
4. **Speed matters.** This is a preflight, not a philosophy seminar.
5. **Do not let noisy history override clear intent.** Semantics first, signals second.
6. **Break repeat-failure loops.** If one broad skill keeps winning and carries warning signals, prefer the narrower healthy skill when the fit is comparable.
7. **Refresh awareness.** The index is rebuilt from `scripts/build-skill-index.py`. Run it after major skill edits or after logging fresh observations.

## Relationship to find-skills (Vercel)

| | find-local-skills (this) | find-skills (Vercel) |
|---|---|---|
| **Purpose** | Route tasks to installed skills | Discover and install new skills |
| **Source** | Local skill-index.json | skills.sh ecosystem |
| **When** | Every task preflight | When user needs new capabilities |
| **Output** | Skill names + SKILL.md paths | Install commands + skills.sh links |

**Typical flow:** find-local-skills first. If no local skill matches and the task would benefit from specialized knowledge, suggest `find-skills` to search skills.sh for something to install.

## Integration

Every agent workspace should include:

```markdown
## Skill Routing (HARD)
Before executing any non-trivial task, consult find-local-skills to identify relevant installed skills.
Load only the returned skill(s). If no local match and the task needs specialized knowledge,
use find-skills (Vercel) to search skills.sh for installable options.
```

## Index Location
`/home/podhi/.openclaw/workspace/orchestration/skill-index.json`

## Related Files
- Observations log: `/home/podhi/.openclaw/workspace/orchestration/skill-observations.jsonl`
- Logger helper: `/home/podhi/.openclaw/workspace/scripts/log-skill-observation.py`
- Index builder: `/home/podhi/.openclaw/workspace/scripts/build-skill-index.py`
