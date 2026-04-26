---
name: sync-skills
description: >
  Bidirectional sync of skills between local skill directories and the
  goatedskills GitHub repo. Pulls remote changes first, then pushes local
  changes — ensuring nothing is lost from either side. Use when the user says
  "sync skills", "push skills", "pull skills", "update skills", "publish skills",
  "get latest skills", or "sync goatedskills". Replaces the old push-skills and
  pull-skills as a single unified workflow.
metadata:
  author: podhi
  version: 2.0.0
related_skills: [find-local-skills, skill-creator, find-skills]
---

# sync-skills

Bidirectional sync between local skill directories and the `goatedskills` GitHub repo.

## Source-of-Truth Model

```
GitHub: itsAR-VR/goatedskills    ← shared canonical repo
        ↕  bidirectional sync
~/.claude/skills/                ← primary local skill directory
        ↓  distribute
~/.codex/skills/                 ← Codex consumer
~/.agents/skills/                ← Agents consumer
```

**Key rule: NEVER use `--delete` in rsync.** Both directions are additive-only.
Skills that exist only in the repo survive. Skills that exist only locally survive.
After sync, both sides have the union of all skills.

## When to Use

- User says "sync skills", "push skills", "pull skills", "update skills"
- After creating a new skill with `skill-creator`
- After editing or updating an existing skill
- Before sharing skills across machines
- When another machine has pushed new skills to the repo

## Platform Detection

The skill works on both macOS and Linux. Detect paths at the start:

```bash
# Detect goatedskills repo location
if [ -d "$HOME/Desktop/Codespace/goatedskills" ]; then
  REPO="$HOME/Desktop/Codespace/goatedskills"          # macOS
elif [ -d "$HOME/.openclaw/workspace/goatedskills" ]; then
  REPO="$HOME/.openclaw/workspace/goatedskills"         # Linux
else
  echo "ERROR: goatedskills repo not found"; exit 1
fi

# Primary local skills directory
SKILLS="$HOME/.claude/skills"

# Consumer directories (distribute to these after sync)
CONSUMERS=("$HOME/.codex/skills" "$HOME/.agents/skills")
```

## Workflow

### Step 1 — Pull remote into local repo
```bash
cd "$REPO" && git pull --ff-only origin main
```
If `--ff-only` fails, try `git pull --rebase origin main`.

### Step 1.5 — Refresh marketplace skill packs (non-fatal, auto-discovering)

Some skills are managed by external marketplaces (e.g., the Corey Haines
Marketing Skills pack and the Matt Pocock Skills pack, both via `npx skills`).
Refresh them here so any upstream updates land in `$SKILLS` *before* the
additive rsync below picks them up and propagates them into the repo and
other consumers.

A skill is treated as a marketplace meta-skill when it has both a
`manifest.txt` (the names it manages) and `scripts/update.sh`. Discovery is
automatic — drop a new pack into `$SKILLS/<pack-name>/` with those two files
and Step 1.5 picks it up next sync. No edits to this skill required.

```bash
echo "[sync-skills] Discovering marketplace meta-skills..."
for manifest in "$SKILLS"/*/manifest.txt; do
  [ -f "$manifest" ] || continue
  pack_dir="$(dirname "$manifest")"
  pack_name="$(basename "$pack_dir")"
  update_script="$pack_dir/scripts/update.sh"
  if [ -x "$update_script" ]; then
    echo "[sync-skills] → refreshing $pack_name"
    bash "$update_script" || echo "[sync-skills] $pack_name refresh non-fatal failure — continuing"
  else
    echo "[sync-skills] $pack_name has manifest.txt but no executable scripts/update.sh — skip"
  fi
done
```

This step is intentionally non-fatal. If `npx` is unavailable or the registry
is unreachable, sync continues with whatever marketplace state currently
exists locally.

### Step 1.6 — Restore repo precedence over marketplace-managed names

`npx skills add ... --copy` silently overwrites any local skill whose
directory name matches a marketplace skill. Default rsync mtime semantics
won't restore the repo version in Step 2 because the marketplace file is
newer. So we restore explicitly — but **only** for names that the
marketplace meta-skill claims as its own (via `manifest.txt`). This way
local edits to non-marketplace skills survive untouched.

```bash
echo "[sync-skills] Building marketplace-managed name set from manifests..."
MANIFEST_NAMES=$(mktemp)
for manifest in "$REPO/skills"/*/manifest.txt; do
  [ -f "$manifest" ] || continue
  # strip comments and blank lines
  grep -vE '^\s*(#|$)' "$manifest" >> "$MANIFEST_NAMES"
done
sort -u "$MANIFEST_NAMES" -o "$MANIFEST_NAMES"
echo "[sync-skills] $(wc -l < "$MANIFEST_NAMES") marketplace-managed names tracked."

RESTORED=0
while IFS= read -r name; do
  [ -z "$name" ] && continue
  if [ -f "$REPO/skills/$name/SKILL.md" ] && [ -f "$SKILLS/$name/SKILL.md" ]; then
    if ! diff -q "$REPO/skills/$name/SKILL.md" "$SKILLS/$name/SKILL.md" >/dev/null 2>&1; then
      rsync -a --delete "$REPO/skills/$name/" "$SKILLS/$name/"
      RESTORED=$((RESTORED + 1))
    fi
  fi
done < "$MANIFEST_NAMES"
rm -f "$MANIFEST_NAMES"
echo "[sync-skills] Restored $RESTORED repo-authoritative skills over marketplace overwrites."
```

To override repo precedence for a specific marketplace skill (i.e., adopt
the upstream version), delete the repo copy: `rm -rf "$REPO/skills/<name>/"`,
commit, and re-sync. The next Step 1.5 lands the marketplace version, and
Step 1.6 has nothing to restore for that name.

To add another marketplace pack: drop a `manifest.txt` in its meta-skill
directory listing the names it owns. Step 1.6 picks it up automatically.

### Step 2 — Pull: repo → local (additive, no --delete)
```bash
rsync -av --exclude='.DS_Store' --exclude='.system' --exclude='.git' \
  "$REPO/skills/" "$SKILLS/"
```
This brings in any skills that exist in the repo but not locally.

### Step 3 — Push: local → repo (additive, no --delete)
```bash
rsync -av --exclude='.DS_Store' --exclude='.system' --exclude='.venv' \
  --exclude='__pycache__' --exclude='*.pyc' --exclude='node_modules' \
  "$SKILLS/" "$REPO/skills/"
```
This brings in any skills that exist locally but not in the repo.

### Step 4 — Update the skill graph (incremental, no rebuild)

Add any new skills to the knowledge graph:

```bash
cd "$REPO" && python3 scripts/add-skill-to-graph.py --all
```

This appends new skill nodes + edges to `graphify-out/skill-graph.json` (the skill
registry — distinct from graphify's full AST graph at `graphify-out/graph.json`).
Skills already in the graph are skipped. No rebuild needed.

### Step 5 — Validate SKILL.md frontmatter (blocks push on invalid YAML)

Claude Code and Codex CLI both require every SKILL.md to begin with a
`---`-delimited YAML block containing at minimum `name:` and `description:`.
A missing or malformed block makes the loader silently skip the skill and
print a warning on every user session. Catch it here, once, before push:

```bash
cd "$REPO"
if ! python3 scripts/validate-skill-frontmatter.py --skills-dir "$REPO/skills"; then
  echo "ERROR: One or more SKILL.md files have invalid frontmatter. Push blocked."
  echo "Each SKILL.md must start with:"
  echo "  ---"
  echo "  name: <skill-name>"
  echo "  description: <one-line description>"
  echo "  ---"
  exit 1
fi
```

### Step 6 — Security scan (blocks push on HIGH/CRITICAL)

Run the static security scanner on the merged skills before pushing:

```bash
cd "$REPO"
if ! python3 scripts/scan-skills-security.py --skills-dir "$REPO/skills" --fail-on HIGH; then
  echo "ERROR: Security scan found HIGH or CRITICAL findings. Push blocked."
  echo "Fix the findings or update the whitelist in scripts/scan-skills-security.py"
  exit 1
fi
echo "Security scan passed — no HIGH or CRITICAL findings."
```

### Step 7 — Commit and push if there are changes
```bash
cd "$REPO"
if [ -n "$(git status --porcelain -- skills graphify-out)" ]; then
  git add skills/ graphify-out/
  git commit -m "chore(skills): sync [$(date +%Y-%m-%d)]"
  git push origin main
else
  echo "No changes to push — repo already in sync"
fi
```

### Step 8 — Distribute to other consumers (additive, no --delete)
```bash
for CONSUMER in "${CONSUMERS[@]}"; do
  if [ -d "$CONSUMER" ]; then
    rsync -av --exclude='.DS_Store' --exclude='.system' \
      "$SKILLS/" "$CONSUMER/"
  fi
done
```

### Step 9 — Confirm
```bash
echo "claude: $(ls "$SKILLS" | wc -l) skills"
for CONSUMER in "${CONSUMERS[@]}"; do
  if [ -d "$CONSUMER" ]; then
    echo "$(basename $(dirname $CONSUMER)): $(ls "$CONSUMER" | wc -l) skills"
  fi
done
echo "repo:   $(ls "$REPO/skills" | wc -l) skills"
```
All counts should match.

## Quick Summary

```
pull remote → refresh marketplace packs → restore repo precedence → merge repo into local → merge local into repo → graph update → validate frontmatter → security scan → commit+push → distribute
```

## Important: No --delete

The previous push-skills used `rsync --delete` which caused skills existing
only in the repo (e.g., created on another machine) to be deleted. This skill
uses **additive-only** rsync in both directions. To intentionally remove a
skill, delete it from both local AND repo manually.

## Troubleshooting

### git pull --ff-only failed
- **Cause:** Local repo has diverged
- **Fix:** `cd "$REPO" && git pull --rebase origin main`

### Permission denied on git push
- **Cause:** SSH key not loaded or HTTPS auth expired
- **Fix:** Run `gh auth login` or `ssh-add`

### Skill counts don't match after sync
- **Cause:** A consumer dir has extra files (e.g., .DS_Store counted)
- **Fix:** Compare with `diff <(ls "$SKILLS" | sort) <(ls "$CONSUMER" | sort)`

### Want to delete a skill permanently
- Delete from `~/.claude/skills/<name>/` AND `goatedskills/skills/<name>/`
- Commit the deletion: `cd "$REPO" && git add -A skills/ && git commit && git push`

## Related Skills
- **skill-creator**: Create a new skill from scratch
- **find-local-skills**: Search installed skills
- **find-skills**: Search the clawhub registry
