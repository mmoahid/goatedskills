I'll apply the **ecc-blueprint** pattern: decomposing this migration into a step-by-step plan with explicit dependencies.

---

## ECC-Blueprint Analysis

### Step 0: Foundation & Discovery (Weeks 1-4)
**Goal:** Map the monolith before touching it.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 0.1 Runtime dependency analysis | Service boundary candidates | None |
| 0.2 Event storming workshop (14 engineers) | Domain events, aggregates, bounded contexts | 0.1 |
| 0.3 Identify write-heavy vs. read-heavy paths | CQRS applicability map | 0.2 |
| 0.4 Catalog external integrations (payments, push, email) | Extraction priority list | 0.1 |

**Key constraint:** 3 deploys/week means deployment pipeline is *not* the bottleneck—organizational coupling is.

---

### Step 1: Strangler Fig Infrastructure (Weeks 3-8)
**Goal:** Enable incremental extraction without big-bang.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 1.1 Deploy event bus (Kafka/Redis Streams/RabbitMQ) | Async messaging backbone | 0.2 (need domain events to design topics) |
| 1.2 Implement API gateway / reverse proxy | Request routing layer | None (parallel to 1.1) |
| 1.3 Add outbox pattern to monolith | Guaranteed event publishing | 1.1 |
| 1.4 Establish schema registry (Avro/Protobuf) | Contract evolution discipline | 1.1 |

**Decision:** Kafka over RabbitMQ—200K DAU with growth, needs log-based replay for new services.

---

### Step 2: First Extraction—Low-Risk, High-Value (Weeks 6-14)
**Goal:** Prove pattern; build team confidence.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 2.1 Extract notification service (email/push/SMS) | Standalone deployable | 1.1–1.4, 0.4 |
| 2.2 Migrate notification triggers to async events | Monolith emits `NotificationRequested` | 2.1 |
| 2.3 Run shadow mode: dual-write + compare | Validation of event semantics | 2.2 |
| 2.4 Cut over with kill switch | Independent service in production | 2.3 |

**Why notifications first:** Stateless, user-visible failure is tolerable (retryable), no complex data ownership.

---

### Step 3: Data Ownership Decoupling (Weeks 12-24)
**Goal:** Break the monolith's database coupling.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 3.1 Identify "entity services" (User, Order, Content) | Service ownership map | 0.2 |
| 3.2 Implement change data capture (Debezium) | Monolith DB changes → events | 1.1 |
| 3.3 Extract read models to dedicated DBs per service | CQRS read path separation | 3.2 |
| 3.4 Migrate writes for User service | User owns its data | 3.1, 3.2 |

**Critical path:** CDC must precede any write extraction—prevents dual-write inconsistency.

---

### Step 4: Core Domain Extraction (Weeks 20-40)
**Goal:** Extract business complexity; monolith shrinks.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 4.1 Extract payment processing | PCI scope reduction | 3.4 (needs user context) |
| 4.2 Extract order/transaction orchestration | Saga pattern implementation | 4.1, 3.4 |
| 4.3 Extract content/recommendation engine | ML pipeline independence | 3.3 |
| 4.4 Monolith reduced to API composition layer | "Thin monolith" | 4.1–4.3 |

**Saga choice:** Orchestration over choreography for payments—200K DAU needs explicit failure visibility.

---

### Step 5: Organizational & Operational Maturity (Weeks 30-52)
**Goal:** 14 engineers can own 8-10 services sustainably.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 5.1 Define service ownership (2-3 engineers/service) | On-call rotations, runbooks | 4.4 |
| 5.2 Standardize observability (distributed tracing, SLOs) | Per-service dashboards | 1.1 onward |
| 5.3 Implement contract testing (Pact) | Consumer-driven confidence | 1.4 |
| 5.4 Deploy pipeline per service (from 3/week → on-demand) | Team autonomy | 5.1 |

---

### Step 6: Monolith Decommission (Weeks 48-60)
**Goal:** Zero monolith traffic.

| Action | Output | Dependencies |
|--------|--------|--------------|
| 6.1 Strangle remaining routes via gateway | All traffic through services | 4.4 |
| 6.2 Archive monolith data to cold storage | Compliance retention | 6.1 |
| 6.3 Decommission monolith infrastructure | Cost reduction | 6.2 |

---

## Dependency Graph Summary

```
0. Discovery → 1. Infrastructure ─┬→ 2. First Extraction
                                  ├→ 3. Data Decoupling ─┬→ 4. Core Extraction → 6. Decommission
                                  │                      └→ 5. Ops Maturity ────┘
                                  └→ 5. Ops Maturity (observability baseline)
```

---

## Resource Allocation (14 Engineers)

| Phase | Split | Rationale |
|-------|-------|-----------|
| 0-2 | 4 platform, 6 feature, 4 monolith maintenance | Platform builds runway |
| 3-4 | 3 platform, 8 feature (2 per extraction pod), 3 maintenance | Parallel extraction streams |
| 5-6 | 2 platform/SRE, 10 feature (service ownership), 2 maintenance | Embed ops in teams |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Event schema drift | Schema registry + backward compatibility enforcement |
| Distributed transaction failure | Saga + dead letter queues + manual reconciliation UI |
| Team cognitive overload | Extract 1 service/month max; maintain 3-month runway |
| Performance regression | Shadow mode + latency SLOs per event path |

---

## Final Answer

**Migration Plan for Django Monolith → Event-Driven Microservices**

Execute over **12–15 months** in six sequential phases with explicit dependencies:

1. **Foundation (Weeks 1–4):** Map domains via event storming; catalog integrations.
2. **Infrastructure (Weeks 3–8):** Deploy Kafka, API gateway, outbox pattern, schema registry—*enables all extraction*.
3. **First Extraction (Weeks 6–14):** Notifications service first—proves the pattern with low blast radius.
4. **Data Decoupling (Weeks 12–24):** Implement CDC (Debezium); separate read models; transfer User service write ownership.
5. **Core Extraction (Weeks 20–40):** Payments → Order orchestration → Content engine; monolith becomes thin composition layer.
6. **Operationalization & Decommission (Weeks 30–60):** Service ownership assignments, per-service deploy pipelines, distributed tracing, then full monolith retirement.

**Key dependency chain:** Infrastructure must precede extraction; CDC must precede write ownership transfer; first extraction success gates parallel extraction streams.

**Team structure evolution:** Start with platform/feature split; shift to 2–3 engineer service ownership pods by month 6; target 8–10 services with on-call rotations by completion.