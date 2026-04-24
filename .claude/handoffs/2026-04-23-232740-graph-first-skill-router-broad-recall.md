# Handoff: Graph-First Skill Router (Broad Recall)

## Session Metadata
- Created: 2026-04-23 23:27:40
- Project: /Users/AR180/Desktop/Codespace/goatedskills
- Branch: feat/security-scanner-and-dedup
- Session duration: ~1.5 hours

### Recent Commits (for context)
  - 00f3dfc fix: resolve Codex review comments on PR #3
  - 94888c9 feat(security): add static skill corpus scanner with prompt-injection detection
  - de22d35 chore(skills): deduplicate and security-harden skill corpus
  - 35ac8d4 chore(skills): update content-strategy skill
  - 9c2c44f chore(skills): sync [2026-04-22]

## Handoff Chain

- **Continues from**: None (fresh start)
- **Supersedes**: None

> This is the first handoff for this task.

## Current State Summary

Implemented a two-stage retrieval model for the skill router. Stage 1 (broad recall) uses keyword/token overlap to find seed skills, then expands via graph structure (1-hop neighbors, 2-hop neighbors, community members) with configurable score decay. Stage 2 (precision) will be handled by a downstream LLM that filters the broad candidate pool. The implementation is complete in `scripts/query-skill-graph.py` and fully tested (31/31 tests passing). All tunable parameters are exposed for experimental evaluation.

## Codebase Understanding

### Architecture Overview

The skill graph is built by `build_skill_graph_lib.py` and stored in `graphify-out/skill-graph.json`. It contains nodes (skills with descriptions, triggers, communities) and links (relationships between skills). Louvain community detection produces 126 communities.

The router (`query-skill-graph.py`) operates in three phases:
1. **Keyword scoring** (`score_skill`): exact name matches (+10), trigger matches (+5), synonym name matches (+3), token overlap (+1.5 per token), partial segment matches (+2 primary / +0.5 secondary), compound bonus (+5 for multi-segment matches)
2. **Graph expansion**: from strong seeds (score >= `seed_score_threshold` with strong reason), expand to neighbors and community members with `hop_decay` score reduction
3. **Filtering & ranking**: apply `min_score` floor, sort descending, optionally cap with `top_n`

### Critical Files

| File | Purpose | Relevance |
|------|---------|-----------|
| `scripts/query-skill-graph.py` | Main router implementation | Core file modified — added graph expansion + tunable params |
| `tests/query_skill_graph_test.py` | Regression + unit tests | Updated for broad-recall behavior |
| `graphify-out/synonyms.json` | Query synonym mappings | Broad synonyms restored from `main` |
| `graphify-out/skill-graph.json` | Skill graph data | Copied from `main` (missing on current branch) |
| `graphify-out/query-regression-fixtures.json` | Test fixtures | Copied from `main` |

### Key Patterns Discovered

- Hyphenated skill IDs (e.g., `cold-email`) require special tokenization: regex `[a-z0-9]+(?:-[a-z0-9]+)*` preserves them as single tokens
- Word boundary checks in `score_skill` prevent substring matches (e.g., `ck` inside `track`)
- `importlib.util` pattern in tests for loading hyphenated filenames (`query-skill-graph.py`)
- Community labels are derived at query time via `assign_keyword_category` from `build_skill_graph_lib`

## Work Completed

### Tasks Finished

- [x] Copy Phase 1 files from `main` to current branch (current branch lacked commit `28d7cc6`)
- [x] Implement graph expansion in `query()` (1-hop, 2-hop, community)
- [x] Add tunable parameters: `neighbor_hops`, `community_expand`, `seed_score_threshold`, `min_score`, `hop_decay`
- [x] Add CLI flags for all new parameters
- [x] Restore broad synonym expansion from `main`
- [x] Update test suite for broad-recall behavior
- [x] Fix failing test (`test_strong_seed_expands_graph` — `top_n` was hiding graph-expanded items)
- [x] Verify all 31 tests pass

### Files Modified

| File | Changes | Rationale |
|------|---------|-----------|
| `scripts/query-skill-graph.py` | Added graph expansion logic, tunable params, CLI flags, `match_type` labeling | Core feature implementation |
| `tests/query_skill_graph_test.py` | Rewrote `TestNeighborExpansion`, added `test_zos_prompt_must_include_audit`, `test_explain_output_structure`, `test_min_score_filters_low_scores` | Tests must validate broad-recall behavior |
| `graphify-out/synonyms.json` | Copied from `main` | Current branch was missing broad synonyms |
| `graphify-out/skill-graph.json` | Copied from `main` | Required for tests to run |
| `graphify-out/query-regression-fixtures.json` | Copied from `main` | Required for regression tests |

### Decisions Made

| Decision | Options Considered | Rationale |
|----------|-------------------|-----------|
| Two-stage retrieval (broad recall → LLM precision) vs. precision keyword matching | Keep precision-only approach | User explicitly requested broad recall so downstream LLM can filter without token burn |
| Tunable parameters exposed in function + CLI | Hardcode defaults only | User wants to run evaluations to find optimal settings |
| `match_type` differentiation | Single unified score | Must distinguish direct matches from graph-expanded candidates for downstream filtering |
| `top_n` cap applies after graph expansion | Cap before expansion | Capping after ensures graph-expanded items compete fairly with direct matches |
| Broad synonym expansion | Pruned synonyms for precision | Restored full synonym map because broad recall is the goal |

## Pending Work

## Immediate Next Steps

1. **Run parameter evaluation experiments**: Vary `seed_score_threshold` (try 3.0, 5.0, 7.0), `min_score` (0.1, 0.5, 1.0), `hop_decay` (0.2, 0.3, 0.5) against a representative prompt set. Measure how many graph-expanded items appear and whether precision degrades.
2. **Wire downstream LLM filter**: The router now returns a broad candidate pool. Implement or wire the LLM-based precision filter that takes these results and selects the best matches.
3. **Evaluate on real prompts**: Test with actual user prompts from logs to validate that the broad pool contains the truly relevant skills.

### Blockers/Open Questions

- [ ] What is the optimal parameter set? Needs empirical evaluation.
- [ ] Should `seed_score_threshold` be adjusted per community or globally?
- [ ] How should the downstream LLM handle `match_type` labels? (Should it weight direct matches higher?)

### Deferred Items

- Community label caching: `get_community_label` re-computes category for every query. Could be cached in the graph file at build time.
- Performance optimization: Graph expansion does O(seeds * avg_degree^hops) neighbor lookups. For very large graphs, consider pre-computing adjacency lists.

## Context for Resuming Agent

## Important Context

- **Current branch is `feat/security-scanner-and-dedup`** which does NOT include Phase 1 commit `28d7cc6`. We copied the Phase 1 files (`query-skill-graph.py`, `query_skill_graph_test.py`, graph files, synonyms) from `main` via `git show main:<path>` before modifying them. If this branch eventually merges with `main`, watch for conflicts.
- **All 31 tests pass** — run `pytest tests/query_skill_graph_test.py -v` to verify.
- **Graph expansion requires strong seeds**: A seed must have `score >= seed_score_threshold` (default 5.0) AND have a strong reason (name_match, trigger_match, synonym_name_match, token_overlap >= 2, partial_match >= 1, or compound_match >= 1). Weak seeds do not expand.
- **`top_n` hides graph-expanded items in tests**: The test `test_strong_seed_expands_graph` uses `top_n=None` for this reason. If you add similar tests, avoid capping results unless testing the cap behavior specifically.

### Assumptions Made

- The downstream LLM precision filter exists or will be built separately.
- `skill-graph.json` and `synonyms.json` will be kept in sync with the skill corpus (normally handled by `/graphify`).
- Default parameters (`seed_score_threshold=5.0`, `min_score=0.5`, `hop_decay=0.3`) are reasonable starting points but not optimized.

### Potential Gotchas

- `get_community_label` imports `assign_keyword_category` from `build_skill_graph_lib` at runtime. If that module moves or the function is renamed, queries will crash.
- `score_skill` uses `Counter` on `meaningful_task_tokens` — if a token appears multiple times in the query, its segment-match score is multiplied by count. This can inflate scores for repetitive queries.
- Graph expansion can produce many candidates. Without `top_n`, the result list may be long. Always set `min_score` or `top_n` in production.
- The `query()` function modifies `task_tokens` in place during synonym expansion, but the original tokens are preserved in `debug_info["original_tokens"]`.

## Environment State

### Tools/Services Used

- pytest for testing
- Python 3.9+ (uses `list[str]` syntax from `__future__` annotations)

### Active Processes

- None

### Environment Variables

- None relevant

## Related Resources

- `docs/planning/` — contains phase plans for the broader skill router work
- `scripts/query-skill-graph.py` — main router
- `tests/query_skill_graph_test.py` — test suite
- `graphify-out/skill-graph.json` — graph data
- `graphify-out/synonyms.json` — synonym mappings
- `graphify-out/query-regression-fixtures.json` — regression test fixtures

---

**Security Reminder**: Before finalizing, run `validate_handoff.py` to check for accidental secret exposure.
