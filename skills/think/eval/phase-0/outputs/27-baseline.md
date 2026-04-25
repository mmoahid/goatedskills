# Migration Plan: Django Monolith → Event-Driven Microservices

## Executive Summary

**Target state:** Strangler Fig pattern with async event backbone, preserving Django where it works, extracting where it doesn't.

**Timeline:** 18-24 months to full decomposition; meaningful decoupling in 6 months.

---

## Phase 0: Foundation (Months 1-2)

### Team Structure (14 engineers → 3 streams)

| Stream | Size | Focus |
|--------|------|-------|
| Platform | 3 | Event infrastructure, observability, deployment |
| Extraction | 8 | Domain decomposition, service extraction |
| Sustaining | 3 | Monolith maintenance, incident response |

Rotate 1 engineer/month to prevent knowledge silos.

### Technical Prerequisites

```python
# Immediate monolith changes (no new infra needed)

# 1. Introduce outbox pattern for all writes
class Order(models.Model):
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        OutboxEvent.objects.create(
            aggregate_type='order',
            aggregate_id=self.id,
            event_type='order_created',
            payload={...},
            # committed in same transaction
        )

# 2. Async worker polls outbox, publishes to Kafka
```

**Infra to deploy:**
- Kafka (or AWS MSK / Confluent Cloud—managed to conserve team bandwidth)
- Schema Registry (Avro/Protobuf)
- Dead letter queues from day one

---

## Phase 1: Event Backbone + First Slice (Months 3-6)

### Domain Decomposition

Use **event storming** with domain experts. Likely boundaries for consumer app:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Identity      │────→│   Core Domain   │←────│   Engagement    │
│  (auth, profiles│     │ (orders, payments│     │ (notifications, │
│   KYC)          │     │   inventory)     │     │   recommendations│
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 ↓
                         ┌─────────────────┐
                         │  Event Bus      │
                         │  (Kafka)        │
                         └─────────────────┘
```

### First Extraction: Notifications (low risk, clear boundary)

**Why first:** High write volume, tolerable latency, no strong consistency needs.

```
Django monolith          New Service (Python/FastAPI or Go)
     │                            │
     │── OrderEvent ─────────────→│
     │   (Kafka)                  │── Process
     │                            │── Send push/email/SMS
     │←── DeliveryAck ────────────│   (idempotent, at-least-once)
```

**Critical rule:** Monolith remains source of truth for `orders` table. New service owns `notification_preferences` and `delivery_state`.

### Deployment Safety

| Guardrail | Implementation |
|-----------|---------------|
| Shadow mode | Run new service, discard side effects, compare outputs |
| Feature flags | LaunchDarkly or Unleash; instant rollback |
| Dual write period | Write to both old and new paths, read from old |

---

## Phase 2: Core Domain Extraction (Months 7-14)

### Extract Payments (strong consistency needs → Saga pattern)

```python
# Orchestration saga in new Payment Service

class PaymentSaga:
    def execute(self, order_id, amount):
        # Step 1: Reserve funds
        yield ReserveFunds(amount)
        
        # Step 2: Confirm order (compensatable)
        yield ConfirmOrder(order_id)
        
        # Step 3: Capture funds (pivot: can't compensate after)
        yield CaptureFunds()
        
        # Step 4: Fulfill
        yield InitiateFulfillment(order_id)
```

**Compensation on failure:** ReleaseFunds, CancelOrder

### Extract Inventory (event sourcing candidate)

High contention on hot SKUs? Consider **CQRS + event sourcing**:

```
Command Side          Event Store           Query Side
─────────────        ─────────────         ──────────
ReserveItem    →→→   InventoryEvents  →→→  AvailableStock (materialized view)
                     (Kafka topic)
```

### Monolith Shrinking Strategy

Track lines of code per domain:

```
Month 3:  80K LOC (100% monolith)
Month 6:  75K LOC (notifications extracted)
Month 12: 55K LOC (payments, inventory extracted)
Month 18: 30K LOC (core commerce remains)
Month 24: 15K LOC (or full retirement)
```

---

## Phase 3: Operational Maturity (Months 15-18)

### Observability Stack

| Layer | Tool | Purpose |
|-------|------|---------|
| Traces | OpenTelemetry + Jaeger/Tempo | Request flow across services |
| Metrics | Prometheus | SLIs, business KPIs |
| Logs | Structured (JSON) → Loki/ELK | Correlation via trace_id |
| Alerting | PagerDuty | SLO-based, not threshold-based |

**Distributed tracing in Django:**

```python
# Middleware: propagate trace context
class TracingMiddleware:
    def __call__(self, request):
        carrier = request.headers
        context = TraceContextTextMapPropagator().extract(carrier)
        
        with tracer.start_as_current_span(
            "django_request",
            context=context,
            kind=SpanKind.SERVER
        ):
            return self.get_response(request)
```

### Testing Strategy

```
Contract tests (Pact):    Consumer ↔ Provider (CI gate)
Integration tests:        Docker-compose with Kafka, real schemas
Chaos tests:              Kill services, verify graceful degradation
Load tests:               Mirror production traffic (weekend replay)
```

---

## Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| Distributed transactions | Saga + idempotency keys; avoid 2PC |
| Event schema evolution | Schema registry with compatibility modes |
| Team cognitive load | "You build it, you run it" + platform abstractions |
| Performance regression | Async path adds ~10-50ms; measure before/after |
| Data consistency | Eventual consistency acceptable? If not, keep synchronous call |

---

## Decision Log (recorded, not assumed)

| Decision | Rationale |
|----------|-----------|
| Kafka over RabbitMQ | Replay, retention, backpressure for 200K DAU growth |
| Keep Django for remaining monolith | Team expertise, working code, bounded rewrite |
| Python for new services (not Go/Rust) | Staffing reality; extract first, optimize language later |
| No Kubernetes initially | 14 engineers; ECS/Fargate or managed containers reduce ops load |

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Deployment frequency | 3/week → 20/week (per service) |
| Lead time for changes | Days → Hours |
| Change failure rate | <5% (maintain or improve) |
| Mean recovery time | <30 minutes (rollback via feature flag) |
| Engineering time on new features | 40% → 70% (reduce maintenance tax) |

---

## Immediate Next Steps (This Week)

1. **Schedule event storming** with product + engineering (2 days)
2. **Deploy Kafka** to staging; implement outbox pattern on one model
3. **Instrument** current monolith with OpenTelemetry baseline
4. **Define** first SLOs for notification delivery latency

The goal isn't microservices for their own sake—it's **team autonomy and safe, frequent deployments**. Extract where those benefits are clear; strangle where they're not.