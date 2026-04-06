# Intent: Deep Build

## Why This Exists

The `build` skill runs a single-model execution pipeline. It's effective, but shares
the same blind spot as all single-model workflows: **the implementing model reviews
its own work.** Self-review catches surface issues but systematically misses certain
error classes — the same reasoning patterns that produced the bug also rationalize
it during review.

Deep Build solves this by inserting **cross-model verification at every gear**:
- Opus 4.6 implements (best coding model with extended thinking)
- Codex/GPT-5.4 independently verifies each diff (different model, different blind spots)
- The combination catches what neither catches alone

## How It Relates to Other Skills

```
deep-sweep ──(produces plan)──> deep-build ──(produces code)──> ship
     │                              │
     │  analysis only               │  full execution
     │  multi-model planning        │  multi-model building
     │  output: phase plan          │  output: working, QA'd code
     │                              │
     └──────────── both use Opus + Codex cross-verification ──┘
```

- **deep-sweep**: The planning counterpart. Can be invoked as Gear 1 of deep-build.
- **build**: The single-model version. deep-build enhances every gear with cross-model verification.
- **terminus-maximus**: The implementation engine. deep-build uses it as the core of Gear 3.

## Design Decisions

### Why Opus implements and Codex verifies (not the other way)?
- Opus 4.6 has the deepest extended thinking for complex implementation
- Opus has full tool access in Claude Code (Read, Write, Edit, Bash, etc.)
- Codex runs in read-only sandbox by default — perfect for safe verification
- Different roles for different strengths

### Why verify EVERY diff, not just the final result?
- Catching bugs at the subphase level is cheaper than finding them in final review
- Each diff is small enough for Codex to analyze thoroughly
- Compound bugs (A looks fine, B looks fine, A+B breaks) are caught by cross-monitor

### Why parallel subphase lanes?
- Independent subphases have no reason to wait for each other
- Parallelism reduces total wall-clock time significantly
- Cross-monitor catches interaction effects between parallel lanes
- Follows the dispatching-parallel-agents pattern from Superpowers

### Why the three-pass minimum?
Every piece of code gets verified three times by different mechanisms:
1. **Implementation review** — Opus self-reviews as it implements (terminus-maximus)
2. **Cross-model review** — Codex independently reviews the diff
3. **QA verification** — Tests + visual QA + security review

This mirrors the testing pyramid (unit → integration → e2e) but applied to review.
