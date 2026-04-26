## Decision Framework

This is a **conditional "yes, but staged"** — not a binary choice. The 18-month runway is your binding constraint.

---

### First, Clarify What "Moat" Actually Means

| Moat Type | Open-Source Risk | Test |
|-----------|-----------------|------|
| **Data access** | Low | Your data isn't in the 15K lines |
| **Model weights** | Low | Weights ≠ library code |
| **Proprietary algorithms** | High | Is the *implementation* the secret sauce? |
| **Integration/ops** | Very low | Internal tooling, vendor relationships |
| **Speed of iteration** | Medium | Public code slows refactoring |

**Critical question:** Can a competitor replicate your results with the open-sourced library + public data? If yes, your moat was already thin.

---

### The Recruiting Claim: Verify It

Open source *can* help recruiting, but not automatically:

- **Works when:** Library is technically impressive, domain is hot, you have bandwidth to engage community
- **Fails when:** Code is undocumented, team is too small to triage PRs, or it's "throw it over the wall"

With 18 months runway, you probably lack resources for genuine community stewardship. A dead repo hurts recruiting more than no repo.

---

### Recommended Path: Staged Release

| Phase | Timeline | Action | Purpose |
|-------|----------|--------|---------|
| **1. Audit** | Weeks 1-2 | Identify truly proprietary components; separate from infrastructure | Risk mapping |
| **2. Modularize** | Weeks 3-6 | Split into: (a) generic ML infra, (b) domain-specific algorithms | Create clean boundary |
| **3. Open infra** | Month 2-3 | Release generic components (data loaders, training loops, eval frameworks) | Recruiting signal + community goodwill |
| **4. Evaluate** | Month 3-4 | Measure: PR quality, issue volume, recruiting pipeline change | Go/no-go for deeper release |
| **5. Conditional** | Month 4+ | Open algorithms *only if* (a) recruiting working, (b) no competitive replication observed, (c) runway >12 months | Preserve optionality |

---

### Hard Constraints Given 18 Months Runway

- **Don't** open-source if it requires >0.3 FTE to maintain — you need every cycle on product/revenue
- **Don't** open-source algorithms that would let a well-funded competitor close the gap in <6 months
- **Do** use the open release as a *narrative asset* for fundraising (shows technical depth, community building)

---

### Alternative: Strategic Partial Disclosure

If full open-source feels wrong:

- **Research papers** describing techniques (establishes credibility, harder to replicate than it looks)
- **Blog posts** with selective technical depth
- **Conference talks** by your team
- **"Open core"** model: open infrastructure, paid/closed extensions

These give recruiting benefits with controlled commoditization risk.

---

### Bottom Line

Open-source the **plumbing**, protect the **proprietary algorithms** until you either (a) raise more funding, or (b) confirm the algorithms aren't actually the moat you thought they were. Use the release as a controlled experiment with a 2-month evaluation gate.