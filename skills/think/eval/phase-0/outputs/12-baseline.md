## Root Cause Analysis: API p95 Latency Spike (80ms → 450ms)

### Immediate Hypothesis Ranking

| Change | Likelihood | Rationale |
|--------|-----------|-----------|
| **(3) psycopg2 → asyncpg** | **High** | Driver swaps are high-risk; subtle behavioral differences in connection handling, prepared statements, or transaction defaults often manifest as tail latency |
| (2) New analytics middleware | Medium | Could add synchronous I/O or blocking calls in request path |
| (1) DB pool 10 → 50 | Lower | Usually improves throughput; *could* hurt if misconfigured with asyncpg |

---

### Why asyncpg is the Prime Suspect

**Connection Pool Semantics Differ Fundamentally**

| Aspect | psycopg2 | asyncpg |
|--------|----------|---------|
| Pool type | Thread-based (synchronous) | Async-native |
| Connection acquisition | Blocking, thread-safe | Coroutine-based, requires `async/await` |
| Default prepared statements | None | **Automatic** (can cause planning overhead) |
| Binary protocol | Text + binary | **Pure binary** |
| `executemany()` | Client-side loop | **Server-side pipeline** |

**Specific Failure Modes After Upgrade:**

1. **Pool size mismatch with asyncpg's design**
   - asyncpg's `create_pool()` defaults to `min_size=10`, `max_size=10` — if your code sets `max_size=50` without adjusting `min_size`, you may hit connection establishment latency on burst
   - Worse: if old code used `psycopg2.pool.ThreadedConnectionPool` with blocking semantics, new async code may **await connection acquisition** in ways that serialize unexpectedly

2. **Prepared statement cache bloat**
   - asyncpg caches prepared statements per connection by default
   - If your queries are dynamically generated (even subtly, e.g., `IN (...)` with varying element counts), you get **cache misses + deallocation overhead**
   - Symptom: tail latency spikes, not median — matches p95 jump

3. **Implicit transaction behavior change**
   - asyncpg defaults to autocommit off; explicit `BEGIN` required
   - If middleware (2) or application code assumed psycopg2's behavior, transactions may hold connections longer

4. **Event loop contention**
   - If analytics middleware (2) does **synchronous I/O** (e.g., HTTP POST to analytics service) inside async code, it blocks the event loop
   - With psycopg2 + threads, this was fine; with asyncpg + single event loop, it's catastrophic

---

### Diagnostic Queries (Run These Now)

```sql
-- Postgres-side: check for prepared statement thrashing
SELECT pid, state, wait_event_type, wait_event, query_start, query 
FROM pg_stat_activity 
WHERE datname = 'your_db' AND query_start < now() - interval '100ms';

-- Check connection rate (spike = pool churn)
SELECT count(*) FROM pg_stat_activity WHERE backend_start > now() - interval '1 minute';
```

**Application-side:**
```python
# Add to your asyncpg pool init for visibility
pool = await asyncpg.create_pool(
    dsn=DSN,
    min_size=50,  # Match max_size to avoid creation latency
    max_size=50,
    command_timeout=5,
    server_settings={
        'jit': 'off',  # Disable JIT for short OLTP queries
    },
    init=lambda conn: conn.set_type_codec(
        'json', encoder=json.dumps, decoder=json.loads, schema='pg_catalog'
    ),  # Ensure type codecs are pre-registered
)
```

---

### Most Probable Root Cause

> **asyncpg's automatic prepared statement caching interacting poorly with query patterns, combined with pool configuration that doesn't pre-warm connections, causing p95 requests to hit: (a) statement prepare overhead, (b) connection creation on burst, or (c) event loop blocking from analytics middleware making sync calls in async path.**

---

### Validation Steps

| Check | How | Expected if confirmed |
|-------|-----|----------------------|
| Prepared statement rate | `pg_stat_statements` or asyncpg `prepare()` logging | High `prepare` vs `execute` ratio |
| Pool wait time | asyncpg pool metrics / logs | Acquisition latency spikes correlate with p95 |
| Middleware I/O pattern | Code review of analytics middleware | `requests.post()` or similar inside `async def` |
| JIT compilation | `EXPLAIN (ANALYZE, BUFFERS)` on slow queries | `JIT:` lines showing compilation time |

---

### Fix (If Confirmed)

```python
# Disable automatic prepared statements for dynamic queries
await conn.fetch(
    "SELECT ... WHERE id = ANY($1::int[])",  # Use array instead of dynamic IN list
)

# Or explicitly with prepared=False if using Connection.fetch
# (asyncpg doesn't expose this directly; use execute + cursor for control)

# Better: parameterize consistently, or set prepared_statement_cache_size=0 
# in server_settings for testing
```

**Immediate mitigation:** Roll back to psycopg2, or set `min_size=50` and audit analytics middleware for sync calls.