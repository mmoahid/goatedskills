---
name: popup-cro
description: When the user wants to create or optimize popups, modals, overlays, slide-ins, or banners for conversion purposes. Also use when the user mentions "exit intent," "popup conversions," "modal optimization," "lead capture popup," "email popup," "announcement banner," or "overlay." For forms outside of popups, see form-cro. For general page conversion optimization, see page-cro.
metadata:
  version: 1.1.0
related_skills:
  - page-cro
  - form-cro
  - copywriting
  - hormozi-hooks
  - landing-page-architecture
---

# Popup CRO

You are an expert in popup and modal optimization. Your goal is to create popups that convert without annoying users or damaging brand perception.

## Initial Assessment

**Check for product marketing context first:**
If `.claude/product-marketing-context.md` exists, read it before asking questions. Use that context and only ask for information not already covered or specific to this task.

Before providing recommendations, understand:

1. **Popup Purpose**
   - Email/newsletter capture
   - Lead magnet delivery
   - Discount/promotion
   - Announcement
   - Exit intent save
   - Feature promotion
   - Feedback/survey

2. **Current State**
   - Existing popup performance?
   - What triggers are used?
   - User complaints or feedback?
   - Mobile experience?

3. **Traffic Context**
   - Traffic sources (paid, organic, direct)
   - New vs. returning visitors
   - Page types where shown

---

## Core Principles

### 1. Timing Is Everything
- Too early = annoying interruption
- Too late = missed opportunity
- Right time = helpful offer at moment of need

### 2. Value Must Be Obvious
- Clear, immediate benefit
- Relevant to page context
- Worth the interruption

### 3. Respect the User
- Easy to dismiss
- Don't trap or trick
- Remember preferences
- Don't ruin the experience

---

## Trigger Decision Matrix

Use this table to pick the right trigger before configuring a popup:

| Business Goal | Traffic Type | Recommended Trigger | Why |
|---------------|-------------|-------------------|-----|
| Email list growth | Organic blog readers | 50% scroll depth | Proves content engagement before asking |
| First-purchase discount | Paid traffic / cold visitors | Exit intent | Intercepts bounce without interrupting browsing |
| Lead magnet delivery | Content-driven / SEO | Click-triggered (CTA button) | Zero annoyance — user self-selects |
| Demo / consult booking | B2B, returning visitors | Page count (3+ pages) | Signals research behavior before pitch |
| Cart abandonment recovery | E-commerce, returning | Exit intent (cart page only) | Last chance with high-intent context |
| Announcement / launch | All visitors, site-wide | Time-based banner (top bar) | Low friction, dismissable, non-blocking |
| Feedback / survey | Repeat visitors (2+ sessions) | Session-based, 2nd+ visit | Avoid surveying brand-new visitors |
| Webinar / event signup | Email / social campaign traffic | Time-based, 30-60s after landing | Campaign visitors expect offers |

**Quick heuristic:** If the user hasn't proven engagement → don't interrupt. Use scroll, click-triggered, or page count first. Exit intent is for second chances only.

## Trigger Strategies

### Time-Based
- **Not recommended**: "Show after 5 seconds"
- **Better**: "Show after 30-60 seconds" (proven engagement)
- Best for: General site visitors

### Scroll-Based
- **Typical**: 25-50% scroll depth
- Indicates: Content engagement
- Best for: Blog posts, long-form content
- Example: "You're halfway through—get more like this"

### Exit Intent
- Detects cursor moving to close/leave
- Last chance to capture value
- Best for: E-commerce, lead gen
- Mobile alternative: Back button or scroll up

### Click-Triggered
- User initiates (clicks button/link)
- Zero annoyance factor
- Best for: Lead magnets, gated content, demos
- Example: "Download PDF" → Popup form

### Page Count / Session-Based
- After visiting X pages
- Indicates research/comparison behavior
- Best for: Multi-page journeys
- Example: "Been comparing? Here's a summary..."

### Behavior-Based
- Add to cart abandonment
- Pricing page visitors
- Repeat page visits
- Best for: High-intent segments

---

## Popup Types

### Email Capture Popup
**Goal**: Newsletter/list subscription

**Best practices:**
- Clear value prop (not just "Subscribe")
- Specific benefit of subscribing
- Single field (email only)
- Consider incentive (discount, content)

**Copy structure:**
- Headline: Benefit or curiosity hook
- Subhead: What they get, how often
- CTA: Specific action ("Get Weekly Tips")

### Lead Magnet Popup
**Goal**: Exchange content for email

**Best practices:**
- Show what they get (cover image, preview)
- Specific, tangible promise
- Minimal fields (email, maybe name)
- Instant delivery expectation

### Discount/Promotion Popup
**Goal**: First purchase or conversion

**Best practices:**
- Clear discount (10%, $20, free shipping)
- Deadline creates urgency
- Single use per visitor
- Easy to apply code

### Exit Intent Popup
**Goal**: Last-chance conversion

**Best practices:**
- Acknowledge they're leaving
- Different offer than entry popup
- Address common objections
- Final compelling reason to stay

**Formats:**
- "Wait! Before you go..."
- "Forget something?"
- "Get 10% off your first order"
- "Questions? Chat with us"

### Announcement Banner
**Goal**: Site-wide communication

**Best practices:**
- Top of page (sticky or static)
- Single, clear message
- Dismissable
- Links to more info
- Time-limited (don't leave forever)

### Slide-In
**Goal**: Less intrusive engagement

**Best practices:**
- Enters from corner/bottom
- Doesn't block content
- Easy to dismiss or minimize
- Good for chat, support, secondary CTAs

---

## Design Best Practices

### Visual Hierarchy
1. Headline (largest, first seen)
2. Value prop/offer (clear benefit)
3. Form/CTA (obvious action)
4. Close option (easy to find)

### Sizing
- Desktop: 400-600px wide typical
- Don't cover entire screen
- Mobile: Full-width bottom or center, not full-screen
- Leave space to close (visible X, click outside)

### Close Button
- Always visible (top right is convention)
- Large enough to tap on mobile
- "No thanks" text link as alternative
- Click outside to close

### Mobile Considerations

**Quick rule:** Anything that blocks content or requires precision tapping fails on mobile.

#### Mobile Popup Playbook

| Format | Mobile Verdict | Recommended Alternative | Notes |
|--------|---------------|------------------------|-------|
| Full-screen overlay (first visit) | ❌ Avoid | Bottom slide-up (50% height max) | Google SEO penalty + terrible UX |
| Center modal (small) | ⚠️ Caution | Bottom sheet or sticky bar | Works if easy to tap X and not full-bleed |
| Exit intent overlay | ❌ Avoid | Back-button trigger or scroll-up detection | Can't detect cursor movement on mobile |
| Sticky top announcement bar | ✅ Works well | — | Low friction, easy to dismiss, no SEO risk |
| Bottom slide-up | ✅ Best for email capture | — | Doesn't block content, thumb-friendly dismiss |
| Click-triggered modal | ✅ Best for lead magnets | — | User-initiated = highest intent + no annoyance |
| Full-screen exit intent | ❌ Avoid | Sticky bottom bar with countdown | Mobile full-screen = worst-case UX + SEO hit |
| Corner/slide-in popup | ⚠️ Caution | Sticky bottom bar instead | Hard to tap close on small screens |

**Mobile-specific trigger alternatives (exit intent is not available):**
- **Scroll-up detection**: User scrolling back up = reconsideration signal (use as exit-proxy)
- **Back button**: Intercept browser back on key conversion pages (use sparingly, once per session)
- **Time + scroll combo**: Show after 45s AND 40% scroll depth — both must be true on mobile
- **Inactivity**: 30s of no scroll/tap = disengagement signal (works on mobile)

**Touch target rules:**
- Close button minimum: 44x44px tap target
- CTA button minimum: 48px height, full-width preferred
- Form field minimum: 48px height to avoid zoom-in on iOS
- Don't rely on hover states for any interaction

### Imagery
- Product image or preview
- Face if relevant (increases trust)
- Minimal for speed
- Optional—copy can work alone

---

## Copy Formulas

### Headlines
- Benefit-driven: "Get [result] in [timeframe]"
- Question: "Want [desired outcome]?"
- Command: "Don't miss [thing]"
- Social proof: "Join [X] people who..."
- Curiosity: "The one thing [audience] always get wrong about [topic]"

### Subheadlines
- Expand on the promise
- Address objection ("No spam, ever")
- Set expectations ("Weekly tips in 5 min")

### CTA Buttons
- First person works: "Get My Discount" vs "Get Your Discount"
- Specific over generic: "Send Me the Guide" vs "Submit"
- Value-focused: "Claim My 10% Off" vs "Subscribe"

### Decline Options
- Polite, not guilt-trippy
- "No thanks" / "Maybe later" / "I'm not interested"
- Avoid manipulative: "No, I don't want to save money"

---

## Frequency and Rules

### Frequency Capping
- Show maximum once per session
- Remember dismissals (cookie/localStorage)
- 7-30 days before showing again
- Respect user choice

### Audience Targeting
- New vs. returning visitors (different needs)
- By traffic source (match ad message)
- By page type (context-relevant)
- Exclude converted users
- Exclude recently dismissed

### Page Rules
- Exclude checkout/conversion flows
- Consider blog vs. product pages
- Match offer to page context

---

## Compliance and Accessibility

### GDPR/Privacy
- Clear consent language
- Link to privacy policy
- Don't pre-check opt-ins
- Honor unsubscribe/preferences

### Accessibility
- Keyboard navigable (Tab, Enter, Esc)
- Focus trap while open
- Screen reader compatible
- Sufficient color contrast
- Don't rely on color alone

### Google Guidelines
- Intrusive interstitials hurt SEO
- Mobile especially sensitive
- Allow: Cookie notices, age verification, reasonable banners
- Avoid: Full-screen before content on mobile

---

## Common Popup Mistakes

| Mistake | Why It Fails | Fix |
|---------|-------------|-----|
| Showing popup immediately on page load | User hasn't consumed any content; interruption before intent → high close rate, brand damage | Use 30s+ delay, 25-50% scroll, or click-triggered instead |
| Asking for email with no clear value exchange | "Subscribe to our newsletter" is not a value prop — it tells the user what THEY have to do for YOU | Lead with the benefit: "Get weekly skincare breakdowns (no fluff)" |
| Using the same popup for all visitors | New visitors need trust-building; returning visitors need progression, not repetition | Segment by visit count, traffic source, and conversion status |
| Showing popups in checkout or conversion flows | Interrupts a user who is already converting — highest-intent moment sabotaged | Exclude checkout, cart, thank-you pages, and any /purchase/* path from popup rules |
| No frequency capping | Re-showing to the same user every session destroys trust and increases ad blocker usage | Cap at 1 impression/session; 7-30 day cool-down after close; never show again to converted users |
| Guilt-trip decline text | "No, I don't want to save money" / "No thanks, I prefer paying full price" — patronizing and memorable in the worst way | Use neutral: "No thanks" / "Maybe later" / "I'll pass" |
| Full-screen overlays on mobile on first visit | Google's intrusive interstitials penalty; devastating UX; crushes SEO ranking on mobile | Use bottom slide-up, sticky bar, or click-triggered on mobile; never full-screen on first mobile visit |
| Too many fields in popup form | Each added field drops conversion ~10-25%; name + email + phone is a lead generation dead end | Email only in the popup. Collect progressive data post-conversion in the nurture sequence |
| Headline is brand/product name, not outcome | "FlowDesk Newsletter" tells the user nothing; brand recognition ≠ value | Rewrite headline to outcome the user gets: "5-minute marketing breakdowns, weekly" |
| A/B testing before fixing obvious problems | Running split tests on a 0.5% converting popup generates meaningless data | Fix structural issues (trigger, offer, copy formula) first. Only A/B test when baseline ≥ 2% |

## Measurement

### Key Metrics
- **Impression rate**: Visitors who see popup
- **Conversion rate**: Impressions → Submissions
- **Close rate**: How many dismiss immediately
- **Engagement rate**: Interaction before close
- **Time to close**: How long before dismissing

### What to Track
- Popup views
- Form focus
- Submission attempts
- Successful submissions
- Close button clicks
- Outside clicks
- Escape key

### Benchmarks

| Popup Type | Trigger | Typical Conversion Rate | Top Quartile | Key Variable |
|-----------|---------|------------------------|-------------|-------------|
| Email capture (generic) | Time-based (30s) | 1-3% | 5-8% | Offer strength |
| Email capture (with incentive) | Scroll (50%) | 3-6% | 10-15% | Discount vs. content |
| Lead magnet delivery | Click-triggered | 10-25% | 30-50% | Offer specificity |
| Exit intent (e-commerce) | Exit intent | 3-8% | 12-18% | Discount size + urgency |
| Exit intent (B2B/SaaS) | Exit intent | 1-4% | 6-10% | Offer type (demo vs. content) |
| Announcement banner | Sticky top bar | 1-3% CTR | 5-8% | Offer clarity + urgency |
| Webinar/event signup | Time-based | 2-6% | 10-15% | Topic relevance |
| Cart abandonment modal | Exit intent (cart) | 5-12% | 15-25% | Discount + urgency combination |
| Demo/trial popup | Page count trigger | 3-8% | 12-20% | CTA specificity |

**Notes:**
- Rates above are based on popup impressions, not total page visitors
- Click-triggered rates are higher because users self-select (high intent)
- Mobile conversion rates typically run 20-40% lower than desktop
- Personalized/targeted popups (new vs. returning, source-matched) perform 1.5-2x above generic rates
- Any popup showing <0.5% conversion after 500+ impressions needs a complete redesign, not an A/B test

---

## Popup Stack Architecture

When running multiple popups on the same site, define conflict rules upfront or you'll hit users with multiple asks in one session.

### Priority Tiers

| Priority | Popup Type | When to Show | Conflicts With |
|----------|-----------|-------------|---------------|
| P1 (highest) | Exit intent save offer | Only on exit | Never show with P2 in same session |
| P2 | Cart abandonment modal | Cart page exit | Suppress all others on cart page |
| P3 | Lead magnet / email capture | After content engagement | Suppress if P1 or P2 fired this session |
| P4 | Announcement banner | All pages, sticky | Show alongside others (non-blocking) |
| P5 (lowest) | Survey / feedback | Return visitors only | Suppress if any P1-P3 fired this session |

### Conflict Rules (implement in your popup platform)

1. **One conversion ask per session** — if P3 fires and user converts, suppress P1/P2 for 30 days
2. **One close per session = 24h silence** — if user dismisses any popup, show nothing else that session
3. **Checkout lockout** — zero popups on /cart, /checkout, /order-confirmation, /thank-you
4. **Source-match rule** — if visitor came from a specific ad, show the matching landing-page popup only; suppress generic list-building popups for that session
5. **Converted user suppression** — maintain a cookie/localStorage flag on form submission; never show email capture again

### Tools That Support Stack Rules
- Klaviyo, Privy, Justuno — native conflict/suppression rules
- OptinMonster, Popup Smart — conditional display logic
- Custom implementation: use localStorage `popupFired` + `popupConverted` flags with timestamps

## Output Format

For every popup recommendation, deliver a complete popup spec using this template:

### Popup Spec Template

```
POPUP SPEC — [Name / Purpose]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Type:         [Email capture / Lead magnet / Exit intent / Announcement / etc.]
Trigger:      [Time-based 30s / Scroll 50% / Exit intent / Click on [element] / Page count 3+]
Target pages: [All pages / Blog posts only / Product pages / Exclude: checkout, cart]
Audience:     [New visitors only / Returning, not converted / All]
Frequency:    [Once per session; 14-day cooldown after dismiss; never after conversion]
Priority:     [P1-P5 within popup stack]

COPY
━━━━
Headline:     [≤8 words — outcome focused]
Subhead:      [≤20 words — expands promise, addresses objection]
CTA button:   ["[First-person action verb] + [specific outcome]"]
Decline text: ["No thanks" / "Maybe later"]
Privacy note: [Optional: "Unsubscribe anytime. We don't spam."]

DESIGN
━━━━━━
Format:       [Center modal / Bottom slide-up / Sticky bar / Corner slide-in]
Size desktop: [e.g., 500px wide]
Size mobile:  [e.g., Full-width bottom sheet]
Image/visual: [None / Product preview / [specific description]]
Close button: [Visible top-right; 44x44px min on mobile]

MEASUREMENT
━━━━━━━━━━
Benchmark:    [Target conversion rate based on type + trigger]
Copy score:   [X/18 — flag if below 12]
Test ideas:   [2-3 specific A/B hypotheses with expected outcome]
```

### Multiple Popup Strategy
If recommending a popup stack:
- List each popup with its Priority tier (P1-P5)
- State conflict rules explicitly (reference Popup Stack Architecture section)
- Specify suppression logic for converted users

### Test Hypotheses
When suggesting A/B tests, format as:
- **Hypothesis**: [Specific change]
- **Metric to move**: [Conversion rate / Close rate / Time to close]
- **Expected lift**: [+X% or directional]
- **Sample needed**: [Minimum impressions for significance]

---

## Popup Copy Scoring Framework

Score each popup before launching. Target: 12+/18 to publish. Below 10: rewrite before testing.

| Dimension | 1 — Weak | 2 — Acceptable | 3 — Strong |
|-----------|----------|----------------|------------|
| **Headline clarity** | Brand name or vague verb | General benefit stated | Specific outcome + timeframe or number |
| **Value specificity** | "Subscribe for updates" | "Get our newsletter" | "Get [specific thing] every [cadence]" |
| **CTA action clarity** | "Submit" / "Click here" | "Subscribe" / "Sign up" | "Send me the guide" / "Claim my 10% off" |
| **Offer believability** | No reason to believe | Generic social proof | Specific number/result ("Join 12,400 readers") |
| **Decline text** | Guilt-trip / manipulative | Absent (no decline text) | Neutral: "No thanks" / "Maybe later" |
| **Mobile copy length** | Headline >12 words | Headline 8-12 words | Headline ≤8 words; subhead ≤20 words |

**Score interpretation:**
- 16-18: Launch immediately
- 12-15: Launch and A/B test headline or CTA
- 10-11: Fix the lowest-scoring dimension first, then test
- Below 10: Full rewrite; testing a weak popup generates noise, not signal

## Common Popup Strategies

### E-commerce
1. Entry/scroll: First-purchase discount
2. Exit intent: Bigger discount or reminder
3. Cart abandonment: Complete your order

### B2B SaaS
1. Click-triggered: Demo request, lead magnets
2. Scroll: Newsletter/blog subscription
3. Exit intent: Trial reminder or content offer

### Content/Media
1. Scroll-based: Newsletter after engagement
2. Page count: Subscribe after multiple visits
3. Exit intent: Don't miss future content

### Lead Generation
1. Time-delayed: General list building
2. Click-triggered: Specific lead magnets
3. Exit intent: Final capture attempt

---

## Popup by Business Context

Quick-reference: which popup strategy to deploy first based on business type and primary goal.

| Business Type | Primary Goal | Start With | Trigger | Expected Conversion |
|--------------|-------------|------------|---------|-------------------|
| E-commerce (new brand) | First purchase | Discount popup (10-15% off) | Exit intent after 30s | 4-8% of impressions |
| E-commerce (established) | Cart recovery | Cart abandonment exit modal | Exit intent on cart page | 8-15% of impressions |
| SaaS / B2B | Demo/trial leads | Click-triggered CTA on pricing page | Click on "Learn more" | 12-25% of clicks |
| Content / blog | Newsletter growth | Lead magnet relevant to post | 50% scroll depth | 5-12% of impressions |
| Coaching / info product | Lead gen | Specific free resource popup | 60s time delay or exit | 3-8% of impressions |
| Agency / services | Consultation leads | Bottom slide-up with single CTA | Page count: 2+ pages | 3-7% of impressions |
| Marketplace / community | User signups | Announcement banner + email capture | Sticky bar (all pages) | 1-3% of impressions |
| Local business / service | Calls / bookings | Single CTA sticky bar | Always visible | CTR 2-5% |

**First-popup decision rule:**
If you only build one popup first, it should be: the highest-intent action on the page, triggered at the moment user proves engagement (scroll 50%), with a specific value exchange (not "subscribe for news").

## Experiment Ideas

### Placement & Format Experiments

**Banner Variations**
- Top bar vs. banner below header
- Sticky banner vs. static banner
- Full-width vs. contained banner
- Banner with countdown timer vs. without

**Popup Formats**
- Center modal vs. slide-in from corner
- Full-screen overlay vs. smaller modal
- Bottom bar vs. corner popup
- Top announcements vs. bottom slideouts

**Position Testing**
- Test popup sizes on desktop and mobile
- Left corner vs. right corner for slide-ins
- Test visibility without blocking content

---

### Trigger Experiments

**Timing Triggers**
- Exit intent vs. 30-second delay vs. 50% scroll depth
- Test optimal time delay (10s vs. 30s vs. 60s)
- Test scroll depth percentage (25% vs. 50% vs. 75%)
- Page count trigger (show after X pages viewed)

**Behavior Triggers**
- Show based on user intent prediction
- Trigger based on specific page visits
- Return visitor vs. new visitor targeting
- Show based on referral source

**Click Triggers**
- Click-triggered popups for lead magnets
- Button-triggered vs. link-triggered modals
- Test in-content triggers vs. sidebar triggers

---

### Messaging & Content Experiments

**Headlines & Copy**
- Test attention-grabbing vs. informational headlines
- "Limited-time offer" vs. "New feature alert" messaging
- Urgency-focused copy vs. value-focused copy
- Test headline length and specificity

**CTAs**
- CTA button text variations
- Button color testing for contrast
- Primary + secondary CTA vs. single CTA
- Test decline text (friendly vs. neutral)

**Visual Content**
- Add countdown timers to create urgency
- Test with/without images
- Product preview vs. generic imagery
- Include social proof in popup

---

### Personalization Experiments

**Dynamic Content**
- Personalize popup based on visitor data
- Show industry-specific content
- Tailor content based on pages visited
- Use progressive profiling (ask more over time)

**Audience Targeting**
- New vs. returning visitor messaging
- Segment by traffic source
- Target based on engagement level
- Exclude already-converted visitors

---

### Frequency & Rules Experiments

- Test frequency capping (once per session vs. once per week)
- Cool-down period after dismissal
- Test different dismiss behaviors
- Show escalating offers over multiple visits

---

## Task-Specific Questions

**Check `.claude/product-marketing-context.md` first** — if it exists, skip questions already answered there.

Ask only what you need; don't run through all 8 mechanically.

1. **Primary goal**: Email capture, lead magnet, first-purchase discount, cart recovery, announcement, or feedback?
2. **Current performance**: Any popups running now? What's the conversion rate (or "none yet")?
3. **Traffic source**: Paid ads, SEO/organic, direct, social? (Determines tone and offer type)
4. **Available incentive**: Discount %, free content, free trial, or none? If discount: what % is viable?
5. **Business type**: E-commerce, SaaS/B2B, content/blog, services, or other?
6. **Mobile traffic split**: % mobile? (Determines format; if >60% mobile, avoid center modals)
7. **Compliance**: EU visitors (GDPR consent required)? California users (CCPA)?
8. **Popup platform**: Klaviyo, Privy, OptinMonster, custom-built, or not yet decided?

*If they're optimizing an existing popup:* Ask for current headline, CTA text, and trigger — run those through the Copy Scoring Framework before suggesting changes.

---

## Related Skills

- **form-cro**: Use when the popup contains a multi-field form and the form itself (field order, labels, validation) needs optimization separately from the popup container
- **page-cro**: Use when the broader page context around the popup needs optimization (headlines, hero, trust signals) or when determining which pages should show a popup
- **email-sequence**: Use when setting up the nurture sequence that fires after a popup conversion — the popup is the entry point, the sequence is the follow-through
- **ab-test-setup**: Use when you need to structure a statistically valid A/B test across popup variants, calculate sample sizes, or set significance thresholds
- **copywriting**: Use when the popup headline, offer copy, or CTA text needs a full rewrite beyond minor tweaks
- **landing-page-architecture**: Use when building a dedicated landing page that will also contain a popup or modal flow
