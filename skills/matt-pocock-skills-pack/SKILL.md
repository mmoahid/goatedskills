---
name: matt-pocock-skills-pack
description: >
  Install, update, and route to the Matt Pocock Skills marketplace pack
  (engineering-focused: TDD, refactoring, code review, GitHub triage,
  pre-commit setup, skill authoring helpers, and more). Use when the user
  says "install matt pocock skills", "update matt pocock skills", or
  invokes any of the bundled commands like /tdd, /qa, /triage-issue,
  /to-prd, /to-issues, /write-a-skill, /scaffold-exercises, /zoom-out,
  /caveman, /obsidian-vault, /design-an-interface, /git-guardrails-claude-code,
  /improve-codebase-architecture, /domain-model, /ubiquitous-language.
  Wraps `npx skills add mattpocock/skills` with idempotent install / update /
  verify scripts. Stays current via the sync-skills refresh hook.
metadata:
  author: podhi
  version: 1.0.0
  source: mattpocock/skills
related_skills: [sync-skills, marketing-skills-pack, skill-creator]
---

# matt-pocock-skills-pack

Meta-skill that installs and keeps current the **Matt Pocock Skills**
marketplace pack — an engineering-focused library distributed via the
`skills` CLI.

## What's in the Pack

21 skills covering engineering workflows:

| Skill | Purpose |
|-------|---------|
| `tdd` | Test-driven development workflow |
| `qa` | Interactive QA session for changes |
| `triage-issue` | Triage a bug or issue |
| `github-triage` | Bulk GitHub issue triage |
| `to-issues` | Break a plan / spec into GitHub issues |
| `to-prd` | Turn the current conversation into a PRD |
| `write-a-skill` | Create new agent skills |
| `scaffold-exercises` | Create exercise directory structures |
| `migrate-to-shoehorn` | Migrate test files to shoehorn |
| `improve-codebase-architecture` | Find deepening architectural opportunities |
| `request-refactor-plan` | Create a detailed refactor plan |
| `setup-pre-commit` | Set up Husky pre-commit hooks |
| `git-guardrails-claude-code` | Set up Claude Code git guardrails |
| `edit-article` | Edit and improve articles |
| `caveman` | Ultra-compressed communication |
| `zoom-out` | Step back and reconsider scope |
| `grill-me` | Interview the user rigorously |
| `obsidian-vault` | Search, create, manage Obsidian vault |
| `design-an-interface` | Generate multiple interface variants |
| `domain-model` | Domain modeling helper |
| `ubiquitous-language` | Establish ubiquitous language |

**Source of truth:** `https://github.com/mattpocock/skills`
**Install command (canonical):** `npx skills add mattpocock/skills`

## When to Use

- User says "install matt pocock skills", "set up matt pocock pack"
- User says "update matt pocock skills" or "refresh matt pocock pack"
- User invokes any of the bundled commands listed above and they aren't installed
- A first-time bootstrap of an engineering-focused workspace

## Workflow

### Install (first time)
```bash
bash "$HOME/.claude/skills/matt-pocock-skills-pack/scripts/install.sh"
```
Wraps `npx -y skills@latest add mattpocock/skills -g -y --copy`.

### Update
```bash
bash "$HOME/.claude/skills/matt-pocock-skills-pack/scripts/update.sh"
```
Called automatically by `sync-skills` Step 1.5 on every sync.

### Verify
```bash
bash "$HOME/.claude/skills/matt-pocock-skills-pack/scripts/verify.sh"
```

## Integration with sync-skills

Listed in `sync-skills/SKILL.md` Step 1.5 alongside `marketing-skills-pack`.
The 21 marketplace-managed names are enumerated in `manifest.txt` so Step 1.6
preserves repo precedence on any future name collision (zero collisions today).

## Troubleshooting

### `npx: command not found`
- **Cause:** Node.js is not installed.
- **Fix:** Install Node 20+ (`brew install node`). Re-run install.

### `/tdd` doesn't trigger after install
- **Cause:** Skill landed at project scope, not global.
- **Fix:** Re-run install (always uses `-g`). Verify with `npx skills list -g`.

### Update reports "package not found"
- **Cause:** Pack was never installed at the targeted scope.
- **Fix:** `update.sh` auto-falls-back to `add`.

## Related Skills

- **sync-skills** — bidirectional sync; calls this skill's `update.sh` every run.
- **marketing-skills-pack** — sibling marketplace pack (Corey Haines marketing).
- **skill-creator** — write your own skills from scratch (`write-a-skill` is the marketplace version).
