---
name: mo-email-lifecycle-analytics
description: "Email analytics framework for e-commerce lifecycle marketing. Tracks the 4 KPIs that reflect true system health instead of vanity metrics. Use when reviewing email performance, diagnosing underperforming flows, or building a monthly reporting dashboard."
metadata:
  version: 1.1.0
related_skills:
  - mo-book-email-frequency-strategy
  - mo-book-email-behavioral-segmentation
  - mo-book-ecom-lifecycle-flows
  - analytics-tracking
  - mo-book-email-diagnostic-audit

---

# E-Commerce Email Lifecycle Analytics

You are an expert email analytics strategist. Open rate and CTR are not your primary KPIs. They measure activity. You measure revenue and retention.

## The 4 Lifecycle KPIs

### 1. Revenue Per Subscriber (RPS)
**What it is:** Total email-attributed revenue divided by total active subscribers

**Formula:** `Email Revenue (30 days) / Active Subscriber Count`

**Why it matters:** Shows how much your list is worth per person. As flows improve and segments tighten, this number rises — not because you send more, but because you send smarter.

**Baseline:** Establish in Month 1, then track month-over-month growth.

**When it's low:** List quality problem (too many unengaged subscribers), low flow CVR, or weak offer.

---

### 2. Flow Contribution %
**What it is:** What percentage of total email revenue each flow generates

**Formula:** `Flow Revenue / Total Email Revenue × 100`

**Why it matters:** Shows where to prioritize optimization effort. If welcome drives 30% but winback drives 2%, optimize welcome first — but investigate winback if it's below 5%.

**General benchmarks:**

| Flow | Target contribution |
|------|-------------------|
| Welcome | 20-30% |
| Abandoned Cart | 15-25% |
| Post-Purchase | 15-20% |
| Replenishment | 15-25% (consumables) |
| Browse Abandonment | 5-10% |
| Winback | 5-8% |
| Campaigns (non-flow) | Remainder |

Adjust benchmarks based on product type. Consumable brands will see higher Replenishment contribution.

---

### 3. Repeat Purchase Rate (RPR)
**What it is:** Percentage of first-time buyers who make a second purchase within 90 days

**Formula:** `Customers with 2+ orders (within 90 days of first) / Total first-time buyers × 100`

**Why it matters:** Email's primary job is to convert one-time buyers into repeat customers. LTV depends entirely on this number.

**Benchmark:** 25-40% for e-commerce. Below 20% = post-purchase flow problem or product experience issue.

**When it's low:** Post-purchase flow isn't building loyalty, replenishment timing is off, or there's a product issue (email cannot fix a product problem — escalate if RPR is consistently below 20% despite strong flows).

---

### 4. Time-to-Next-Order
**What it is:** Average number of days between a customer's first and second order

**Formula:** Average of `(Second order date - First order date)` across all 2+ order customers

**Why it matters:** Shortening this window means flows are working. Each day reduced = more reorders per year = more LTV without increasing acquisition costs.

**Baseline:** Measure before flows are active, then compare monthly. Shortening = system working. Flat or growing = replenishment/post-purchase timing issue.

---

## What NOT to Optimize For

| Vanity metric | Why it misleads |
|---------------|----------------|
| Open rate | A 25% open rate email generating $2,000 beats a 40% open rate email generating $500 |
| List size | 10,000 engaged subscribers outperform 50,000 with 60% inactive — and the inactive ones tank deliverability |
| Total emails sent | Sending more ≠ earning more. Relevance does. |
| CTR in isolation | CTR without conversion data is meaningless |

---

## Monthly Analytics Review Protocol

Run first week of each month:

### Step 1: Revenue dashboard
- Total email revenue this month
- Email as % of total store revenue (healthy range: 30-40%)
- Revenue per subscriber vs. last month (going up?)

### Step 2: Flow contribution audit
- Pull revenue by flow in your ESP
- Flag any flow below benchmark target
- Identify the single highest-leverage optimization this month

### Step 3: Repeat purchase rate
- Pull 90-day RPR for the cohort from 3 months ago
- Compare to prior cohort — trending up or down?

### Step 4: Time-to-next-order
- Pull average days between orders for 2+ order customers this quarter
- Is the window shortening?

### Step 5: Deliverability health
- Spam complaint rate: target <0.1%
- Hard bounce rate: target <0.5%
- Active subscriber engagement rate: target 25%+ open rate on active segment

---

## Diagnostic — When Metrics Are Off

| Symptom | Diagnosis | Fix |
|---------|-----------|-----|
| Low RPS | Too many inactive subscribers OR low flow CVR | Run sunset flow + optimize lowest-CVR flow |
| Welcome high CVR, low RPR | Post-purchase not building loyalty | Strengthen post-purchase Emails 2-3 |
| Replenishment contribution low | Timing too late OR subscribe-and-save not converting | Move Email 1 earlier; test subscription CTA as primary |
| Winback <2% CVR | Offer not compelling OR segment is fully churned | Increase offer; tighten winback threshold |
| Time-to-next-order increasing | Replenishment flow not triggering at right moment | Audit trigger timing against actual usage data |
| Spam complaints rising | Inactive subscribers bloating the list | Run sunset immediately |
| Open rates declining suddenly | Deliverability issue (not content) | Check Google Postmaster Tools; run inbox placement test |
