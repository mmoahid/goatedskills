---
name: push-skills
description: >
  Push new or updated skills from ~/.openclaw/skills back to the goatedskills
  GitHub repo, commit the changes, and push to remote. Use when the user says
  "push skills", "publish skills", "commit skills to repo", "push to goatedskills",
  "share my new skill", "export skills", or "update the skills repo". Covers
  export, git commit, push, and cross-consumer distribution. For pulling updates
  from the repo, see pull-skills. For creating new skills, see skill-creator.
metadata:
  author: podhi
  version: 1.0.0
related_skills: [pull-skills, find-local-skills, skill-creator, find-skills]
---

# push-skills

Export local skill changes to the `goatedskills` GitHub repo and push to remote.

## Source-of-Truth Model

```
~/.openclaw/skills/          ← where skills are created/edited locally
        ↓  export
goatedskills/skills/         ← staging area inside the repo
        ↓  git commit + push
GitHub: itsAR-VR/goatedskills  ← canonical source of truth
```

After pushing, run `distribute-skills.sh` if other consumers need the update
immediately (they'll catch it on the next `pull-skills` run otherwise).

## When to Use

- After creating a new skill with `skill-creator`
- After editing or updating an existing skill
- User says "push skills", "publish this skill", "commit to goatedskills"
- Before sharing skills with the Jarvis/Terodhi family machines

## Workflow

### Step 1 — Export local skills to repo
```bash
bash /home/podhi/.openclaw/workspace/scripts/sync-openclaw-skills-to-goatedskills.sh
```
This: (1) `git pull --ff-only` to avoid drift, (2) rsyncs `~/.openclaw/skills/`
→ `goatedskills/skills/`, (3) logs changed file count.

Check what changed:
```bash
git -C /home/podhi/.openclaw/workspace/goatedskills status --short -- skills
```

### Step 2 — Commit
```bash
cd /home/podhi/.openclaw/workspace/goatedskills
git add skills/
git commit -m "chore(skills): add/update <skill-name-or-summary>"
```
Use a descriptive commit message. For multiple skills: list them.
For a single skill: `feat(skills): add pull-skills`

### Step 3 — Push to GitHub
```bash
git push origin main
```

### Step 4 — Distribute to other consumers (optional, immediate)
```bash
bash /home/podhi/.openclaw/workspace/scripts/distribute-skills.sh
```
Run this if `.claude/skills`, `.codex/skills`, or `.agents/skills` need the
new skill right now. Otherwise they'll get it on the next `pull-skills` run.

## Quick One-Liner

```bash
bash /home/podhi/.openclaw/workspace/scripts/sync-openclaw-skills-to-goatedskills.sh && \
cd /home/podhi/.openclaw/workspace/goatedskills && \
git add skills/ && \
git commit -m "chore(skills): sync from ~/.openclaw/skills [$(date +%Y-%m-%d)]" && \
git push origin main && \
bash /home/podhi/.openclaw/workspace/scripts/distribute-skills.sh
```

Or use `AUTO_PUSH=1` to have the existing export script handle commit+push:
```bash
AUTO_PUSH=1 bash /home/podhi/.openclaw/workspace/scripts/sync-openclaw-skills-to-goatedskills.sh
```

## Examples

### Example: User just created a new skill and wants to publish it
**User says:** "push skills" or "push the new skill to the repo"
**Actions:**
1. Run export script
2. Show `git status` diff (which skill files changed)
3. Commit with a meaningful message naming the skill(s)
4. Push to GitHub
5. Run distribute so all local consumers have it

**Result:** Skill live in GitHub repo; all local consumers updated.

### Example: Bulk push after a skill-creation session
**User says:** "I created 3 skills today, push them all"
**Actions:**
1. Run export script — all 3 will appear in `git status`
2. Commit listing all 3: `feat(skills): add pull-skills, push-skills, distribute-skills`
3. Push

## Auto-Push vs Manual

The export script supports `AUTO_PUSH=1` to skip manual commit steps.
Use manual when you want to review changes first. Use `AUTO_PUSH=1` for
routine syncs where you trust the local state.

## Troubleshooting

### git push rejected (non-fast-forward)
- **Cause:** Repo has commits you don't have locally
- **Fix:** `git -C goatedskills pull --rebase origin main` then retry push

### Export script shows 0 changed files
- **Cause:** Skills already in sync with repo
- **Action:** Nothing to do — repo is already up to date

### Permission denied on git push
- **Cause:** SSH key not loaded or HTTPS auth expired
- **Fix:** `eval $(ssh-agent) && ssh-add ~/.ssh/id_ed25519` or re-run `gh auth login`

## Related Skills
- **pull-skills**: Pull latest skills from the repo to all local consumers
- **skill-creator**: Create a new skill before pushing
- **clawhub**: For publishing to the clawhub.com public registry (separate from goatedskills)
