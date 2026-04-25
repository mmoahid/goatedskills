## Validation: `ALTER TABLE users ADD COLUMN email_verified BOOLEAN NOT NULL DEFAULT false;`

### Verdict: **NOT SAFE** as written for your constraints. Requires modification.

---

## Why This Fails

| Mechanism | What Happens | Duration |
|-----------|-----------|----------|
| **AccessExclusiveLock** | Blocks reads/writes on `users` during rewrite | **Full table rewrite** |
| **DEFAULT value population** | 50M rows × `false` written to new column | Minutes to hours |
| **NOT NULL enforcement** | Table scan to validate (or trust the default) | Additional time |

At 200 writes/sec, you'll accumulate a massive backlog or hit statement timeouts. No downtime budget = unacceptable.

---

## Root Cause: PostgreSQL Version Behavior

| Version | Behavior for `ADD COLUMN DEFAULT NOT NULL` |
|---------|-------------------------------------------|
| **< 11** | Full table rewrite, lock until completion |
| **≥ 11** | Metadata-only default for **nullable** columns; still rewrites for `NOT NULL` |

Your `NOT NULL` forces a rewrite even on modern PostgreSQL because the constraint requires verifying no nulls exist (or trusting the default, which still needs application).

---

## Safe Alternative: Multi-Step Migration

```sql
-- Step 1: Add nullable column (metadata-only, ~instant in PG11+)
ALTER TABLE users ADD COLUMN email_verified BOOLEAN DEFAULT false;

-- Step 2: Backfill in batches (run from application or script)
-- Repeat until 0 rows affected:
UPDATE users 
SET email_verified = false 
WHERE id BETWEEN $1 AND $2 
  AND email_verified IS NULL;

-- Step 3: Add NOT NULL when backfill complete (fast: validates catalog only)
ALTER TABLE users ALTER COLUMN email_verified SET NOT NULL;

-- Step 4: Clean up default if you want per-row control
ALTER TABLE users ALTER COLUMN email_verified DROP DEFAULT;
```

**Lock durations:** Step 1 = milliseconds; Step 3 = milliseconds. Step 2 = no lock.

---

## If You Must Do It in One Statement

| Option | Trade-off |
|--------|-----------|
| `pg_repack` / `pg_squeeze` | Requires 2× disk, complex, but online |
| Logical replication to new table | Migration complexity, brief cutover |
| Accept `NULL` semantics | Use `COALESCE(email_verified, false)` in app; add `CHECK` later |

---

## Critical Missing Context

- **PostgreSQL version?** (determines if any metadata optimization exists)
- **Is `email_verified` queried by index?** (affects whether you need `DEFAULT` in index)
- **Can you tolerate brief `NULL` in app logic?** (enables the safe path)

Without PG11+, **no safe single-statement path exists** for this constraint combination at your scale.