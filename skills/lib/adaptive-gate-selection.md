# Adaptive Gate Selection

Shared reference loaded by the Z2A absorbed skills (`phase-plan`, `deep-sweep`, `deep-build`, `verify`). Describes how each skill decides — at invocation time — which of its internal gates to run, skip, or defer based on the **current harness** and **pre-existing environment protections**.

## Why this exists

The skills absorb GSD's gate patterns (plan-checker, integration-checker, nyquist-auditor, gsd-verifier, phase-gaps, etc.). Not every environment needs every gate:

- A **Claude Code** user may already have ECC's `pre:bash:commit-quality` hook (duplicate of plan-checker for commit msgs)
- An **OpenClaw** user may have `session-memory` bundled hook (covers context preservation that `gsd-context-monitor` was going to handle)
- A **Codex** user has no tool-event hooks at all — the skill gates ARE the protection layer

Running a gate that duplicates an existing harness protection is theater. Skipping a gate that's load-bearing in this environment is a regression. The skill should **reason about both** before acting.

## The decision procedure (run at skill invocation)

```
1. DETECT harness
   - Set CLAW_HARNESS env var OR let skill-gate-logger.sh auto-detect
   - Record detected harness for this invocation

2. ENUMERATE pre-existing protections
   - Claude Code: parse ~/.claude/settings.json — which PreToolUse/PostToolUse
     hooks are registered? which cover the same intent as this skill's gates?
   - OpenClaw: run `openclaw hooks list` — which bundled hooks are enabled?
     any project-level hooks in ./hooks/?
   - Codex/OpenCode/Kilo/Gemini: check the respective config / profile surface
   - Unknown harness: assume no overlapping protections (run all gates)

3. DECIDE per-gate (not per-skill)
   For each gate this skill would invoke, ask:
   - Is there a harness-level mechanism already doing this intent?
   - If YES and the mechanism is active → SKIP the gate with reason
   - If YES but not active → run the gate (fallback protection)
   - If NO → run the gate
   - Always log the decision via skill-gate-logger.sh

4. LOG every decision
   bash $HOME/.claude/skills/lib/skill-gate-logger.sh \
     --skill <this-skill> \
     --gate <gate-name> \
     {--verdict PASS|FAIL|ESCALATE|PARTIAL  OR  --skipped "why"} \
     --reason "<one-line reason>"
```

## Gate → harness overlap map

| Gate (from absorbed skills) | Claude Code overlap | OpenClaw overlap | Codex/OpenCode/Kilo/Gemini overlap |
|------------------------------|---------------------|------------------|-------------------------------------|
| plan-checker (commit-msg validation) | ECC `pre:bash:commit-quality` (strict superset) | N/A (no git event model) | N/A |
| plan-checker (goal-backward plan audit) | No overlap | No overlap | No overlap |
| integration-checker (prior-phase coherence) | No overlap | No overlap | No overlap |
| phase-gaps RED TEAM | No overlap | No overlap | No overlap |
| gsd-prompt-guard (injection scan on writes) | Currently inert unless path includes `.planning/` | N/A (different event model) | N/A |
| gsd-read-injection-scanner | ✅ registered, fires on all Read | N/A | N/A |
| gsd-context-monitor | Statusline-coupled; requires `gsd-statusline.js` under `statusLine` key | OpenClaw's `session-memory` bundled hook handles `/new` `/reset` context preservation (overlapping intent) | N/A |
| nyquist-auditor (test coverage) | No overlap | No overlap | No overlap |
| gsd-verifier (goal-backward post-exec) | No overlap | No overlap | No overlap |
| 8-track deep-clean audit | No overlap (quality audit is language-specific) | No overlap | No overlap |
| doc-verifier | No overlap | No overlap | No overlap |

**Rule of thumb:** gates that do "goal-backward" work (map requirements ↔ commits ↔ tests) have no harness overlap — run them always. Gates that do "pattern scanning" on specific file paths or git events overlap with harness hooks — check before running.

## Invocation patterns

### Pattern A: Run gate + log verdict

```
Agent(
  subagent_type: "gsd-plan-checker",
  prompt: <plan-checker prompt>
)

# After verdict returned:
bash $HOME/.claude/skills/lib/skill-gate-logger.sh \
  --skill phase-plan \
  --gate plan-checker \
  --verdict PASS \
  --phase 12 \
  --reason "all 4 success criteria mapped to commits + tests"
```

### Pattern B: Skip redundant gate + log reason

```
# Harness detection + overlap check reveals duplication
bash $HOME/.claude/skills/lib/skill-gate-logger.sh \
  --skill phase-plan \
  --gate plan-checker-commit-msg \
  --skipped "ECC pre:bash:commit-quality already enforces Conventional Commits + secret scan; running plan-checker's commit-msg subset would be duplicative"
```

### Pattern C: Gate not applicable to current harness

```
bash $HOME/.claude/skills/lib/skill-gate-logger.sh \
  --skill deep-build \
  --gate gsd-context-monitor \
  --skipped "OpenClaw bundled session-memory hook already handles context preservation on /new|/reset"
```

## Reading the logs

Per-harness JSONL at:
- Claude Code: `~/.claude/logs/skill-gates.jsonl`
- OpenClaw:    `~/.openclaw/logs/skill-gates.jsonl`
- Codex:       `~/.codex/logs/skill-gates.jsonl`
- (others per harness)

Analyze with:

```bash
# Gate invocation frequency by harness
jq -r '[.harness, .skill, .gate, (.verdict // ("SKIPPED: " + .skipped))] | @tsv' \
  ~/.claude/logs/skill-gates.jsonl | sort | uniq -c | sort -rn

# What got skipped and why
jq -r 'select(.skipped) | [.ts, .skill, .gate, .skipped] | @tsv' \
  ~/.claude/logs/skill-gates.jsonl
```

## Do NOT treat skips as "I don't care"

Every skip is an active decision. The reason field must name:
1. The pre-existing protection that makes this gate redundant, OR
2. The inapplicability (gate doesn't fit this harness's model)

"Not applicable" without a named mechanism = run the gate. Better to do extra work than silently lose protection.

## When to re-run a gate even if skipped

If an invocation logs SKIP for gate X citing mechanism Y, and later in the same session you discover mechanism Y is broken/disabled (e.g., `openclaw hooks list` shows `session-memory` is disabled), re-invoke gate X. The decision is per-invocation, not per-session.

## Adding a new gate

When extending a skill with a new gate:
1. Document its intent in that skill's SKILL.md
2. Add a row to the overlap map in this file
3. Implement the decision at skill invocation per the procedure above
4. Always call the logger — even for runs with no skip
