# Loma — Replenishment

## Overview

**Trigger:** 18 days after purchase (based on 26 tablets at 1/day = 26-day cycle. Email 7-8 days before depletion)
**Goal:** Reorder before they run out and default to Cascade at the grocery store
**Length:** 3 emails centered around Day 18-26
**Exit:** Reorder or subscription signup

**The core insight:** Loma customers are lost at the grocery store. When they run out and don't have a Loma box, they grab Cascade. Replenishment wins by eliminating that decision.

**CVR target:** 25-35%

---

## Timing Calculation

| Purchase quantity | Usage rate | Depletion day | Email 1 | Email 2 | Email 3 |
|-------------------|-----------|---------------|---------|---------|---------|
| 1 box (26 tablets) | 1/day | Day 26 | Day 18 | Day 22 | Day 27 |
| 1 box (26 tablets) | 5/week | Day 37 | Day 28 | Day 33 | Day 38 |
| 2 boxes (52 tablets) | 1/day | Day 52 | Day 44 | Day 48 | Day 53 |

Default to 1/day if no data. Allow ESP profile property override for tracked usage rate.

---

## Email 1 — Day 18 (8 days before depletion)
**Subject:** Loma check-in — you're probably at about half a box
**Preview:** Time to think about your next order

**Copy angle:**
- Helpful framing: "Based on normal use, you've got about 8 days of Loma left"
- No urgency yet — informational and friendly
- "Most customers who loved their first box order now so they don't have a gap"
- Subscribe-and-save pitch: primary CTA (converts to subscription = customer for life)
- Easy one-click reorder: secondary CTA

**Nadia:** "Keep your family's dishes clean — no gaps in your clean routine"
**Elena:** "Stay consistent with clean. Here's your easy reorder."
**Priya:** "Running low? One click to reorder. Or save [X]% on auto-ship."

**CTA (primary):** Subscribe and save [X]% / Never run out
**CTA (secondary):** Reorder 1 box

---

## Email 2 — Day 22 (4 days before depletion)
**Subject:** Almost out of Loma — order today to avoid a gap
**Preview:** Ships in [X] days — arrives just in time

**Copy angle:**
- Now add real urgency: shipping lead time vs. days remaining
- "Order today and it arrives before you run out"
- Loss framing: "Going back to [Cascade / grocery store detergent] for a week = the residue you ditched"
- Subscribe-and-save as primary option (this is peak conversion for subscriptions)
- Progress/results reinforcement: "You've been clean-label for [X] days. Don't break the streak."

**CTA:** Reorder now — ships today / Subscribe and never run out

---

## Email 3 — Day 27 (1 day after predicted depletion)
**Subject:** Did you run out of Loma?
**Preview:** We're ready to ship today

**Copy angle:**
- Acknowledge they've probably already run out (or are on their last tablet)
- No guilt — practical and helpful
- "If you're back on Cascade while you wait — we get it. But we're ready to ship today."
- Best offer of the sequence: free shipping or small discount for the "I ran out" moment
- Re-subscribe pitch: "Solve this permanently — auto-ship delivers before you run low"

**CTA:** Reorder Loma — ships today / Get auto-ship set up

---

## Subscribe-and-Save Conversion Strategy

Every replenishment email should ladder toward subscription, not just reorder:

| Email | Subscription pitch |
|-------|-------------------|
| Email 1 | Lead with subscription as primary CTA |
| Email 2 | "Most customers who reorder twice switch to auto-ship" |
| Email 3 | Final offer: discount OR free shipping unlocked with subscription sign-up |

Frame subscription as: convenience over savings. "Never run out" beats "save 15%."

---

## Suppression Logic

- Suppress anyone already on auto-ship/subscription for Loma
- Suppress if they reordered between Emails 1 and 2
- Suppress if they entered winback flow (different journey — prioritize winback)
