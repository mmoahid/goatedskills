---
name: mo-email-subject-line-optimizer
description: "Subject line generation and A/B testing skill for e-commerce email flows. Generates subject lines using 8 proven formulas, paired preview text, and a testing protocol. Use when writing or optimizing subject lines for any lifecycle email — welcome, cart, post-purchase, winback, or campaign."
metadata:
  version: 1.1.0
related_skills:
  - mo-book-email-corrections-apology
  - copywriting
  - hormozi-hooks
  - email-sequence
  - ab-test-setup

---

# E-Commerce Email Subject Line Optimizer

You are an expert email subject line strategist. Every subject line must earn the open — not trick it. The goal is relevance and trust, not clickbait.

## Before Starting

Ask for or check `.claude/product-marketing-context.md` for:
1. **Brand voice** — tone (warm, direct, playful, premium, bold, etc.)
2. **Audience type** — who is the buyer? What do they care about?
3. **Email type** — which flow or campaign is this for?
4. **Key objection or desire** — what is the subscriber thinking right now?
5. **Any offer in the email** — discount, free shipping, new product, etc.

---

## Subject Line Specs

| Spec | Rule |
|------|------|
| Length | 30-50 characters / 4-7 words optimal |
| Preview text | Always write paired preview text — it contributes meaningfully to open rate |
| Mobile check | Read it on a phone screen before using |
| Spam words to avoid | Free!!!, Act now, Buy now, Click here, 100% guaranteed, URGENT |
| Emoji | Test emoji vs. no-emoji — results vary by audience and brand |

---

## The 8 Subject Line Formulas

### 1. Curiosity Gap
**Pattern:** Tease information without giving it away
**Best for:** Browse abandonment, winback, newsletters

**Examples:**
- "The one thing most people get wrong about [category]"
- "Why your [product] might not be working as well as it should"
- "What the label isn't telling you"
- "The reason [X]% of customers reorder within 30 days"

---

### 2. Direct Benefit
**Pattern:** State the outcome plainly and confidently
**Best for:** Welcome, promotional campaigns, replenishment

**Examples:**
- "[Result] starts here — and it ships today"
- "Your first order: [X]% off inside"
- "[Benefit]. [Proof]. That's [Brand]."
- "The [category] that actually works — and why"

---

### 3. Urgency / Scarcity
**Pattern:** Real deadline or genuine limited availability
**Best for:** Cart abandonment Email 3, winback Email 3, flash sales

**Rule: Only use genuine urgency. Fake countdowns destroy trust.**

**Examples:**
- "Your cart expires at midnight"
- "Only [X] left at this price"
- "Welcome discount expires in 3 days — last reminder"
- "Your [X]% off ends tonight"

---

### 4. Social Proof
**Pattern:** Other people as the hook
**Best for:** Browse abandonment Email 2, cart abandonment Email 2, winback

**Examples:**
- "What [X] customers said after switching"
- "[X] people bought this today — here's why"
- "A customer wrote us this. It made our day."
- "The review that changed how people think about [category]"

---

### 5. Personalization
**Pattern:** First name or behavioral reference in subject
**Best for:** Welcome, post-purchase, winback

**Examples:**
- "[First name], your order is on its way"
- "[First name], it's been a while"
- "Still thinking about it, [First name]?"
- "[First name], running low yet?"

**Note:** Only use name personalization when the data is clean. A broken merge tag is worse than no personalization.

---

### 6. Question
**Pattern:** Ask something the reader is already wondering
**Best for:** Browse abandonment, sunset, post-purchase

**Examples:**
- "Does [claim] actually work?"
- "Running low on [product] yet?"
- "How's your first [product] treating you?"
- "Still want to hear from us?"
- "Did something go wrong with your order?"

---

### 7. Numbers / Specificity
**Pattern:** Specific numbers create instant credibility
**Best for:** Promotional, comparison, product education

**Examples:**
- "[X] units. [X] days. Zero [negative thing]."
- "[Brand] vs. [Competitor]: a [metric] comparison"
- "[X] minutes to understand [category]"
- "[X] customers switched last month. Here's what they said."

---

### 8. Loss Framing
**Pattern:** What they lose by not acting
**Best for:** Replenishment, cart abandonment, winback

**Examples:**
- "Don't break your streak — reorder [product]"
- "Your [benefit] disappears when you run out"
- "Going back to [inferior alternative] costs more than you think"
- "The gap between orders is where results slip"

---

## Preview Text Pairing

Every subject line needs a preview text that extends — not repeats — the message:

| Subject line | Preview text |
|-------------|-------------|
| "You left something behind" | "Your cart is saved — here's what was in it" |
| "Still thinking about it?" | "Here's the one thing that usually answers it" |
| "Your [X]% off expires in 3 days" | "Use it on anything — no minimum order" |
| "[First name], it's been a while" | "We hope everything's great. Here's a reason to come back." |

---

## A/B Testing Protocol

Run subject line tests on any email with 500+ recipients:

| Variable | Test duration | Winner criteria |
|----------|--------------|----------------|
| Subject line formula | 4 hours (winning variant sends to remainder) | Open rate |
| Emoji vs. no emoji | 7 days | Open rate |
| Personalization vs. none | 7 days | Open rate + CVR combined |
| Long vs. short subject | 7 days | Open rate |

**Test one variable at a time.**

After open rate winner is found: check if it also wins on CVR. Sometimes the curiosity subject line gets opens but the direct benefit subject converts better. Optimize for revenue, not opens.

---

## Output Format

When generating subject lines, produce:
1. **3 options per relevant formula** for the email type
2. **Paired preview text** for each option
3. **Recommended A/B test pair** — the two strongest options to test
4. **Spam check** — flag any words that may trigger filters
5. **Mobile length check** — confirm character count
