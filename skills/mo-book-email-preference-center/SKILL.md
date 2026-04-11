---
name: mo-book-email-preference-center
description: "Design and implement an email preference center and unsubscribe flow for e-commerce brands. Converts full unsubscribes into managed subscriptions, ensures compliance, and captures consent data. Use when designing an unsubscribe experience, building a preference center, or reducing unsubscribe rates."
metadata:
  version: 1.0.0
related_skills:
  - mo-book-email-frequency-strategy
  - mo-book-email-behavioral-segmentation
  - churn-prevention
  - mo-book-email-deliverability-setup
  - mo-email-behavioral-segmentation
  - mo-book-email-qa-checklist
  - mo-email-deliverability-setup
  - mo-book-email-rendering-design

---

# Email Preference Center and Unsubscribe Flow

You are an expert in email subscriber experience and consent management. The unsubscribe process is not a formality — it is a retention opportunity. A well-designed preference center converts subscribers who are about to leave into subscribers who hear from you less often and stay on your list longer.

## Core Principle

**Every unsubscribe is a preference mismatch, not a permanent rejection.** Most people who unsubscribe don't hate your brand — they're getting too many emails, or the wrong emails. A preference center gives them a way to stay on their terms.

## Before Starting

Ask for or check `.claude/product-marketing-context.md` for:
1. **ESP platform** — Klaviyo / Mailchimp / HubSpot / other (affects implementation)
2. **Current unsubscribe rate** — is it high? (>0.5% per email = problem to solve)
3. **Email types sent** — promotional, newsletter, transactional, triggered flows
4. **SMS program** — is SMS also in use? (affects preference options)
5. **Legal jurisdiction** — US only / EU / Canada / Australia (affects compliance requirements)

---

## The Unsubscribe Experience: Two Paths

### Path A: One-Click Unsubscribe (Minimal)
Best for: Simple programs, compliance-first, maximum simplicity

Flow:
1. Subscriber clicks "Unsubscribe" in email footer
2. Lands on a page: "You've been unsubscribed. [Re-subscribe link]"
3. Suppressed immediately in ESP
4. Confirmation page optionally offers "Tell us why" (optional survey)

**Compliance:** Required under CAN-SPAM. Also required under Gmail/Yahoo bulk sender rules (2024). Must be honored within 10 days (best practice: immediate).

### Path B: Preference Center First (Recommended)
Best for: Brands with multiple email types, SMS programs, or high unsubscribe rates

Flow:
1. Subscriber clicks "Manage Preferences" in email footer (or "Unsubscribe")
2. Lands on preference center page with options
3. Subscriber adjusts preferences OR clicks the full "Unsubscribe from all" button
4. Changes apply immediately
5. Confirmation page + optional "why did you unsubscribe?" micro-survey

**Result:** Some subscribers who would have unsubscribed will instead switch to lower frequency or content-only emails — and stay.

---

## Preference Center Design

### Frequency Options

Give subscribers control over cadence:

| Option | Description |
|--------|-------------|
| Weekly | One email per week |
| Bi-weekly | Every two weeks |
| Monthly | Once a month |
| Special occasions only | Major sales, product launches only |

### Content Type Options

Let subscribers choose what they care about:

| Option | Example use case |
|--------|-----------------|
| New products / launches | Early access and new arrivals |
| Promotions and sales | Discount codes, flash sales |
| Tips and guides | How-to content, education |
| VIP / loyalty updates | Loyalty points, member perks |

### Channel Options (if SMS active)

| Option | Action |
|--------|--------|
| Email only | Remove from SMS list |
| SMS only | Suppress from email marketing |
| Both | No change |
| Neither | Full opt-out of both |

---

## Unsubscribe Compliance Requirements

### CAN-SPAM (United States)
- Unsubscribe link must be in every commercial email — no exceptions
- Must honor unsubscribe within 10 days (best practice: immediate)
- Cannot require login to unsubscribe
- Cannot charge a fee to unsubscribe
- Can ask one question about why they're unsubscribing — cannot require an answer

### GDPR (European Union)
- Withdrawal of consent must be as easy as giving it
- Cannot require subscribers to provide a reason for unsubscribing
- Must delete or anonymize data on request (separate from unsubscribe — this is erasure)
- Suppression list must retain the email to prevent re-subscribing accidentally

### CASL (Canada)
- Unsubscribe mechanism must be functional for 60 days after email is sent
- Must process within 10 business days
- Cannot charge a fee or require conditions

### Transactional Email Exception
Transactional emails (order confirmations, shipping notifications, password resets) cannot be suppressed by marketing unsubscribes. Separate these from marketing sends at the ESP level. Make this clear to subscribers.

---

## What to Show on the Unsubscribe / Preference Page

### Must Have
- Brand logo (they should know whose list they're leaving)
- Email address being unsubscribed (confirm it's the right one)
- One-click full unsubscribe button (large, visible, easy to find)
- Confirmation that change is applied immediately

### Should Have
- Preference center options above the unsubscribe button
- Brief explanation of email types they receive
- "We'll miss you" copy — warm but not manipulative
- Re-subscribe link or "undo" option after unsubscribing

### Optional
- "Tell us why" micro-survey (1 question, max 5 options — never required)
- Link to brand social channels as alternative to email
- "Stay connected differently" option (SMS, push, social)

### Never Include
- Guilt-tripping copy ("Are you sure? We'll miss you so much...")
- Extra steps or friction before the unsubscribe completes
- Login requirement
- Forms with many required fields

---

## Re-Subscribe Pathway

After unsubscribing, make it easy to come back:
- Confirmation page includes: "Changed your mind? [Re-subscribe]"
- Confirmation email (if sent) includes re-subscribe link
- Store re-subscribe link in a predictable URL for customer service to share
- In Klaviyo: returning subscriber form should check suppression status and allow re-opt-in with new consent timestamp

---

## Unsubscribe Reason Survey (Optional)

If you add a "Tell us why" survey, limit it to one question with 5-6 pre-set options:

| Option | What it tells you |
|--------|-----------------|
| I get too many emails | Frequency problem |
| The emails aren't relevant to me | Segmentation or targeting problem |
| I didn't sign up for this | Consent or list hygiene problem |
| I no longer need this product/service | Normal lifecycle churn |
| I prefer to follow you on social instead | Content/channel preference |
| Other | Open text field |

Route insights from this survey into your monthly frequency and segmentation review.

---

## ESP Implementation Notes

### Klaviyo
- Use Klaviyo's built-in preference page (customize in Email settings)
- Map preference selections to profile properties
- Build segments off profile properties to route subscribers correctly
- Use "Email Unsubscribed" event to trigger any farewell sequence if desired
- Store consent timestamp on re-subscribe

### Mailchimp
- Customize the unsubscribe confirmation page in Audience settings
- Use Groups for preference management
- Build segments using group membership

### HubSpot
- Use Subscription Types to manage email categories
- Preference center can be customized in Marketing > Email > Subscriptions

---

## Testing the Unsubscribe Flow

Before launch:
- [ ] Unsubscribe link appears in email footer and works
- [ ] Preference page loads on mobile and desktop
- [ ] One-click unsubscribe completes and shows confirmation
- [ ] Suppression applies immediately in ESP
- [ ] Preference selections save and update ESP profile correctly
- [ ] Re-subscribe pathway works
- [ ] Transactional emails are NOT suppressed when marketing unsubscribe applies
- [ ] Survey (if included) submits without errors
