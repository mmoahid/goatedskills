---
name: pull-skills
description: >
  Pull and sync skills from the goatedskills GitHub repo into all local
  skill consumers: ~/.openclaw/skills, ~/.claude/skills, ~/.codex/skills,
  and ~/.agents/skills. Use when the user says "pull skills", "sync skills",
  "update skills from repo", "pull from goatedskills", "sync goatedskills",
  or "get latest skills". Covers full cross-tool distribution in one workflow.
  For pushing new or updated skills back to the repo, see push-skills.
  For creating new skills, see skill-creator.
metadata:
  author: podhi
  version: 1.0.0
related_skills: [push-skills, find-local-skills, skill-creator, find-skills]
---

# pull-skills

Sync the latest skills from the `goatedskills` GitHub repo to all local
skill consumers on this machine.

## Source-of-Truth Model

```
goatedskills repo (GitHub: itsAR-VR/goatedskills)
        ↓  pull
~/.openclaw/skills/          ← primary runtime (OpenClaw reads this)
        ↓  distribute
~/.claude/skills/            ← Claude Code reads this
~/.codex/skills/             ← Codex reads this
~/.agents/skills/            ← .agents consumer reads this
```

**Hardlink note:** existing skill files across `.openclaw`, `.claude`, and `.codex`
share inodes (hardlinked at setup time). Updates to existing files propagate
automatically. Only **new** skill directories need explicit distribution.

## When to Use

- User says "pull skills", "sync skills", "update skills", "get latest skills"
- You need skills updated before running a skill-dependent task
- After someone pushes new skills to the `goatedskills` repo
- Periodic maintenance (the 6h cron runs this, but manual refresh is always safe)

## Workflow

### Step 1 — Pull from repo
```bash
bash /home/podhi/.openclaw/workspace/scripts/sync-goatedskills-to-openclaw-skills.sh
```
This: (1) `git pull --ff-only` on the goatedskills repo, (2) rsyncs
`goatedskills/skills/` → `~/.openclaw/skills/` non-destructively, (3) logs to
`workspace/logs/goatedskills-sync.log`.

### Step 2 — Distribute new skill dirs to consumers
Run the distribution script (created alongside this skill):
```bash
bash /home/podhi/.openclaw/workspace/scripts/distribute-skills.sh
```
This rsyncs `~/.openclaw/skills/` into `.claude/skills/`, `.codex/skills/`,
and `.agents/skills/`. Skips files already in sync. Non-destructive.

### Step 3 — Refresh skill index
```bash
python3 /home/podhi/.openclaw/workspace/scripts/build-skill-index.py
```
Rebuilds `/home/podhi/.openclaw/workspace/orchestration/skill-index.json`
so skill routing reflects the new state.

### Step 4 — Confirm
```bash
echo "openclaw: $(ls ~/.openclaw/skills/ | wc -l) skills" && \
echo "claude:   $(ls ~/.claude/skills/ | wc -l) skills" && \
echo "codex:    $(ls ~/.codex/skills/ | wc -l) skills" && \
echo "agents:   $(ls ~/.agents/skills/ | wc -l) skills"
```
All counts should match.

## Quick One-Liner

All four steps can be chained:
```bash
bash /home/podhi/.openclaw/workspace/scripts/sync-goatedskills-to-openclaw-skills.sh && \
bash /home/podhi/.openclaw/workspace/scripts/distribute-skills.sh && \
python3 /home/podhi/.openclaw/workspace/scripts/build-skill-index.py && \
echo "pull complete"
```

## Examples

### Example: User says "pull skills"
**User says:** "pull skills" or "sync skills from the repo"
**Actions:**
1. Run the three-step workflow above
2. Report counts before/after
3. Mention any new skill names if the count increased

**Result:** All local skill consumers updated; skill index rebuilt.

### Example: Skill routing returns stale results
**User says:** "find-local-skills returned something old"
**Actions:**
1. Run pull-skills workflow to refresh from repo
2. Re-run `python3 scripts/build-skill-index.py`
3. Retry the failing skill lookup

## Troubleshooting

### git pull --ff-only failed
- **Cause:** Local repo has diverged (uncommitted changes or merge conflict)
- **Fix:** `cd /home/podhi/.openclaw/workspace/goatedskills && git status` then
  stash or reset, then re-run the sync script

### Counts still mismatched after distribute
- **Cause:** A skill dir exists in one consumer but not another
- **Fix:** Run `distribute-skills.sh` again; check logs for rsync errors

### Skill index not updated
- **Cause:** `build-skill-index.py` failed or the cron hasn't run yet
- **Fix:** Run `python3 /home/podhi/.openclaw/workspace/scripts/build-skill-index.py` manually

## Related Skills
- **push-skills**: Push local skill changes back to the goatedskills repo
- **skill-creator**: Create a new skill from scratch
- **clawhub**: Install skills from clawhub.com (external, not goatedskills)
