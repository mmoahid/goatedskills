---
name: llm-council
description: >
  Stress-test a high-stakes decision by fanning the same question across three
  different model families — Claude (local), GPT-5.4 xhigh via Codex, and
  MiniMax-M2.7 via its Anthropic-compatible endpoint — each wrapped in a
  Verbalized Sampling prompt that surfaces tail-distribution insights, then
  synthesizing a structured decision brief. Use when the user says "council
  this", "stress test this", "pressure test", "test this decision", "have the
  council weigh in", or presents a choice between options with real stakes.
  Supports analytical lenses (default, founder, investor, creator, builder) via
  --lens flag. Combines between-model diversity, within-model diversity
  (Verbalized Sampling), and analytical diversity (lenses) — all three layers
  from Alex Prompter's stack. For single-model brainstorming, see moa. For
  adversarial verification loops, see ecc-santa-method.
metadata:
  author: AR180
  version: 1.0.0
related_skills: [moa, ecc-santa-method, codex, deep-sweep, multi-agent-patterns]
---

# LLM Council

Three-model decision analysis with Verbalized Sampling and customizable lenses.
Implements the stack from Alex Prompter's April 2026 thread:

1. **Between-model diversity** — different training data, different blind spots.
   Claude (Anthropic) + GPT-5.4 xhigh (OpenAI) + MiniMax-M2.7 (Chinese lab).
2. **Within-model diversity** — Verbalized Sampling (Stanford, 2510.01171) asks
   each model to generate 3 candidates with probability estimates, then return
   the lowest-probability tail insight instead of the modal response.
3. **Analytical diversity** — swappable lenses shape what each model looks for.

## When to Use

Trigger phrases:
- "council this: ..."
- "stress test this: ..."
- "pressure test this: ..."
- "test this decision: ..."
- "have the council weigh in on ..."
- Any message that presents a binary or multi-option choice with real stakes

Do **not** auto-trigger on:
- Casual brainstorming or exploratory questions (use direct Claude or `moa`)
- Code review or refactoring (use `code-review`, `deep-sweep`)
- Simple factual lookups

## Prerequisites (verify once)

Before the first run, confirm these are on PATH:

```bash
command -v codex >/dev/null && codex --version
command -v claude >/dev/null   # for reference only; council uses codex + curl + local Claude
test -r ~/.config/minimax/token-plan.key && echo "minimax key present ($(wc -c < ~/.config/minimax/token-plan.key) bytes)"
```

If MiniMax key is missing, tell the user to save it:
```
umask 077 && read -rs "K?Paste MiniMax Token Plan key: " && printf '%s' "$K" > ~/.config/minimax/token-plan.key && unset K
```

## Workflow (executed by Claude when triggered)

### Step 1 — Parse input

Extract:
- **Decision text**: everything after the trigger phrase (and after any `--lens X`).
- **Lens**: `--lens default|founder|investor|creator|builder` (if absent, use `default`).
- **Session id**: `council-$(date +%s)` — used as the temp-file namespace.

Example: user says `council this --lens founder: should we self-host our DB or use RDS?`
→ decision = `should we self-host our DB or use RDS?`, lens = `founder`.

### Step 2 — Load the lens

Read the lens file:
```
[~/.claude/skills/llm-council/lenses/{LENS}.md](lenses/default.md)
```

Each lens file defines 4 analytical sub-questions the council should answer.
If the user provided their own lens content (e.g. "use lens: bull case / bear
case / macro / exit"), skip the file read and use their definition inline.

### Step 3 — Build the Verbalized Sampling prompt

Read the VS template:
```
[~/.claude/skills/llm-council/prompts/verbalized-sampling.md](prompts/verbalized-sampling.md)
```

Render it by substituting `{{DECISION}}` and `{{LENS_BODY}}`. Write the result
to `/tmp/council-{SESSION}-prompt.txt` — each council member reads this file
(avoids stdin-size limits on codex, see codex skill's 4KB warning).

### Step 4 — Fan out (in this exact order)

**4a. Claude's perspective — FIRST, BEFORE reading others.**

Generate Claude's tail-sampled response directly in context. Do not peek at
codex or MiniMax output before this. Structure exactly as the VS template
requires (3 candidates with probabilities, selected = lowest). Save to
`/tmp/council-{SESSION}-claude.md`.

Order matters: reading other models first anchors Claude on their framings
and collapses the council back to consensus — defeating the point.

**4b. Launch Codex (GPT-5.4 xhigh) in the background.**

Use the nohup detached pattern per the codex skill. xhigh reasoning on a
genuine decision often runs 2-6 minutes, exceeding Bash's 600s cap.

```bash
SESSION="council-$(date +%s)"
PROMPT_FILE="/tmp/${SESSION}-prompt.txt"
CODEX_OUT="/tmp/${SESSION}-codex.out"

nohup codex exec \
  --model gpt-5.4 \
  -c model_reasoning_effort=xhigh \
  --sandbox read-only \
  --skip-git-repo-check \
  --full-auto \
  "$(cat $PROMPT_FILE)" \
  > "$CODEX_OUT" 2>/dev/null &
CODEX_PID=$!
echo "codex PID: $CODEX_PID"
```

**4c. Call MiniMax-M2.7 directly via curl with MAXIMUM reasoning budget (~90-180s).**

MiniMax's Anthropic-compatible endpoint natively accepts Anthropic's
`thinking` parameter. We crank both `max_tokens` and `budget_tokens` to the
**empirically-verified ceiling** for MiniMax-M2.7's 204,800-token context
window, so it spends real compute on the decision rather than returning the
modal response. Verbalized Sampling only works if the model actually explores
its distribution; a shallow pass just re-emits the obvious answer.

The numbers below (`max_tokens: 131072`, `budget_tokens: 120000`) were verified
against `api.minimax.io/anthropic` on 2026-04-18. Higher values (200000) were
silently dropped by the gateway; 131072 was the cleanest working ceiling.
`budget_tokens` is a *cap* not a *floor* — if the decision is simple MiniMax
will use less, if it's hard it can think for the full budget.

Direct curl is faster than spawning `claw-mm` (no REPL startup) and keeps the
shell free for other orchestration.

```bash
MINIMAX_KEY="$(tr -d '\n\r' < ~/.config/minimax/token-plan.key)"
PROMPT_JSON="$(jq -Rs '{
  model: "MiniMax-M2.7",
  max_tokens: 131072,
  thinking: { type: "enabled", budget_tokens: 120000 },
  messages: [ { role: "user", content: . } ]
}' < "$PROMPT_FILE")"

curl -sS -X POST https://api.minimax.io/anthropic/v1/messages \
  -H "content-type: application/json" \
  -H "anthropic-version: 2023-06-01" \
  -H "Authorization: Bearer $MINIMAX_KEY" \
  -d "$PROMPT_JSON" \
  > "/tmp/${SESSION}-minimax.json"

# Extract the final text block (drop the thinking block for the council view)
jq -r '.content[] | select(.type=="text") | .text' \
  "/tmp/${SESSION}-minimax.json" > "/tmp/${SESSION}-minimax.md"

# Keep the thinking block around in case you want to inspect it for leaked tail insights
jq -r '.content[] | select(.type=="thinking") | .thinking' \
  "/tmp/${SESSION}-minimax.json" > "/tmp/${SESSION}-minimax-thinking.md"
```

Run 4c in the foreground — MiniMax at max reasoning returns in ~90-180s for a
typical decision, occasionally longer for genuinely hard calls. Codex keeps
running in the background. If MiniMax returns a 429 (Token Plan concurrency
cap), retry after 5s. If a request hangs past 4 minutes, it likely got
dropped by the gateway — re-issue, don't wait indefinitely.

**On inspecting the MiniMax thinking trace:** sometimes the tail-distribution
insight shows up inside the `thinking` block but gets moderated out of the
final `text`. If the final MiniMax brief feels consensus-y, skim
`/tmp/${SESSION}-minimax-thinking.md` — the synthesizer (Step 7) can reference
tail insights from thinking traces directly, labeled `[TAIL-MiniMax-Think]`.

### Step 5 — Wait for Codex

After MiniMax returns, check if Codex is done:

```bash
ps -p $CODEX_PID > /dev/null 2>&1 && echo "running" || echo "done"
```

If still running, use `ScheduleWakeup` with 180-270s delay (stays in Anthropic's
prompt cache window, avoids cold restart). Each wake: re-check, read if done.

Never poll in a tight sleep loop — that burns context. Wake-up or loop the
skill with a reasonable cadence.

### Step 6 — Read all three perspectives

```bash
cat "/tmp/${SESSION}-claude.md"
cat "/tmp/${SESSION}-codex.out"
cat "/tmp/${SESSION}-minimax.md"
```

Pay attention to:
- Which CANDIDATE each model selected (probability score)
- Where the selected tail insight diverges from the obvious/modal answer
- What each model flagged as "NOT considering"

### Step 7 — Synthesize (Claude, chairman role)

Produce the final decision brief in this exact structure. Under 500 words.
No process explanation. Verdict must be real, not "it depends".

```
COUNCIL BRIEF — [decision in one line]
LENS: {LENS}

THE QUESTION
[restate; reframe if the user asked the wrong question]

WHERE THE COUNCIL AGREES
[2-3 convergence points across Claude + GPT-5.4 + MiniMax]

WHERE THE COUNCIL DISAGREES
[1-2 genuine tensions with both sides' reasoning. Surface any
tail-distribution insight that challenges the consensus — label it
[TAIL-X] where X is the model that surfaced it.]

RISK
[most likely failure mode, one sentence]

BLIND SPOT
[unquestioned assumption the user is making, one sentence]

OPPORTUNITY
[unseen upside, one sentence]

VERDICT
[2-3 sentences, clear recommendation, takes a position]

TEST IT THIS WEEK
[specific action + metric + threshold that would confirm or falsify the verdict]

---
Council members: Claude Opus 4.7 (local) · GPT-5.4 xhigh (Codex) · MiniMax-M2.7
Session: {SESSION}  ·  Lens: {LENS}
```

### Step 8 — Offer follow-ups

After presenting the brief, use `AskUserQuestion` to offer:
- "Run again with a different lens?"
- "Resume the Codex session for deeper analysis with `codex exec resume --last`?"
- "Pressure-test a follow-up decision?"

## Examples

### Example 1: Founder lens

**User says:** `council this --lens founder: should we raise a seed round now or bootstrap another 6 months?`

**Actions:**
1. Parse → decision = "raise seed now vs bootstrap 6 more months", lens = `founder`
2. Load `lenses/founder.md` (Customer / Technical / Timing / Competition)
3. Render VS prompt to `/tmp/council-1744000000-prompt.txt`
4. Claude generates tail-sampled perspective → `/tmp/council-...-claude.md`
5. Launch codex xhigh (nohup) → PID tracked
6. Curl MiniMax → `/tmp/council-...-minimax.md` (~30s)
7. ScheduleWakeup(240s), check codex, repeat if needed
8. Read all three, synthesize chairman brief

**Result:** Structured brief with three independent perspectives synthesized into
a concrete verdict + a falsifiable test for this week.

### Example 2: Default lens, quick

**User says:** `stress test this: kill the mobile app and go web-only for Q3?`

**Actions:**
1. Parse → lens defaults to `default` (Risk / Opportunity / Execution / Assumption)
2. Same flow as Example 1 but with default lens
3. If Codex returns in under 2 min, no ScheduleWakeup needed — synthesize inline

### Example 3: User-supplied inline lens

**User says:** `council this, lens: user-retention / unit-economics / distribution / defensibility: should I sunset the free tier?`

**Actions:**
1. Parse → inline lens overrides file-based lens
2. Skip lens file read; use user's 4 sub-questions directly in VS prompt
3. Continue normal flow

## Troubleshooting

### Codex exits with code 2, empty output
- **Cause:** Wrong reasoning-effort flag (`--reasoning-effort` doesn't exist).
- **Fix:** Use `-c model_reasoning_effort=xhigh` (the codex skill convention).

### Codex exits with code 2, large input
- **Cause:** Prompt > 4KB piped via stdin.
- **Fix:** Pass the prompt as the positional argument from a file: `"$(cat $PROMPT_FILE)"` (already the pattern above). Never pipe large content via stdin to codex.

### MiniMax curl returns 401
- **Cause:** Key file is stale, has a trailing newline, or key was rotated.
- **Fix:** Check `wc -c < ~/.config/minimax/token-plan.key` (expect ~120-160 bytes, no newline). Rotate at https://platform.minimax.io/subscribe/coding-plan and re-save.

### MiniMax curl returns 429
- **Cause:** Token Plan concurrent-request ceiling hit (common if `ct-mm` team panes are also firing).
- **Fix:** Retry after 5s. If persistent, pause the team session before running the council.

### Codex still running after 10 minutes
- **Cause:** Unusually complex decision or the prompt is ambiguous (xhigh thrashes).
- **Fix:** `kill $CODEX_PID`, simplify the decision statement, retry. Or downgrade to `-c model_reasoning_effort=high` for a 2-3 min response.

### Synthesis feels consensus-y, no real tension
- **Cause:** The three models converged on the modal answer — VS didn't surface a tail insight, or the decision is genuinely uncontroversial.
- **Fix:** Re-run with a different lens. If still consensus-y, trust it — not every decision has a tail insight, and a unanimous verdict is itself useful information.

### "Tail insights" all sound the same across models
- **Cause:** Decision is too abstract, models fall back to generic business-school framings.
- **Fix:** Restate the decision with concrete numbers, timeframes, and constraints. Specificity forces specificity.

## Related Skills

- **moa** — For single-prompt fanout without the VS wrapper or synthesis structure. Lighter weight.
- **ecc-santa-method** — Adversarial multi-agent verification with convergence. Use when you need a *proof* rather than a *decision*.
- **deep-sweep** — Cross-model deep analysis of code/architecture (not decisions). Orchestrates Opus + GPT-5.4 for technical verification.
- **codex** — Upstream dependency. Source of truth for all `codex exec` patterns used here.
- **multi-agent-patterns** — Theory: when council-style fanout helps vs. single-agent workflows.

## Design Notes

**Why Verbalized Sampling inside each model instead of sampling across models?**
Because alignment training suppresses tail insights in *every* model uniformly.
Multi-model fanout gives you different suppressed distributions, but each
distribution is still mode-collapsed. VS asks each model to explicitly
explore *its own* tails before the council compares notes. The two techniques
compose — they don't substitute.

**Why synthesize in the same model that generated one of the perspectives?**
Self-preference bias (NeurIPS 2024) means Claude-synthesizing-Claude's-own
output will rank it higher. The mitigation here is that the synthesis prompt
explicitly labels the tail insights by source and asks for *structural*
synthesis (convergence, tension, blind spot) rather than ranking. If you want
bias-free ranking, swap the chairman role to a model outside the council
(e.g., Gemini 3.1 Pro via `--lens gemini-chairman`, not yet implemented).

