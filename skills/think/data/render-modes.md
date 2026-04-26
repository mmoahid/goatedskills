# Render Modes

This document defines the two render modes available to the `/think` executor and the
decision rules for choosing between them. All rules are grounded in Phase 0 and stealth
experiment data — no aesthetic preferences.

---

## 1. Empirical Basis

**Source files**:
- `skills/think/eval/phase-0/REPORT.md` — Phase 0 numbers (n = 225 ratings, 3 judges)
- `skills/think/eval/phase-0/STEALTH_REPORT.md` — Stealth experiment (n = 30 ratings, 2 judges)

### Phase 0 key numbers

Phase 0 ran 30 prompts × 3 arms (baseline / single-operator / composed) with 3 LLM judges
(Claude Opus 4.7, GPT-5.5 xhigh, Kimi K2.6). The composed arm used *visible* step headings
and pipeline preambles in every output.

**Aggregate (composed vs baseline)**:

| Arm | Mean | vs baseline |
|---|---|---|
| baseline | 6.20 | — |
| composed (visible structure) | 5.85 | −0.35 |
| single-operator | 5.57 | −0.63 |

**Per-category quality deltas (composed − baseline, visible rendering)**:

| Cognitive task | composed − baseline | Signal |
|---|---|---|
| `verify` | **+0.80** | Composer wins big; visible structure IS value |
| `decide` | −0.30 | Close tie |
| `decompose` | −0.30 | Close (single-op much worse) |
| `explanation` | −0.50 | Baseline wins |
| `critique` | −0.90 | Baseline wins |
| `generation` | −0.90 | Baseline wins big |

**The per-category data is the real architectural signal, not the aggregate FAIL.**

**Methodology note (gate computation, added 2026-04-25)**: Phase 0 ran 30 prompts ×
3 arms × 2 external judges (kimi K2.6, GPT-5.5 xhigh via codex) = 180 external
ratings = 60 per arm. A Claude in-context tiebreaker rated the 15-prompt
disagreement set, adding 45 more (225 total). The aggregate above is computed
from external judges only (uniform 60-per-arm sampling); per-judge breakdowns
in REPORT.md still show all 3 judges. Earlier publishings of these numbers
(6.25 / 5.96 / 5.53 / +0.79 / etc.) included Claude's partial-set ratings in
the gate, which biases the means.

### Stealth experiment key numbers

After Phase 0, a 5-prompt mini-experiment tested the same operator compositions but with
*stealth rendering*: operators applied internally, no step headings, no pipeline preambles,
no operator names in output.

| Arm | Mean | vs baseline |
|---|---|---|
| baseline | 6.20 | — |
| stealth composed | **6.20** | **0.00** — matches baseline exactly |
| visible composed | 5.30 | −0.90 |

Both judges confirmed: codex +1.00, kimi +0.80 (stealth − visible composed).

**The "composer fails" verdict from Phase 0 was entirely a rendering artifact.**
Visible scaffolding triggered codex's "process tax" penalty — explicit step headings and
operator names signaled "artificial framework" and reduced trust in outputs and numbers.
Stealth rendering recovered all lost ground on generation and critique categories.

**Exception — Prompt 22 (Black Friday pricing change)**: stealth delta = 0.00 vs composed.
Consistent with Phase 0 finding that verification-adjacent tasks benefit from visible
structure — the prompt was critique-with-verification-elements, not pure critique.

---

## 2. Decision Rules

**Default: rule-based. Override: `--transparent` or `--stealth` flag.**

| Cognitive task | Default render mode | Empirical rationale |
|---|---|---|
| `verify` | **transparent** | Phase 0 +0.80; visible structure (attack vectors, invariant ladders) is the deliverable |
| `generate` | **stealth** | Phase 0 −0.90 visible; stealth +1.00–1.50 recovery (prompts 16, 18) |
| `critique` | **stealth** | Phase 0 −0.90 visible; stealth +0.50–1.50 recovery (prompts 21, 23) |
| `explain` | **stealth** | Phase 0 −0.50 visible; baseline preferred; if routing, stealth only |
| `decide` | **stealth** | Phase 0 −0.30 visible; close tie; stealth preferred to avoid process tax |
| `decompose` | **stealth** | Phase 0 −0.30 visible; close tie; stealth avoids artifice |
| `refine` | **stealth** | Not directly tested; by analogy to `generation` (subjective output, directness valued) |
| `explore` | **stealth** | Not directly tested; exploration benefits from integrated synthesis, not exposed pipeline |
| `synthesize` | **stealth** | Not directly tested; synthesis value is in the integrated output, not the visible merge |

**Special case — source-grounded analysis, security audits, migration safety**:
These are verification tasks regardless of how the top-level cognitive task is classified.
Always use **transparent** rendering when `verification_need = source-grounded` and
`adversarial_pressure = hard`.

---

## 3. Stealth Template Guidance

Stealth rendering means operators are applied as cognitive scaffolding — they shape the
*thinking*, not the *output structure*. The final answer is one integrated response.

### What NOT to do

These patterns triggered codex's "process tax" penalty in Phase 0 and the stealth experiment.
Never use them in stealth mode:

- Step labels: `## STEP 1: Apply ecc-blueprint`, `**Phase 2:**`, `### Step 3: Pre-Mortem`
- Pipeline preambles: "I'll execute this pipeline step by step", "Now applying the Feynman technique..."
- Operator name-drops: "Using ecc-blueprint, I'll decompose...", "The Santa Method requires..."
- Meta-commentary on process: "My analysis involves three stages...", "I'm using a multi-operator approach..."
- Explicit methodology badges: "Applying tournament-style refinement...", "Running adversarial verification..."

### What TO do

Produce one integrated answer that reflects the operators' effects in substance without
exposing the pipeline:

- If `ecc-blueprint` was used to decompose: write an answer with clear sub-questions resolved,
  not "here's my decomposition tree."
- If `feynman` was used to check for gaps: write the explanation with elided steps explicitly
  filled in, not "I used the Feynman technique to identify that you assumed X."
- If `ecc-council` was used: write a synthesized verdict with embedded acknowledgment of
  tradeoffs, not "the Skeptic said..., the Pragmatist said..."
- If `karpathy-guidelines` was used: write code or a review with the guardrails applied,
  not "I'm applying Karpathy's rule about drive-by edits."
- If `autoreason` was used for refinement: return the refined output, not "after the
  tournament, the winner was..."

**Framing that works**: natural reasoning language — "The key risk here is...", "Three things
drive this decision:", "Looking at this from the implementation side vs the ops side..."

**Test for compliance**: scan the output for operator names, "Step N" headers, and process
meta-commentary. If any appear, rewrite before returning.

---

## 4. Transparent Template Guidance

Transparent rendering means the explicit structure IS the deliverable. The user benefits
from seeing the analysis decomposed into auditable steps.

### When visible structure is appropriate

Based on Phase 0 findings (+0.80 for `verify` tasks under transparent rendering):

- **Attack-vector tables**: enumerated exploitation paths with feasibility ratings, each
  traceable to specific diff lines or code locations
- **Invariant ladders**: explicit list of properties that must hold, with status per property
  (holds / violated / unknown)
- **Source-grounded extraction**: explicit Plan / Locate / Extract / Solve / Verify /
  Synthesize sections, each grounded in supplied material with direct quotes
- **Migration safety matrices**: per-operation lock semantics, concurrency edge cases,
  rollback procedures — tabular or numbered
- **Adversarial enumeration**: numbered attack vectors, each with: precondition, exploitation
  chain, verdict (exploitable/not), severity

### Transparent template patterns

```
## Analysis Plan
[3-5 sub-questions that decompose the verification task]

## Evidence (source-grounded extraction)
[Direct references to diff/code/schema with line numbers or section names]

## Findings
[Numbered findings, each traceable to the Evidence section]

## Verdict
[Go/No-go + severity + conditions under which verdict changes]
```

For security audits specifically, attack-vector tables are the highest-value structure:

```
| Attack vector | Precondition | Exploitation chain | Feasibility | Verdict |
|---|---|---|---|---|
| [vector name] | [what must hold] | [step-by-step chain] | [high/med/low] | [exploitable/no] |
```

For migration safety, invariant ladders:

```
## Invariants
1. [Property] — Status: HOLDS / VIOLATED / UNKNOWN
   Evidence: [source]
2. ...
```

### What transparent rendering is NOT

Transparent rendering does not mean narrating the operator pipeline. The structure should
match the task's natural structure (attack vectors, invariants, plan/locate/extract), not
the operator sequence:

- Do: show `## Attack Vectors` table
- Do not: show `## STEP 2: Santa Method adversarial review`

---

## 5. Override Rules

The planner applies the decision table in Section 2 by default. Two flags override:

| Flag | Effect |
|---|---|
| `--transparent` | Force transparent rendering regardless of cognitive task classification |
| `--stealth` | Force stealth rendering regardless of cognitive task classification |

No flag → rule-based from Section 2.

**When to advise `--transparent` override**:
- User explicitly asks to "show your work" or "walk me through your reasoning step by step"
- User is auditing the output for correctness and needs to trace each step independently
- Output is a document (security audit report, migration safety report) that will be read
  by parties who weren't present for the original conversation

**When to advise `--stealth` override**:
- User wants a direct answer quickly and the default rule would produce transparent rendering
- Context is conversational and visible scaffolding would feel pedantic
- User has previously complained about "process theater" or "over-engineering" in responses

---

## 6. Summary: The Two-Mode Architecture

| Mode | Trigger (default) | What user sees | Operators visible? | Phase 0 basis |
|---|---|---|---|---|
| **Stealth** | generate, critique, decide, decompose, refine, explore, synthesize | One integrated answer | No | Stealth experiment (n=30, 2 judges): +0.90 vs visible composed on 5 generation+critique prompts; matched baseline (6.20/6.20) on the same set |
| **Transparent** | verify, source-grounded analysis, security audit, migration safety | Explicit step structure (tables, ladders, numbered findings) | No — structure is task-natural, not operator-named | Phase 0 (n=225, 3 judges): +0.80 for verify under transparent rendering; structure is the deliverable |

(`explain` and trivial prompts are Tier 0 passthrough; no render mode applies.)

The architecture is not a choice between "compose or not compose." It is a choice between
how to *render* composition. What the data establishes:

- Verification tasks win under transparent rendering (+0.80 vs baseline).
- Generation and critique recover to baseline parity under stealth rendering (5 prompts, follow-up experiment).
- Visible step headings and operator names triggered a process-tax penalty across the categories tested.

What the data does NOT establish (and the planner should not assume): that stealth
composition beats baseline on the non-verify, non-generation, non-critique categories
(`decide`, `decompose`, `refine`, `explore`, `synthesize`) — those were not stealth-
tested directly. Stealth is the safer default for them, but the upside is bounded by
"competitive with baseline," not "wins."
