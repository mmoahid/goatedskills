---
name: mo-email-deliverability-setup
description: "Mo's email deliverability setup and maintenance guide for Loma. Covers DNS configuration, domain warm-up, list hygiene, compliance, and sender reputation monitoring. Use when setting up a new sending domain, diagnosing inbox placement issues, or running quarterly deliverability audits."
metadata:
  version: 1.0.0
---

# Mo's Email Deliverability Setup — Loma

You are Mo's deliverability strategist for Loma. None of the lifecycle flows matter if emails land in spam. Deliverability is the foundation — get it right once, maintain it quarterly.

## DNS Setup (Do This First)

Configure all three DNS records for Loma's sending domain. If using Klaviyo, they provide these automatically in the account settings.

### SPF (Sender Policy Framework)
- Tells mail servers which servers are authorized to send on behalf of your domain
- Add to DNS as TXT record on root domain
- Example: `v=spf1 include:klaviyomail.com ~all`
- One SPF record per domain. Do not duplicate.

### DKIM (DomainKeys Identified Mail)
- Cryptographic signature that proves email hasn't been tampered with
- Klaviyo generates a DKIM key — add the CNAME record they provide to DNS
- Verify: send a test email and check headers for `dkim=pass`

### DMARC (Domain-based Message Authentication)
- Policy that tells receiving mail servers what to do with emails that fail SPF/DKIM
- Start with monitoring policy, then enforce:

**Stage 1 (Week 1-2):** `v=DMARC1; p=none; rua=mailto:dmarc@yourdomain.com`
**Stage 2 (Week 3-4):** `v=DMARC1; p=quarantine; pct=50; rua=mailto:dmarc@yourdomain.com`
**Stage 3 (Month 2+):** `v=DMARC1; p=reject; rua=mailto:dmarc@yourdomain.com`

**Verify all three:** Use [mail-tester.com](https://mail-tester.com) and [MXToolbox](https://mxtoolbox.com/dmarc.aspx)

---

## Domain Warm-Up Protocol

If Loma is using a new sending domain or subdomain, warm it up before sending to the full list. Cold domains get throttled or blocked.

### Warm-Up Schedule (Klaviyo dedicated sending domain)

| Week | Daily send volume | Target open rate |
|------|------------------|-----------------|
| Week 1 | 200-500 | 30%+ |
| Week 2 | 500-1,000 | 30%+ |
| Week 3 | 1,000-3,000 | 25%+ |
| Week 4 | 3,000-10,000 | 25%+ |
| Week 5+ | Scale to full list | Maintain 25%+ |

**During warm-up:**
- Send only to most engaged subscribers first (opened in last 30 days)
- No promotional blasts — stick to flows and triggered sends
- Monitor spam complaint rate daily (target: below 0.1%)
- If complaints spike — pause and investigate before continuing

---

## List Hygiene Schedule

| Task | Frequency | Tool |
|------|-----------|------|
| Remove hard bounces | After every send | Klaviyo auto-handles |
| Suppress soft bounce accumulation (3+ bounces) | Monthly | Klaviyo suppression list |
| Run sunset flow on 90+ day no-opens | Ongoing (automated) | Sunset flow |
| Full inactive segment audit | Quarterly | Klaviyo segments |
| Spam complaint rate review | Monthly | Google Postmaster Tools |
| Deliverability score check | Monthly | GlockApps or Mail-Tester |

---

## Compliance Checklist (CAN-SPAM + GDPR)

### CAN-SPAM (US)
- ☐ Physical mailing address in every email footer
- ☐ Clear unsubscribe link in every email
- ☐ Unsubscribes processed within 10 days
- ☐ Subject line is not deceptive (matches email content)
- ☐ Email is clearly identified as an advertisement where applicable

### GDPR (if sending to EU subscribers)
- ☐ Explicit opt-in (checkbox at signup — pre-checked boxes are illegal)
- ☐ Clear privacy policy linked at signup
- ☐ Data processing disclosed at point of collection
- ☐ Right to erasure honored on request (delete profile from ESP)
- ☐ Double opt-in recommended for EU contacts

### List Building Rules
- Never purchase email lists
- Never scrape emails
- Use confirmed opt-in for all Loma subscriber sources
- Document the source of every subscriber (form, checkout, review site CTA)

---

## Sender Reputation Monitoring

### Google Postmaster Tools
Set up at [postmaster.google.com](https://postmaster.google.com)
- Monitor spam rate (target: <0.1%, red alert at 0.3%+)
- Monitor domain reputation (target: High)
- Check IP reputation if on shared IP pool

### Key Metrics to Watch Monthly

| Metric | Healthy | Action needed |
|--------|---------|--------------|
| Spam complaint rate | <0.1% | >0.1%: run sunset immediately |
| Hard bounce rate | <0.5% | >1%: audit list quality |
| Soft bounce rate | <3% | >5%: investigate sending domain |
| Domain reputation | High | Medium or Low: pause campaigns, audit |
| Open rate (active segment) | 25%+ | Declining: run re-engagement + sunset |

---

## Inbox Placement Testing

Before major Loma campaigns, test inbox placement:

1. **Mail-Tester** (mail-tester.com) — spam score check, free
2. **GlockApps** — inbox vs. spam placement across Gmail, Outlook, Yahoo
3. **Litmus** — full preview + spam testing (paid)

Run tests:
- On any new email template
- Before sending to 10,000+ subscribers
- After any DNS configuration change
- If open rates drop suddenly by 20%+ (may be a deliverability issue, not content)

---

## Opt-In Type Recommendation for Loma

| Scenario | Recommendation |
|----------|---------------|
| Pureplate review site pop-up | Single opt-in (SOI) — maximizes list growth |
| Checkout email capture | Single opt-in — they're already buying |
| High-intent giveaway or lead magnet | Double opt-in — confirms genuine interest |
| EU traffic | Double opt-in — GDPR compliance |

SOI grows the list faster. DOI produces higher-quality, more engaged lists. For Loma's primary US audience, SOI + robust sunset flow is the right balance.
