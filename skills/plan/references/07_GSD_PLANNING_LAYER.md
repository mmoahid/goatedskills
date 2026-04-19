# 07 — GSD Planning Layer

Deep reference for the GSD-absorbed planning mechanisms invoked from `phase-plan`. This layer adds **adversarial plan validation** to the existing phase-plan skill — a plan is not trusted until it passes plan-checker + integration-checker gates.

## Intent

The default phase-plan flow writes a plan.md and hands off. GSD adds three quality gates:

1. **Pre-flight discussion** — prevents over-scoped or under-specified plans
2. **Plan-checker gate** — verifies the plan will achieve the goal (not just look complete)
3. **Integration-checker gate** — verifies the plan slots cleanly alongside prior phases

All three are **additive**. If you bypass them (e.g., for trivial phases), record the reason in the plan's Context section.

## Pre-flight Discussion Template

Absorbed from `/gsd-discuss-phase`. Use this turn BEFORE drafting plan.md:

```
Before I write phase-N/plan.md, let me align on a few things:

1. Goal (one sentence): <state what you think the phase should deliver>
2. Prior context: <scan prior phases, list what's already established>
3. Open questions: <list anything that needs research before planning>
4. Out of scope: <what this phase explicitly does NOT do>

Is this right? Any of these need correction?
```

If the user surfaces ambiguity → pause, clarify, don't draft yet. If clear → proceed to research (if needed) then drafting.

## Research Subroutines — Agent Invocation

Each agent is installed at `~/.claude/agents/gsd-<name>.md`. Invoke via the Agent tool with `subagent_type: "gsd-<name>"`.

### `gsd-project-researcher`

**When:** First phase of a project, unfamiliar repo, or project has evolved significantly.

**Prompt template:**
```
Investigate the project at <working-dir>. Return a structured brief:
- Tech stack (languages, frameworks, key deps)
- Architecture style (monolith/modular/microservices)
- Existing patterns (state management, data access, auth)
- Constraints discovered (license, performance, platform)
- Recent activity (last 10 commits, active areas)

User's phase goal: <one-sentence goal>

Surface anything that would change how the plan should be structured.
```

### `gsd-phase-researcher`

**When:** Phase domain is specialized (e.g., streaming, real-time, specific framework) and needs targeted investigation.

**Prompt template:**
```
Deep-dive the following domain/question for phase-N:
<domain question>

User's phase goal: <goal>
Known constraints: <from prior phases>

Return: relevant patterns, pitfalls, library options, decision factors.
```

### `gsd-assumptions-analyzer`

**When:** Draft plan contains "we assume X" / "if Y" / "probably Z" statements that, if wrong, would invalidate the plan.

**Prompt template:**
```
Surface hidden assumptions in this draft plan:
<paste draft plan.md>

User request (verbatim): <original prompt>

Return: list of assumptions ranked by plan-invalidating impact (high/med/low), with verification steps for each high-impact item.
```

### `gsd-advisor-researcher`

**When:** Similar problems have been solved elsewhere (prior art, open-source projects, canonical patterns) and borrowing would save work.

**Prompt template:**
```
Find 2-3 prior art examples for this problem:
<problem statement>

Preference: battle-tested libraries or open-source projects over hand-rolled.

Return: comparison table (approach, tradeoffs, effort-to-adopt), recommendation.
```

### `gsd-ui-researcher`

**When:** Phase touches UI surfaces — new screens, flows, affordances, or interaction patterns.

**Prompt template:**
```
Research UI/UX patterns for <feature>.

Existing design system: <link or describe>
Platform: <web/iOS/Android/desktop>
Accessibility requirements: <WCAG level>

Return: recommended patterns, anti-patterns to avoid, reference implementations.
```

### `gsd-user-profiler`

**When:** The user's preferences, expertise level, or priorities aren't clear from the conversation and would materially change the plan.

**Prompt template:**
```
Build a user profile from this conversation history:
<conversation excerpt>

Return:
- Expertise level (novice/intermediate/expert) in domain
- Stated priorities (speed/quality/safety/learning)
- Workflow preferences (tight iteration vs. big batch)
- Known constraints (time, team, budget)

The plan should match this profile.
```

## Plan-Checker Gate — Invocation

After drafting plan.md in memory (NOT on disk yet), invoke:

```
Agent({
  subagent_type: "gsd-plan-checker",
  description: "Validate phase-N plan before writing to disk",
  prompt: `
Verify this plan will achieve the stated goal.

<phase_goal>
<one-sentence goal>
</phase_goal>

<user_request_verbatim>
<original user prompt>
</user_request_verbatim>

<prior_phase_summaries>
<list of prior phase goals + outputs>
</prior_phase_summaries>

<draft_plan_md>
<paste full draft>
</draft_plan_md>

Check goal-backward: does executing every task in this plan produce the goal?
Flag:
- Requirements with no corresponding task
- Tasks that don't actually achieve their stated requirement
- Broken / circular / implicit dependencies
- Planned artifacts without wiring between them
- Scope that will exceed context budget
- Contradictions with user decisions in prior phases

Return one of: PASS | FAIL (with specific revisions) | ESCALATE (with unresolved questions).
`
})
```

### Revision Loop

- Attempt 1: FAIL → revise per checker notes → re-invoke
- Attempt 2: FAIL → revise → re-invoke
- Attempt 3: FAIL → ESCALATE to user with the checker's persistent issues

Do not exceed 3 revision loops — if the plan can't pass in 3 tries, the problem is likely upstream (unclear goal, missing research, or scope too large).

## Integration-Checker Gate — Invocation

After plan.md is written to disk, before handoff:

```
Agent({
  subagent_type: "gsd-integration-checker",
  description: "Verify phase-N plan integrates with prior phases",
  prompt: `
Verify this new phase plan integrates cleanly with the existing phase history.

<new_plan_path>
docs/planning/phase-<N>/plan.md
</new_plan_path>

<prior_phase_dirs>
<ls -dt docs/planning/phase-* output>
</prior_phase_dirs>

Check:
- Scope overlap with prior phases (should be zero or explicit)
- Dependency declarations match reality (if phase-N depends on phase-M outputs, verify phase-M has shipped them)
- Terminology consistency (same names for same concepts across phases)
- File path conventions (new files go where prior patterns established)
- No contradictions with decisions recorded in prior phase plans

Return: PASS | FAIL (with specific conflicts and required plan edits).
`
})
```

On FAIL, revise plan.md in place (Edit tool), then re-invoke once. If it still fails, surface to user.

## UI Pre-Check

For UI-heavy phases, between plan-checker PASS and integration-checker, invoke `gsd-ui-checker`:

```
Agent({
  subagent_type: "gsd-ui-checker",
  prompt: `
Validate the UI approach in this plan against the project's design system and patterns.

<plan_md_path>...</plan_md_path>
<design_system_location>...</design_system_location>

Flag: off-pattern components, accessibility gaps, inconsistent spacing/typography tokens, missing empty/error states.
`
})
```

## Roadmap Refresh

For multi-phase projects (3+ phases planned), after plan.md is finalized:

```
Agent({
  subagent_type: "gsd-roadmapper",
  prompt: `
Refresh docs/planning/ROADMAP.md to include phase-<N>.

Inputs: all docs/planning/phase-*/plan.md files.

Produce:
- Updated phase timeline (sequential / parallel lanes)
- Dependency graph (which phase blocks which)
- Milestone mapping (which phases ship together)
- Risk roll-up (from each phase's risks section)
`
})
```

## Skip / Bypass

Some phases are small enough that the full gate ceremony is overhead. You MAY skip gates when ALL of:

- Phase scope is < 50 LOC
- Single file, single concern, single outcome
- No dependency on prior phases
- User has approved the draft plan inline

Record the skip reason in the plan's Context section: *"Gates skipped: <reason>. Approved by user inline."*

Do NOT skip gates for:

- Multi-subphase plans
- Auth / payments / data migration
- Anything touching production schemas
- First phase of a new project

## Failure Recovery

If a gate surfaces a problem that's upstream (e.g., user's goal was ambiguous), don't iterate in the gate loop — pause and re-discuss with the user. Gates are for validating the plan matches the intent, not for inferring missing intent.

## Related

- `03_PROCEDURE.md` — base phase-plan procedure
- `06_MULTI_AGENT_COORDINATION.md` — concurrent phase coordination
- `~/.claude/get-shit-done/references/gates.md` — GSD gates reference (authoritative)
- `deep-sweep` — when research scope warrants parallel wave instead of inline agents
- `deep-build` — next step after phase-plan for cross-verified execution
- `verify` — post-execution audit + cleanup
