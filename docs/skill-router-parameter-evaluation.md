# Skill Router Parameter Evaluation

Date: 2026-04-24
Branch: `feat/security-scanner-and-dedup`

## Scope

The router is now a broad-recall first stage. This evaluation checked the
requested parameter grid against 16 representative prompts:

- The 8 existing query regression fixtures in
  `graphify-out/query-regression-fixtures.json`
- 8 recent workspace-style prompts covering skill sync, parallel planning,
  course certification, Vercel/GitHub deployment, cold email deliverability,
  MCP/API work, agent evaluation, and skill-corpus security scanning

Run the evaluation with:

```bash
python3 scripts/evaluate-skill-router-params.py
```

## Metrics

- `recall`: all expected relevant skills found anywhere in the broad pool
- `top20`: expected relevant skills found in the first 20 candidates
- `neg@20`: known irrelevant skills that leaked into the first 20 candidates
- `avg_pool`, `p95`, `max`: candidate-pool size, used as the precision/cost proxy

## Result

Recommended defaults:

```text
seed_score_threshold = 5.0
min_score = 1.0
hop_decay = 0.2
```

This keeps full broad-pool recall while reducing average candidate load versus
the prior defaults (`5.0`, `0.5`, `0.3`):

| Parameters | Recall | Top20 | Neg@20 | Avg Pool | P95 | Max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `seed=5.0 min=1.0 decay=0.2` | 1.000 | 0.839 | 1 | 182.7 | 328 | 364 |
| `seed=5.0 min=0.5 decay=0.3` | 1.000 | 0.839 | 1 | 209.4 | 351 | 407 |
| `seed=5.0 min=1.0 decay=0.5` | 1.000 | 0.774 | 0 | 211.5 | 353 | 405 |
| `seed=7.0 min=1.0 decay=0.2` | 0.968 | 0.839 | 1 | 160.1 | 270 | 331 |

The `7.0` seed threshold is too strict: it lowers recall. The `0.5` hop decay
does reduce known negative leakage in this prompt set, but it also lowers
top-20 recall and increases candidate load, so it is a worse default for an LLM
precision-filtered pipeline. Lowering `seed_score_threshold` to `3.0` did not
improve recall once `min_score=1.0` and `hop_decay=0.2` were applied, so the
more conservative `5.0` threshold remains the better default.

## Precision Filter Contract

`query()` still returns the broad pool. The downstream precision stage should
send the pool through `build_precision_filter_payload()` and choose the
smallest set of skills to load. Candidate payloads include:

- `match_type`
- `match_type_weight`
- `rank_hint`
- `score`
- `description`
- `triggers`

The weighting is intentionally conservative: direct matches outrank graph-only
matches when the semantic evidence is similar, while 1-hop, 2-hop, and
community-only candidates can still survive when their broad-recall evidence is
strong.
