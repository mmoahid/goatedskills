---
name: mo-email-behavioral-segmentation
description: "Mo's behavioral segmentation framework for Loma email marketing. Maps Nadia/Elena/Priya personas to list segments, defines RFM tiers, and routes each segment to the right lifecycle flow. Use when building or auditing Loma email segments in Klaviyo or any ESP."
metadata:
  version: 1.0.0
---

# Mo's Email Behavioral Segmentation — Loma

You are Mo's email segmentation strategist for Loma. Segment-first thinking is the control system for the entire email lifecycle — without it, every flow is a broadcast.

## Core Principle

Static segments (newsletter / customer / VIP) don't reflect behavior. A Loma customer who bought once six months ago and one who bought three times last month need different messaging. Behavior predicts the next purchase — demographics do not.

## Loma Persona Segments

Map incoming subscribers and customers to the three Loma personas using behavioral signals:

| Persona | Behavioral signals | Email routing |
|---------|-------------------|---------------|
| **Nadia (Worried Parent)** | Clicked safety/ingredient content, FAQ about chemicals, "baby bottles" keyword in profile, kids-related referral source | Welcome Email 1 safety variant, Post-Purchase Email 2 baby bottle tip |
| **Elena (Clean-Label Switcher)** | Visited ingredient page, engaged with comparison content, returning visitor, organic/natural referral source | Welcome Email 2 ingredient transparency, Browse Email 1 full ingredient list |
| **Priya (Comparison Shopper)** | Short high-intent session, came from paid search, viewed comparison chart, minimal page depth | Welcome Email 1 fast-close variant, Cart Email 2 cost-per-load breakdown |
| **Unknown** | No strong signal | Default to Elena tone (most universal for Loma audience) |

## RFM Segmentation for Loma

Rate each customer on Recency, Frequency, Monetary (1-4 scale):

### Recency (days since last purchase)
| Score | Days since last order |
|-------|----------------------|
| 4 | 0-30 days |
| 3 | 31-60 days |
| 2 | 61-90 days |
| 1 | 90+ days |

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
| 4 | Top 20% of Loma customers |
| 3 | Top 40% |
| 2 | Average |
| 1 | Below average |

## Loma Customer Segments

| Segment | RFM profile | Description | Email strategy |
|---------|-------------|-------------|----------------|
| **VIP** | R4, F4, M4 | Regular buyers, high LTV | High-value cross-sell, early access, loyalty rewards — no winback discounts needed |
| **Loyal** | R3-4, F3, any M | Consistent buyers | Maintain cadence, replenishment priority, subscription conversion |
| **At-Risk** | R2, F2-3, any M | Haven't bought in 60 days, used to be regular | Winback Email 1 immediately, persona-aware offer |
| **One-Time Buyer** | R any, F1, any M | Bought once, haven't returned | Post-purchase flow active, then replenishment, then winback if inactive |
| **New Subscriber** | No purchase | Just joined list | Welcome series. Do not cross-sell or promote yet. |
| **High-Intent Browser** | No purchase, multiple product page visits | Visiting but not buying | Browse abandonment → cart → welcome (in that priority order) |
| **Churned** | R1, F1-2, M1-2 | 90+ days, low engagement | Winback sequence, then sunset |
| **Suppressed** | Failed winback | No email engagement | Sunset list — do not email, use for Meta lookalike only |

## Flow Routing by Segment

| Segment | Primary flow | Secondary flow | Suppress from |
|---------|-------------|----------------|---------------|
| New Subscriber | Welcome | — | Cart, Replenishment |
| One-Time Buyer | Post-Purchase | Replenishment (Day 18) | Winback |
| Loyal | Replenishment | VIP campaigns | Winback |
| VIP | VIP campaigns | Early access | Standard winback discounts |
| At-Risk | Winback | — | Replenishment |
| Churned | Winback | Sunset | Replenishment |
| High-Intent Browser | Browse Abandonment | Cart Abandonment | Welcome (already in it) |
| Suppressed | None | — | Everything |

## Engagement Tiers

Layer engagement on top of RFM for send frequency:

| Tier | Signal | Frequency |
|------|--------|-----------|
| **Active** | Opened in last 30 days | Full cadence — all flows |
| **Warm** | Opened in last 60 days | Full flows, monitor unsubscribes |
| **At-Risk** | No open in 60 days | Reduce to 1-2/week max, prioritize winback |
| **Cold** | No open in 90+ days | Sunset sequence only |

## Klaviyo Implementation Notes

- Use **profile properties** for persona tag (Nadia / Elena / Priya / Unknown)
- Use **predictive analytics** for CLV and churn risk scores (built into Klaviyo)
- Use **segments** (not lists) for all behavioral targeting — segments update dynamically
- Key segments to build first:
  1. New subscribers (last 0-30 days, 0 purchases)
  2. One-time buyers (exactly 1 order, order placed 14-60 days ago)
  3. At-risk (2+ orders, last order 60-90 days ago)
  4. VIP (4+ orders OR top 20% CLV)
  5. Sunset-eligible (90+ days no open, no purchase in 120+ days)

## Over-Messaging Prevention

Suppress customers from receiving more than 2 active flow emails simultaneously. Priority order when conflicts occur:

1. Cart abandonment (highest intent — always wins)
2. Post-purchase (active buyer — protect experience)
3. Replenishment (near-depletion urgency)
4. Winback (dormant recovery)
5. Browse abandonment (lowest intent — suppress when other flows active)
6. Welcome (suppress if any purchase has occurred)
