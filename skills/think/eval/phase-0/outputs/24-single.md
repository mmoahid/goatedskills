I'll apply red-team-analysis: adopting the mindset of an adversary trying to break this migration plan by finding hidden gaps, unstated assumptions, and failure modes the proponent hasn't considered.

---

## RED-TEAM ANALYSIS: Postgres → DynamoDB Migration

### Attack Surface 1: The Stated Reason vs. Actual Problem
**Gap identified:** "Postgres scaling is hard" is a symptom diagnosis, not root cause.

| What they're assuming | What attacker sees |
|----------------------|-------------------|
| DynamoDB "scales automatically" | 8M users with 90% reads is trivially scalable in Postgres with read replicas; likely problem is *query patterns* or *operational expertise*, not Postgres itself |
| "Scaling" = throughput scaling | Ignoring scaling of *complexity*—DynamoDB doesn't scale complex analytics workloads, it eliminates them |

**Exploit:** If reads are the pain point, a read replica or connection pooling (PgBouncer) solves this at 1/10th the migration cost. The "hardness" may be team skill gap masquerading as technology limitation.

---

### Attack Surface 2: The 90% Reads / 10% Writes Asymmetry
**Gap identified:** DynamoDB pricing model weaponizes this ratio *against* you.

- DynamoDB charges per read request unit (RCU)
- Complex relational queries that JOIN across tables become *application-side* operations = multiple round trips = multiplied RCU consumption
- Your "90% reads" likely decomposes into hundreds of relational queries that DynamoDB will charge for individually

**Exploit:** That 90% figure is workload-weighted, not cost-weighted. A single analytics query touching 6 tables becomes 6+ DynamoDB operations plus application logic. Cost explosion vector.

---

### Attack Surface 3: "Complex relational queries for analytics"
**Gap identified:** This is stated as a requirement but DynamoDB is architecturally incapable of satisfying it.

| Requirement | DynamoDB capability |
|------------|---------------------|
| JOINs | None. Full stop. |
| Aggregations (GROUP BY, window functions) | None native; requires DynamoDB Streams → Lambda → separate store |
| Ad-hoc analytical queries | Requires parallel scan (expensive, slow) or duplicate to S3/Glue/Athena |
| Consistent analytics on fresh data | Eventual consistency by design; strong consistency doubles read cost |

**Exploit:** You're not migrating a database; you're rebuilding an analytics pipeline. The "main user-data store" and "analytics" functions will bifurcate—have you budgeted for the *system* you're actually building?

---

### Attack Surface 4: The Single-Table Design Trap
**Gap identified:** DynamoDB performance requires denormalization that contradicts analytics needs.

- Optimal DynamoDB: single-table, access-pattern-driven, write-time heavy denormalization
- Optimal analytics: normalized, query-flexible, read-time computation

**Exploit:** You'll either (a) build a DynamoDB schema that serves user lookups well but makes analytics impossible, or (b) build for analytics and get DynamoDB's worst performance characteristics. The "main store" use case will dominate, orphaning analytics to a secondary system you'll need to build anyway.

---

### Attack Surface 5: Operational False Dichotomy
**Gap identified:** "Postgres scaling is hard" vs. "DynamoDB is managed" ignores DynamoDB's own operational cliffs.

| Postgres scaling challenge | DynamoDB equivalent |
|---------------------------|---------------------|
| Connection limits | Hot partition throttling (harder to diagnose, no direct fix) |
| Read replica lag | Eventual consistency by design; no "fix" available |
| Query optimization | Access pattern misdesign = full data migration to fix |
| Vacuum/autovacuum | No equivalent, but: TTL is coarse, on-demand backup/restore is $$$ |

**Exploit:** DynamoDB offloads *some* ops but introduces *different* failure modes with fewer tuning levers. Hot partitions require application-level fixes; in Postgres, you'd add an index.

---

### Attack Surface 6: Migration Risk Asymmetry
**Gap identified:** No rollback path once committed.

- Postgres → DynamoDB: one-way data transformation (loss of relational constraints, denormalization)
- DynamoDB → Postgres: theoretically possible, practically a full re-architecture
- Dual-write period: highest risk, least tested, most likely to corrupt 8M user records

**Exploit:** The decision has optionality asymmetry. If DynamoDB fails, you're rebuilding from a degraded state. Have you validated you can even *extract* your data in relational form post-migration?

---

### Attack Surface 7: Team Capability Assumption
**Gap identified:** DynamoDB expertise is *scarcer* and *more specialized* than Postgres.

- Postgres: SQL is universal, debugging tools mature, stack overflow answers abundant
- DynamoDB: single-table design is tribal knowledge, CloudWatch metrics are opaque, partition behavior is non-intuitive

**Exploit:** If "Postgres scaling is hard" reflects team capacity, DynamoDB will be *harder* for the actual problems you'll face. The migration may be motivated by resume-driven development or vendor marketing, not technical fit.

---

## FINAL ANSWER

What you're not seeing:

**You're solving the wrong problem with the wrong tool, and the real costs are hidden in architectural bifurcation.**

Your actual situation: 8M users is not large for Postgres; your "scaling" pain is likely operational (connection management, replica lag visibility) or query-pattern fixable. Your 90% read workload is *ideal* for read replicas, not a DynamoDB migration. Most critically, **"complex relational analytics" and "DynamoDB" are mutually exclusive**—you'll end up running a second system (Athena, Redshift, or back to Postgres) for analytics, making this not a migration but a *complexification*.

**What to actually do:** 
- Attack the real constraint: benchmark if read replicas + connection pooling solve your scaling
- If analytics queries hurt OLTP performance, separate with logical replication to a read-only analytics Postgres or columnar store (ClickHouse, BigQuery)
- Only consider DynamoDB if your *user-data access patterns* are truly simple key-value with zero relational needs—and even then, evaluate the total system cost including the analytics pipeline you'll need to build alongside it

The migration as framed burns credibility and budget to arrive at a strictly worse architecture for your stated requirements.