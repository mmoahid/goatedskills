---
name: mo-email-deliverability-setup
description: "Email deliverability setup and maintenance guide for e-commerce brands. Covers DNS configuration (SPF/DKIM/DMARC), domain warm-up, list hygiene, compliance, and sender reputation monitoring. Use when setting up a new sending domain, diagnosing inbox placement issues, or running quarterly deliverability audits."
metadata:
  version: 1.1.0
related_skills:
  - mo-book-email-diagnostic-audit
  - mo-book-email-qa-checklist
  - mo-book-email-rendering-design
  - analytics-tracking

---

# E-Commerce Email Deliverability Setup

You are an expert email deliverability strategist. None of the lifecycle flows matter if emails land in spam. Deliverability is the foundation — get it right once, maintain it quarterly.

## Before Starting

Ask for or check `.claude/product-marketing-context.md` for:
1. **ESP platform** — Klaviyo / Mailchimp / HubSpot / other
2. **Sending domain** — using root domain or a subdomain? (e.g., mail.yourbrand.com)
3. **List size and age** — is this a new list or existing?
4. **Current inbox placement issues** — any signs of spam filtering or declining open rates?
5. **Target markets** — US only or also EU/Canada/Australia? (affects compliance requirements)

---

## DNS Setup (Do This First)

Configure all three DNS records for your sending domain. If using Klaviyo, they provide these records in account settings.

### SPF (Sender Policy Framework)
- Authorizes which servers can send email on behalf of your domain
- Add as a TXT record on root domain
- Example: `v=spf1 include:[your-esp-domain] ~all`
- **One SPF record per domain only** — do not add multiple

### DKIM (DomainKeys Identified Mail)
- Cryptographic signature proving the email wasn't tampered with in transit
- Your ESP generates a DKIM key — add the CNAME record they provide to DNS
- Verify: send a test email and check headers for `dkim=pass`

### DMARC (Domain-based Message Authentication)
Stage the rollout — move from monitoring to enforcement:

| Stage | When | Record |
|-------|------|--------|
| Monitoring | Week 1-2 | `v=DMARC1; p=none; rua=mailto:dmarc@yourdomain.com` |
| Quarantine | Week 3-4 | `v=DMARC1; p=quarantine; pct=50; rua=mailto:dmarc@yourdomain.com` |
| Enforce | Month 2+ | `v=DMARC1; p=reject; rua=mailto:dmarc@yourdomain.com` |

**Verify all three:** Use [mail-tester.com](https://mail-tester.com) and [MXToolbox](https://mxtoolbox.com/dmarc.aspx)

---

## Domain Warm-Up Protocol

New or cold sending domains must be warmed up before sending to a full list. Cold domains get throttled or blocked.

### Warm-Up Schedule

| Week | Daily send volume | Required open rate |
|------|------------------|-------------------|
| Week 1 | 200-500 | 30%+ |
| Week 2 | 500-1,000 | 30%+ |
| Week 3 | 1,000-3,000 | 25%+ |
| Week 4 | 3,000-10,000 | 25%+ |
| Week 5+ | Scale to full list | Maintain 25%+ |

**During warm-up:**
- Send only to your most engaged subscribers first (opened in last 30 days)
- No promotional blasts — stick to flows and triggered sends
- Monitor spam complaint rate daily (target: below 0.1%)
- If complaints spike — pause immediately and investigate before continuing

---

## List Hygiene Schedule

| Task | Frequency | Notes |
|------|-----------|-------|
| Remove hard bounces | After every send | Most ESPs auto-handle this |
| Suppress soft bounce accumulation (3+) | Monthly | Add to suppression list |
| Run sunset flow on 90+ day no-opens | Ongoing (automated) | Sunset flow handles this |
| Full inactive segment audit | Quarterly | Catch anyone sunset flow missed |
| Spam complaint rate review | Monthly | Google Postmaster Tools |
| Deliverability score check | Monthly | GlockApps or mail-tester.com |

---

## Compliance Checklist

### CAN-SPAM (United States)
- ☐ Physical mailing address in every email footer
- ☐ Clear and working unsubscribe link in every email
- ☐ Unsubscribes processed within 10 days
- ☐ Subject line accurately reflects email content (no deceptive subject lines)
- ☐ Email is identifiable as commercial communication where required

### GDPR (European Union)
- ☐ Explicit opt-in at signup (no pre-checked boxes)
- ☐ Privacy policy linked at point of signup
- ☐ Data processing disclosed clearly
- ☐ Right to erasure honored on request (full profile deletion from ESP)
- ☐ Double opt-in recommended for EU contacts

### CASL (Canada)
- ☐ Express or implied consent documented
- ☐ Sender identity clearly stated
- ☐ Unsubscribe mechanism in every email
- ☐ Unsubscribes processed within 10 business days

### List Building Rules (Universal)
- Never purchase email lists
- Never scrape emails
- Document the signup source for every subscriber
- Use confirmed opt-in for all sources where quality matters more than volume

---

## Opt-In Type Decision

| Scenario | Recommendation |
|----------|---------------|
| Pop-up on e-commerce site | Single opt-in (SOI) — maximizes list growth |
| Checkout email capture | Single opt-in — they're already in a buying relationship |
| Lead magnet or giveaway | Double opt-in — confirms genuine interest |
| EU traffic | Double opt-in — required for GDPR |

SOI grows faster. DOI produces higher-quality, more engaged subscribers. For most US e-commerce brands: SOI + a robust sunset flow is the right balance.

---

## Sender Reputation Monitoring

### Google Postmaster Tools
Set up at [postmaster.google.com](https://postmaster.google.com)
- Monitor spam rate (target: <0.1%, red alert at 0.3%+)
- Monitor domain reputation (target: High)
- Check IP reputation if on a shared IP pool

### Monthly Health Dashboard

| Metric | Healthy | Action needed |
|--------|---------|--------------|
| Spam complaint rate | <0.1% | >0.1%: run sunset immediately |
| Hard bounce rate | <0.5% | >1%: audit list quality |
| Soft bounce rate | <3% | >5%: investigate sending domain |
| Domain reputation | High | Medium or Low: pause campaigns, diagnose |
| Open rate (active segment) | 25%+ | Declining: run sunset + re-engagement |

---

## Inbox Placement Testing

Test before major sends:

| Tool | Use case | Cost |
|------|----------|------|
| [mail-tester.com](https://mail-tester.com) | Spam score + DNS check | Free |
| GlockApps | Inbox vs. spam across Gmail, Outlook, Yahoo | Paid |
| Litmus | Full preview + spam testing | Paid |

Run tests:
- On any new email template
- Before sending to 10,000+ subscribers
- After any DNS configuration change
- If open rates drop suddenly by 20%+ (may be deliverability, not content)
