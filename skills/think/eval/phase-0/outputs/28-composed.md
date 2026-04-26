I'll execute this pipeline step by step, passing context forward.

---

## STEP 1: ecc-blueprint — Atomic Decomposition

**Trust Service Criteria → Control Families → Action Items**

| TSC | Control Family | Atomic Action Items (25-person SaaS context) |
|-----|---------------|---------------------------------------------|
| **Security (CC)** | CC1: Control Environment | Assign security roles; board-level security policy approval; code of conduct |
| | CC2: Communication & Info | Risk register creation; vendor inventory; customer data flow mapping |
| | CC3: Risk Assessment | Annual risk assessment; threat modeling for product |
| | CC4: Monitoring Activities | Log aggregation (SIEM or managed); quarterly access reviews; vulnerability scanning |
| | CC5: Control Activities | Change management process; production access controls; SDLC security gates |
| | CC6: Logical & Physical Access | SSO implementation; MFA enforcement; offboarding automation; least privilege |
| | CC7: System Operations | Backup testing; incident response plan; disaster recovery runbook |
| | CC8: Change Management | Git-based change control; peer review mandate; environment separation |
| **Availability (A1)** | | Uptime monitoring; SLA documentation; failover testing; capacity planning |
| **Processing Integrity (PI1)** | | Data validation controls; error handling; processing monitoring (if applicable) |
| **Confidentiality (C1)** | | Encryption at rest/transit; key management; data classification |
| **Privacy (P1-P8)** | | Privacy notice; consent mechanisms; data retention/deletion (GDPR/CCPA alignment) |

**Startup-Specific Pruning (1 part-time security engineer):**
- Defer PI1 unless processing financial/health data
- Privacy: leverage existing GDPR work if EU customers exist
- Focus: Security + Availability minimum viable; Confidentiality as table stakes

---

## STEP 2: phase-plan — 90-Day Roadmap with Dependencies

**Context from Step 1:** 11 control families, 30+ atomic items, single part-time engineer constraint.

```
PHASE 1: FOUNDATION (Days 1-30)
├── [1.1] Week 1-2: Governance & Scoping
│   └── Dependencies: NONE
│   └── Actions: Security policy v1; TSC scoping (Security + Availability); 
│       risk register draft; vendor inventory; part-time→fractional planning
├── [1.2] Week 3-4: Identity & Access Baseline  
│   └── Dependencies: 1.1 (policy defines roles)
│   └── Actions: SSO (Okta/Entra ID); MFA all systems; access review process;
│       offboarding checklist; admin account inventory
└── Gates: Policies approved; all employees in SSO; no orphaned accounts

PHASE 2: EVIDENCE COLLECTION (Days 31-60)
├── [2.1] Week 5-6: Technical Controls & Monitoring
│   └── Dependencies: 1.2 (identity layer for audit trails)
│   └── Actions: Centralized logging (Datadog/Elastic/managed SIEM); 
│       vulnerability scanning (Tenable/Qualys); backup verification;
│       encryption audit; key rotation schedule
├── [2.2] Week 7-8: Operational Processes
│   └── Dependencies: 1.1, 2.1 (logs exist to review)
│   └── Actions: Incident response plan + tabletop; change management 
│       enforcement in Git; quarterly access review #1; DR walkthrough;
│       vendor security reviews
└── Gates: 30 days of clean logs; documented incidents (even zero); 
    change tickets for all prod changes

PHASE 3: AUDIT PREP & OBSERVATION (Days 61-90)
├── [3.1] Week 9-11: Gap Remediation & Observation Window
│   └── Dependencies: 2.2 (processes running to observe)
│   └── Actions: Penetration test; fix critical findings; policy v2 from 
│       lessons learned; security awareness training; finalize evidence 
│       repository (Drata/Secureframe/Vanta or manual)
├── [3.2] Week 12: Auditor Engagement & Final Prep
│   └── Dependencies: 3.1 (observation period minimum 2-4 weeks)
│   └── Actions: Select auditor; provide evidence package; Type I "readiness" 
│       assessment optional; schedule Type II observation start (Day 90+)
└── Gates: Evidence organized by TSC; no open criticals; auditor selected
```

**Critical Path:** 1.1 → 1.2 → 2.1 → 2.2 → 3.1 → 3.2
**Parallel Tracks:** Vendor reviews (ongoing); policy refinement (iterative)

---

## STEP 3: pre-mortem — Reverse-Timeline Failure Analysis

**Context from Steps 1-2:** 90-day roadmap, single part-time engineer, SaaS startup.

**SCENARIO: Audit fails at Day 90. What was missed?**

| When It Actually Broke | What We Missed | Root Cause |
|------------------------|----------------|------------|
| **Day 87** | Auditor rejects evidence: screenshots without timestamps, no system-generated logs | Manual evidence collection; engineer used spreadsheets not tool |
| **Day 75** | Critical finding: 3 ex-employees still have AWS access | Offboarding checklist existed but wasn't automated; HR→IT handoff gap |
| **Day 62** | Penetration test reveals SQL injection; no time to remediate | SDLC security gates not enforced; no SAST/DAST in CI/CD |
| **Day 58** | Only 14 days of usable logs; previous 30 days were DEBUG level, not audit | Logging misconfiguration; no log retention validation |
| **Day 45** | Change management "process" = Slack approvals; no audit trail | Engineer prioritized "easy" over "auditable"; Git enforcement skipped |
| **Day 33** | Vendor assessment reveals subprocessor lacks SOC2; customer contract violation | Vendor inventory incomplete; legal not looped in |
| **Day 28** | CEO refuses to sign security policy; "too busy" | Board-level approval not scheduled; policy seen as IT not governance |
| **Day 14** | Part-time engineer quits; no documentation, no transition | Bus factor of 1; no fractional CISO backup; burnout |
| **Day 7** | Wrong scope: customer demands Confidentiality + Privacy, we scoped only Security | Sales/customer success not consulted during scoping |

**Failure Modes by Category:**
- **People (40%):** Single point of failure, no executive buy-in, role ambiguity
- **Process (35%):** "Checkbox" over "operationalized," manual where automated needed
- **Technology (20%):** Tool selection for cost not auditability, misconfiguration
- **External (5%):** Auditor mismatch, customer scope creep

---

## FINAL SYNTHESIZED ANSWER

### SOC 2 Type II 90-Day Roadmap for 25-Person SaaS Startup

**Given your constraints (25 people, 1 part-time security engineer), success requires ruthless prioritization, automation, and anti-fragility against single points of failure.**

---

#### **WEEK-BY-WEEK EXECUTION**

| Week | Focus | Key Deliverables | Anti-Failure Tactic |
|------|-------|------------------|---------------------|
| 1-2 | **Governance** | Signed security policy; scoped TSC (Security + Availability minimum); risk register v1 | CEO calendar block for policy sign-off; document everything for transition |
| 3-4 | **Identity Foundation** | SSO + MFA everywhere; access review process; offboarding runbook with HR | Automate deprovisioning; test with mock termination |
| 5-6 | **Observability** | Centralized logging with 90-day retention; vulnerability scanning; backup tests | Validate log integrity weekly; set alerts on retention |
| 7-8 | **Operational Discipline** | Git-enforced change management; incident response tabletop; DR walkthrough | No Slack approvals; require ticket numbers in commits |
| 9-10 | **Validation** | Penetration test; fix criticals; security training for all 25 | Schedule pen test by Day 50 latest; buffer for remediation |
| 11 | **Tooling** | Deploy compliance automation (Drata/Secureframe/Vanta) OR organized evidence repo | If budget-constrained: structured Google Drive + calendar reminders |
| 12 | **Auditor Handoff** | Evidence package; auditor selected; Type II observation begins | Pre-brief auditor on scope; confirm observation period start |

---

#### **CRITICAL SUCCESS FACTORS (from Pre-Mortem)**

| Risk | Mitigation |
|------|------------|
| **Engineer burnout/departure** | Budget $3-5K/month for fractional CISO backup; all docs in Notion/Git |
| **Evidence rejected** | Use system-generated logs, not screenshots; compliance tool auto-collects |
| **Scope creep** | Confirm with top 3 customers before finalizing TSC |
| **Executive blockers** | 30-min monthly security steering with CEO; policy approval = Day 1 priority |
| **"Checkbox compliance"** | Run every control for 2+ weeks before audit; real incidents > fake clean records |

---

#### **RESOURCE REALITY CHECK**

| Approach | Cost | Effort | Audit Success Probability |
|----------|------|--------|---------------------------|
| Manual + spreadsheets | $15-25K audit only | 20+ hrs/week engineer | 40% |
| **Compliance platform (recommended)** | $40-60K total | 10-15 hrs/week engineer | 85% |
| + Fractional CISO oversight | +$30-50K | 5 hrs/week engineer, 10 hrs/week external | 95% |

**Recommended stack for your profile:** Vanta or Secureframe ($15-25K/year) + fractional CISO 1 day/week ($3-4K/month for 3 months) = ~$55K total, 90% success probability.

---

#### **DAY 90 OUTCOME**

If executed: **Type II observation period begins** (not audit complete—Type II requires 3-12 months of observation). You will have:
- Operational controls running for 30-60 days
- Clean evidence trail
- Auditor relationship established

**Realistic SOC 2 Type II report in hand: Month 6-9** from start, not Day 90. Day 90 = "audit-ready" for observation start.

---

*The pre-mortem reveals that failure comes not from missing controls, but from treating compliance as a project rather than an operational system. Build the machine, don't paint the picture of one.*