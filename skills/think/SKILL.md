---
name: think
description: >
  Cognitive-planner meta-skill. For any prompt, extracts an 8-dimension fingerprint,
  selects a tier (0–4), a render mode, and 1–4 operators from a curated catalog, then
  executes — as one integrated answer (stealth, default) or visible structured analysis
  (transparent — for verify / source-grounded / security audit / migration safety).
  Use when: the user types `/think <prompt>`, the prompt is non-trivial and would
  benefit from structured reasoning, or the user wants composed thinking (decompose
  + critique + verify) without exposing pipeline scaffolding. Empirically grounded
  (see eval/phase-0/REPORT.md, STEALTH_REPORT.md): verify wins +0.80 under transparent;
  stealth recovers generation and critique to baseline. Never expose "Step N"
  scaffolding in stealth — process-tax penalty erases the substance benefit.
argument-hint: "<prompt> [--transparent] [--stealth] [--council] [--passthrough]"
allowed-tools: [Bash, Read, Grep, Glob, Skill]
related_skills: [skill-oracle, prompt-oracle, llm-council, ecc-council, autoreason, deep-sweep, ecc-blueprint, recursive-reasoning-operator, verify, ecc-santa-method, cross-modal-review, moa]
---

# /think — Cognitive-Planner Meta-Skill

## What it does

Routes any prompt to a reasoning plan: a tier (0–4), a render mode (stealth or
transparent), and a sequence of 1–4 operators from `data/think-catalog.json`.
Then executes the plan and returns the answer.

The two-render-mode architecture is empirically grounded — Phase 0 showed visible
step scaffolding triggers a process-tax penalty (−0.35 vs baseline overall, up to
−0.90 on generation), but stealth rendering recovers all lost ground (+0.90 vs
visible, matches baseline exactly). For verification tasks, visible structure IS
the deliverable (+0.80 vs baseline). See `data/render-modes.md` for the rules.

## When to use

- Prompt is non-trivial and would benefit from a structured reasoning plan
- User explicitly invokes `/think <prompt>`
- Verification, source-grounded analysis, security audit, migration safety (transparent value)
- Generation, critique, decomposition, decision (stealth value)
- Irreversible stakes, explicit `--council`, or hard-adversarial high-stakes non-verify prompts (Tier 4 council escalation)

## When NOT to use

- Trivial lookups, math, single facts → answer directly, no /think overhead
- One-line code completions → answer directly
- Pure stylistic edits ("make this shorter") → answer directly
- The user has already invoked a specific operator (e.g., `/llm-council`, `/feynman`) → they've routed themselves; respect that

## Architecture in three sentences

1. The **rubric** (`data/rubric.md`) classifies the prompt across 8 cognitive dimensions.
2. The **catalog** (`data/think-catalog.json`) supplies operators with composability and render-mode metadata.
3. The **planner-executor** (this SKILL.md) selects a tier + render mode + operator sequence, then produces either one integrated answer (stealth) or visible structured analysis (transparent).

---

## Execution Flow

Follow these steps in order. Do not skip steps.

### Step 1 — Locate the repo and read state

```bash
# Resolve the goatedskills repo. Priority order:
#   1) GOATEDSKILLS_REPO env var (explicit override)
#   2) git rev-parse --show-toplevel, if cwd is inside a goatedskills checkout
#   3) Common fallback paths (Desktop, /workspace, openclaw workspace)
if [ -n "$GOATEDSKILLS_REPO" ] && [ -d "$GOATEDSKILLS_REPO/skills/think" ]; then
  REPO="$GOATEDSKILLS_REPO"
elif TOP=$(git rev-parse --show-toplevel 2>/dev/null) && [ -d "$TOP/skills/think" ]; then
  REPO="$TOP"
elif [ -d "$HOME/Desktop/Codespace/goatedskills/skills/think" ]; then
  REPO="$HOME/Desktop/Codespace/goatedskills"
elif [ -d "/workspace/goatedskills/skills/think" ]; then
  REPO="/workspace/goatedskills"
elif [ -d "$HOME/.openclaw/workspace/goatedskills/skills/think" ]; then
  REPO="$HOME/.openclaw/workspace/goatedskills"
else
  echo "ERROR: goatedskills repo not found. Set GOATEDSKILLS_REPO or run from inside the checkout." >&2
  exit 1
fi

# Build catalog if not present (one-time)
if [ ! -f "$REPO/skills/think/data/think-catalog.json" ]; then
  python3 "$REPO/skills/think/scripts/build-catalog.py" >&2
fi
```

Read in this order:
1. `$REPO/skills/think/data/think-catalog.json` — operator catalog (15 operators with composability)
2. `$REPO/skills/think/data/render-modes.md` — stealth vs transparent decision rules
3. `$REPO/skills/think/data/rubric.md` — 8-dimension fingerprint reference (skim only; full read on first use of session)

Hold these in working memory through all subsequent steps.

### Step 2 — Parse flags and prompt

Extract from the input string after `/think`:

| Flag | Effect |
|---|---|
| `--transparent` | Force transparent render regardless of fingerprint |
| `--stealth` | Force stealth render regardless of fingerprint |
| `--council` | Skip planning entirely; jump to Tier 4 escalation (invoke llm-council) |
| `--passthrough` | Skip routing; answer prompt directly (Tier 0) |
| (no flag) | Apply default rules from rubric and render-modes.md |

The prompt is everything after `/think` minus any flags.

### Step 3 — Fingerprint the prompt

Apply `data/rubric.md` to extract the 8 dimensions. Reason about each
dimension in your internal chain of thought; do not output the fingerprint
to the user.

The 8 dimensions (one value each):

1. **Cognitive task** — decide / verify / generate / critique / explore / explain / decompose / refine / synthesize
2. **Information state** — well-defined / ambiguous / contested / unknown-unknowns
3. **Stakes** — low / medium / high / irreversible
4. **Output shape** — single answer / option set / framework / range / decision
5. **Time horizon** — snap / standard / deep
6. **Domain breadth** — narrow / cross-domain
7. **Verification need** — none / soft / source-grounded
8. **Adversarial pressure** — none / soft / hard

Reason about each — do not pattern-match to a keyword table.

### Step 4 — Select tier

The tier governs plan length only. Render mode is set independently in Step 5.
Apply this logic — derived directly from REPORT.md and STEALTH_REPORT.md:

| Trigger | Tier | Plan length |
|---|---|---|
| Trivial (lookup, math, single fact, stylistic edit), `cognitive_task = explain`, OR `--passthrough` flag | **0 — passthrough** | 0 ops |
| One operator is the obvious clean fit (rare; usually skip to Tier 2) | **1 — single op** | 1 op |
| `cognitive_task ∈ {generate, critique, decide, decompose, refine, explore, synthesize}` AND non-trivial | **2 — composed** | 2 ops |
| `cognitive_task = verify`, OR (`verification_need = source-grounded` AND `stakes ∈ {high, irreversible}`) | **2–3 — composed (with optional gate)** | 2–3 ops; gate after op 2 if Tier 3 |
| `--council` flag, OR `stakes = irreversible`, OR (`adversarial_pressure = hard` AND `stakes ∈ {high, irreversible}` AND `cognitive_task ≠ verify`) | **4 — council escalation** | delegates to `llm-council` |

**Precedence when multiple rows match**: Tier 4 wins over all others except when `cognitive_task = verify` (verify tasks have a comparative advantage at Tier 2–3 transparent — see the verify row precedence below). Tier 3 wins over Tier 2 when both apply. Otherwise pick the most specific row that fits.

**Tier 0 is the first question.** For `explain` tasks, baseline beat composed by
−0.50 in Phase 0 even with stealth. Pass through; do not route.

**Tier 1 is rare.** Phase 0 visible single-op was the worst arm (5.57 vs 6.20
baseline). The stealth experiment did not test Tier 1 single-op — it tested
Tier 2 stealth (the same 2-op composition as the original composed arm, just
rendered without scaffolding). Use Tier 1 only when one operator is an obvious
clean fit and adding a second would dilute it.

**Tier 2 is the routing floor for non-verify cognitive tasks.** STEALTH_REPORT
recommends Tier 1–stealth-composed (i.e., 2 operators with stealth rendering)
for `generate` and `critique`; Tier 2 stealth applies the same logic to
`decide` / `decompose` / `refine` / `explore` / `synthesize`. The render mode
(stealth) is what made composition competitive — see Step 5.

**Tier 2–3 (composed transparent in Step 5) is the home turf** — Phase 0 showed
+0.80 for `verify` tasks under transparent rendering. Visible structure IS the
deliverable here. Tier 3 adds a verification gate after operator 2 (see Step 7).

**Tier 4 verify carve-out**: when `cognitive_task = verify`, the verify row
wins even if `adversarial_pressure = hard` AND stakes are high. Escalating
verify tasks to a council discards the +0.80 comparative advantage.

**Tier 4 council** is reserved for: irreversible stakes; explicit `--council`;
or hard-adversarial high-stakes prompts that are NOT verify tasks. Do not
escalate contested-but-recoverable high-stakes decisions — Tier 2 stealth is
the right tool unless the decision is genuinely irreversible.

### Step 5 — Select render mode

Render mode is determined independently of tier. Apply this decision in order:

1. Flag override: `--transparent` or `--stealth` wins if present.
2. Force-transparent rule: if `cognitive_task = verify` OR (`verification_need = source-grounded` AND `stakes ∈ {high, irreversible}`), render mode is **transparent**. Security audits, migration safety, and source-grounded high-stakes analysis fall here.
3. Otherwise, default by cognitive task:

| Cognitive task | Default render mode |
|---|---|
| `verify` | (covered by force-transparent rule above) |
| `explain` | n/a — Tier 0 passthrough has no render mode |
| `generate`, `critique`, `decide`, `decompose`, `refine`, `explore`, `synthesize` | **stealth** |

The two render modes are described in detail in `data/render-modes.md`.

### Step 6 — Select operator sequence

Pick 1–4 operators from `data/think-catalog.json` that match the fingerprint. Apply these constraints **in this order** (render-mode fit is a hard filter, applied first):

1. **Render-mode fit** (hard filter): each operator's `suitable_render_modes` must include the chosen render mode (or `either`). Operators tagged transparent-only (`recursive-reasoning-operator`, `verify`, `ecc-santa-method`, `cross-modal-review`) are ineligible for stealth plans, even when `composes_well_with` references them. Stealth-only operators (`feynman`, `karpathy-guidelines`, `socratic`, `prompt-oracle`) are ineligible for transparent plans.
2. **Composability**: among render-mode-compatible operators, every adjacent pair must NOT be in each other's `composes_poorly_with` list. Prefer pairs in `composes_well_with`.
3. **Position**: prefer `early` operators first (decompose, fingerprint), `late` operators last (verify, synthesize).
4. **Cost discipline**: if `time_horizon = snap`, exclude operators with `cost = heavy` (`autoreason`, `deep-sweep`, `llm-council`).
5. **No redundancy**: never include two operators from the same category (e.g., two synthesizers, two verifiers) unless the second specifically gates the first.

**Common sequences** (examples — not lookup tables; reason from the fingerprint):

| Fingerprint shape | Likely sequence |
|---|---|
| explain + simple | (no operators — Tier 0 passthrough) |
| generate + standard + narrow | `karpathy-guidelines → autoreason` (Tier 2 stealth) |
| generate + cross-domain + high-stakes | `karpathy-guidelines → autoreason` (Tier 2 stealth, refine pass) |
| critique + soft adversarial | `karpathy-guidelines → ecc-blueprint` (Tier 2 stealth) |
| critique + obvious clean fit on one operator | `karpathy-guidelines` (Tier 1 stealth, exception) |
| decompose + ambiguous + narrow | `ecc-blueprint → ecc-council` (Tier 2 stealth) |
| decide + standard + narrow | `ecc-blueprint → ecc-council` (Tier 2 stealth) |
| decide + ambiguous + cross-domain + soft adversarial | `ecc-blueprint → ecc-council` (Tier 2 stealth) |
| explore + cross-domain | `comparative-analysis-orchestrator → ecc-council` (Tier 2 stealth) |
| verify + source-grounded + hard adversarial | `recursive-reasoning-operator → ecc-santa-method` (Tier 2–3 transparent) |

### Step 7 — Optional verification gate

For Tier 3 plans only, after the second operator, evaluate:

- Does the partial answer cover all sub-questions identified in the decompose step?
- Are claims traceable to supplied evidence (when applicable)?
- Are there obvious counterexamples or overlooked attack vectors?

If the gate fails → escalate to Tier 4 (invoke `llm-council`) and return its output.
If the gate passes → continue to the final operator.

### Step 8 — Execute the plan

Branch on (tier, render mode):

#### Tier 0 — passthrough

Answer the prompt directly. Do not invoke /think machinery. Do not preface
with "this is a passthrough" or "no operators needed." Just answer.

#### Tier 1–3 — STEALTH render

For each planned operator:
1. The operator's `description_summary` and `frontmatter_description` in `think-catalog.json` are sufficient for stealth execution — do not re-read the operator's SKILL.md unless an explicit cognitive move is unclear
2. Apply the operator's cognitive move **internally**
3. Hold the result in working memory; do not output it as a separate section

After all operators have been applied, produce **one integrated answer** that
reflects all the cognitive moves in substance.

**Stealth rules — these patterns trigger process-tax penalties; never use them**:

- ❌ Step labels: `## Step 1: Decompose`, `**Phase 2: Critique**`
- ❌ Pipeline preambles: "I'll execute this in three stages...", "Now applying ecc-council..."
- ❌ Operator name-drops: "Using `ecc-blueprint`, I'll decompose...", "The Santa Method requires..."
- ❌ Process meta-commentary: "My analysis involves...", "After running the tournament..."
- ❌ Methodology badges: "Applying tournament-style refinement..."

**Stealth substitutes**:

- If you decomposed (ecc-blueprint): write an answer that resolves clear sub-questions, not a "decomposition tree"
- If you applied feynman: fill in elided steps explicitly; never say "I checked for gaps"
- If you ran ecc-council: write a synthesized verdict with embedded acknowledgment of tradeoffs ("the strongest counter is...", "this trades off X against Y"), not "the Skeptic said..."
- If you used karpathy-guidelines: produce code or review with the guardrails applied silently
- If you used autoreason: return the refined output, not "the tournament winner was..."

**Test for compliance before returning**: scan the output for operator names, "Step N" / "Phase N" headers, and process meta-commentary. If any appear, rewrite before returning.

#### Tier 1–3 — TRANSPARENT render

For each planned operator, apply the cognitive move with **task-natural visible
structure**. The structure must match the task's nature, not the operator's name:

- ✅ `## Attack Vectors` table (a security audit's natural structure)
- ✅ `## Invariants` ladder with HOLDS / VIOLATED / UNKNOWN
- ✅ `## Evidence`, `## Findings`, `## Verdict` sections
- ❌ `## Step 2: Santa Method adversarial review` (operator-named, not task-natural)

**Transparent template patterns**:

```
## Analysis Plan
[3–5 sub-questions that decompose the verification task]

## Evidence (source-grounded extraction)
[Direct references to diff/code/schema with line numbers or section names]

## Findings
[Numbered findings, each traceable to the Evidence section]

## Verdict
[Go/No-go + severity + conditions under which the verdict changes]
```

For security audits, the highest-value structure is an attack-vector table:

```
| Attack vector | Precondition | Exploitation chain | Feasibility | Verdict |
|---|---|---|---|---|
| <vector> | <what must hold> | <step-by-step chain> | <high/med/low> | <exploitable / no> |
```

For migration safety, an invariant ladder:

```
## Invariants
1. [Property] — Status: HOLDS / VIOLATED / UNKNOWN
   Evidence: [source]
2. ...
```

#### Tier 4 — council escalation

Invoke `llm-council` via the Skill tool, passing the original prompt:

```
Skill(skill="llm-council", args="<original prompt verbatim>")
```

Return its output. Do not add a /think wrapper around it.

### Step 9 — Return the answer

Return the answer to the user. Do not append:
- A summary of which operators were used
- A "plan trace"
- A "what /think did" preamble or postscript

The user invoked /think to get a better answer, not a process audit. Plan
introspection is not exposed by default in any tier or render mode; if the user
wants to inspect the plan, they invoke the planner separately or read the
catalog directly.

---

## Worked Examples

### Example 1: high-stakes decision, ambiguous, cross-domain (Tier 2 stealth)

**Prompt**: `/think Should we adopt Kubernetes for our 50-person engineering org?`

**Fingerprint**: decide / ambiguous / high / decision / standard / cross-domain / soft / soft

**Tier**: 2 — composed (`decide` is a non-verify cognitive task → Tier 2 stealth is the routing floor; the high-stakes cross-domain fingerprint reinforces it)
**Render mode**: stealth (cognitive_task = decide → stealth default)
**Operators**: `ecc-blueprint` → `ecc-council`

**Stealth output (sketch)**:

> Adopting Kubernetes at 50 engineers is the wrong inflection point for most orgs.
> The decision really hinges on three sub-questions: (1) do you have multi-cluster,
> multi-region traffic that exceeds what ECS Fargate or Cloud Run can handle?
> (2) are you sustaining ≥3 platform engineers as a permanent investment? (3) do
> your services need bin-packing, custom schedulers, or operator-pattern infra
> that lighter platforms can't deliver?
>
> [continues with synthesis acknowledging tradeoffs without naming operators]

### Example 2: source-grounded security verification (Tier 3 transparent)

**Prompt**: `/think Does this auth diff introduce a privilege escalation path? <diff>`

**Fingerprint**: verify / well-defined / high / decision / deep / narrow / source-grounded / hard

**Tier**: 3 — composed + gate
**Render mode**: transparent (verify + source-grounded + hard adversarial)
**Operators**: `recursive-reasoning-operator` → `ecc-santa-method`

**Transparent output (sketch)**:

```
## Analysis Plan
1. Identify all auth-affecting code paths in the diff
2. Enumerate access-control invariants that must hold
3. Search for state transitions that could violate them
4. Adversarial sweep for known privilege-escalation patterns

## Evidence
- Lines 12–34: new role-resolution function
- Lines 56–78: middleware change to skip role check on /admin/preview
[direct quotes]

## Attack Vectors
| Vector | Precondition | Exploitation chain | Feasibility | Verdict |
|---|---|---|---|---|
| `/admin/preview` bypass | unauthenticated request | request → middleware skip → admin handler | high | EXPLOITABLE |
| ...

## Verdict
BLOCK. The middleware change introduces an unauthenticated /admin/preview path.
Conditions to lift: add explicit role check inside the preview handler.
```

### Example 3: trivial lookup (Tier 0)

**Prompt**: `/think What's the syntax for a Python list comprehension?`

**Fingerprint**: explain / well-defined / low / single answer / snap / narrow / none / none

**Tier**: 0 — passthrough
**Render mode**: n/a

**Output**: just answer the question. No operators. No /think overhead.

### Example 4: irreversible decision (Tier 4)

**Prompt**: `/think We're deleting the legacy auth system tonight — is it safe?`

**Fingerprint**: decide / contested / irreversible / decision / deep / cross-domain / source-grounded / hard

**Tier**: 4 — council escalation (irreversible stakes)
**Action**: invoke `llm-council` via Skill tool with the original prompt; return its output unmodified.

---

## Anti-patterns

1. **Do not expose the plan to the user in stealth mode.** No "Step 1...", no operator names, no pipeline preambles. The stealth experiment showed +0.90 quality recovery from removing this scaffolding.

2. **Tier 2 stealth is the routing floor — not Tier 1.** Phase 0 visible single-op was the worst arm (5.57 vs 6.20). The stealth experiment recovered generation and critique to baseline parity by re-rendering the *2-operator composed plan* without visible scaffolding — it did not test Tier 1 single-op. The bad arm in Phase 0 was visible rendering, not composition. Default to Tier 2 stealth for non-verify cognitive tasks; reserve Tier 1 for cases where one operator is an obvious clean fit and a second would dilute.

3. **Do not over-compose.** A 4-operator plan is rarely better than a 2-operator plan. If you can't articulate why each operator is load-bearing, drop it.

4. **Do not fake transparency.** Transparent mode means task-natural structure (attack vectors, invariants, plan/evidence/findings/verdict) — not operator-named sections.

5. **Always pass through on `cognitive_task = explain`.** Phase 0 showed baseline beats composed by −0.50 on explanation, and the stealth experiment did not revise this. Explanation is the only category where the data unambiguously says "do not route."

6. **Do not over-route generation and critique under transparent rendering.** Phase 0 visible composed lost −0.90 on generation and −0.90 on critique. The stealth experiment recovered both to baseline parity at Tier 2 stealth (2 ops applied internally). Transparent composition for these categories is the worst-case path; if you find yourself wanting transparent generation, stop and check whether the task is actually `verify`.

7. **Do not conflate stakes with verification need.** "Should we pivot our product?" is high-stakes but not source-grounded — it's a decision-framework prompt, not a recursive-extraction one. Stakes raises tier; verification need flips render mode to transparent.

8. **Do not invoke operators just because their composes_well_with says so.** Composability is a *filter* against bad pairings, not a *signal* to compose. The fingerprint drives selection; composability rules out incompatible pairs after selection.

9. **Do not escalate to Tier 4 for contested high-stakes decisions.** Tier 4 is reserved for irreversible stakes, the explicit `--council` flag, or hard-adversarial high-stakes prompts that aren't verify tasks. A contested decision with `stakes = high` is a Tier 2 stealth job, not a council escalation.

10. **Do not leak pipeline structure via softer scaffolding.** The Step 8 stealth rules ban `## Step N` headers and operator names — but watch for the equivalents that recreate the same process-tax signal: "Let me break this into three parts...", "First / second / finally..." numbered framings on tasks where a list isn't natural, headings that mirror staged reasoning ("Decompose / Critique / Synthesize"), or transitional phrases like "Now applying critique..." Stealth means task-natural prose, not the same pipeline with different labels. If you can reverse-engineer the operator sequence from the output's structure, you've leaked.

---

## Flag reference

| Flag | Effect |
|---|---|
| `--transparent` | Force transparent render regardless of fingerprint |
| `--stealth` | Force stealth render regardless of fingerprint |
| `--council` | Skip planning entirely; invoke `llm-council` directly (Tier 4) |
| `--passthrough` | Skip routing; answer the prompt directly (Tier 0) |
| (no flag) | Default rules from rubric and render-modes.md |

---

## Relationship to other skills

| Skill | When to use instead of /think |
|---|---|
| **prompt-oracle** | The user asked "what skills should I use?" — that's prompt-oracle's job, not /think's. /think uses prompt-oracle as a planner-assist operator only when fingerprinting is genuinely uncertain. |
| **skill-oracle** | The user asked "find a skill for X." skill-oracle is graph-based skill discovery; /think is reasoning-plan composition. |
| **llm-council** | The user explicitly invoked council, OR /think escalated to Tier 4. |
| **autoreason** | The user wants tournament-style refinement on subjective output. /think uses autoreason as an operator inside a stealth Tier 2 plan when the output benefits from refinement. |
| **deep-sweep** | The user wants exhaustive multi-model analysis. /think rarely composes deep-sweep — it's already a heavy multi-model orchestrator. |

---

## Notes

- **Empirical basis**: Phase 0 (n=225, 3 judges) and the stealth-composition experiment (n=30, 2 judges). Reports live at `eval/phase-0/REPORT.md` and `eval/phase-0/STEALTH_REPORT.md`. Re-read them when the catalog or render rules are revised.
- **No keyword-based routing**: the fingerprint drives the plan via reasoning, not lookup tables. If you find yourself writing `if "kubernetes" in prompt: …`, stop.
- **No keyword exclusion either**: do not refuse to route based on prompt content; the planner's job is to fingerprint cognitive shape, not topic.
- **Catalog is regeneratable**: `python3 scripts/build-catalog.py` rebuilds `data/think-catalog.json` from `operators.json` + each operator's SKILL.md frontmatter. Run after adding or modifying operators.
- **Future ports** (Phase 5, deferred): `five-whys`, `pre-mortem`, `red-team-analysis`, `ooda-loop`, `wrap-decision-framework`, `six-thinking-hats`, `jobs-to-be-done`, `post-mortem`, `after-action-review`. When ported, add to `operators.json` with composability and render-mode metadata.
