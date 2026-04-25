I'll execute this pipeline step by step, passing context forward.

---

## STEP 1: five-whys — Root-cause iteration

**Starting problem:** "Postgres scaling is getting hard"

| Why? | Answer | Deeper question |
|------|--------|---------------|
| 1. Why is scaling hard? | Queries are slow under load | Is it the database or the queries? |
| 2. Why are queries slow? | Complex analytics JOINs on live user tables | Why run analytics on OLTP store? |
| 3. Why run analytics on OLTP? | No data warehouse / ETL pipeline exists | Is this a tooling gap or priority gap? |
| 4. Why no ETL/warehouse? | Team bandwidth went to feature delivery; "we'll fix later" | Is the real constraint team structure? |
| 5. Why perpetually deferred? | Analytics treated as secondary; no SLO owned by any team | **Root cause: Organizational pattern, not technical limit** |

**Emerging insight:** Postgres may be perfectly adequate for 8M users with 90% reads. The "scaling pain" is likely **analytics workload co-located with OLTP**, amplified by missing data infrastructure and no ownership for query patterns.

**Root cause candidates ranked:**
1. **Query patterns** (analytics on OLTP) — most likely
2. **Schema** (over-normalized for analytics, under-indexed for reads?)
3. **Infra** (connection limits, single-primary write bottleneck?)
4. **Team skill** (missing operational expertise: read replicas, partitioning, connection pooling)

---

## STEP 2: red-team-analysis — Adversarial review

*Context from Step 1: Real problem is likely analytics-on-OLTP + missing data infrastructure, not Postgres intrinsic limits.*

**DynamoDB failure modes your team likely hasn't modeled:**

| Category | Failure Mode | Why It's Invisible Now |
|----------|-----------|----------------------|
| **Query model mismatch** | Complex relational analytics become **application-layer JOINs** with N+1 scans, or impossible | Your analytics queries use 3-5 table JOINs; DynamoDB requires single-table design or GSIs that explode write amplification |
| **Hot partition / throttling** | 90% reads sounds safe, but **analytics access patterns create skew** (power users, recent data concentration) | "90% reads" assumes uniform distribution; DynamoDB punishes access pattern skew with hard throttles |
| **GSI backfill hell** | Adding analytics access pattern later requires **new GSI = full table scan + 2x write cost forever** | Postgres index creation is painful but bounded; DynamoDB GSI changes are architectural events |
| **Cost cliff at scale** | On-demand pricing for 8M users with analytics scanning; **RCU/WCU provisioning is a new operational skill** | Current pain is latency, not cost; DynamoDB can silently 10x your bill with scan-heavy analytics |
| **Eventual consistency traps** | Analytics requiring cross-item consistency fail; **strongly consistent reads cost 2x, don't work on GSIs** | Your "complex relational queries" likely assume read-after-write; DynamoDB defaults to stale data |
| **Backup/restore asymmetry** | Point-in-time recovery exists but **cross-table transactional integrity is limited to 25 items** | Postgres backups restore relational integrity; DynamoDB requires application-layer reconciliation |
| **The "just add Athena" trap** | Team eventually bolts on **DynamoDB → S3 → Athena/Glue for analytics**, recreating the data pipeline they avoided building | This is the predicted end-state; you've migrated databases but still need the ETL infrastructure |

**Critical red-team insight:** DynamoDB doesn't solve "analytics on OLTP." It **makes the problem invisible until production, then forces a more expensive bifurcated architecture** (DynamoDB for OLTP, something else for analytics).

---

## STEP 3: ecc-council — 4-voice council

*Context from Steps 1-2: Root cause is organizational (analytics on OLTP, missing data infra). DynamoDB introduces severe query model mismatch and hidden cost/complexity for analytics.*

### Voice 1: The Skeptic (Why this fails)

> "You're solving the wrong problem with the wrong tool. Postgres with 8M users and 90% reads is not a scaling crisis—it's a workload isolation problem. DynamoDB will make your analytics queries **impossible without architectural contortions**, and your team will spend 6-12 months learning single-table design only to discover they need Athena anyway. The 'Postgres is hard' narrative is a distraction from building proper data infrastructure."

### Voice 2: The Pragmatist (What actually works)

> "Keep Postgres for user data. Add read replicas for the 90% read load—trivial with 8M rows. Spend the migration effort on: (1) CDC (Debezium) to a data warehouse (BigQuery/Snowflake/ClickHouse), (2) move analytics queries there, (3) add pgBouncer for connection pooling if that's the actual bottleneck. This solves the real problem with known tools and preserves relational semantics where they matter."

### Voice 3: The Cautious Optimist (When DynamoDB could fit)

> "DynamoDB makes sense **only if** you can definitively answer: your access patterns are truly key-value or simple query, your analytics can be fully decoupled to a separate system, and you have operational expertise for capacity planning. Even then, you'd likely want **DynamoDB for a narrow use case**, not your main user store. The 'main user-data store' scope is the warning flag."

### Voice 4: The Systems Thinker (Second-order effects)

> "This migration signals organizational debt: no one owns data architecture, so infrastructure decisions are driven by surface-level pain. DynamoDB will create **new expertise silos** (NoSQL design, DAX caching, DMS for replication), further fragmenting the team. Meanwhile, the analytics users will build shadow Postgres instances or CSV exports. The system will route around the migration, increasing total complexity."

**Council consensus:** 3 of 4 voices reject the migration as framed; the optimist requires narrowing scope dramatically.

---

## FINAL SYNTHESIZED ANSWER

### What you're not seeing

**The "Postgres scaling" problem is almost certainly misdiagnosed.** With 8M users and 90% reads, Postgres is not the bottleneck—**co-located analytics workloads on your OLTP store** are. Your team lacks data infrastructure (warehouse, ETL, query ownership), and DynamoDB will not fix this; it will obscure it, then compound it.

### The hidden risks of your planned migration

| Your assumption | The reality |
|---------------|-------------|
| "DynamoDB scales better" | It scales *differently*—for simple access patterns. Complex analytics become application-layer problems or require entirely separate systems. |
| "Reads are cheap at 90%" | DynamoDB charges per access unit; analytics scans are catastrophically expensive. Hot partitions from data skew will throttle you unpredictably. |
| "We'll figure out analytics after" | This is the predicted path: DynamoDB → DMS → S3 → Athena/Glue, recreating the data pipeline you avoided—with more moving parts and higher total cost. |
| "One database to rule them all" | You're heading toward *two* databases (DynamoDB + analytics store) with a harder operational boundary than Postgres→read replica→warehouse. |

### What to do instead

1. **Verify the actual bottleneck** — Is it connection limits? (Add pgBouncer). Query latency? (Analyze `pg_stat_statements`). Lock contention? (Check for long-running analytics queries holding locks).

2. **Separate OLTP and analytics immediately** — Read replicas for read scaling; Debezium/CDC to ClickHouse/BigQuery/Snowflake for analytics. This is days of work, not months.

3. **If you still want DynamoDB** — Scope it narrowly: specific high-write, simple-access-pattern microservice, not your main user store. Validate with a dark launch on non-critical data.

4. **Address the organizational root cause** — Assign ownership for query patterns and data SLOs. The recurring "we'll fix data infrastructure later" is the actual scaling limit.

**Bottom line:** You're proposing to change your database engine because your data architecture is immature. The migration will consume 6-12 months, leave you with harder analytics problems, and delay the actual fix—workload separation—which you could start this week on Postgres.