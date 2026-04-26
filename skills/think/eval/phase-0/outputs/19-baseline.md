# Postmortem: Payment Gateway 500s Due to Redis Memory Exhaustion

**Incident ID:** PAY-2024-001  
**Date:** [Date]  
**Duration:** 4 hours  
**Severity:** SEV-1 (Revenue-critical)  
**Reporter:** [Team/Name]

---

## Executive Summary

Our payment gateway returned HTTP 500 errors for **4 hours**, causing **~$280,000 in failed transactions** (estimated lost revenue, not including downstream customer churn). The root cause was a Redis cluster node exhausting memory due to an **unbounded session cache** that grew without TTL or eviction limits. No alerting existed for Redis memory utilization, delaying detection until customer complaints and transaction monitoring surfaced the issue.

---

## Timeline (All Times UTC)

| Time | Event |
|------|-------|
| T+0:00 | Redis node memory usage crosses 90%; no alert fires |
| T+1:30 | Memory at 100%; OOM killer begins evicting keys unpredictably |
| T+2:00 | Payment sessions start failing; `500 Internal Server Error` rates climb |
| T+2:45 | Customer success reports merchant complaints |
| T+3:00 | On-call engineer paged via transaction volume anomaly (not Redis) |
| T+3:30 | Redis memory identified as root cause |
| T+3:45 | Emergency cache flush + node restart |
| T+4:00 | Service fully recovered; transactions processing normally |

---

## Root Cause Analysis

### The Failure Chain

```
Unbounded session cache
        ↓
   No TTL on keys
        ↓
   Memory grows linearly with session volume
        ↓
   No memory alerting → silent saturation
        ↓
   OOM → Redis evicts arbitrary keys (including critical payment state)
        ↓
   Payment handler: session lookup fails → unhandled exception → 500
```

### Why the Session Cache Was Unbounded

| Design Flaw | Intent vs. Reality |
|-------------|------------------|
| Keys written with `SET` but no `EX` / `PX` | Assumed sessions would be explicitly deleted on completion |
| No `maxmemory-policy` configured | Default `noeviction` on some nodes; others used `allkeys-lru` unpredictably |
| Cache treated as temporary, implemented as durable | Engineering debt from rapid feature shipping |

### Detection Gap

- **Missing:** Redis memory utilization alerts, memory fragmentation ratio, eviction rate
- **Present but delayed:** Transaction success rate SLO alert (fired at 25% failure rate, ~2 hours in)

---

## Impact

| Metric | Value |
|--------|-------|
| Failed transactions | ~$280,000 attempted value |
| Estimated immediate revenue loss | ~$280,000 (100% failure during window) |
| Merchant accounts affected | [X] |
| Customer support tickets | [Y] |
| Engineering time to resolve | 4 hours detection + 1 hour recovery |

---

## Corrective Actions

### Immediate (Completed)

| Action | Owner | Status |
|--------|-------|--------|
| Added TTL (24h) to all new session keys | Payments team | ✅ Done |
| Flushed unbounded cache; restarted node | SRE | ✅ Done |
| Configured `maxmemory-policy volatile-lru` with 80% threshold | SRE | ✅ Done |

### Short-term (This Sprint)

| Action | Owner | Due |
|--------|-------|-----|
| PagerDuty alert: Redis memory > 75% for 5 min | SRE | [Date] |
| PagerDuty alert: Redis eviction rate > 0 | SRE | [Date] |
| Audit all Redis usage for missing TTLs | Platform | [Date] |
| Add circuit breaker: fail open to degraded payment flow (not 500) on cache miss | Payments | [Date] |

### Medium-term (Next Quarter)

| Action | Owner | Due |
|--------|-------|-----|
| Implement cache key schema with mandatory TTL enforcement (lint + runtime) | Platform | [Date] |
| Redis memory dashboards in primary on-call runbook | SRE | [Date] |
| Chaos test: Redis node failure / memory pressure simulation | SRE | [Date] |
| Review: should session state live in Redis vs. persistent store? | Architecture | [Date] |

---

## Lessons Learned

1. **Silent failures are the worst failures.** Redis was the dependency; transaction volume was the symptom. Alert on the dependency.
2. **Unbounded growth is a time bomb.** Every cache needs a bounded eviction strategy—preferably TTL + size limits + policy.
3. **500s on payment are never acceptable.** A cache miss should degrade gracefully (e.g., re-authenticate, slower path) not hard-fail.

---

## Questions? Contact

- **Incident lead:** [Name]
- **SRE on-call:** [PagerDuty rotation]
- **Postmortem review:** [Date + Calendar link]