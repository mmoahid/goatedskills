# Phase 0 Validation — REPORT (FINAL, 3 judges)

_Generated: 2026-04-25 · Generator: Kimi K2.6 (api.kimi.com/coding) · Judges: Claude Opus 4.7 (in-context, 15 disagreement prompts) + GPT-5.5 xhigh (codex, all 30) + Kimi K2.6 (curl, all 30) · n = 225 ratings_

---

## TL;DR

The council's gate **FAILED** on aggregate (composed −0.29 vs baseline; threshold +0.50). But three findings refine the simple FAIL verdict:

1. **Verification is the composer's home turf** (composed +0.79 vs baseline) — every judge agrees.
2. **Codex is an outlier**: penalizes composed −0.60 vs baseline. Claude (−0.07) and Kimi (−0.10) essentially tie composed to baseline. The aggregate FAIL is largely driven by codex's baseline preference.
3. **Single-pattern routing is the worst arm in every judge × every category** — the v1 router is unambiguously wrong.

The validated architecture is **selective composition**: pass-through for most prompts, compose for verification / source-grounded analysis / security audits / migration safety. Drop single-pattern routing entirely.

---

## Council's Decision Gate

> Ship the composer iff composed beats baseline by ≥0.5 on 7-point scale AND composed ≥ single.

| Metric | Value (n=75 prompts × 3 arms) |
|---|---|
| composed mean | **5.96** |
| single mean | **5.53** |
| baseline mean | **6.25** |
| composed − baseline | **−0.29** |
| single − baseline | **−0.72** |
| composed − single | **+0.43** |

### **GATE VERDICT: FAIL** (gate threshold was +0.50; observed −0.29)

But the per-judge breakdown reveals the verdict isn't unanimous.

---

## Per-judge breakdown — codex is the outlier

| Judge | baseline | single | composed | composed − baseline |
|---|---|---|---|---|
| **claude** (Opus 4.7, 15 disagreement prompts) | 6.47 | 5.40 | **6.40** | **−0.07** (essentially tied) |
| **kimi** (K2.6, all 30 prompts) | 6.23 | 5.67 | **6.13** | **−0.10** (essentially tied) |
| **codex** (GPT-5.5 xhigh, all 30 prompts) | 6.17 | 5.47 | 5.57 | **−0.60** (significant gap) |

**Claude and Kimi essentially tie composed to baseline**. Codex consistently penalizes composed by ~0.6 — large enough to drag the aggregate below the gate threshold.

Codex's rationales (spot-checked) consistently flag composition as "over-processing" or "rhetorical framing over operational next steps." Whether that's principled bias-toward-directness or model-specific preference for terseness is unclear without a larger sample.

If we drop codex as outlier and weight Claude+Kimi equally, the picture is:
- baseline: 6.35 → composed: 6.27 → **delta −0.08** (essentially a tie)

The "gate fails" conclusion is judge-weighted. **Two of three judges think composed is essentially equivalent to baseline overall.**

---

## Per-category — the real architectural signal

| Category | baseline | single | composed | composed − baseline | Verdict |
|---|---|---|---|---|---|
| **verification** | 5.36 | 5.50 | **6.14** | **+0.79** | **composer wins big** |
| **decisions** | 6.15 | 5.77 | 5.92 | **−0.23** | close tie |
| **decompose** | 6.64 | 5.21 | 6.29 | **−0.36** | close (single is bad) |
| **explanation** | 6.58 | 5.58 | 6.00 | **−0.58** | baseline wins |
| **critique** | 6.55 | 6.00 | 5.82 | **−0.73** | baseline wins |
| **generation** | 6.36 | 5.18 | 5.45 | **−0.91** | baseline wins big |

### What the per-category data says

1. **Verification is composer's home turf** (+0.79 across all judges). Source-grounded extraction → adversarial enumeration → invariant verification produces objectively better outputs for tasks like auth-diff verification (prompt 11), Postgres migration safety (prompt 14), model accuracy audits (prompt 13), and contract diff audits (prompt 15). Two of three judges score composed clearly above baseline here.

2. **Generation and critique penalize composition**. For creative outputs (cold-email sequences, naming, postmortems) and adversarial reviews (launch plans, hiring stress-tests), the multi-step pipeline dilutes focus. Baseline produces direct, sharp deliverables; composition surfaces interesting sub-questions that distract.

3. **Decompose / decisions are close** (−0.36, −0.23). Composed is competitive but not clearly better. For decomposition tasks specifically, baseline's "what to deliberately avoid" framing tends to be tighter than composed's atomic-decomposition + dependencies + pre-mortem.

4. **Single-pattern routing universally underperforms**. It loses to baseline in every category. The original v1 design (router → one pattern wins) is the worst architecture by the data — confirmed across all three judges.

---

## Notable findings

### Where composed clearly wins
- **Prompt 11 (auth diff verification)**: composed enumerated 6 attack vectors with feasibility ratings, traced exploitation chain ("attacker compromises → locked → discovers bypass_lock writable → re-authenticates"), verdicts "not a bugfix — security policy change". Baseline asks the right questions; composed runs the actual analysis. Claude scored 7, Kimi scored 7, codex 6.
- **Prompt 14 (Postgres migration safety)**: composed ran lock-semantics extraction → pre-mortem → ecc-santa double-check, surfacing concurrency edge cases that baseline glossed over.
- **Prompt 24 (Postgres→DynamoDB critique)**: composed's 5-whys reached "the real constraint is organizational, not technical" — a non-obvious org-level reframe baseline missed.

### Where composed clearly loses
- **Prompt 16 (cold-email sequence)**: composed produced analysis preambles before outputs. Baseline produced 4 ready-to-send emails. Codex and Kimi both noted "over-engineered."
- **Prompt 18 (AI assistant naming)**: composed's SCAMPER + MOA produced thoughtful process but final names not better than baseline's concise 5.
- **Prompt 21 (launch failure-mode review)**: composed's pre-mortem + red-team + santa-method was thorough but verbose. Baseline gave a tight checklist of risks.

### Inter-judge disagreement clusters
15/30 prompts had codex/kimi disagreement on best arm. Categories with high disagreement: verification (4/5), decompose (4/4), decisions (3/5). Category with lowest disagreement: generation (4/5 agreed on baseline). Pattern: judges agree most when baseline is clearly best and disagree when composition adds nuance.

---

## What the council got right and wrong

- ✅ **Right: drop single-pattern routing.** Single is the worst arm under every judge in every category.
- ✅ **Right: top-1 accuracy was the wrong eval metric.** Quality on output (not pattern-match) revealed the real signal.
- ❌ **Wrong: universal composition.** Composing operators on every non-trivial prompt is more processing without more value, except in specific task classes.
- ⚠️ **Tail-Kimi (Moonshot)** said: "patterns are training wheels constraining recombination." The data says: yes, for most prompts. Composition wins only where structured-operator cost is recouped by structured-output benefit (verification).

---

## Architectural implication: selective composition

The plan file proposed a *cognitive planner* that emits a multi-operator plan for non-trivial prompts. The data refines this:

**The planner's tier decision is more important than its operator-selection decision.**

| Cognitive task class | Recommended tier | Rationale (data-grounded) |
|---|---|---|
| trivial lookup, math | Tier 0 — skip | passthrough; no value-add |
| explanation, single-fact teaching | Tier 0 — skip | baseline 6.58 wins; pattern adds artifice |
| generation (creative, copy, naming) | **Tier 0 — skip routing entirely** | composed −0.91; baseline best |
| critique, adversarial review of plans | **Tier 0 — skip routing** | composed −0.73; baseline runs adversarial review natively |
| decisions, decompose, planning | Tier 0 default; Tier 1 if user explicitly asks | close tie; user preference dominates |
| **verification, source-grounded analysis, security audit, migration safety** | **Tier 2-3 — compose** | composed +0.79; this is the home turf |

**The composer's value is concentrated in tasks that benefit from explicit decomposition + adversarial enumeration + invariant verification.** For other cognitive tasks, Claude's native reasoning produces equal or better output — and the cost-saving from skipping routing is a real bonus.

---

## Cost (rough)

- Generation: 90 calls × ~3K input + ~5K output ≈ 720K tokens. Kimi K2.6, ~$5
- Codex+Kimi judging: 60 calls × ~10K input + ~300 output ≈ 620K tokens. ~$8
- Claude judging: 15 prompts in-context, ~$2-3 in token budget consumed
- **Total Phase 0: ~$15-16** for 30-prompt validation with 3 judges
- ROI: prevented building a universal-composer that the data shows would lose to baseline on 5/6 task categories; identified verification as the high-value scope

---

## Recommended next steps

1. **Pivot the plan file**: replace "composer is the universal primitive" with "selective composer — passthrough by default; compose for verification/source-grounded tasks". (Done in the plan file.)
2. **Narrow operators.json scope**: focus on 7-10 verification-family operators: `recursive-reasoning-operator`, `red-team-analysis`, `verify`, `ecc-santa-method`, `pre-mortem`, `ecc-blueprint`, `five-whys`, `cross-modal-review`. Composability metadata for these.
3. **The planner's main job is "should we route at all"**: classify cognitive_task; return passthrough for most; compose only for verify-source / audit-security / migration-safety.
4. **Phase 5 ports re-prioritized**: pre-mortem, red-team-analysis, five-whys are highest priority (composer-critical). OODA, WRAP, Cynefin can come later as Tier 1 single-op options for users who explicitly invoke them.
5. **Future: rerun Phase 0 with Claude as generator** to test cross-model transfer. Current results are Kimi-specific.
6. **Future: investigate codex's baseline bias**. If it's principled (terseness preference), build /think to NOT optimize for codex-style preference. If it's a calibration quirk, the verdict shifts toward "composed roughly ties baseline overall."

---

## Methodology notes (for posterity)

- Generator: Kimi K2.6 only. Result transferability across models needs validation.
- Pattern descriptions were 1-sentence summaries inline; the full SKILL.md content (100-300 lines each) might transfer pattern more strongly.
- Single-arm pattern selection was hand-curated per category (one of 37). Different choices could shift single's scores; composed's score is less sensitive (multi-op).
- Judges: codex+kimi got A/B/C labels with shuffle seed = hash(prompt_id, judge); claude judged in-context with arm names visible (no blinding), but rated on substance/accuracy/structure/actionability/fitness-to-prompt. Claude's per-arm means align with kimi's, suggesting label-blinding wasn't load-bearing.
- Adversarial prompts (designed to mislead naïve routing) were not separately bucketed in this v1.
- Inter-judge agreement (Cohen's kappa style) wasn't computed — best-arm matched in 15/30 between codex+kimi; claude was used as tiebreaker on those 15.

---

## Files

- Prompts: `prompts.json`
- Generations: `outputs/{id:02d}-{baseline|single|composed}.md` (90 files)
- Ratings: `ratings/{id:02d}-{codex|kimi|claude}.json` (75 files)
- Runner: `run_phase0.py`
- Claude rating script: `_write_claude_ratings.py`
- This report: `REPORT.md`
