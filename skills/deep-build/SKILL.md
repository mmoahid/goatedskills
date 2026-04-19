---
name: deep-build
description: >
  Multi-model execution orchestrator with GSD-absorbed execution layer. Runs the
  full build pipeline (plan, eng-review, implement, review, QA, ship) with
  Opus 4.6 + Codex/GPT-5.4 cross-verification at every gear, enhanced by GSD's
  codebase-mapper (structural context), nyquist-auditor (goal-backward test
  coverage), gsd-executor patterns (atomic commits + checkpoint protocols),
  gsd-debugger (structured fix loop), and gsd-verifier (post-execution
  goal-backward check). Use when: "deep build", "build with cross-verify",
  "multi-model build", "build thoroughly", "execute this plan", "gsd execute".
  For analysis-only see deep-sweep. For single-model build see build. For
  post-build audit see verify.
metadata:
  author: AR180
  version: 1.1.0
related_skills:
  - phase-plan
  - deep-sweep
  - verify
  - build
  - voice-model-strategy
  - comparative-analysis-orchestrator
  - gstack-autoplan
  - terminus-maximus
---

# Deep Build

Full execution pipeline enhanced with multi-model cross-verification at every stage.
**Opus 4.6** implements. **Codex/GPT-5.4** independently verifies every diff. Parallel
subphase lanes with cross-comparison ensure nothing slips through.

**Relationship to other skills:**
- `deep-sweep` = analysis/planning only (produces a plan)
- `build` = single-model execution with gears (produces code)
- **`deep-build`** = multi-model execution with gears (produces cross-verified code)

## When to Activate

| Signal | Example |
|--------|---------|
| Explicit invocation | "deep build", "/deep-build" |
| High-stakes implementation | Auth, payments, data migrations, public APIs |
| Complex multi-subphase builds | 3+ subphases touching different domains |
| Maximum confidence builds | "I want this bulletproof before we ship" |
| Post deep-sweep execution | "Now build what we planned in the deep sweep" |

## Composition

Composes the full skill chain, enhanced with multi-model verification + GSD execution layer:

| Gear | Primary Skill | Multi-Model Enhancement | GSD Agent Layer |
|------|--------------|------------------------|-----------------|
| 0. Preflight | `$skill-oracle` + `$graphify` + `$gitnexus` | Auto-resume + dual graph freshness check | `gsd-codebase-mapper` — structural brief of existing code before any edits |
| 1. Validate | `$phase-gaps` | Quick plan validation (plan must already exist) | `gsd-nyquist-auditor` — goal-backward test coverage map |
| 2. Eng Review | `$phase-gaps` + `mcp__gitnexus__impact` | RED TEAM + Codex + blast radius per subphase | `gsd-nyquist-auditor` (continues) + `gsd-pattern-mapper` for structural fit |
| 3. Implement | `$terminus-maximus` | Opus implements, Codex verifies each diff | `gsd-executor` patterns: atomic commits per task, checkpoint protocols, deviation handling |
| 3-fail. Debug | on-fault escalation | Codex independent debug | `gsd-debugger` — structured fix loop (reproduce → isolate → fix → verify) |
| 3b. Graph Sync | `$graphify --update` + `gitnexus analyze` | Refresh both graphs after implementation | — |
| 4. Review | `$phase-review` + `$code-review` + `mcp__gitnexus__detect_changes` | Multi-model review + symbol-level change mapping | `gsd-verifier` — goal-backward verification against plan.md |
| 5. QA | 4-layer: tests + visual + functional + Codex | Full-stack QA with browser control | `gsd-debugger` on any failing test (structured loop) |
| 6. Ship | `$commit-work` | Standard commit discipline | Atomic commit history from Gear 3 enables clean PR |

## Adaptive Gate Selection (harness-aware)

Before firing each gear's gates (codebase-mapper, nyquist-auditor, gsd-executor, gsd-debugger, gsd-verifier), check the active harness for pre-existing protections that cover the same intent.

- **On Claude Code with ECC installed**: `pre:bash:commit-quality` + `post:bash:*` hooks cover some execution-safety territory. Don't duplicate.
- **On OpenClaw**: bundled `session-memory` handles context preservation on `/new`/`/reset`. Skip `gsd-context-monitor` equivalents.
- **On minimal Codex/OpenCode**: no overlapping hook layer — run all gates, they're the protection.
- **Procedure + overlap map**: `~/.claude/skills/lib/adaptive-gate-selection.md`

**Every gear gate decision MUST be logged:**

```bash
bash $HOME/.claude/skills/lib/skill-gate-logger.sh \
  --skill deep-build \
  --gate <gate-name> \
  {--verdict PASS|FAIL|ESCALATE|PARTIAL  OR  --skipped "<why>"} \
  --reason "<one-line reason>"
```

## Gear System

> Detailed procedures in `references/procedure.md`.
> Implementation lane patterns in `references/implementation-lanes.md`.
> QA protocol in `references/qa-protocol.md`.
> Agent prompts in `references/agent-prompts.md`.

---

### Gear 0 — Preflight

1. Run `$skill-oracle` — discover skills for the problem domain
2. `git status --porcelain` — check workspace state
3. `ls -dt docs/planning/phase-* 2>/dev/null | head -10` — scan active phases
4. **Dual graph check:**
   - **Graphify:** If `graphify-out/graph.json` exists and is current → read `graphify-out/GRAPH_REPORT.md` for god nodes and community structure. If stale → `/graphify . --update`. Feed to implementation agents.
   - **GitNexus:** Run `gitnexus status` — verify index is current. If stale → `gitnexus analyze --embeddings`. Run `mcp__gitnexus__impact` on the primary symbols referenced in the plan to pre-compute blast radius for Gear 2 eng review.
   - Both are optional — deep-build proceeds without them, but with reduced structural awareness.
5. **Auto-resume latest incomplete phase:**
   - Find the latest `docs/planning/phase-{N}/` directory
   - Read root `plan.md` — check if Phase Summary is empty (incomplete)
   - Scan subphases — find first with empty Output/Handoff
   - If incomplete phase found → resume from that point
   - If all phases complete → **STOP**: tell user to run `/deep-sweep` first
5. If **no phases exist** → **STOP**: tell user to run `/deep-sweep` to create a plan

**Gate:** Active phase identified. Entry gear determined based on phase state.

**IMPORTANT:** Deep-build does NOT create plans. Run `/deep-sweep` first.

---

### Gear 1 — Validate Plan

**Prerequisite:** A plan must exist at `docs/planning/phase-{N}/`. If none exists,
STOP and instruct: `"No plan found. Run /deep-sweep first to create one."`

Quick validation of the existing plan:
- Read the plan and all subphase plans from disk
- Quick `$phase-gaps` pass to verify it's still current against codebase
- Codex quick-check: verify referenced files/functions still exist
- Check for conflicting changes since plan was created (`git log --since`)

If plan is stale or conflicts found:
- Recommend user runs `/deep-sweep` to refresh
- Or proceed with noted caveats (user's choice)

**Gate:** Plan validated and current. Ready for eng-review or implementation.

---

### Gear 2 — Eng Review (Multi-Model)

Run two reviewers in parallel:

```
# Agent 1: Opus RED TEAM
Agent(
  name: "eng-review-opus",
  model: "opus",
  prompt: "RED TEAM this plan using $phase-gaps pattern..."
)

# Agent 2: Codex Codebase Verification
codex exec --model gpt-5.4 -c model_reasoning_effort=high --sandbox read-only \
  "Verify this plan is implementable against the actual codebase..." 2>/dev/null
```

Cross-compare findings. Update plan with:
- Implementation risks identified
- Codebase constraints discovered
- Revised approach where needed

**Gate:** Plan locked, eng-reviewed, ready for implementation.

---

### Gear 3 — Implement (Parallel Lanes + Cross-Check)

This is the core differentiator. See `references/implementation-lanes.md` for full detail.

**For each subphase**, spawn a **named implementation lane**:

```
# Primary: Opus implements the subphase
Agent(
  name: "impl-{sub}",
  model: "opus",
  subagent_type: "general-purpose",
  prompt: <Implementation prompt — terminus-maximus pattern>
)
```

**Independent subphases run in parallel.** Dependent subphases run sequentially.

**After EACH subphase completes**, run Codex verification:

```bash
# Cross-model diff verification
# IMPORTANT: Never pipe large diffs via stdin — let Codex read from disk.
# For small diffs (<4KB), piping is fine. For larger diffs, write to a temp file.
git diff HEAD~1 > /tmp/deep-build-diff.patch
codex exec --model gpt-5.4 \
  -c model_reasoning_effort=high --sandbox read-only \
  --skip-git-repo-check \
  "Read /tmp/deep-build-diff.patch and review for bugs, edge cases, security issues. For each finding: severity, file:line, description, fix." 2>/dev/null
```

**Cross-Subphase Monitor** (runs after every 2nd subphase):

```
Agent(
  name: "cross-monitor",
  model: "opus",
  prompt: "Check for conflicts between completed subphases..."
)
```

If Codex or cross-monitor finds CRITICAL/HIGH issues:
1. Communicate to the impl-{sub} agent (if still running) via SendMessage
2. Or spawn a fix agent for that subphase
3. Re-verify after fix

**Gate:** All subphases implemented. Each diff Codex-verified. No unresolved CRITICAL/HIGH.

---

### Gear 3b — Dual Graph Sync

After all implementation subphases complete, refresh both graphs so Gear 4 reviewers have current structural context:

```bash
# Update graphify knowledge graph (AST only — no LLM cost)
graphify . --update 2>/dev/null || true

# Re-index GitNexus code graph
gitnexus analyze --embeddings 2>/dev/null || true
```

Both are deterministic and free (no LLM calls). The updated graphs feed into Gear 4:
- `GRAPH_REPORT.md` — community context for review agents
- `mcp__gitnexus__detect_changes` — maps the implementation diff to all affected symbols, ensuring reviewers check every downstream dependency

---

### Gear 4 — Review (Multi-Model Code Review)

Run three review agents in parallel:

```
# 1. Opus Code Review (code-review pattern)
Agent(
  name: "review-opus",
  model: "opus",
  subagent_type: "code-reviewer",
  prompt: "Review all changes from this implementation phase..."
)

# 2. Codex Independent Review
codex exec --model gpt-5.4 -c model_reasoning_effort=high --sandbox read-only \
  "Review this complete diff: $(git diff [base]...HEAD)" 2>/dev/null

# 3. Security Review (on sensitive code)
Agent(
  name: "security-review",
  subagent_type: "security-reviewer",
  prompt: "Security audit of all changes..."
)
```

Cross-compare all three review outputs:
- Unanimous findings → fix immediately
- Conflicting findings → Opus tie-breaker agent resolves
- Security CRITICAL → blocks until fixed

Run `$phase-review` quality gates:
- `npm run lint` (or project equivalent)
- `npm run build`
- DB migrations if applicable

**Gate:** All CRITICAL/HIGH fixed. Lint + build pass. Phase plan updated with Output/Handoff.

---

### Gear 5 — QA (4-Layer Verification)

> Full protocol in `references/qa-protocol.md`.

Four QA layers run in parallel where independent:

**Layer 1 — Automated Tests**
```
Agent(
  name: "qa-tests",
  subagent_type: "tdd-guide",
  prompt: "Run full test suite, verify 80%+ coverage,
           write tests for uncovered new code..."
)
```

**Layer 2 — Visual QA** (if UI changes)
```
Agent(
  name: "qa-visual",
  prompt: "Run $browse-qa — desktop + mobile (375px) screenshots,
           console error check, critical interaction path,
           explicit pass/fail with evidence..."
)
```

**Layer 3 — Functional QA** (actually interact with the app)

Uses real browser tools to test the app works end-to-end:

```
Agent(
  name: "qa-functional",
  prompt: "Functionally test the app using browser tools:
           - mcp__claude-in-chrome__navigate → open the app
           - mcp__claude-in-chrome__computer → interact with UI elements
           - mcp__claude-in-chrome__read_page → verify content rendered
           - mcp__claude-in-chrome__read_console_messages → check for errors
           - mcp__claude-in-chrome__javascript_tool → validate app state
           Run critical user flows. Verify data persists.
           Test error states. Check auth-gated routes.
           Use OpenClaw persistent profile for logged-in flows.
           For repeatable tests: npx playwright test (if available)"
)
```

Tools available for functional QA:
- **Claude-in-Chrome MCP** — navigate, click, type, read pages, check console
- **Computer Use** — screenshot-based interaction for complex flows
- **Playwright CLI** — `npx playwright test` for programmatic test scripts
- **OpenClaw profile** — persistent auth for logged-in flow testing

**Layer 4 — Codex Functional Verification**
```bash
codex exec --model gpt-5.4 -c model_reasoning_effort=high --sandbox read-only \
  "Analyze the implementation and test suite:
   - Untested edge cases and missing integration tests
   - API endpoints: verify request/response contracts
   - CLI commands: verify argument parsing and output
   - Data flows: verify transformations are correct
   - Error paths: verify graceful degradation" 2>/dev/null
```

**QA failure handling (max 3 retries per layer):**
- Test failure → fix code, re-run tests
- Visual QA failure → fix UI, re-screenshot
- Functional QA failure → fix interaction, re-test flow
- Codex gap → write missing test, re-verify
- After 3 retries → escalate to user

**Gate:** All tests pass. Coverage >= 80%. Visual QA pass. Functional flows verified. No console errors.

---

### Gear 6 — Ship

Follow `$commit-work` discipline:

1. `git status` — identify session-scoped changes only
2. Stage explicitly (never `git add .`)
3. Logical commit boundaries (split if needed)
4. Conventional Commits message format
5. Run final verification (lint + build)
6. Commit

If user requested push:
- `git push -u origin {branch}`

Present completion summary:
- What was built (subphases completed)
- What was verified (Codex findings addressed)
- QA results (test coverage, visual QA, security)
- Any open items or follow-ups

---

## Hard Rules

1. **Codex verifies EVERY diff.** No implementation subphase ships without cross-model verification. If Codex is unavailable, use degraded mode (see edge-cases.md).
2. **Parallel by default.** Independent subphases implement in parallel. Only serialize on data dependencies.
3. **Named agents always.** Enables lane communication. Pattern: `impl-{sub}`, `review-opus`, `qa-browse`, `cross-monitor`.
4. **Fix before proceeding.** CRITICAL/HIGH findings from any gear must be fixed before entering the next gear.
5. **Everything on disk.** All progress, findings, and QA results written to the phase plan directory.
6. **Re-read before modify.** Always read current file state from disk. Never rely on cached content.
7. **Multi-agent conflict check.** `git status` + last 10 phases scan at start of every gear.
8. **Session-scoped commits only.** Never blindly stage all changes (other agents may be working).
9. **80% coverage gate.** Tests must exist and pass for new code. Coverage >= 80%.
10. **Visual QA is not optional.** If the change has UI, browse-qa runs. No exceptions.
11. **Three verification passes minimum.** Every piece of code gets: implementation review (Opus), cross-model review (Codex), and QA verification.
