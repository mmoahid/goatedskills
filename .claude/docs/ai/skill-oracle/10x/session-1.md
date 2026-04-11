# 10x Analysis: Skill Oracle & Repository Workflow
Session 1 | Date: 2026-04-11

## Current Value

**goatedskills** is a curated library of 291 AI agent skills with a Python-based knowledge graph for semantic discovery. Skills are SKILL.md files with frontmatter (name, description, related_skills) organized in a flat directory structure. The **skill-oracle** routes inbound tasks to the highest-impact skill by querying a graphify-compatible graph.json (286 nodes, 673 edges, 108 communities). New skills are appended incrementally via `add-skill-to-graph.py` — no full rebuilds needed.

**Who uses it:** AR's multi-agent system across Claude Code, Codex, and Agents — running on macOS (AR180) and Linux (podhi) machines.

**Core action:** User sends a task prompt -> skill-oracle queries graph -> finds best skill(s) -> installs missing ones locally -> returns SKILL.md paths for the agent to follow.

## The Question

What would make this 10x more valuable? Not 10% better routing — game-changing. The kind of thing that makes the skill library an indispensable intelligence layer rather than a lookup table.

---

## Diagnostic: Where We Are Now

### What Works
- Incremental graph append (no rebuild tax)
- 673 edges from `related_skills` frontmatter create navigable neighborhoods
- God nodes (frontend-design: 24 edges, design-system-starter: 23) act as natural hubs
- Weighted scoring (name: 10, trigger: 5, token: 1.5, partial: 2) handles obvious queries well
- 1-hop neighbor expansion surfaces related skills the user didn't think to ask for

### What's Broken (from agent analysis)

| Problem | Severity | Data |
|---------|----------|------|
| **99 orphan skills (35%)** have zero edges | CRITICAL | Can never be discovered via neighbor expansion |
| **16 broken edge references** | HIGH | mo-book-email-* naming mismatches, missing remotion refs |
| **99 singleton communities** | HIGH | Louvain can't cluster disconnected nodes |
| **0% accuracy on generic queries** | HIGH | "monitoring", "page load speed" return nothing |
| **No synonym mapping** | MEDIUM | "website" doesn't match "landing-page-architecture" |
| **Triggers underutilized** | MEDIUM | Only quoted phrases extracted; most skills have 0-2 triggers |
| **No query normalization** | MEDIUM | "Write me a cold email" and "cold email template" score differently |
| **No CI/CD gates** | LOW | Manual quality control only, no automated validation |

### The Fundamental Gap

The graph is a **passive lookup table**. It answers "which skill matches these keywords?" but can't answer:
- "Which skills have I used most?" (no usage tracking)
- "Which skills work well together?" (no co-occurrence data)
- "What skill am I missing for this workflow?" (no gap detection)
- "Has this skill been updated since I installed it?" (no versioning)

---

## Massive Opportunities

### 1. Skill Composition Engine — "Workflows, Not Skills"

**What**: Instead of returning a single best skill, the oracle composes multi-skill workflows. When a user says "launch a new product," it returns an ordered pipeline: `market-research` -> `value-equation` -> `landing-page-architecture` -> `goated-ads` -> `cold-email`, with dependency edges and handoff points defined.

**Why 10x**: Single-skill routing is a lookup. Composition is intelligence. The 673 edges already encode skill relationships — they just aren't used as execution sequences. A user asking for "launch a product" today gets one skill. With composition, they get a complete playbook.

**Unlocks**:
- Skill chains that auto-advance (output of skill A feeds skill B)
- "Meta-skills" that are just curated pipelines of atomic skills
- Community-level workflows (all Marketing & Content skills in optimal order)
- Competitive moat: no other skill system composes dynamically

**Effort**: High — needs a pipeline execution model, not just query scoring
**Risk**: Over-composition (returning 8 skills when 1 would do)
**Score**: 🔥 **Must do**

### 2. Usage-Weighted Graph — "Skills That Learn"

**What**: Track which skills get invoked, how often, in what contexts, and whether users complete the workflow or bail out. Feed this back into edge weights and scoring. A skill that's been invoked 50 times with 90% completion rate scores higher than one invoked twice.

**Why 10x**: The current graph is static metadata. Usage data makes it a learning system. The 99 orphan skills might stay orphaned forever because nobody discovers them — but if even one gets used and succeeds, usage data creates a new edge that metadata couldn't.

**Unlocks**:
- Personalized routing (your usage patterns != someone else's)
- Skill deprecation signals (never used = probably not valuable)
- "Trending skills" — what's being used this week
- Quality signals without manual curation

**Effort**: High — needs telemetry pipeline, storage, and feedback loop
**Risk**: Cold start problem (no data for new skills); privacy if shared
**Score**: 🔥 **Must do**

### 3. Semantic Embeddings Layer — "Understanding, Not Matching"

**What**: Replace keyword scoring with embedding-based similarity. Embed all skill descriptions + user queries into the same vector space. "How do I make my website faster?" matches `performance-optimizer`, `lighthouse-audit`, and `core-web-vitals` even though none of those words appear in the query.

**Why 10x**: Keyword matching fails on the semantic gap — the #1 finding from the query quality audit. "Page load speed" returns 0 results because no skill has those exact tokens. Embeddings close this gap entirely. The 99 orphan skills become discoverable through semantic similarity even without explicit `related_skills` edges.

**Unlocks**:
- Zero-configuration discovery (no trigger phrases needed)
- Cross-language matching (user vocabulary != skill vocabulary)
- Automatic community detection from semantic clusters (replaces fragile Louvain on sparse graphs)
- Hybrid scoring: embedding similarity * graph centrality * usage weight

**Effort**: Very High — needs embedding model, vector store, and indexing pipeline
**Risk**: Embedding quality varies; hallucinated relevance; latency overhead
**Score**: 👍 **Strong** — massive value but heavy infrastructure

---

## Medium Opportunities

### 4. Auto-Enrich Orphan Skills

**What**: Run a one-time enrichment pass over the 99 orphan skills. For each one: (a) read the SKILL.md, (b) use LLM to suggest 3-5 `related_skills` based on description similarity to existing graph members, (c) append suggestions to frontmatter, (d) add edges to graph.json. This is a batch script, not a product feature.

**Why 10x**: 35% of the skill library is invisible to neighbor expansion. Fixing this with one script turns 187 connected skills into 286 connected skills — a 53% increase in discoverable surface area. The 99 singleton communities collapse into meaningful clusters.

**Impact**: Every query that triggers neighbor expansion returns richer results. Skills that were never found start appearing.

**Effort**: Medium (LLM-assisted, human-reviewed batch)
**Score**: 🔥 **Must do** — highest ROI move available

### 5. Synonym & Alias Map

**What**: Add a `synonyms.json` to `graphify-out/` that maps common user language to skill terminology. Example: `{"website": ["landing-page", "frontend"], "speed": ["performance", "optimization", "lighthouse"], "email": ["cold-email", "email-sequence", "outbound"]}`. Query engine loads this and expands user tokens before scoring.

**Why 10x**: The query quality audit showed 0% accuracy on generic queries. Synonym expansion is the cheapest fix — it's a static JSON file that the existing scoring engine consults. No new infrastructure, no embeddings, no ML. Just a lookup table that closes the vocabulary gap.

**Impact**: Generic queries like "help me with my website" suddenly find `landing-page-architecture`, `frontend-design`, `core-web-vitals`. Users don't need to know skill names.

**Effort**: Medium (manual curation initially, then LLM-assisted expansion)
**Score**: 🔥 **Must do** — fixes the #1 accuracy gap immediately

### 6. Skill Versioning & Freshness

**What**: Add `version` and `last_updated` fields to SKILL.md frontmatter. The oracle checks whether the locally installed skill matches the repo version. If stale, it auto-updates on next invocation. Add a `--check-updates` flag to show all outdated local skills.

**Why 10x**: Right now there's no way to know if a local skill is outdated. The `sync-skills` script syncs everything additively, but doesn't signal which skills changed. Versioning turns the skill library from "install and forget" to "always current."

**Impact**: Users always run the latest skill version. Breaking changes are surfaced, not silently applied.

**Effort**: Medium
**Score**: 👍 **Strong**

### 7. Trigger Phrase Enrichment

**What**: The current trigger extractor only finds quoted phrases and "when the user says..." patterns. Expand it to extract: action verbs from the first sentence, domain keywords from headers, and explicit `triggers:` frontmatter field (new). Run enrichment across all 291 skills.

**Why 10x**: Triggers are the second-highest scoring signal (5.0 per match) but most skills have 0-2 triggers. Enriching them dramatically improves recall without changing the scoring algorithm.

**Impact**: More skills match more queries. The scoring weights already favor triggers — we just need more of them.

**Effort**: Medium
**Score**: 👍 **Strong**

---

## Small Gems

### 8. `--explain` Flag for Query Debugging

**What**: Add `--explain` to `query-skill-graph.py` that shows why each skill scored as it did: which tokens matched, which triggers fired, which neighbor expanded it.

**Why powerful**: When a query returns unexpected results (or no results), there's currently no way to debug it. `--explain` turns the oracle from a black box into a transparent system. Takes ~20 lines of code to implement.

**Effort**: Low
**Score**: 🔥 **Must do**

### 9. Fix the 16 Broken Edge References

**What**: Audit and fix the 16 broken edges in graph.json. Most are naming mismatches (e.g., `mo-book-email-campaign` references `email-sequence` but the actual skill ID is `email-sequence-builder`).

**Why powerful**: Broken edges are silent failures — they create edges to nodes that don't exist, so neighbor expansion hits dead ends. Fixing 16 edges recovers lost connectivity for free.

**Effort**: Low (15-minute manual audit)
**Score**: 🔥 **Must do**

### 10. Pre-computed "Skill Packs" for Common Workflows

**What**: Add a `packs/` directory with curated skill lists for common workflows: `launch-product.json`, `code-review-full.json`, `design-sprint.json`. Each pack lists 3-7 skills in execution order. The oracle checks packs before querying the graph — if a pack matches the task, return the whole pack.

**Why powerful**: Composition (Opportunity #1) is the big vision. Packs are the cheap version — hand-curated bundles that work today with zero infrastructure. The Hormozi skills and Impeccable suite are already implicit packs; this makes them explicit and queryable.

**Effort**: Low
**Score**: 👍 **Strong**

### 11. Graph Health Dashboard in GRAPH_REPORT.md

**What**: Extend the report generator to include: orphan count + list, broken edge audit, community size distribution, average connectivity, and a "health score" (0-100). Run this on every `add-skill-to-graph.py` invocation.

**Why powerful**: The graph degrades silently — orphans accumulate, edges break, communities fragment. A health score makes degradation visible. "Graph health: 67/100 (99 orphans, 16 broken edges)" is immediately actionable.

**Effort**: Low
**Score**: 👍 **Strong**

### 12. `skill-oracle --install-missing` as Default Behavior

**What**: Currently the oracle returns skill paths but the caller must decide whether to install. Make installation the default — if a matched skill isn't in `~/.claude/skills/`, copy it immediately. Add `--dry-run` for when you just want to see matches without installing.

**Why powerful**: Removes one decision point from every skill routing. The user asked for help with a task; they want the skill, not a report about where the skill lives.

**Effort**: Low
**Score**: 🔥 **Must do**

---

## Recommended Priority

### Do Now (Quick wins — this week)

1. **Fix 16 broken edges** — 15-minute audit, recovers lost connectivity
2. **Auto-enrich 99 orphan skills** — LLM-assisted batch adds `related_skills`, connects 35% of the library
3. **Add `synonyms.json`** — Static lookup table, fixes 0% generic query accuracy
4. **Add `--explain` flag** — ~20 lines of code, makes query debugging transparent
5. **Make `--install-missing` default** — Removes friction from every oracle invocation

### Do Next (High leverage — next 2 weeks)

1. **Trigger phrase enrichment** — Batch enrich all 291 skills with richer triggers
2. **Skill versioning** — Add `version` + `last_updated` to frontmatter, auto-update stale installs
3. **Graph health dashboard** — Extend GRAPH_REPORT.md with orphan/broken/health metrics
4. **Pre-computed skill packs** — Curate 5-10 workflow bundles for common tasks

### Explore (Strategic bets — next month)

1. **Skill Composition Engine** — Dynamic multi-skill pipelines from graph traversal
2. **Usage-Weighted Graph** — Telemetry feedback loop that makes the graph learn from invocations
3. **Semantic Embeddings Layer** — Vector similarity for zero-configuration discovery (replaces keyword matching)

### Backlog (Good but not now)

1. **CI/CD gates** — Automated validation on skill PRs (linting, frontmatter schema, broken edge detection)
2. **Community-driven contributions** — Open the repo for external skill submissions
3. **Cross-repo skill linking** — Skills that reference code patterns in specific repos (kynship-forecast, etc.)

---

## Questions

### Answered
- **Q**: How many skills are discoverable today? **A**: 187/286 (65%) — the other 99 are orphans with no graph edges.
- **Q**: What's the query accuracy? **A**: 100% on specific queries ("cold email"), 0% on generic ones ("monitoring", "page load speed").
- **Q**: Why are there 108 communities for 286 skills? **A**: 99 are singletons (one orphan each). Only 9 communities have meaningful cluster membership.
- **Q**: Is the graph format compatible with graphify MCP? **A**: Yes — nodes/links/hyperedges format matches graphify-compatible output.

### Blockers
- **Q**: Should synonym expansion be manual-only or LLM-generated? (Manual is safer; LLM scales better)
- **Q**: For usage tracking — where does telemetry get stored? Local SQLite? Appended to graph.json? Separate file?
- **Q**: Should skill packs be queryable via the same scoring engine, or a separate lookup?

## Next Steps
- [ ] Run orphan enrichment batch: LLM suggests `related_skills` for all 99 orphans
- [ ] Create `graphify-out/synonyms.json` with initial 30-50 synonym mappings
- [ ] Fix 16 broken edge references in graph.json
- [ ] Add `--explain` flag to `query-skill-graph.py`
- [ ] Add `--install-missing` default to skill-oracle workflow
- [ ] Curate first 3 skill packs: `launch-product`, `code-review-full`, `design-sprint`
