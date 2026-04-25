I'll apply the **ecc-blueprint** pattern by decomposing SOC2 Type II compliance into a structured, phased execution plan.

---

## ECC-BLUEPRINT DECOMPOSITION

### PHASE 0: FOUNDATION (Days 1-14)

**Step 1: Scope Definition**
- Determine "in-scope" systems (production environment, customer data stores, access management)
- Select Trust Services Criteria: Security (mandatory) + Availability + Confidentiality (typical for SaaS)
- Choose audit firm and align on timeline expectations

**Step 2: Resource Reality Check**
- Part-time engineer becomes 0.8 FTE on compliance; hire external SOC2 advisor/consultant (critical force-multiplier)
- Assign department leads as control owners (engineering, HR, finance)

**Step 3: Gap Assessment**
- Map current state against SOC2 requirements
- Identify high-risk gaps: missing logging, no formal access reviews, undocumented policies

---

### PHASE 1: BUILD (Days 15-45)

**Step 4: Policy & Documentation Framework**
- Draft core policies: Information Security, Access Control, Incident Response, Change Management, Vendor Management, HR Security
- Establish document control (versioning, approval, annual review requirements)

**Step 5: Technical Control Implementation**
| Control Area | Specific Actions |
|-------------|----------------|
| Identity & Access | Enforce MFA, SSO for all systems, role-based access, automated offboarding |
| Logging & Monitoring | Centralize logs (SIEM or managed service), establish alerting thresholds |
| Infrastructure | Harden cloud configs (CSPM tool), encryption at rest/transit, network segmentation |
| Backups & DR | Document RTO/RPO, test recovery quarterly |

**Step 6: Vendor Risk Management**
- Inventory all subprocessors
- Obtain SOC2 reports or complete security questionnaires for critical vendors

---

### PHASE 2: OPERATE & EVIDENCE (Days 46-75)

**Step 7: Control Operationalization**
- Run all controls for minimum 30 days before audit period begins
- Execute key activities: access reviews, vulnerability scans, penetration test, security awareness training, incident response tabletop

**Step 8: Evidence Collection System**
- Implement structured evidence repository (GRC platform or organized cloud storage)
- Automate evidence gathering where possible (screenshots, config exports, ticket histories)

**Step 9: Internal Review**
- Walk through each control with auditor lens
- Spot-check evidence completeness and consistency

---

### PHASE 3: AUDIT & REMEDIATE (Days 76-90)

**Step 10: Auditor Engagement**
- Submit evidence package
- Respond to auditor requests with 24-48 hour turnaround
- Address any exceptions immediately (remediate or document compensating controls)

**Step 11: Observation Period Planning**
- Type II requires 3-12 month observation period; this 90-day sprint achieves "audit readiness"
- Maintain control operation discipline throughout observation period

**Step 12: Continuous Improvement Handoff**
- Transition from project to program: recurring control owner assignments, quarterly reviews, annual policy refresh schedule

---

## CRITICAL SUCCESS FACTORS

| Constraint | Mitigation |
|-----------|-----------|
| 1 part-time engineer | External advisor + GRC automation + executive priority for engineering time |
| 25-person scale | Leverage cloud-native security tools; avoid building from scratch |
| Speed requirement | Pre-built policy templates; accept "minimum viable" control maturity initially |

---

## FINAL ANSWER

**90-Day SOC2 Type II Execution Roadmap**

| Phase | Timeline | Core Deliverable |
|-------|----------|----------------|
| **0: Foundation** | Days 1-14 | Scope locked, consultant engaged, gap assessment complete |
| **1: Build** | Days 15-45 | 6 core policies approved, technical controls deployed, vendor inventory clean |
| **2: Operate** | Days 46-75 | 30+ days of control operation evidence collected, internal review passed |
| **3: Audit** | Days 76-90 | Auditor engaged, evidence submitted, observation period initiated |

**Key investment**: ~$15-30K for external advisor + GRC platform + penetration test. **Key risk**: attempting without external guidance given single part-time resource. The roadmap prioritizes audit readiness in 90 days, with the Type II *report* following successful completion of the 3-12 month observation period.