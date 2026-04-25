I'll apply the five-whys pattern iteratively to trace from the symptom to the root cause.

---

## Why 1: Why did p95 latency jump from 80ms to 450ms?

**The API requests are spending significantly more time waiting for something during request processing.**

The three changes all touch the request path: DB pool sizing, new middleware, and driver swap. The latency spike is post-deploy and sustained, not transient—suggesting a systemic bottleneck, not a warmup issue.

---

## Why 2: Why are requests spending more time waiting?

**Likely contention for database connections or inefficient connection acquisition, despite (or because of) the larger pool.**

The pool increased 5×, but asyncpg is fundamentally different from psycopg2: it's async-native, uses different connection mechanics, and has different pool behavior. The middleware is new but if it were CPU-bound or purely in-process, we'd expect throughput degradation with less dramatic latency spikes—450ms suggests I/O blocking.

---

## Why 3: Why would a larger pool cause connection contention or slow acquisition?

**The asyncpg pool may not actually be providing connections efficiently due to configuration mismatch with the application's async runtime.**

asyncpg's pool has `max_size`, `min_size`, and critical behavior differences from typical sync pools: it creates connections lazily by default, and connection establishment in asyncpg is heavier (it does more protocol negotiation). If the app uses `asyncio` with a pattern like `asyncpg.create_pool(max_size=50)`, but request handlers acquire connections with `pool.acquire()` without proper timeout or if the pool is shared across threads/processes incorrectly, you get: many tasks competing for a pool that's slow to warm, or connection storms during traffic bursts.

More specifically: psycopg2's pool (likely `psycopg2.pool` or SQLAlchemy's) was probably a threaded pool with pre-warmed connections or simpler semantics. asyncpg's pool defaults to `min_size=0`, meaning cold-start acquisition latency on every traffic spike.

---

## Why 4: Why did this manifest as sustained high p95 rather than just brief warmup?

**The application likely has a synchronous call pattern or blocking operation inside async code, causing event loop blockage that cascades.**

Here's the critical intersection: if the new analytics middleware performs a *synchronous* database call (or any blocking I/O) inside an async handler, or if the asyncpg pool is being used from sync code via `asyncio.run()` or `loop.run_until_complete()` per-request, each call blocks the event loop. With 50 pool slots available but event loop blocked, requests pile up. The p95 explodes because tail latency captures the queueing behind blocked tasks.

Alternatively: asyncpg connections are *not thread-safe* and *not fork-safe*. If the application runs in a multi-process WSGI-style server (e.g., gunicorn sync workers) and the pool was initialized pre-fork, or if threads share connections incorrectly, you get silent corruption/reconnection storms. The "fix" of increasing pool size to 50 exacerbated this by making the broken pattern handle more concurrent broken connections.

---

## Why 5: Why wasn't this caught pre-deploy, and what's the actionable root cause?

**The migration from psycopg2 to asyncpg was treated as a drop-in replacement without accounting for architectural incompatibilities in how the application uses (or misuses) async patterns, compounded by insufficient load testing with realistic concurrency.**

The pool size increase masked the real issue (insufficient connections) but asyncpg's different pool semantics turned it into a latency bomb. The analytics middleware likely triggered the code path that exposed this—perhaps it's the first async-native middleware, or it added concurrent DB operations that the misconfigured pool couldn't satisfy.

---

## Final Answer

**Root cause:** The upgrade from psycopg2 to asyncpg introduced an async driver into an application architecture not properly adapted for it—likely using asyncpg's pool incorrectly from sync contexts, with `min_size=0` causing cold-start connection latency, and/or blocking the event loop with synchronous calls in async handlers. The 5× pool increase exacerbated the problem by allowing more concurrent requests to hit the broken acquisition path simultaneously. The new analytics middleware was the trigger that exposed this latent misconfiguration under load.

**Actionable fix:** Audit asyncpg pool initialization—ensure `min_size` matches expected concurrency, verify no sync I/O in async code paths, confirm the pool isn't shared across threads/processes unsafely, and validate the application server model (async-native like uvicorn vs. sync workers) matches the driver architecture. Revert to psycopg2 or properly isolate asyncpg with explicit async boundaries if full migration isn't feasible.