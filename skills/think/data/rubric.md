# Cognitive-Shape Rubric

This rubric is used by the `/think` planner to extract a prompt's cognitive fingerprint.
Each dimension drives a specific plan-structure decision, not a pattern selection lookup.
The planner reasons about the fingerprint dynamically — no keyword tables, no static prefix
matching, no pre-committed "if X then operator Y" logic.

**Source authority**: Phase 0 REPORT.md (quantitative) + master plan file + Council Verdict.

---

## How to Use This Rubric

1. For each dimension, select the value that best describes the prompt.
2. Multiple values may partially apply — choose the dominant one.
3. The fingerprint as a whole (not individual dimensions) drives plan structure.
4. Rubric output feeds into tier selection and operator composition — see `data/render-modes.md`
   for the render mode decision that follows.

---

## Dimension 1: Cognitive Task

**What it is**: The primary mental operation the prompt requires.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `decide` | Choose between options with real stakes; a verdict is needed |
| `verify` | Check whether a claim, diff, or system property holds against evidence |
| `generate` | Produce new content — copy, names, emails, code, plans |
| `critique` | Adversarially review an existing artifact or plan for flaws |
| `explore` | Open-ended research or discovery with no predetermined endpoint |
| `explain` | Teach or clarify a concept or mechanism to build understanding |
| `decompose` | Break a large objective into smaller well-defined parts |
| `refine` | Improve an existing output on a subjective quality axis |
| `synthesize` | Merge multiple perspectives, sources, or outputs into one coherent whole |

**What it tells the planner**: Which operator types are eligible for the plan. Verification-family
operators (`recursive-reasoning-operator`, `verify`, `ecc-santa-method`, `cross-modal-review`)
are the home turf of `verify` tasks. Generation and critique tasks benefit most from stealth
rendering; `explain` tasks typically need no operator at all (Tier 0 passthrough).

**Examples**:

- `decide` — "Should we adopt Kubernetes for our 50-person eng org?" (options exist, stakes are real)
- `verify` — "Does this auth diff introduce a privilege escalation path?" (claim to check against evidence)
- `generate` — "Write a cold-email sequence for a B2B SaaS targeting CTOs" (produce new content)
- `critique` — "What are the failure modes in this Black Friday launch plan?" (adversarial review)
- `explore` — "What are the tradeoffs of different distributed consensus algorithms?" (discovery)
- `explain` — "How does transformer attention work?" (teaching/clarification)
- `decompose` — "Break down everything we need to migrate from Postgres to DynamoDB" (partition objective)
- `refine` — "Make this landing page headline more compelling" (subjective improvement)
- `synthesize` — "Combine the findings from these three research reports into one recommendation" (merge)

---

## Dimension 2: Information State

**What it is**: How well-defined, complete, and uncontested the information in or around the
prompt is.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `well-defined` | All relevant information is supplied or unambiguously knowable; answer space is bounded |
| `ambiguous` | Key terms or constraints are underspecified; multiple valid interpretations exist |
| `contested` | Reasonable experts disagree; the question has no consensus answer |
| `unknown-unknowns` | The asker doesn't know what they don't know; the problem space is not yet mapped |

**What it tells the planner**: Whether to add a verification gate after extraction operators.
`well-defined` information allows confident plan execution; `ambiguous` or `contested` states
justify a verification gate to catch misreadings; `unknown-unknowns` justifies adding an
exploration operator (e.g., `socratic` or `ecc-blueprint`) at the start to surface the
actual question space before committing to a plan.

**Examples**:

- `well-defined` — "Is this SQL migration safe to run on a live table?" (migration provided, criteria known)
- `ambiguous` — "Should we use microservices?" (no team size, no stack, no constraint specified)
- `contested` — "Is TDD worth the overhead for an early-stage startup?" (legitimate expert disagreement)
- `unknown-unknowns` — "We're not growing — something is wrong" (problem space not yet mapped)

---

## Dimension 3: Stakes

**What it is**: The consequence severity if the answer is wrong or the action goes badly.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `low` | Wrong answer is easy to correct; no significant downtime, data loss, or cost |
| `medium` | Mistake is recoverable but costs meaningful time, money, or trust |
| `high` | Mistake causes significant business harm, data breach risk, or user impact |
| `irreversible` | Action cannot be undone; rollback cost approaches or exceeds the cost of getting it right |

**What it tells the planner**: Plan length and council escalation threshold.
`low` stakes → prefer Tier 0 or Tier 1; longer plans add cost without value-add.
`high` stakes → Tier 2-3; verification gates justified.
`irreversible` stakes → Tier 4 council escalation regardless of other dimensions, or explicitly
request `llm-council` as fallback.

**Examples**:

- `low` — "Suggest a better variable name for this function" (easy to change)
- `medium` — "Is this refactor pattern safe for our codebase?" (recoverable but costs a sprint)
- `high` — "Does this dependency update introduce a security regression?" (breach risk)
- `irreversible` — "We're deleting the legacy auth system tonight — is it safe?" (no rollback)

---

## Dimension 4: Output Shape

**What it is**: The structural form the answer should take.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `single answer` | One clear answer, recommendation, or explanation |
| `option set` | Multiple alternatives with tradeoffs for the user to choose from |
| `framework` | A reusable structure, rubric, or checklist for ongoing use |
| `range` | Bounded estimate with uncertainty or confidence intervals |
| `decision` | A verdict — go/no-go, approve/reject — with rationale |

**What it tells the planner**: Which operator to use last. Synthesizer operators (`ecc-council`,
`moa`, `llm-council`) are natural terminators for `decision` and `option set` shapes.
Framework-builder operators (`ecc-blueprint`, `comparative-analysis-orchestrator`) fit
`framework` shapes. `single answer` shape is compatible with any operator or passthrough.

**Examples**:

- `single answer` — "Explain why React re-renders on state change" (one explanation)
- `option set` — "Give me three approaches to rate-limiting a public API" (alternatives)
- `framework` — "Build a rubric for evaluating ML model quality" (reusable)
- `range` — "How long will this migration take?" (estimate with uncertainty)
- `decision` — "Should we launch this feature to all users tonight?" (go/no-go)

---

## Dimension 5: Time Horizon

**What it is**: The depth of analysis the user expects or the answer warrants.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `snap` | Quick answer expected or appropriate; user wants fast over thorough |
| `standard` | Normal depth; no explicit rush, no explicit request for exhaustive analysis |
| `deep` | User signals or the task warrants thorough multi-angle analysis |

**What it tells the planner**: Per-operator depth budget and maximum plan length.
`snap` → Tier 0 or Tier 1 maximum; constrain operator depth.
`standard` → Tier 1-2 maximum; normal operator depth.
`deep` → Tier 2-3 allowed; operators may run at full depth.

**Examples**:

- `snap` — "Quick sanity check: is this a memory leak?" (explicit speed signal)
- `standard` — "Review this PR for correctness" (normal review depth)
- `deep` — "I want a thorough security audit of our auth system before launch" (explicit depth request)

---

## Dimension 6: Domain Breadth

**What it is**: Whether the prompt is narrow (single domain, single perspective) or
cross-domain (spans disciplines, perspectives, or system boundaries).

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `narrow` | Single domain, single perspective; one type of expertise is sufficient |
| `cross-domain` | Multiple disciplines or perspectives must be integrated; no single expert covers the full space |

**What it tells the planner**: Whether to include a multi-perspective operator.
`narrow` → no need for `moa`, `ecc-council`, or `llm-council`.
`cross-domain` → multi-perspective operators (`moa`, `ecc-council`, `comparative-analysis-orchestrator`)
are justified and may add genuine value.

**Examples**:

- `narrow` — "Is this Postgres index going to speed up this query?" (single: database performance)
- `cross-domain` — "Should we build vs buy the analytics pipeline?" (engineering + finance + ops + product)
- `narrow` — "Fix the race condition in this goroutine" (single: Go concurrency)
- `cross-domain` — "What are the risks of moving from SOC 2 Type I to Type II this year?" (security + legal + ops)

---

## Dimension 7: Verification Need

**What it is**: How strongly the output needs to be checked against ground truth, evidence,
or invariants before being trusted.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `none` | Answer is self-contained or stylistic; verification would add no meaningful quality |
| `soft` | Some sanity-check or consistency review is useful but source-grounding is not required |
| `source-grounded` | Output MUST be traceable to supplied material, code, or external evidence; hallucination risk is high |

**What it tells the planner**: Whether to append a verification operator.
`none` → no verification operator in plan.
`soft` → optionally append `verify` if stakes are medium or above.
`source-grounded` → append `recursive-reasoning-operator` and/or `cross-modal-review` or
`ecc-santa-method`; verification is load-bearing, not optional.

**Examples**:

- `none` — "Generate five product name ideas" (stylistic; no ground truth to verify against)
- `soft` — "Is this architecture pattern consistent with our existing conventions?" (consistency check)
- `source-grounded` — "Does this PR introduce any auth regressions?" (must be traced to the diff)
- `source-grounded` — "Is this Postgres migration safe?" (must be traced to lock semantics + schema)

---

## Dimension 8: Adversarial Pressure

**What it is**: The degree to which the answer must withstand active challenge, stress-testing,
or adversarial attack scenarios.

**Values and what they mean**:

| Value | Meaning |
|---|---|
| `none` | No adversarial lens needed; straightforward analysis or generation |
| `soft` | A sanity-level stress test is useful — common failure modes worth surfacing |
| `hard` | Adversarial actors, failure modes, or edge cases must be systematically enumerated |

**What it tells the planner**: Whether to insert a stress-testing operator.
`none` → no stress-testing operator.
`soft` → a single critique pass or a verification gate may suffice.
`hard` → insert an adversarial operator before the final synthesis — `ecc-santa-method`,
`cross-modal-review`, or (post-Phase 5) `pre-mortem` or `red-team-analysis`.

**Examples**:

- `none` — "Summarize this meeting transcript" (no adversarial angle relevant)
- `soft` — "Is this our best option for rate limiting?" (surface common failure modes)
- `hard` — "Can an attacker bypass this new lock-bypass flag?" (systematic attack enumeration required)
- `hard` — "What could go wrong when we launch on Black Friday?" (structured failure-mode mapping)

---

## Putting It Together: Sample Fingerprints

### Example A: "Should we adopt Kubernetes for our 50-person eng org?"

| Dimension | Value | Plan-structure signal |
|---|---|---|
| Cognitive task | `decide` | Council/synthesis operator at end |
| Information state | `ambiguous` | Add verification gate after decomposition |
| Stakes | `high` | Tier 2-3 plan; gate justified |
| Output shape | `decision` | Synthesizer terminates plan |
| Time horizon | `standard` | Normal operator depth |
| Domain breadth | `cross-domain` | Multi-perspective operator justified |
| Verification need | `soft` | Optional verify gate |
| Adversarial pressure | `soft` | One stress-test pass before final |

**Resulting plan shape**: decompose (ecc-blueprint) → multi-perspective (ecc-council) → verification gate → decision synthesis.

---

### Example B: "Does this auth diff introduce a privilege escalation path?"

| Dimension | Value | Plan-structure signal |
|---|---|---|
| Cognitive task | `verify` | Verification-family operators |
| Information state | `well-defined` | Diff is supplied; direct extraction |
| Stakes | `high` | Tier 2-3; gates justified |
| Output shape | `decision` | Verdict (yes/no + severity) |
| Time horizon | `deep` | Full operator depth allowed |
| Domain breadth | `narrow` | No multi-perspective operator needed |
| Verification need | `source-grounded` | Must trace claims to diff lines |
| Adversarial pressure | `hard` | Enumerate attack vectors systematically |

**Resulting plan shape**: source-grounded extraction (recursive-reasoning-operator) → adversarial enumeration (ecc-santa-method) → verdict gate.

---

### Example C: "Explain how transformer attention works"

| Dimension | Value | Plan-structure signal |
|---|---|---|
| Cognitive task | `explain` | Tier 0 passthrough; baseline wins on explanation (Phase 0 −0.58) |
| Information state | `well-defined` | No gap-filling needed |
| Stakes | `low` | Short or no plan |
| Output shape | `single answer` | One integrated explanation |
| Time horizon | `standard` | Normal depth |
| Domain breadth | `narrow` | Single domain |
| Verification need | `none` | No verification operator |
| Adversarial pressure | `none` | No stress-testing |

**Resulting plan shape**: Tier 0 — passthrough. No operators invoked. Claude's native explanation capability exceeds composed output on this task class (Phase 0 data).

---

## Anti-patterns to Avoid

1. **Do not use this rubric as a lookup table.** Values are inputs to planner reasoning, not
   triggers for hard-coded operator assignments. The rubric constrains cognitive shape;
   the planner selects the plan.

2. **Do not over-classify.** Most prompts have one dominant cognitive task. Avoid treating
   every prompt as multi-task — that leads to over-composed plans.

3. **Do not ignore Tier 0.** Phase 0 data shows baseline beats composed on explanation,
   generation, and critique when composition is rendered visibly. For these categories, the
   planner's main decision is whether to route at all — and the default answer is no.

4. **Do not conflate stakes with verification need.** High stakes does not automatically mean
   source-grounded verification. "Should we pivot our product?" is high-stakes but not
   source-grounded (no supplied evidence to verify against); it needs a decision framework,
   not a recursive extraction chain.
