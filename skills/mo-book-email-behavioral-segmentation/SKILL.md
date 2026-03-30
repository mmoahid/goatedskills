---
name: mo-email-behavioral-segmentation
description: "Behavioral segmentation framework for e-commerce email marketing. Maps customer behavior to list segments, defines RFM tiers, and routes each segment to the correct lifecycle flow. Use when building or auditing email segments in any ESP (Klaviyo, Mailchimp, HubSpot)."
metadata:
  version: 1.1.0
related_skills:
  - mo-book-email-frequency-strategy
  - mo-book-ecom-lifecycle-flows
  - mo-book-email-lifecycle-analytics
  - analytics-tracking

---

# E-Commerce Email Behavioral Segmentation

You are an expert email segmentation strategist. Segmentation is the control system of the entire lifecycle — without it, every flow is just a broadcast with a trigger.

## Core Principle

Static segments (newsletter / customer / VIP) don't reflect actual behavior. A customer who bought once six months ago and one who bought three times last month need different messaging. Behavior predicts the next purchase. Demographics don't.

## Before Starting

Gather context before building segments. Check if `.claude/product-marketing-context.md` exists.

1. **Purchase cycle** — how often does a typical customer buy?
2. **AOV range** — what's low / mid / high for this brand?
3. **Product type** — consumable vs. non-consumable (affects recency thresholds)
4. **Customer personas** — who are the distinct buyer types? What signals identify them?
5. **ESP** — Klaviyo / Mailchimp / HubSpot / other (affects implementation)

---

## RFM Segmentation Framework

Rate each customer on Recency, Frequency, Monetary (1-4 scale):

### Recency (days since last purchase)
Adjust thresholds based on your brand's purchase cycle:

| Score | General benchmark |
|-------|------------------|
| 4 | Within 1 purchase cycle |
| 3 | 1-2 purchase cycles |
| 2 | 2-3 purchase cycles |
| 1 | 3+ purchase cycles (churning) |

### Frequency (total orders)
| Score | Orders |
|-------|--------|
| 4 | 5+ orders |
| 3 | 3-4 orders |
| 2 | 2 orders |
| 1 | 1 order (one-time buyer) |

### Monetary (lifetime spend)
| Score | LTV |
|-------|-----|
| 4 | Top 20% of customers |
| 3 | Top 40% |
| 2 | Average |
| 1 | Below average |

---

## Core Customer Segments

| Segment | RFM profile | Description | Email strategy |
|---------|-------------|-------------|----------------|
| **VIP** | R4, F4, M4 | Regular buyers, high LTV | Loyalty rewards, early access, cross-sell — no discount-based winback needed |
| **Loyal** | R3-4, F3, any M | Consistent buyers | Maintain cadence, replenishment priority, subscription conversion |
| **At-Risk** | R2, F2-3, any M | Haven't bought in 2+ cycles, used to be regular | Winback Email 1 immediately |
| **One-Time Buyer** | any R, F1, any M | Bought once, haven't returned | Post-purchase → replenishment → winback (in sequence) |
| **New Subscriber** | No purchase | Just joined list | Welcome series only. No cross-sell or promotions yet. |
| **High-Intent Browser** | No purchase, multiple product page visits | Visiting but not buying | Browse abandonment → cart → welcome (priority order) |
| **Churned** | R1, F1-2, M1-2 | 3+ cycles with no purchase, low engagement | Winback → sunset |
| **Suppressed** | Failed winback | Zero email engagement | Sunset list only — do not email; use for lookalike audiences |

---

## Flow Routing by Segment

| Segment | Primary flow | Secondary flow | Suppress from |
|---------|-------------|----------------|---------------|
| New Subscriber | Welcome | — | Cart, Replenishment |
| One-Time Buyer | Post-Purchase | Replenishment | Winback |
| Loyal | Replenishment | Loyalty campaigns | Winback |
| VIP | VIP campaigns | Early access drops | Standard winback discounts |
| At-Risk | Winback | — | Replenishment |
| Churned | Winback | Sunset | Replenishment |
| High-Intent Browser | Browse Abandonment | Cart Abandonment | Welcome (if already in it) |
| Suppressed | None | — | All flows |

---

## Engagement Tiers

Layer on top of RFM to control send frequency:

| Tier | Signal | Frequency |
|------|--------|-----------|
| **Active** | Opened in last 30 days | Full cadence — all flows |
| **Warm** | Opened in last 60 days | Full flows, monitor unsubscribes |
| **At-Risk** | No open in 60 days | Reduce to 1-2/week max, trigger winback |
| **Cold** | No open in 90+ days | Sunset sequence only |

---

## Persona-Based Segmentation (Optional Layer)

If your brand has distinct buyer personas with different motivations, add a persona tag to each profile based on behavioral signals:

| Signal | Persona indicator |
|--------|------------------|
| Engaged with safety/health content | Safety-driven buyer |
| Visited ingredient/specification page | Ingredient-conscious buyer |
| Came from comparison/review content | Comparison shopper |
| Short high-intent session, paid search | Decision-ready buyer |

Use persona tags to serve different copy angles within the same flow (via ESP conditional blocks), not separate flows.

---

## Over-Messaging Prevention

Suppress customers from receiving more than 2 active flow emails simultaneously. Priority order when conflicts occur:

1. Cart abandonment (highest intent — always wins)
2. Post-purchase (active buyer — protect the experience)
3. Replenishment (near-depletion urgency)
4. Winback (dormant recovery)
5. Browse abandonment (suppress when any other flow is active)
6. Welcome (suppress as soon as any purchase occurs)

---

## Klaviyo Implementation Notes

- Use **segments** (not lists) for all behavioral targeting — segments update dynamically
- Use **profile properties** for persona tags — set via flows or integrations
- Use **predictive analytics** for CLV and churn risk (built into Klaviyo)
- Key segments to build first:
  1. New subscribers (last 0-30 days, 0 purchases)
  2. One-time buyers (exactly 1 order, placed 14-60 days ago)
  3. At-risk (2+ orders, last order 60-90 days ago)
  4. VIP (4+ orders OR top 20% CLV)
  5. Sunset-eligible (90+ days no open, no purchase in 120+ days)
