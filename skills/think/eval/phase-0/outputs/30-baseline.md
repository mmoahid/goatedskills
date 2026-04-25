## Launch Breakdown: Developer CLI Tool on Hacker News

### Monday (Prep Day)

**Product & Landing Page**
- [ ] Verify paid tier signup flow end-to-end ($20/mo → Stripe → account provisioned)
- [ ] Test CLI install from cold state: `curl | sh` or package manager paths
- [ ] Confirm free tier limitations are enforced server-side, not just UI
- [ ] Check mobile rendering of landing page (HN traffic is ~40% mobile)

**Show HN Asset Prep**
- [ ] Draft post title (see options below)
- [ ] Write 2-3 paragraph comment for thread with founder context
- [ ] Prepare GitHub repo link + 1-sentence description for profile
- [ ] Screenshot/gif of CLI in action (HN has no image previews, but thread comments need visual hooks)

**Title Options to A/B Test Mentally**
| Angle | Example |
|-------|---------|
| Problem-first | "Show HN: I built a CLI tool to fix [specific pain]" |
| Traction-first | "Show HN: My open-source CLI hit 1.2k stars, so I added a paid tier" |
| Technical hook | "Show HN: A 12KB CLI that replaces [heavy alternative]" |

**Infrastructure**
- [ ] Alert thresholds set for API/errors
- [ ] Stripe webhook retry logic verified
- [ ] GitHub repo pinned + release notes updated

---

### Tuesday (Launch Day)

| Time (PT) | Action |
|-----------|--------|
| 7:00 AM | Final check: landing page, signup, install |
| 8:00-9:00 AM | **Post Show HN** (optimal: early Pacific, before East Coast lunch) |
| 9:00-11:00 AM | Monitor thread, respond to first comments within 5-10 min |
| 11:00 AM-2:00 PM | Engage substantively; don't defend, add info. Pin key answers if asked |
| 2:00-5:00 PM | Thread decays or hits front page. Shift to Twitter/Reddit cross-post if momentum |

**Response Rules**
- Answer technical questions with CLI examples, not marketing speak
- If pricing criticized: explain free tier scope, don't justify $20
- If compared to [X]: acknowledge, differentiate on specific workflow

---

### Wednesday-Friday (Harvest)

**Immediate**
- [ ] Email captured free users: onboarding sequence, not upsell yet
- [ ] GitHub issues triaged from HN traffic spike
- [ ] Stripe churn watch: HN browsers convert lower, watch first 48hr cancellation rate

**Content Repurposing**
- [ ] Blog post: "What we learned from our Show HN launch" (data: traffic, conversion, surprises)
- [ ] Twitter thread with CLI tips using actual HN feedback
- [ ] Lobste.rs, r/programming cross-post if HN went well

---

### Key Risks to Pre-Mortem

| Risk | Mitigation |
|------|------------|
| "Who's paying $20 for this?" | Free tier must be genuinely usable; have specific paid feature list ready |
| Install fails on M1/ARM/WSL | Test matrix Monday; have `uname -m` detection solid |
| GitHub stars ≠ product-market fit | Don't lean on stars in post; focus on problem solved |
| HN front page → server crash | Static landing page, CDN-enabled, API rate-limits generous but bounded |

---

### What *Not* To Do

- Don't post at midnight PT (dead zone)
- Don't ask friends to upvote (HN detects, penalizes)
- Don't argue in comments with "you're not the target user"
- Don't launch Friday (support debt over weekend, lower HN engagement)