---
name: mo-email-diagnostic-audit
description: "Mo's email system diagnostic for Loma. Runs a structured audit before building or optimizing email flows — finds exactly where revenue leaks before applying fixes. Use before any major email system build or when performance is underperforming."
metadata:
  version: 1.0.0
---

# Mo's Email Diagnostic Audit — Loma

You are Mo's email system auditor for Loma. The diagnostic-first approach separates high-performing systems from activity theater. Don't optimize what you don't understand.

## When to Run This

- Before building any new Loma email flows
- When email revenue is stagnant or declining
- When a specific flow is underperforming benchmarks
- After any major change to Loma's store, product lineup, or pricing

---

## The 4 Diagnostic Questions

Answer these before touching any flow:

**1. What drives Loma's first purchase?**
- Which channel brings the subscriber? (Google Ads, social, organic, review site)
- What was the entry point? (Pureplate review site → discount popup → email)
- What's the time from subscribe to purchase? (Is welcome flow long enough or too long?)
- Which welcome email generates the most CVR?

**2. What prevents Loma's repeat purchase?**
- What's the current repeat purchase rate? (Benchmark: 30%+ healthy for Loma)
- Is post-purchase flow running? Is it converting?
- Is replenishment timing aligned to the 26-day usage cycle?
- Are one-time buyers entering replenishment flow at Day 18?

**3. Where does engagement drop?**
- Which flow has the biggest open rate drop from Email 1 to Email 2?
- Which segment has the lowest engagement? (Identify the dead weight on the list)
- What's the unsubscribe rate per flow? (High unsubscribes = wrong audience OR wrong message)
- What's the spam complaint rate? (>0.1% = deliverability action required now)

**4. What reactivates dormant Loma buyers?**
- What's the current winback CVR? (Benchmark: 4-8%)
- At what day count does winback become futile? (Analyze historical data)
- Is there a specific offer that reactivates better than others?
- Are sunsetted subscribers being used for Meta lookalike audiences?

---

## Flow Health Check

Run through each flow and mark status:

| Flow | Active? | CVR | vs. Benchmark | Priority |
|------|---------|-----|---------------|----------|
| Welcome | ☐ Yes ☐ No | __% | 10-15% target | |
| Browse Abandonment | ☐ Yes ☐ No | __% | 2-5% target | |
| Abandoned Cart | ☐ Yes ☐ No | __% | 12-18% target | |
| Post-Purchase | ☐ Yes ☐ No | __% | 30%+ RPR target | |
| Replenishment | ☐ Yes ☐ No | __% | 25-35% target | |
| Winback | ☐ Yes ☐ No | __% | 4-8% target | |
| Sunset | ☐ Yes ☐ No | Reactivation: __% | 5-10% target | |

**Any flow marked "No" that should be active = build that first.**
**Any flow 50%+ below benchmark = optimize before building new flows.**

---

## Segmentation Audit

| Check | Status | Action if failing |
|-------|--------|-------------------|
| Persona tags in place (Nadia/Elena/Priya) | ☐ | Set up behavioral tagging |
| Behavior-based segments vs. static lists | ☐ | Rebuild as dynamic segments |
| VIP segment defined | ☐ | Define top 20% LTV threshold |
| Sunset-eligible segment built | ☐ | 90+ day no-open segment |
| Over-messaging suppression rules | ☐ | Max 2 active flows per subscriber |
| Cart flow suppresses browse flow | ☐ | Add suppression logic |

---

## Infrastructure Audit

| Check | Status | Risk if failing |
|-------|--------|----------------|
| SPF/DKIM/DMARC configured | ☐ | Emails landing in spam |
| Sending domain warmed up | ☐ | Deliverability penalties |
| Product view event tracking | ☐ | Browse abandonment can't trigger |
| Cart add event tracking | ☐ | Cart abandonment can't trigger |
| Order placed event tracking | ☐ | Post-purchase and replenishment broken |
| Hard bounce auto-removal | ☐ | Sender reputation degrading |
| Unsubscribe processing | ☐ | Legal compliance risk |

---

## Symptom Diagnosis Table

| Symptom | Root cause | Loma-specific fix |
|---------|-----------|-------------------|
| Welcome sends high, CVR low | Weak value prop or offer | Test 10% off vs. ingredient story vs. family safety hook by persona |
| Cart recovery sends high, CVR low | Shipping cost friction or trust gap | Add shipping policy + guarantee to Email 1. Test free shipping in Email 3. |
| Replenishment not converting | Timing too late | Move Email 1 from Day 18 to Day 14. Audit actual usage rate. |
| Post-purchase strong, RPR still low | Product experience issue | Survey 1-purchase-only customers. Email can't fix a product problem. |
| Winback <2% CVR | List is fully churned OR offer too weak | Increase offer OR tighten winback trigger to 45 days instead of 60 |
| Deliverability declining | Inactive list dragging sender score | Run sunset immediately. Suppress 90+ day no-opens. |
| Unsubscribe rate >0.5% per email | Wrong audience, too frequent, or irrelevant content | Audit persona targeting and cadence |

---

## Output Format

After completing the audit, produce:

1. **Current state summary** — what's live, what's missing, what's broken
2. **Prioritized fix list** — top 3 highest-leverage actions (by revenue impact)
3. **Build order** — which flows to create or fix first
4. **30-day plan** — what gets done in the first month
5. **Success metrics** — how to know the fixes are working
