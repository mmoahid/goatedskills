---
name: audit-lexical-ontology
description: Audit identifiers and namespaces for lexical-semantic and ontological correctness; output a Markdown report with actionable fixes.
related_skills: [naming-analyzer, semantic-noise, module-stutter, code-review]
---

# Instructions

Read all references in `references/` before using this skill.

## Signals

- The user says: "naming feels off", "planner vs planning", "module naming convention",
  "agentive suffix misuse", "semantic role mismatch", "ontology drift", "lexical audit"
- A naming refactor is planned or ongoing
- Confusion exists between *thing* vs *doer* vs *process* vs *tool* in identifiers
- The codebase has inconsistent conventions between directories/modules/classes/functions

## References

**Directory:** `references/`

- `01_INTENT.md`
- `02_PRECONDITIONS.md`
- `03_RULES.md`
- `04_PROCEDURE.md`
- `05_OUTPUT.md`

## Scripts

If scripts are present, also read `scripts/INDEX.md` and follow any automated steps first.
