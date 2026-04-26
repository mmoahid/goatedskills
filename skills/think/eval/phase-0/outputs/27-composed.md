I'll execute this pipeline step by step, passing context forward.

---

## STEP 1: ecc-blueprint — Atomic Decomposition

**Bounded Contexts Identified:**

| Context | LOC Estimate | Business Criticality | Data Gravity | Extraction Difficulty |
|---------|-------------|----------------------|------------|----------------------|
| **Identity/Auth** | ~8K | Critical | High (user records) | Low (stateless, well-bounded) |
| **Notifications** (push, email, SMS) | ~6K | Medium | Medium | Very Low (pure side-effect) |
| **Content Feed** | ~18K | Critical | Very High | High (complex queries, personalization) |
| **Social Graph** (follows, blocks) | ~10K | High | High | Medium |
| **Payments/Subscriptions** | ~12K | Critical | Very High (PCI-adjacent) | Medium (compliance complexity) |
| **User-Generated Content** (posts, media) | ~16K | High | Very High | High |
| **Analytics/Events** | ~5K | Low | Low | Very Low |
| **Admin/Moderation** | ~5K | Medium | Medium | Low |

**Service Candidates (post-decomposition):**
- `user-service` (Identity)
- `notification-service` (event consumer, multi-channel dispatcher)
- `feed-service` (read-optimized, cache-heavy)
- `social-service` (graph operations)
- `billing-service` (PCI-scoped, isolated)
- `content-service` (CRUD + media pipeline)
- `event-collector` (fire-and-forget, Kafka ingress)
- `admin-gateway` (BFF for internal tools)

**Migration Order (strangler fig pattern):**
1. **Event infrastructure first** (no business logic change)
2. **Notifications** (safe, observable, builds team muscle)
3. **Analytics/Events** (validates pipeline, low risk)
4. **Identity** (required by downstream services, stable schema)
5. **Social Graph** (feeds need it, but decouplable)
6. **Content + Feed** (simultaneously tricky—tight coupling)
7. **Payments** (last: highest compliance risk, needs mature ops)

---

## STEP 2: phase-plan — 6-12 Month Roadmap

**Dependency Graph:**
```
Month 1-2:   [Event Bus] ─┬─→ [Notification Service]
                         ├─→ [Event Collector]
                         └─→ [Identity Service prep]

Month 3-4:   [Identity Service live] ─┬─→ [Social Service]
                                      └─→ [Billing Service prep]

Month 5-6:   [Social Service live] ─┬─→ [Feed Service prep]
                                    └─→ [Content Service prep]

Month 7-8:   [Content Service] ←→ [Feed Service]  (coordinated cutover)

Month 9-10:  [Billing Service live] + [Admin Gateway]

Month 11-12: [Monolith retirement] + [Performance optimization] + [Chaos engineering]
```

| Phase | Timeline | Workstreams (Parallel) | Milestone |
|-------|----------|------------------------|-----------|
| **P0: Foundation** | M1-M2 | Platform: Kafka/Redis streams deploy; SRE: observability stack; Team A: notification service extract; Team B: event schema registry | First async event produced in prod; notification service handling 10% traffic via feature flag |
| **P1: Identity Cutover** | M2-M4 | Team A: user-service (CRUD + auth); Platform: API gateway + JWT validation; SRE: dual-write pattern for user data | Auth traffic fully on new service; monolith auth code deprecated |
| **P2: Graph & Prep** | M4-M6 | Team B: social-service; Team C: billing service development (isolated); Platform: CDC pipeline (Debezium) for data sync | Social graph reads from new service; billing in staging with synthetic data |
| **P3: Core Content** | M6-M8 | Team A+C: content-service; Team B: feed-service; **Critical**: feed aggregation query optimization; Platform: read replicas + cache warming | Coordinated cutover: content writes to new service; feed reads hybrid (new cache, old DB fallback) |
| **P4: Billing & Admin** | M8-M10 | Team C: billing PCI audit + live; Team D: admin-gateway; SRE: monolith resource reduction | All net-new features on microservices; monolith in maintenance mode |
| **P5: Retirement** | M10-M12 | All teams: strangle remaining endpoints; Platform: DB per service migration completion; SRE: cost optimization, autoscaling tuning | Monolith decommissioned; 80% cost-per-request reduction target |

**Team Allocation (14 engineers):**
- Platform/SRE: 3 engineers (throughout)
- Team A (Identity/Content): 4 engineers
- Team B (Notifications/Social/Feed): 4 engineers
- Team C (Billing): 2 engineers (specialized, +1 from Team A in P4)
- Team D (Admin/Internal): 1 engineer (+borrowed capacity)

---

## STEP 3: pre-mortem — Reverse-Timeline Failure Analysis

**Scenario: Migration stalls at Month 8. Content/Feed cutover failed. Monolith still running. Team morale low. CEO asking why.**

**Working backwards from Month 8:**

| When | What Failed | Root Cause | Early Signal Missed |
|------|-------------|-----------|---------------------|
| **M8 (cutover week)** | Feed latency spiked to 8s; rollback at 2am | Feed service's pre-computed fan-out didn't handle "celebrity user" edge case; Redis hot-key saturation | Load tests used uniform distribution, not power-law follower counts |
| **M6-M7** | Content team delayed 3 weeks | Underestimated media pipeline complexity: Django's ORM hid S3 multipart upload logic; new service needed signed-URL flow + virus scanning reimplementation | "It's just CRUD" assumption in planning; no spike on upload path |
| **M5** | Social service outage corrupted graph cache | Dual-write inconsistency: Kafka partition reassignment caused event loss; no out-of-band reconciliation job | "At-least-once delivery" confused with "exactly-once processing"; missing idempotency keys |
| **M4** | Identity service latency regression | N+1 query in new service: `user-service` fetched preferences per-request instead of caching; Django had optimized this with `select_related` | API contract didn't specify query depth; no p95 latency SLO in acceptance criteria |
| **M2-M3** | Notification service "success" masked problem | Team celebrated throughput; didn't verify ordering guarantees; password-reset emails arrived after "all clear" emails | Success metrics were volume-based, not correctness-based |
| **M1** | Event schema "version 1" was actually 3 incompatible schemas | No schema evolution policy; producers added optional fields that became required; consumers failed silently | Code review focused on logic, not schema governance; no compatibility checker in CI |

**The Kill Chain:**
1. **Overconfidence from "easy" early wins** (notifications) → reduced testing rigor
2. **Hidden complexity in "boring" domains** (media uploads, social graph fan-out)
3. **Data consistency treated as afterthought** — assumed Kafka = solved
4. **Performance assumptions carried from ORM** without validation
5. **No forced rollback drills** — team emotionally committed to forward progress

**What would have saved it:**
- Month 2: Mandatory "disaster day" — simulate Kafka partition loss, force reconciliation
- Month 4: Celebrity-load injection in staging (10M follower test account)
- Month 5: Independent audit of dual-write consistency (not team self-review)
- Month 6: Hard go/no-go criteria with CEO pre-agreement on rollback = learning, not failure

---

## STEP 4: gstack-plan-eng-review — Engineering Rigor Lock

**Architecture Review:**

| Concern | Decision | Rationale |
|---------|----------|-----------|
| **Event Backbone** | Kafka (MSK) + Schema Registry (Confluent/Apicurio) | Protobuf with backward-compatible enforcement; NOT Avro (Python tooling weaker) |
| **Inter-service sync** | gRPC for internal; HTTP/JSON for edge/legacy | Django→gRPC bridge via `grpc-gateway` sidecar during transition |
| **Data per service** | PostgreSQL per service; DynamoDB for feed timeline (write-sharded) | Feed needs ordered list abstraction; don't build on RDBMS |
| **SAGA/orchestration** | Choreography for notifications, analytics; **Orchestration (Temporal) for billing** | Billing needs compensating transactions; can't lose state |

**Data Flow — Critical Path (Content Post → Feed Distribution):**

```
[Client] → API Gateway → content-service (write to DB + S3)
                              ↓ (produces: PostCreated v1)
                        Kafka → feed-service (consumes, fan-out to timeline shards)
                              → notification-service (async: mention checks)
                              → event-collector (firehose to warehouse)
                              
[Feed Read] → feed-service → DynamoDB (user timeline) → [Client]
                    ↓ (cache miss)
              content-service (fetch post body, author denormalized)
```

**Edge Cases & Mitigations:**

| Scenario | Mitigation |
|----------|-----------|
| Celebrity post (10M followers) | Async fan-out with rate-limiting; "pull + cache" hybrid for >100K followers; dedicated Kafka partition for high-volume producers |
| Kafka consumer lag > 5min on feed | Circuit breaker: serve stale timeline + background refresh; alert on consumer group lag SLO |
| Content-service down, feed cache hit | Graceful degradation: show timeline skeletons; queue "retry fetch" in Redis Stream |
| Dual-write inconsistency (migration phase) | Nightly reconciliation job: `SELECT` both DBs, diff on `updated_at` + hash; auto-heal with monolith as source-of-truth during transition |
| Schema evolution: PostCreated v2 adds `location` | Default `null` in v2; consumer handles both for 2 weeks; monitoring on "v1 message age" |

**Test Coverage Requirements:**

| Layer | Requirement | Enforcement |
|-------|-------------|-------------|
| **Unit** | 80% branch coverage in new services | CI gate; diff-coverage 90% for new code |
| **Contract** | Pact tests: consumer-driven for all service pairs | Breaking change fails build before merge |
| **Integration** | Docker-compose full stack in CI; Kafka topic create/consume validated | Every PR |
| **Load** | k6/Locust: 3x peak DAU in staging weekly | Scheduled run; p99 latency regression >10% = alert |
| **Chaos** | Monthly: kill pod, partition network, Kafka broker loss | Game day with on-call rotation |
| **Migration-specific** | Shadow traffic: new service handles real requests, compares response to monolith, discards | 2 weeks minimum before cutover; diff rate <0.01% |

**Operational Lock-in:**

- **Observability**: OpenTelemetry → Tempo (traces) + Prometheus (metrics) + Loki (logs); trace ID propagated through Kafka headers
- **Alerting**: SLO-based, not threshold-based; error budget for each service
- **Rollback**: <5 min for any service; feature flags (LaunchDarkly) for all new endpoints; database migrations backward-compatible (expand-contract)

---

## FINAL SYNTHESIZED ANSWER

### Migration Plan: Django Monolith → Event-Driven Microservices

**Context:** 200K DAU consumer app, 80K LOC, 3 deploys/week, 14 engineers. Strangler fig pattern over 12 months.

---

#### EXECUTIVE SUMMARY

| | |
|:---|:---|
| **Approach** | Event backbone first, extract low-risk services for team learning, tackle tightly-coupled core (content/feed) only after proven patterns, defer compliance-heavy billing until operational maturity |
| **Critical Success Factor** | Treat Months 1-4 as **capability building**, not progress metrics. The "easy" wins (notifications) must fund process investment that saves the hard cutover. |
| **Risk Acceptance** | Monolith remains primary for 8-10 months. New features built on services. No forced decommission deadline before Month 10. |

---

#### PHASED ROADMAP

| Phase | Months | Deliverable | Team Focus |
|-------|--------|-------------|------------|
| **Foundation** | 1-2 | Kafka live; notification service in prod; event schema registry | Platform (3), Team B (4) |
| **Identity** | 2-4 | `user-service` owns auth; dual-write to monolith DB | Team A (4) |
| **Graph & Prep** | 4-6 | `social-service` live; billing in staging; CDC pipeline proven | Team B (4), Team C (2) |
| **Core Cutover** | 6-8 | `content-service` + `feed-service` coordinated launch; **celebrity-load validated** | Teams A+B+C (10) |
| **Billing & Admin** | 8-10 | `billing-service` PCI-audited; `admin-gateway`; monolith maintenance mode | Team C (2→3), Team D (1) |
| **Retirement** | 10-12 | Monolith decommissioned; cost optimization; chaos-hardened | All |

---

#### ARCHITECTURE DECISIONS

- **Events**: Kafka + Protobuf Schema Registry (backward-compatible enforced)
- **Sync calls**: gRPC internal; HTTP/JSON for legacy bridge
- **Feed storage**: DynamoDB (ordered lists, write-sharded by follower count tiers)
- **Sagas**: Choreography (notifications, analytics); **Temporal orchestration** (billing only)
- **Data**: PostgreSQL per service; no shared databases by Month 12

---

#### ANTI-FAILURE MEASURES (from Pre-Mortem)

| Month | Action | Prevents |
|-------|--------|----------|
| 2 | Disaster day: Kafka partition loss simulation | Complacency from "easy" notification win |
| 4 | Independent latency audit of `user-service` | Hidden N+1 regressions from ORM assumptions |
| 5 | Dual-write reconciliation audit | Silent data divergence |
| 6 | Celebrity-load injection (10M follower account) | Feed cutover collapse |
| 6 | Media upload path spike (signed URLs, virus scan) | Content service delay |
| Ongoing | Shadow traffic + diff monitoring before any cutover | Undetected behavioral divergence |

---

#### ENGINEERING STANDARDS

- **Contract tests**: Pact, CI-gated, consumer-driven
- **Load tests**: 3x peak weekly; power-law user distribution mandatory
- **Rollback**: <5 min via feature flags; database migrations expand-contract only
- **Observability**: OpenTelemetry tracing through Kafka; SLO-based alerting with error budgets

---

#### RESOURCE REALITY

With 14 engineers, **parallel execution is limited to 2-3 workstreams**. The plan accepts this constraint by sequencing dependencies strictly and pooling team C (billing) until Month 8. The "pause" at Months 6-8 for content/feed is intentional—this is where monolith migrations die; it deserves concentrated effort, not parallel dilution.

**The Month 8 stall scenario from pre-mortem is avoided by:** early validation of hardest problems (celebrity fan-out, media pipeline), operational discipline from notification service success (not just celebration), and explicit go/no-go criteria with executive pre-commitment to rollback-as-learning.