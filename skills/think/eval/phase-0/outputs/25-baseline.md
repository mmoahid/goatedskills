## Initial Assessment: Solid Foundation with Hidden Failure Modes

This design has sensible primitives—follow-the-sun reduces night disruption, paired coverage adds redundancy—but several structural assumptions will strain under scale or load changes.

---

## Degradation Vectors

### 1. **The 12-Person Math is Tighter Than It Appears**

| Configuration | Reality |
|-------------|---------|
| 3 zones × 2 roles = 6 people "on" per week | 6 remaining for coverage, PTO, training |
| ~4.3 weeks/person/quarter in primary rotation | No buffer for attrition, onboarding, or sustained incidents |

**Growth scenario**: At 18 people, you might expand to 4 zones or add tertiary roles—but the original 3-zone split becomes arbitrary. At 24, you face a **re-architecture decision** the design doesn't anticipate.

**Page volume scenario**: High-volume weeks don't just exhaust the on-call pair; they consume the *next* week's secondary, who gets pulled into handoff context and post-incident work.

---

### 2. **Follow-the-Sun Assumes Geographic Load Symmetry**

The model works if:
- Traffic/user base distributes evenly across zones
- Services have no global blast radius

**What breaks**: A single-region outage pages the *local* shift while the other two sleep through it—then all three shifts wake up for the postmortem and remediation debt. The "sun" metaphor breaks when incidents have **temporal tails** that cross zone boundaries.

---

### 3. **30-Minute Escalation is a Static Threshold in a Dynamic System**

| Context | 30 minutes is... |
|--------|------------------|
| Cascading failure at 2am local | Too long for user impact, too short for coherent debugging |
| Low-priority alert during handoff | Arbitrarily rushed, creating manager noise |
| Repeat offender alert | Never adjusted despite known runbook gaps |

This threshold **doesn't learn**. As page volume increases, the EM becomes a human circuit breaker—then a bottleneck, then a single point of failure.

---

### 4. **Primary/Secondary Decays Without Explicit Contract**

The design implies:
- Secondary shadows actively
- Primary can delegate

**Without enforcement**: Secondary drifts to "backup if primary is unreachable" (reactive) rather than "parallel responder" (proactive). Under growth, new hires land in secondary for quarters without building primary muscle. The pair becomes **1.2 engineers, not 2**.

---

## Likely Failure Sequences

```
High page volume
        ↓
Secondary pulled into active response
        ↓
No true "off" state for either role
        ↓
Fatigue → slower acknowledgment → 30-min escalation fires more
        ↓
EM becomes de facto incident commander for routine pages
        ↓
EM has no capacity for systemic fixes → alert quality degrades
        ↓
[loop]
```

```
Team growth to 20+
        ↓
Preserve 3 zones? (8-person shifts, dilutes expertise)
Add 4th zone? (rebuilds handoff protocols, coverage gaps)
        ↓
Either way: rotation frequency drops, per-person context rots
```

---

## What's Missing (and Would Stabilize)

| Gap | Intervention |
|-----|-----------|
| No **tiered severity** with differentiated response | P1: immediate both roles; P3: async primary, secondary optional |
| No **error budget or paging budget** linked to rotation load | Cap pages/week; auto-escalate to *team* if exceeded, not just manager |
| No **rotation in the escalation path itself** | EM-only becomes EM→staff engineer→incident commander rotation |
| No **secondary graduation criteria** | Require N secondaries with documented co-response before primary eligibility |

---

## Verdict

This design is **durable for steady-state, low-growth, geographically balanced operations**. It degrades predictably along three axes: **scale** (headcount breaks the 3-zone model), **load** (page volume collapses the primary/secondary distinction), and **complexity** (cross-zone incidents and threshold rigidity expose static assumptions). The 30-minute escalation and paired roles are comfort blankets that mask accumulating operational debt rather than surfacing it for systematic repair.