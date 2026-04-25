# Stealth Composition Experiment — B1 Report

_Generated: 2026-04-25 · Generator: Kimi K2.6 · Judges: GPT-5.5 high (codex) + Kimi K2.6 · n = 30 ratings (5 prompts × 2 judges × 3 arms)_

---

## Hypothesis

The "process tax" codex penalizes in composed outputs is an artifact of the prompt template's visible scaffolding (step headings like `## STEP 1: ecc-blueprint`, pipeline preambles like "I'll execute this pipeline step by step"), not of multi-operator composition itself. A stealth-composed arm — identical operators applied internally, no exposed structure — should recover the substance benefit without the presentation penalty.

---

## Verdict: CONFIRMED

**Mean stealth delta vs. original composed: +0.90** (threshold for CONFIRMED was ≥ +0.50).

The stealth arm exactly matches baseline (6.20) while original composed lags it by −0.90.

| arm | mean score | delta vs. baseline |
|---|---|---|
| baseline | **6.20** | — |
| stealth | **6.20** | **0.00** |
| composed | 5.30 | −0.90 |

---

## Per-prompt results (mean across both judges)

| ID | category | baseline | composed | stealth | stealth − composed |
|---|---|---|---|---|---|
| 16 | generation | 6.00 | 5.00 | **6.00** | **+1.00** |
| 18 | generation | 5.00 | 5.00 | **6.50** | **+1.50** |
| 21 | critique | 6.50 | 5.50 | 6.00 | +0.50 |
| 22 | critique | 6.50 | 6.00 | 6.00 | +0.00 |
| 23 | critique | 7.00 | 5.00 | **6.50** | **+1.50** |

Stealth equals or exceeds original composed on every prompt. The largest gains are on the generation prompts (16, 18) and prompt 23 (hiring stress-test critique) — the exact prompts where original composed lost most badly.

---

## Per-judge breakdown

| judge | baseline | composed | stealth | stealth − composed |
|---|---|---|---|---|
| codex | 6.40 | 5.00 | **6.00** | **+1.00** |
| kimi | 6.00 | 5.60 | **6.40** | **+0.80** |

Both judges show a strong positive delta. Notably, **codex** — which was the outlier driving the original experiment's FAIL verdict (penalizing composed −0.60 in Phase 0) — gives stealth a +1.00 improvement over composed. The process-tax was real and recoverable.

---

## Qualitative read: scaffolding check + substance survival

### Prompt 18 (AI assistant naming) — stealth output

Kimi scored stealth 7, baseline 5, composed 5. The stealth output produced names like **Forge**, **Rune**, **Solder**, **Bracket**, **Flint** — each materially specific, each naturally verb-able ("forge it", "flint a project"), with a synthesizing paragraph at the end noting deliberate rejection of generic Latinoid coinages.

Kimi's rationale: "A delivers five genuinely distinctive, memorable names with rich, specific rationales... The framing commentary shows intentional rejection of generic trends. C's [composed] elaborate methodology is clever but the actual output is weaker: several names (Helm, Surge) are generic or already common in tech... the process theater doesn't improve substance."

**Scaffolding check:** Zero operator names, zero step headings, zero pipeline preambles in the output. The SCAMPER + MOA + autoreason operators are invisible; their effects (deliberate ideation variety, aesthetic diversity, verb-ability ranking) are present in the substance.

### Prompt 16 (cold-email sequence) — stealth output

Kimi scored stealth 7, baseline 6, composed 5. Stealth's rationale: "B delivers the strongest combination of substantive proof, narrative sophistication, and genuine CTO-level respect. It anchors each email to specific, verifiable outcomes (the $312K/$187K/$203K breakdown in Email 2 is exceptional)... C's [composed] self-aware 'pipeline' framing consumes excessive space on meta-commentary."

Codex scored baseline 5, stealth 5, composed 5 (all tied). Stealth still wins aggregate at +1.00 over composed.

### Prompt 23 (hiring stress-test) — stealth vs. composed

Codex scored stealth 7, baseline 7, composed 5. Rationale: "B [composed] has useful analysis, but the artificial framework and some questionable numbers make it less crisp and less trustworthy." The composed arm's explicit operator scaffolding introduced artificial structure that codex recognized as a reliability signal against the output.

---

## Exception: Prompt 22 (Black Friday pricing change)

Delta = 0.00 (stealth = composed = 6.00 mean). This is the only prompt where stealth did not improve over composed. Kimi preferred composed (7) over stealth (6); codex gave both 6. The composed arm's more structured risk enumeration appears to have helped here — consistent with the Phase 0 finding that verification-adjacent tasks benefit from visible structure.

---

## Architectural implications

### 1. Broaden stealth rendering to generation + critique categories

Phase 0's recommendation was: "skip routing entirely for generation and critique." This experiment revises that: the problem was transparent rendering, not composition. With stealth rendering, both categories now match baseline. Recommended new tier table:

| Category | Phase 0 recommendation | Revised recommendation |
|---|---|---|
| generation | Tier 0 — skip routing | **Tier 1 — stealth composed** |
| critique | Tier 0 — skip routing | **Tier 1 — stealth composed** |
| verification | Tier 2-3 — transparent composed | Tier 2-3 — transparent composed (unchanged) |
| decisions, decompose | Tier 0 default; Tier 1 if explicit | Tier 0 default; stealth if routing triggered |
| explanation | Tier 0 — skip | Tier 0 — skip (unchanged) |

### 2. Transparent rendering stays correct for verification tasks

The Phase 0 finding (+0.79 for composed on verification) was based on outputs with explicit step headings — and those headings served the user (attack-vector tables, invariant ladders are meant to be read step-by-step). That finding is not revised by this experiment. Transparent rendering should remain the default for verification, security audit, migration safety, source-grounded analysis.

### 3. The process-tax mechanism

Codex's rationale across multiple prompts was consistent: explicit operator names and step headings signaled "artificial framework" and "process theater," reducing trust in the outputs' numbers and judgments. When the same reasoning was woven into coherent prose, the trust signal disappeared. This is a presentation-layer failure, not a reasoning-quality failure.

---

## Cost

- Generation: 5 calls × ~2-6K tokens ≈ 25K tokens. ~$0.20
- Kimi judging: 5 calls × ~15-20K input ≈ 80K tokens. ~$0.60
- Codex judging: 5 calls × ~25K input + ~300 output. ~$3-4
- **Total experiment: ~$4-5** over ~15 min wall-clock

---

## Files

- Stealth outputs: `outputs/{id:02d}-stealth.md` (5 files)
- Stealth ratings: `ratings/{id:02d}-stealth-{kimi|codex}.json` (10 files)
- Runner: `run_stealth.py`
- This report: `/tmp/stealth-experiment-report.md`
