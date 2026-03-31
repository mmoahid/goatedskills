---
name: phase-plan
description: Convert the current conversation into a new numbered planning phase; creates docs/planning/phase-N/ with root and subphase plan.md scaffolds.
related_skills: [skill-oracle, phase-gaps, phase-review, execute, terminus-maximus, gepetto, requirements-clarity]
---

# Instructions

Read all references in `references/` before using this skill.

## Skill Discovery (Required)

Before creating a new phase and before drafting each subphase, run:

1. `/skill-oracle "<capability needed>"` — the primary tool for discovering relevant skills across the full local catalog (~244 skills) and ClawHub registry. Run once per distinct capability the plan requires.

Use the output to:

- Keep only implementable skills in the plan.
- Add a short "Skills available for implementation" note in the root plan and each subphase plan.
- If a desired skill is missing, add it to risks/assumptions and propose a fallback path (or install from ClawHub if available).

The agent should call `/skill-oracle` at planning time and again during execution-time updates when scope changes, so RED TEAM passes and subsequent subphases use current capability signals.

## Multi-Agent Awareness

**IMPORTANT:** Multiple agents may be working on different phases concurrently. Before creating a new phase:

1. **Scan the last 10 phases** for potential file/domain overlaps
2. **Check git status** for uncommitted changes from other agents
3. **Document dependencies** on other active phases in your plan

If you detect overlap with an active phase, note it in your plan's Context section and specify how the phases should coordinate.

See `06_MULTI_AGENT_COORDINATION.md` for detailed procedures.

## Original User Request (verbatim)

When creating the new phase plan, the first section in `docs/planning/phase-<N>/plan.md` must be a verbatim copy of the original user request that triggered `/phase-plan`.

Place this section immediately after the phase title and before `## Purpose`, with the user's text unchanged (no paraphrasing or summary).

Use this heading:

## Original User Request (verbatim)

and paste the exact wording of the triggering prompt beneath it.

## Signals

- The conversation reaches a new direction or architecture decision
- The user says "create a phase plan", "materialize this", "capture this into planning"
- A "we should plan this" moment where structure would help

## References

**Directory:** `references/`

- `01_INTENT.md`
- `02_PRECONDITIONS.md`
- `03_PROCEDURE.md`
- `04_TEMPLATES.md`
- `05_EDGE_CASES.md`
- `06_MULTI_AGENT_COORDINATION.md`
