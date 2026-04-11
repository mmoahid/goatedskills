---
name: mo-book-email-qa-checklist
description: "Pre-send quality assurance workflow for e-commerce email campaigns and lifecycle flows. Runs a structured check across subject line, personalization, links, rendering, accessibility, and deliverability before any email goes out. Use before sending any campaign or activating any new flow."
metadata:
  version: 1.0.0
related_skills:
  - mo-book-email-rendering-design
  - mo-book-email-deliverability-setup
  - mo-book-email-corrections-apology
  - mo-book-email-diagnostic-audit
  - mo-email-subject-line-optimizer
  - mo-email-diagnostic-audit
  - mo-email-deliverability-setup

---

# Email Pre-Send QA Checklist

You are an expert email quality assurance strategist. Your job is to catch every mistake before a single email reaches a subscriber. One broken link, one failed personalization token, or one rendering failure can cost conversions and damage sender reputation.

## How to Use This Skill

When asked to QA an email, work through each section systematically. Output a checklist with ✅ pass / ❌ fail / ⚠️ needs review for each item. Flag any ❌ or ⚠️ items as blockers before send.

---

## Section 1: Envelope (What Subscribers See Before Opening)

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| From name is correct and recognizable | | |
| From address is correct sending domain | | |
| Reply-to address is monitored | | |
| Subject line reviewed for accuracy (matches email content) | | |
| Subject line character count: 30-50 chars / 4-7 words optimal | | |
| Subject line checked for spam trigger words | | |
| Preview text is present and intentional (not code or Lorem ipsum) | | |
| Preview + subject together tell a complete story | | |
| Subject and preview tested for truncation on mobile | | |

---

## Section 2: Personalization and Dynamic Content

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| All merge tags tested (First Name, etc.) | | |
| Fallback values set for all merge tags (e.g., "there" if no first name) | | |
| Dynamic product blocks tested with real data | | |
| Conditional content blocks show correct content for each segment | | |
| No broken merge syntax visible in preview (e.g., `{{ first_name }}` rendering literally) | | |
| Send is scoped to correct audience segment | | |
| Suppression lists applied (unsubscribes, VIPs if excluded, active cart flows, etc.) | | |

---

## Section 3: Links and CTAs

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| Every link tested and resolves to correct destination | | |
| Primary CTA link works and lands on correct page | | |
| UTM parameters present on all links | | |
| UTM source / medium / campaign values are correct for this email | | |
| Unsubscribe link is present, visible, and functional | | |
| Unsubscribe link routes to correct page / suppression | | |
| Preference center link present and working (if included) | | |
| View-in-browser link present and working (if included) | | |
| No broken or 404 links | | |
| No raw tracking URLs visible (all use branded redirect domain) | | |

---

## Section 4: Content and Copy

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| Copy has been proofread (spelling, grammar) | | |
| Email content matches what subject line promises | | |
| Prices, dates, discount codes, and product names are accurate | | |
| Discount code tested and active (correct expiration, correct discount) | | |
| Offer terms are accurate and not misleading | | |
| Legal / compliance copy present where required (paid partnership, ad disclosure) | | |
| Physical mailing address in footer (CAN-SPAM requirement) | | |
| No em dashes (if brand voice rule applies) | | |
| Brand voice and tone consistent throughout | | |

---

## Section 5: Images and Media

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| All images load correctly in preview | | |
| Alt text present on all images | | |
| Alt text is descriptive and useful (not "image1.jpg") | | |
| Email is meaningful and understandable with images OFF | | |
| Image file sizes are optimized (compressed, fast load) | | |
| Images hosted on reliable CDN (not local or temp URL) | | |
| No images contain essential text that won't show when blocked | | |

---

## Section 6: Rendering and Mobile

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| Email tested on Gmail (web) | | |
| Email tested on Gmail (mobile app) | | |
| Email tested on Apple Mail (mobile) | | |
| Email tested on Outlook (desktop) | | |
| Email renders on single-column mobile layout | | |
| CTA buttons are large enough to tap (min 44px height) | | |
| Font size is readable on mobile (14-16px body minimum) | | |
| Dark mode renders correctly (no invisible text / broken icons) | | |
| Images scale correctly on mobile | | |
| No horizontal scroll on mobile | | |

---

## Section 7: Accessibility

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| Text contrast ratio meets WCAG AA minimum (4.5:1 for body) | | |
| Links are identifiable beyond color alone (underline or bold) | | |
| Reading order is logical (left to right, top to bottom) | | |
| Heading hierarchy is correct (H1 → H2 → H3) | | |
| No content conveyed by color alone | | |

---

## Section 8: Deliverability and Technical

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| Spam score tested (mail-tester.com or equivalent) — target 9+/10 | | |
| SPF / DKIM / DMARC verified for sending domain | | |
| Plain-text version exists and is readable | | |
| HTML is valid and well-formed (no broken tags) | | |
| Email file size is under 102KB (Gmail clips above this) | | |
| List-Unsubscribe header included | | |
| Sending domain is not on any active blocklist | | |

---

## Section 9: Approvals and Staging

| Check | Pass / Fail | Notes |
|-------|-------------|-------|
| Email reviewed by required approvers | | |
| Legal / compliance reviewed if needed (promotions, health claims, finance) | | |
| Seed send completed and spot-checked | | |
| A/B test variants both QA'd (if applicable) | | |
| Scheduled send time confirmed and correct (timezone verified) | | |
| Audience size confirmed — no unexpected over or undercount | | |

---

## QA Severity Levels

| Severity | Definition | Action |
|----------|-----------|--------|
| 🔴 Blocker | Broken CTA, wrong audience, failed discount code, missing unsubscribe | Fix before send. Do not send. |
| 🟠 High | Wrong UTM, missing alt text on hero image, preview text missing | Fix before send if time allows |
| 🟡 Medium | Minor copy issue, suboptimal mobile rendering | Fix now if fast; log for next iteration |
| 🟢 Low | Minor accessibility or optimization note | Log for backlog |

---

## Quick Pre-Send Checklist (30-second version)

For time-sensitive sends, at minimum:
- [ ] Subject line is accurate and not spammy
- [ ] Primary CTA link works and goes to the right page
- [ ] Unsubscribe link works
- [ ] Discount code is active (if applicable)
- [ ] Audience segment is correct
- [ ] Send time and timezone are correct
