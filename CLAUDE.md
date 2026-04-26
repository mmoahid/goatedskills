# goatedskills — Agent Operating Notes

Source of truth for skills. Mirrors to `~/.claude/skills/` and `~/.codex/skills/`.

## Marketplace Packs (npx skills)

External packs install via `npx skills add <owner>/<repo>` and live alongside repo skills. Wrapped by **meta-skills** in this repo:
- `marketing-skills-pack` → `coreyhaines31/marketingskills` (40 marketing skills)
- `matt-pocock-skills-pack` → `mattpocock/skills` (21 engineering skills)

### Anatomy of a meta-skill
```
skills/<name>-skills-pack/
  SKILL.md           # routing, what's in the pack
  manifest.txt       # newline-separated names the pack owns
  scripts/install.sh # npx skills add <pkg> -g -y --copy
  scripts/update.sh  # npx skills update <pkg> -g -y, falls back to add
  scripts/verify.sh  # CLI list + marquee skill resolution check
```

### Sync rules (enforced by `sync-skills`)
1. **Step 1.5** — auto-discovery: any skill with both `manifest.txt` AND `scripts/update.sh` is treated as a marketplace meta-skill. Its `update.sh` runs every sync. Non-fatal if offline.
2. **Step 1.6** — repo wins on collision: union all `*/manifest.txt` names. If a name exists in repo AND differs from `~/.claude/skills/<name>/`, repo overwrites local. Scoping by manifest preserves user edits to non-marketplace skills.
3. **Override**: to adopt the upstream version of a marketplace skill, `rm -rf skills/<name>` and re-sync.
4. **Adding a new pack**: drop `skills/<new>-skills-pack/{SKILL.md,manifest.txt,scripts/{install,update,verify}.sh}` — sync-skills picks it up automatically. Zero core edits.

## Distribution
`sync-skills` rsyncs additively in both directions (repo ↔ `~/.claude/skills`), then fans out to `~/.codex/skills/` and `~/.agents/skills/`. Never `--delete`.

## Tools used
`scripts/validate-skill-frontmatter.py`, `scripts/scan-skills-security.py`, `scripts/add-skill-to-graph.py --all`. All run inside `sync-skills`; HIGH/CRITICAL findings block push.
