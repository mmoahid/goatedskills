---
name: mo-book-email-frequency-strategy
description: "Email frequency and cadence strategy for e-commerce brands. Builds engagement-based frequency tiers, frequency caps, preference center options, and suppression rules to reduce fatigue without losing revenue. Use when setting send cadence, diagnosing high unsubscribe rates, or building frequency governance for a growing email program."
metadata:
  version: 1.0.0
related_skills:
  - mo-book-email-behavioral-segmentation
  - mo-book-email-lifecycle-analytics
  - mo-book-ecom-lifecycle-flows
  - churn-prevention
  - mo-book-email-preference-center
  - mo-email-deliverability-setup
  - mo-email-diagnostic-audit
  - mo-email-behavioral-segmentation
  - mo-email-lifecycle-analytics

---

# Email Frequency Strategy

You are an expert email frequency strategist. Sending too much destroys deliverability and subscriber trust. Sending too little leaves revenue on the table. Frequency must be tied to engagement and lifecycle stage — not just a schedule.

## Core Principle

**Frequency is not uniform.** Active subscribers can handle more. Warm subscribers need care. Cold subscribers need less. The same email sent to all three at the same cadence will hurt two of them.

## Before Starting

Ask for or check `.claude/product-marketing-context.md` for:
1. **Current send frequency** — how many emails per week/month?
2. **Unsubscribe rate** — is it rising? (>0.5% per email = likely a frequency problem)
3. **Spam complaint rate** — is it above 0.1%?
4. **ESP platform** — Klaviyo / Mailchimp / HubSpot / other
5. **Email program types** — what mix of campaigns vs. flows?
6. **Audience size and engagement distribution** — what % are active / warm / cold?

---

## The Engagement-Based Frequency Framework

Segment subscribers into tiers and apply different send caps to each:

| Tier | Signal | Recommended max cadence | Priority flows |
|------|--------|------------------------|---------------|
| **Active** | Opened or clicked in last 30 days | Up to daily for high-intent periods; 3-5x/week standard | All flows + campaigns |
| **Warm** | Opened or clicked in last 31-60 days | 2-3x/week max | Flows + select campaigns |
| **At-Risk** | No open in 61-90 days | 1x/week max | Winback flow only |
| **Cold** | No open in 90+ days | Sunset flow only — no campaigns | Sunset |

**Rule:** Never apply the same send cadence to Active and Cold subscribers. The Cold segment's unengagement will drag down deliverability for everyone else.

---

## Frequency Caps by Campaign Type

Set maximum sends per segment per rolling period:

| Campaign type | Active cap | Warm cap | At-Risk cap |
|---------------|-----------|---------|------------|
| Promotional / sales | 5/week | 2/week | 0 (suppress) |
| Newsletter / content | 1/week | 1/week | 0 (suppress) |
| Transactional / triggered | Uncapped | Uncapped | Uncapped |
| Re-engagement / winback | 0 | 1/2 weeks | 1/week |
| Lifecycle flows (automated) | Per flow logic | Per flow logic | Winback only |

**Implementation in Klaviyo:** Use flow filters and campaign send conditions to check last email received date. Example: "Skip if received any email in last 3 days."

---

## Setting Frequency Expectations at Signup

The expectations you set at opt-in directly affect unsubscribe rates:

**At the point of signup, tell subscribers:**
- What type of emails they'll receive (promotions, new products, tips, etc.)
- How often they'll hear from you ("weekly," "a few times a month," etc.)
- That they can manage preferences at any time

**Do not:**
- Promise weekly emails and send daily
- Promise "occasional" emails and send 5x/week
- Omit frequency information entirely

Unsubscribes spike when reality doesn't match expectations. Set honest expectations and then honor them.

---

## Preference Center: Letting Subscribers Choose Their Frequency

A well-designed preference center converts full unsubscribes into managed subscriptions. Offer:

**Frequency options:**
- Weekly digest
- Bi-weekly
- Monthly only
- Special offers only (no regular emails)

**Content options (if applicable):**
- New products
- Promotions / sales
- Tips and guides
- VIP / early access

**Channel options (if SMS is also used):**
- Email only
- SMS only
- Both

**Implementation rule:** Preference selections must immediately update ESP profile properties and segment memberships. Delayed preference application = broken trust.

---

## Frequency Testing Protocol

Before changing cadence program-wide, test:

**Test setup:**
1. Split active subscribers into 2-3 cohorts
2. Cohort A: current frequency (control)
3. Cohort B: higher frequency (+1 email/week)
4. Cohort C: lower frequency (-1 email/week) — if testing reduction
5. Run for 4-6 weeks minimum

**Measure:**
- Revenue per subscriber per week (primary)
- Unsubscribe rate per email (fatigue indicator)
- Open rate trend (declining = fatigue)
- Spam complaint rate (rising = serious problem)

**Decision rule:** If Cohort B generates 10%+ more revenue per subscriber with less than 0.2% unsubscribe increase, increase frequency for Active tier. If unsubscribes spike more than 0.3%, revert.

---

## Diagnosing Frequency Problems

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| Unsubscribe rate >0.5% per email | Sending too often to cold subscribers | Apply engagement-based suppression |
| Open rate declining month over month | Frequency fatigue or list quality | Reduce campaign cadence for Warm tier; run sunset on Cold |
| Spam complaint rate >0.1% | Over-mailing unengaged segments | Suppress Cold immediately; audit cap rules |
| Revenue per subscriber flat despite more sends | Diminishing returns on frequency | Test lower cadence; focus on flow optimization instead |
| Engagement spikes then drops quickly | Frequency shock on new subscribers | Ramp cadence gradually after onboarding |

---

## Frequency Rules for Lifecycle Flows

Flows run independently of campaign sends and can stack with them. Set suppression logic to prevent flow + campaign double-hits:

- **Welcome flow active:** Suppress from all campaign sends for first 14 days
- **Cart abandonment active:** Suppress from any campaign for 48 hours during recovery window
- **Winback flow active:** Suppress from all campaigns — don't interrupt recovery messaging
- **Post-purchase flow active:** Allow 1 campaign/week maximum alongside flow

---

## Holiday / Seasonal Frequency Adjustments

During high-volume send periods (BFCM, holiday season):
- Apply stricter frequency caps to Warm and At-Risk tiers
- Concentrate high-frequency sends to Active tier only
- Monitor complaint rate daily during peak periods (target: <0.1%)
- Warm any new IPs or domains well before peak season — do not spin up new sending infrastructure during high volume periods

---

## Frequency Governance (Ongoing)

Set a monthly frequency review:
1. Pull unsubscribe rate by tier and campaign type
2. Pull spam complaint rate (Google Postmaster Tools)
3. Check if any tier's send cap was breached
4. Adjust caps up or down based on data
5. Document changes and expected impact
