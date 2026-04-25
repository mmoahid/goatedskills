I'll apply the pre-mortem pattern: imagine this hiring strategy failed spectacularly, then work backward to identify why.

---

## PRE-MORTEM: "Q3 Hiring Catastrophe — Post-Mortem from December 2024"

**The failure:** We hired 4 engineers instead of 20, burned $800K in recruiting costs and signing bonuses, two of our original 12 engineers quit, and we had to do a layoff. Runway collapsed from ~18 months to ~10 months.

Working backward to causes:

---

### FAILURE BRANCH 1: Capacity & Bandwidth Collapse

**What killed us:** One recruiter cannot hire 20 senior engineers in 90 days. That's ~2.2 hires/week with ~30-day time-to-fill for seniors (optimistic). Our recruiter was drowning by week 3, candidate experience cratered, offers went stale.

**The math we ignored:** 20 senior hires × ~40 interviews each × ~5 hours per full loop = 4,000 hours of engineering time. Our 12 engineers would spend ~30% of Q3 interviewing instead of building. The 50% onsite requirement added 3-5 days of scheduling friction per candidate.

---

### FAILURE BRANCH 2: Compensation & Market Mismatch

**What killed us:** P75 SF Bay for seniors is ~$380-450K TC. For remote hires, we competed with Google/Meta's global remote programs. For onsite, we had no SF office (implied but not stated—classic assumption gap). Remote candidates at p75 SF rates were suspicious ("why overpay me?") or used us as leverage. Onsite candidates balked at relocating for a 12-person startup with 10 months of runway visibility.

**The cash hemorrhage:** 20 × $400K average = $8M annual burn in new salaries alone. Our $4M raise was already 6 months spent; remaining ~$2-3M couldn't cover Q4 payroll expansion.

---

### FAILURE BRANCH 3: Dilution & Cultural Fracture

**What killed us:** We grew 167% in one quarter. The original 12 engineers lost context, mentorship broke down (no senior-to-senior onboarding ratio), and the 50/50 remote/onsite split created two information hierarchies. Decisions slowed to consensus-by-Slack-thread. Two founding engineers quit rather than manage the chaos.

---

### FAILURE BRANCH 4: "Senior" Definition Collapse

**What killed us:** Desperation to hit the 20 number lowered bars by week 6. We hired "senior" engineers who were senior at larger companies but couldn't operate in our ambiguity. Three were PIP'd or managed out by month 5—more burn, more team trauma.

---

## ROOT CAUSE SYNTHESIS

| Assumption in Strategy | Fatal Flaw |
|------------------------|-----------|
| "20 seniors in Q3" | 10× current hiring velocity with 1 recruiter |
| "50/50 remote/onsite" | No infrastructure for either; SF office missing; two-class culture |
| "P75 SF Bay" | Misaligned with stage risk; cash-inefficient; attracts wrong risk-profile |
| Implicit: "more engineers = more velocity" | Ignored onboarding drag, management vacuum, cultural dilution |

---

## FINAL ANSWER

**The strategy fails on at least four independent vectors: recruiter capacity, cash sustainability, cultural integration, and talent quality at speed.** 

**Stress-test adjustments:**
- **Cap Q3 hiring at 4-6 seniors** (1 recruiter's sustainable capacity)
- **Pick one model** (remote-first with occasional offsites, or single hub) until ~30 engineers
- **Pay p65-70 with heavy equity** to filter for startup-risk-acceptant candidates
- **Hire 1-2 engineering managers first** or promote internally before adding 20 individual contributors
- **Model cash**: 20 seniors consumes ~$2M in first-quarter costs (signing, relocation, prorated salary); verify against actual remaining runway post-6-months burn

The original strategy reads like a plan to spend investor money on headcount signaling rather than engineered organizational growth.