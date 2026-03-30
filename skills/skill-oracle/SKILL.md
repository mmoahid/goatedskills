---
name: skill-oracle
description: >
  Discovers and recommends relevant skills from our local catalog (~172 skills) and ClawHub.
  Use when: asked "do we have a skill for X?", "how do I do X?", "is there a skill that can...",
  or when a capability gap is detected mid-task. Searches local memory catalog first,
  then queries ClawHub semantic search if needed.
argument-hint: "<capability or task description>"
context: fork
allowed-tools: Bash, Read, Write, WebSearch
related_skills: [find-local-skills, find-skills, skill-creator, skill-judge]
---

# skill-oracle: Skill Discovery & Recommendation

Find the right skill for any task — across our full local catalog and the ClawHub registry.

## Why This Exists

OpenClaw shows only ~66 of 172 installed skills in the prompt due to token budget constraints.
This skill gives full access to **all 172 installed skills** plus ClawHub's 3,000+ external registry.

## How to Invoke

```
skill-oracle "find a skill for competitive analysis"
skill-oracle "do we have anything for MCP development?"
skill-oracle "I need help with SQL query optimization"
```

## Search Flow

### Step 1: Search Local Catalog (via memory_search)

Query the local skill catalog for semantically matching skills:

```bash
# The agent should use memory_search with query derived from the user's request
# memory_search returns matches from the pre-indexed skill catalog
```

**What to search:**
- Rephrase the user's request as a capability query
- Try 2-3 variants (synonyms, related concepts)
- Present all matches with ≥0.6 confidence

### Step 2: List Installed Skills (if memory search insufficient)

```bash
ls ~/.openclaw/skills/ | sort
```

Scan names for keyword matches. Many skill names are self-describing.

### Step 3: Query ClawHub Registry (if local search insufficient)

```bash
curl -s "https://clawhub.ai/api/search?q=QUERY_GOES_HERE" | python3 -c "
import json, sys
results = json.load(sys.stdin).get('results', [])
for r in results[:5]:
    print(f\"Score: {r.get('score', 0):.2f} | {r.get('slug')} — {r.get('summary', '')[:80]}\")
"
```

Replace `QUERY_GOES_HERE` with the user's capability description (URL-encode spaces as `+`).

### Step 4: Install (with confirmation)

If a ClawHub skill is found and user wants it:

```bash
npx clawhub@latest inspect <slug>    # preview first
npx clawhub@latest install <slug>    # install to local skills
```

After install: tell user to start a new session for the skill to appear.

---

## Full Local Skill Catalog (Categories)

The following skills are installed locally. Grouped by domain for quick scanning.

### AI / LLM / Research
`advanced-evaluation`, `ai-seo`, `analytics-tracking`, `comparative-analysis-orchestrator`,
`content-research-writer`, `context7-docs`, `context-compression`, `context-degradation`,
`context-fundamentals`, `context-optimization`, `lastXdays`, `recursive-reasoning-operator`,
`semantic-noise`, `reducing-entropy`, `skill-oracle` (this skill), `skill-creator`, `skill-judge`

### Backend / APIs / Infrastructure
`backend-development`, `backend-to-frontend-handoff-docs`, `c4-architecture`,
`database-design`, `database-schema-designer`, `datadog-cli`, `python-development`,
`sentry-debugger`, `webapp-testing`

### Frontend / UI / Web
`artifacts-builder`, `browser-automation`, `canvas-design`, `react-dev`,
`react-useeffect`, `remotion`, `signup-flow-cro`, `ui-skills`

### Content / Marketing / SEO
`ad-creative`, `algorithmic-art`, `brand-guidelines`, `changelog-generator`,
`cold-email`, `content-strategy`, `copy-editing`, `copywriting`, `crafting-effective-readmes`,
`programmatic-seo`, `seo-audit`, `social-content`, `writing-clearly-and-concisely`

### Product / Business
`ab-test-setup`, `churn-prevention`, `competitive-ads-extractor`, `competitor-alternatives`,
`pricing-strategy`, `product-marketing-context`, `referral-program`, `ship-learn-next`

### Code Quality / Review / Refactoring
`agent-md-refactor`, `code-documentation`, `code-refactoring`, `code-review`,
`commit-work`, `qa-regression`, `qa-test-planner`, `structural-duplication`

### Data / Analytics
`raffle-winner-picker`, `schema-markup`, `xlsx`

### Developer Tools / Ops
`browser-automation`, `codex`, `command-creator`, `daily-meeting-update`,
`professional-communication`, `session-handoff`, `terminal-maximus`, `tool-design`,
`video-downloader`, `video-editing`, `voice-model-strategy`, `web-to-markdown`

### Prompts / Agent Design
`popup-cro`, `pptx`, `requirements-clarity`, `theme-factory`

### Security
*(see docs/procedures/security-audit.md)*

---

## Output Format

Respond with:

```
## Skill Oracle Results for: "[user query]"

### 🏠 Local Matches (installed)
| Skill | Location | Why It Matches |
|-------|----------|---------------|
| skill-name | ~/.openclaw/skills/skill-name | Short reason |

### 🌐 ClawHub Matches (installable)
| Skill | Score | Description | Install Command |
|-------|-------|-------------|-----------------|
| slug | 3.8 | Summary | npx clawhub@latest install slug |

### 💡 Recommendation
Primary: `skill-name` — [1-sentence reason]
Alternative: `other-skill` — [reason]

### 📥 To Install ClawHub Skill
Run: npx clawhub@latest install <slug>
Then: Start a new session to activate.
```

If nothing found: say so clearly and suggest building a new skill with `skill-creator`.

---

## Notes

- **Trust:** Only install ClawHub skills with no `isSuspicious: true` flag
- **Inspect before install:** Always run `npx clawhub@latest inspect <slug>` first
- **Local skills take priority:** If a local skill exists for the task, use it — don't install duplicates
- **Build it yourself:** If no good match exists, invoke `skill-creator` to build one

*skill-oracle v1.0 — built 2026-02-24 by Jarvis autonomous executor*
