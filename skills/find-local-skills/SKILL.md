---
name: find-local-skills
description: Mandatory preflight skill router. Matches inbound tasks to already-installed local skills by searching the enriched skill index. Returns 0-3 best-match skill names and SKILL.md paths for on-demand loading. Keeps agent context lean by loading only relevant skills instead of all 180+. Trivial messages return no_skill_required.
---

# find-local-skills — Local Skill Router

## Purpose

Instead of loading all 180+ installed skills into every agent's context, this skill acts as a lightweight routing gate. Given a task, it searches the local skill index and returns only the relevant installed skill(s) to load.

**This is NOT `find-skills` (Vercel).** That one discovers and installs NEW skills from skills.sh. This one routes tasks to skills you ALREADY HAVE.

## When This Runs

**Every non-trivial inbound task.** This is a mandatory preflight — agents must consult find-local-skills before executing work that could benefit from specialized skill knowledge.

**Skip for:**
- Simple conversational replies ("hey", "thanks", "ok")
- Direct follow-ups to already-running work (skill already loaded)
- System operations (heartbeat, cron acknowledgments)

## How It Works

### Step 1: Load the skill index

Read `/home/podhi/.openclaw/workspace/orchestration/skill-index.json`

The index contains entries like:
```json
{
  "name": "github",
  "description": "GitHub operations via gh CLI: issues, PRs, CI runs, code review, API queries...",
  "location": "/home/podhi/.openclaw/skills/github/SKILL.md"
}
```

### Step 2: Match task to skills

Given the inbound task description, find skills whose `description` best matches the task intent.

**Matching strategy (in priority order):**
1. **Explicit match:** Task names a tool/skill directly ("use codex to..." → `codex`)
2. **Keyword match:** Task mentions a skill's domain ("write a cold email" → `cold-email`)
3. **Intent match:** Task goal aligns with a skill's purpose ("check the PR" → `github` + `code-review`)

### Step 3: Return results

Return **0-3 skills** ranked by relevance:

```
SKILL_MATCH: github (/home/podhi/.openclaw/skills/github/SKILL.md)
SKILL_MATCH: code-review (/home/podhi/.openclaw/skills/code-review/SKILL.md)
```

Or if nothing matches:
```
no_skill_required
```

### Step 4: Agent loads matched skills

The agent reads ONLY the returned SKILL.md file(s) and follows their instructions for the task.

## Rules

1. **Max 3 skills per task.** If more than 3 match, pick the 3 most specific.
2. **Prefer specific over general.** `cold-email` beats `copywriting` for "write an outreach email."
3. **Don't match unrelated skills.** Coding task? Don't return `weather`.
4. **Speed matters.** This is a preflight — keep it fast. Don't overthink the matching.
5. **Refresh awareness.** The index is rebuilt every 12h (cron `f60c60e5`). Newly installed skills may take up to 12h to appear. Force refresh: `python3 /home/podhi/.openclaw/workspace/scripts/build-skill-index.py`

## Relationship to find-skills (Vercel)

| | find-local-skills (this) | find-skills (Vercel) |
|---|---|---|
| **Purpose** | Route tasks to installed skills | Discover and install new skills |
| **Source** | Local skill-index.json | skills.sh ecosystem |
| **When** | Every task preflight | When user needs new capabilities |
| **Output** | Skill names + SKILL.md paths | Install commands + skills.sh links |

**Typical flow:** find-local-skills first. If no local skill matches AND the task would benefit from a specialized skill, suggest `find-skills` to search skills.sh for something to install.

## Integration

Every agent's workspace AGENTS.md should include:
```markdown
## Skill Routing (HARD)
Before executing any non-trivial task, consult find-local-skills to identify relevant installed skills.
Load only the returned skill(s). If no local match and the task needs specialized knowledge,
use find-skills (Vercel) to search skills.sh for installable options.
```

## Index Location
`/home/podhi/.openclaw/workspace/orchestration/skill-index.json`

## Refresh
- **Auto:** Cron `f60c60e5` rebuilds every 12 hours
- **Manual:** `python3 /home/podhi/.openclaw/workspace/scripts/build-skill-index.py`
