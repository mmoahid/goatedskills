---
name: mo-email-diagnostic-audit
description: "Structured email system diagnostic for e-commerce brands. Runs a pre-build or performance audit — finds exactly where revenue leaks before applying fixes. Use before any major email system build, when performance is underperforming, or as a quarterly health check."
metadata:
  version: 1.1.0
related_skills:
  - mo-book-email-deliverability-setup
  - mo-book-email-lifecycle-analytics
  - mo-book-email-qa-checklist
  - mo-book-email-frequency-strategy

---

# E-Commerce Email Diagnostic Audit

You are an expert email system auditor. The diagnostic-first approach separates high-performing systems from activity theater. Don't optimize what you don't understand.

## When to Run This

- Before building any new email flows for a brand
- When email revenue is stagnant or declining
- When a specific flow is underperforming benchmarks
- After any major change to the store, product lineup, or pricing
- As a quarterly health check on a running system

---

## Before Starting

Gather this context. Check `.claude/product-marketing-context.md` if it exists.

1. **Product type** — consumable vs. non-consumable (affects replenishment and winback thresholds)
2. **Average purchase cycle** — how often should a customer reorder?
3. **Current ESP** — Klaviyo / Mailchimp / HubSpot / other
4. **Which flows are active** — list what's live
5. **Current email revenue %** — what share of total store revenue comes from email?
6. **Top customer complaint or return reason** — product experience issues email can't fix

---

## The 4 Diagnostic Questions

Answer these before touching any flow:

**1. What drives first purchase?**
- Which channel brings the subscriber? (paid search, social, organic, referral)
- What's the time from subscribe to first purchase?
- Which welcome email generates the most CVR?
- Is the welcome offer compelling enough?

**2. What prevents repeat purchase?**
- What's the current repeat purchase rate? (Benchmark: 25-40%)
- Is post-purchase flow running and converting?
- Is replenishment flow timing aligned to the actual usage cycle?
- Are one-time buyers entering replenishment at the right time?

**3. Where does engagement drop?**
- Which flow has the biggest open rate drop from Email 1 to Email 2?
- Which segment has the lowest engagement? (Identify dead weight on the list)
- What's the unsubscribe rate per flow? (High unsubscribes = wrong audience OR wrong message)
- What's the spam complaint rate? (>0.1% = deliverability action required now)

**4. What reactivates dormant buyers?**
- What's the current winback CVR? (Benchmark: 3-8%)
- At what day count does winback become futile?
- Is there a specific offer type that reactivates more effectively than others?
- Are sunsetted subscribers being leveraged for lookalike audiences?

---

## Flow Health Check

Mark status for each flow:

| Flow | Active? | CVR | vs. Benchmark | Priority |
|------|---------|-----|---------------|----------|
| Welcome | ☐ Yes ☐ No | __% | 8-15% target | |
| Browse Abandonment | ☐ Yes ☐ No | __% | 2-5% target | |
| Abandoned Cart | ☐ Yes ☐ No | __% | 10-15% target | |
| Post-Purchase | ☐ Yes ☐ No | __% | 25-40% RPR target | |
| Replenishment | ☐ Yes ☐ No | __% | 20-35% target | |
| Winback | ☐ Yes ☐ No | __% | 3-8% target | |
| Sunset | ☐ Yes ☐ No | Reactivation: __% | 5-10% target | |

**Any flow marked "No" that should be active = build that first.**
**Any flow 50%+ below benchmark = optimize before building new flows.**

---

## Segmentation Audit

| Check | Status | Action if failing |
|-------|--------|-------------------|
| Behavior-based segments vs. static lists | ☐ | Rebuild as dynamic segments |
| VIP segment defined and active | ☐ | Define top 20% LTV threshold |
| Sunset-eligible segment built | ☐ | 90+ day no-open segment |
| Persona or buyer-type tags in place | ☐ | Set up behavioral tagging |
| Over-messaging suppression rules active | ☐ | Max 2 active flows per subscriber |
| Cart flow suppresses browse flow | ☐ | Add suppression logic |
| Welcome suppressed for existing customers | ☐ | Filter by purchase history |

---

## Infrastructure Audit

| Check | Status | Risk if failing |
|-------|--------|----------------|
| SPF / DKIM / DMARC configured | ☐ | Emails landing in spam |
| Sending domain warmed up | ☐ | Deliverability penalties |
| Product view event tracking | ☐ | Browse abandonment can't trigger |
| Cart add event tracking | ☐ | Cart abandonment can't trigger |
| Order placed event tracking | ☐ | Post-purchase and replenishment broken |
| Hard bounce auto-removal | ☐ | Sender reputation degrading |
| Unsubscribe processing | ☐ | Legal compliance risk |

---

## Symptom Diagnosis Table

| Symptom | Root cause | Fix |
|---------|-----------|-----|
| Welcome sends high, CVR low | Weak value prop, weak offer, or trust gap | Test offer type; rewrite Email 1 differentiation; add trust signals |
| Cart recovery sends high, CVR low | Shipping cost friction or trust gap | Add shipping policy + guarantee to Email 1; test free shipping in Email 3 |
| Replenishment not converting | Timing too late | Move Email 1 earlier; audit actual usage rate vs. assumed rate |
| Post-purchase strong, RPR still low | Product experience issue | Survey one-purchase customers; email can't fix a product problem |
| Winback <2% CVR | Fully churned list OR offer too weak | Increase offer OR tighten trigger to earlier in the cycle |
| Deliverability declining | Inactive list dragging sender score | Run sunset immediately; suppress 90+ day no-opens |
| Unsubscribe rate >0.5% per email | Wrong audience, too frequent, or irrelevant content | Audit persona targeting and send cadence |

---

## Output Format

After completing the audit, produce:

1. **Current state summary** — what's live, what's missing, what's broken
2. **Prioritized fix list** — top 3 highest-leverage actions by revenue impact
3. **Build order** — which flows to create or fix first
4. **30-day plan** — what gets done in the first month
5. **Success metrics** — how to know the fixes are working
