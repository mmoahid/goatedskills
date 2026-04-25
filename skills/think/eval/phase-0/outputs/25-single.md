I'll apply the pre-mortem pattern by imagining this on-call design has already failed, then working backward to identify how it broke.

---

## PRE-MORTEM: "The Rotation Collapsed"

**Final failure state (Month 18):** Burnout-driven attrition has hollowed out the team. Critical pages are missed during handoffs. The engineering manager is effectively on-call 24/7 and threatening to quit. The remaining SREs are refusing to carry secondary pagers. Leadership is discussing outsourcing on-call entirely.

---

## Reverse-Timeline Failure Analysis

### Phase 4: The Collapse (Months 12-18)

**What broke:** The 30-minute escalation threshold became a trap. As page volume increased or team grew to 18, the EM received 15+ escalations weekly, destroying their ability to do strategic work. They stopped responding reliably, breaking the safety net. Meanwhile, the 1-week shift length meant burned-out engineers carried trauma directly into their next rotation with no recovery window.

**Root cause working backward:** The design assumed escalation *volume* would stay flat and that EM availability was infinite.

---

### Phase 3: The Erosion (Months 6-12)

**What broke:** Follow-the-sun handoffs became information loss events. With 3 time zones and growing team, "primary + secondary" became ambiguous—was secondary in *this* timezone or the *next*? Incident context diluted across 6 handoffs/week. Secondary role atrophied into "person who also gets woken up" rather than "structured backup."

**Root cause working backward:** The design conflated geographic distribution with operational redundancy. Adding people increased handoff complexity linearly while assuming coordination cost was constant.

---

### Phase 2: The Stress Fractures (Months 3-6)

**What broke:** The 1-week shift proved too short for psychological recovery but too long for sustained intensity. After a bad week, engineers needed 2-3 weeks to normalize sleep; instead they re-entered rotation in 5-11 weeks depending on team size. As team grew from 12 to 16, individual frequency dropped, but *anticipatory anxiety* increased—longer gaps between shifts meant skill atrophy and dread.

**Root cause working backward:** Fixed 1-week shifts don't scale emotionally; the design optimized for calendar fairness, not human recovery curves.

---

### Phase 1: The Design Assumptions (Day 0)

**What was fragile:**
- **"Primary + secondary"** assumed both roles were equally trained and available; growth creates specialization drift
- **30-minute escalation** assumed EM context was transferrable and that this protected engineers; actually it trained the team to defer judgment
- **Follow-the-sun** assumed 3 time zones × 2 people = seamless coverage; ignored the 2-4 "triple-handoff" windows daily where no timezone owns continuity

---

## Structural Degradation Pathways

| Stressor | Failure Mode |
|----------|-------------|
| Team grows to 18+ | Rotation frequency drops below skill maintenance threshold; on-call becomes unfamiliar, scary |
| Page volume ↑ 50% | 30-min escalations flood EM; secondary becomes de facto primary without authority |
| Team grows to 24+ | Handoff complexity explodes; tribal knowledge fragments across timezones |
| Senior attrition | New hires thrown into primary before shadowing completes; 1-week shifts prevent mentorship embedding |
| Weekend/holiday pages | Follow-the-sun breaks down; "who's weekend?" becomes political |

---

## Final Answer

This design degrades along three axes as conditions change:

**Scale degradation:** The 1-week fixed shift doesn't adapt to team size—too frequent at 12 (recovery insufficient), too sparse at 20+ (skill rot and anxiety). The "primary + secondary" doubling doesn't linearly improve resilience; it multiplies coordination overhead and creates responsibility diffusion.

**Volume degradation:** The 30-minute escalation threshold is a static pressure valve in a dynamic system. It doesn't distinguish "page storm" from "hard problem," eventually converting the EM into a human circuit breaker who burns out or becomes a bottleneck.

**Structural degradation:** Follow-the-sun with 1-week shifts optimizes for geographic coverage but sacrifices *temporal continuity*—the most critical factor in incident response. Growth amplifies handoff surface area without adding mechanisms for state transfer.

What would likely replace this: longer shifts (2-4 weeks) with embedded recovery days, tiered escalation (peer → tech lead → EM), timezone-based *pods* with dedicated handoff rituals, and explicit on-call/off-call skill maintenance requirements separate from rotation frequency.