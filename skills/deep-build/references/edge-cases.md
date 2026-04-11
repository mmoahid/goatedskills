# Edge Cases and Recovery

Known failure modes for Deep Build and how to handle them.

---

## No Plan Exists

**Symptom:** `docs/planning/` is empty or has no incomplete phases.

**Recovery:**
1. STOP — deep-build does NOT create plans
2. Inform user: "No plan found. Run `/deep-sweep` first to create one."
3. Do not proceed to any gear

---

## Codex Unavailable

**Symptom:** `codex` CLI not found or MCP tool fails.

**Recovery:**
1. Check: `which codex` — CLI is the ONLY supported method (no MCP fallback)
2. If CLI not found: inform user, offer **degraded mode**
3. Degraded mode: replace Codex passes with a second Opus agent using a
   "devil's advocate" system prompt
4. Note in phase plan: "Cross-verification was Opus-only (Codex unavailable)"
5. Recommend user installs Codex before next deep-build
6. **Never pipe large content via stdin** — write diffs/plans to /tmp/ and let Codex read from disk

---

## Implementation Agent Blocked

**Symptom:** impl-{sub} agent reports BLOCKED.

**Recovery:**
1. Read the block reason from the agent's output
2. Common blocks and resolutions:
   - **Missing env var** → note, ask user to provide
   - **Missing dependency** → install it, re-run agent
   - **Plan unclear** → refer to eng-review findings
   - **File locked by another agent** → wait, retry
   - **Build fails** → diagnose, fix, retry
3. If unresolvable: mark subphase as BLOCKED in plan, skip to next
4. Report all blocked subphases to user at end

---

## Codex Finds CRITICAL Bug (Fix Loop)

**Symptom:** Codex verification finds a CRITICAL issue in the diff.

**Recovery:**
1. Spawn fix agent for that subphase:
   ```
   Agent(name: "fix-{sub}", model: "opus", prompt: "Fix this CRITICAL issue: ...")
   ```
2. Re-run Codex verification on the fix
3. If still CRITICAL: try once more with more context
4. **Max 3 fix attempts.** After 3: escalate to user
5. Do not proceed to next gear with unresolved CRITICALs

---

## Cross-Monitor Detects Conflict

**Symptom:** cross-monitor agent reports file/type/data conflict between subphases.

**Recovery:**
1. Determine which subphase should "win" (usually the later-completing one)
2. Spawn a merge agent:
   ```
   Agent(name: "merge-{subA}-{subB}", prompt: "Resolve conflict between...")
   ```
3. Re-run cross-monitor to verify resolution
4. If circular: escalate to user — may need plan restructure

---

## QA Failure Loop

**Symptom:** A QA layer keeps failing after fixes.

**Recovery:**
1. **Max 3 retries per layer.** Track retry count.
2. After 3 retries:
   - Collect all failure evidence (screenshots, logs, test output)
   - Present to user with: "Layer {N} failed 3x. Issues: {list}"
   - Ask: fix manually, skip this layer, or abort build
3. Never loop indefinitely on QA failures

---

## Browser Tools Unavailable

**Symptom:** Claude-in-Chrome MCP tools fail or Chrome is not open.

**Recovery:**
1. Check: call `mcp__claude-in-chrome__tabs_context_mcp` — if error, browser not connected
2. **Fallback chain:**
   a. Try Playwright MCP tools (`mcp__plugin_playwright_playwright__*`)
   b. Try Playwright CLI (`npx playwright test`)
   c. Fall back to CLI-only QA (test suite + Codex analysis)
3. Note in QA results: "Visual/functional QA skipped — browser tools unavailable"
4. Layer 1 (tests) and Layer 4 (Codex) still run

---

## Phase Plan Stale/Outdated

**Symptom:** Plan references files that have been renamed/deleted, or codebase
has diverged significantly since plan was created.

**Recovery:**
1. Detected during Gear 1 (Validate Plan):
   - Codex quick-check finds phantom references
   - `git log --since` shows significant changes
2. Options:
   a. Recommend user runs `/deep-sweep` to refresh the plan
   b. Proceed with caveats (user's choice)
   c. Auto-update plan references (risky — may miss intent changes)
3. Default: recommend `/deep-sweep` refresh

---

## Parallel Agent Timeout

**Symptom:** An implementation agent doesn't return within expected time.

**Recovery:**
1. Opus implementation agents: allow up to 15 minutes (complex subphases)
2. Codex verification: allow up to 5 minutes
3. QA agents: allow up to 10 minutes
4. If timeout:
   - Note the missing work
   - Check git status — agent may have partially committed
   - Proceed with available results
   - Mark affected subphase with lower confidence

---

## Context Degradation in Long Builds

**Symptom:** Later gears produce lower-quality work because context is compressed.

**Prevention:**
1. Each agent gets focused context (not full conversation)
2. All findings written to disk (phase plan files)
3. Later agents read from disk, not conversation
4. Keep conversation-level context minimal

**Recovery:**
1. If quality drops: re-read phase plan from disk
2. If severe: spawn fresh agents that read from disk
3. Use `$context-compression` techniques if needed

---

## Git Conflicts with Concurrent Work

**Symptom:** `git status` shows changes from other agents/sessions.

**Recovery:**
1. Detected during Gear 0 (Preflight)
2. Deep-build ONLY touches files in its phase's scope
3. If overlap: warn user, document in plan
4. Never modify files outside the current phase's scope
5. If merge conflict: attempt auto-resolve, escalate if ambiguous

---

## Dev Server Not Running

**Symptom:** Functional QA can't connect to localhost.

**Recovery:**
1. Check if dev server should be running: look for `dev` script in package.json
2. Start it: `npm run dev &` or equivalent
3. Wait for ready signal (poll localhost until 200)
4. If can't start: skip Layer 2 + 3, run Layer 1 + 4 only
5. Note in QA results: "Visual/functional QA skipped — dev server unavailable"

---

## Single Subphase (No Parallelism Needed)

**Symptom:** Plan has only one subphase.

**Recovery:**
1. Still run the full pipeline — single lane is fine
2. Skip cross-monitor (nothing to compare)
3. All 4 QA layers still run
4. The value is the Codex cross-verification, not parallelism
