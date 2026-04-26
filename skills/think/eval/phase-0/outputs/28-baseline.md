# 90-Day SOC 2 Type II Roadmap
## 25-Person SaaS Startup | 1 Part-Time Security Engineer

---

## Executive Summary

SOC 2 Type II requires **evidence of operating controls over time** (minimum 3 months, ideally 6+). This roadmap front-loads control implementation to begin the observation period by Day 30, targeting audit readiness by Month 4-5 and report issuance by Month 6-7.

---

## Phase 1: Foundation & Scoping (Days 1-30)
*Goal: Define scope, implement baseline controls, begin evidence collection*

| Week | Focus | Key Deliverables | Owner |
|:---|:---|:---|:---|
| **1** | **Scoping & Gap Analysis** | Select Trust Services Criteria (typically Security + Availability + Confidentiality); map data flows; identify CUI locations; document system boundaries | Security Lead + Founders |
| | Vendor inventory | List all subprocessors, critical vendors, infrastructure providers | Security Lead |
| **2** | **Policy Framework** | Draft core policies: Information Security, Access Control, Incident Response, Risk Management, Vendor Management, Acceptable Use, Data Classification | Security Lead (leveraging templates—Vanta/Drata/Secureframe or open-source) |
| | HR security baseline | Background check process, onboarding/offboarding checklist, confidentiality agreements | People Ops / Security |
| **3** | **Technical Controls - Identity & Access** | Implement SSO (Okta/Google Workspace); enforce MFA everywhere; disable shared accounts; initial access review | Security Lead + Engineering Lead |
| | Logging & monitoring | Centralize logs (CloudTrail, application logs → SIEM or managed service); define retention | Engineering |
| **4** | **Technical Controls - Infrastructure** | Encrypt data at rest/transit; vulnerability scanning (Dependabot/Snyk); WAF/DDoS protection; backup verification | Engineering |
| | Evidence system | Deploy GRC tool (Vanta/Drata/Secureframe ~$10-15K/year) or structured folder system with dated evidence | Security Lead |

**Critical Path Item:** Begin **continuous monitoring evidence** by Day 30—this is when your Type II observation period starts.

---

## Phase 2: Control Maturation & Automation (Days 31-60)
*Goal: Operationalize controls, close gaps, automate evidence collection*

| Week | Focus | Key Deliverables |
|:---|:---|:---|
| **5** | **Access Management** | Quarterly access reviews scheduled; privileged access documented; service accounts with key rotation; offboarding automation |
| | Endpoint security | MDM deployed (Jamf/Intune/Kandji); disk encryption enforced; antivirus/EDR on all devices |
| **6** | **Change Management** | Formalized SDLC with security review gate; production access requires approval; infrastructure as code with peer review; separation of dev/prod environments |
| | Penetration testing | Engage vendor for external pentest (required annually; schedule now, execute by Day 75) |
| **7** | **Incident Response** | IR plan tested with tabletop exercise; define severity levels; establish communication tree; integrate with PagerDuty/Slack |
| | Security awareness training | Deploy platform (KnowBe4/Hoxhunt); phishing simulation; completion tracking for all employees |
| **8** | **Vendor Management** | Security reviews for all critical vendors; BAAs where required; annual review calendar; vendor risk ratings |

**Automation Priority:** Configure GRC tool integrations (AWS, GitHub, Jira, Google Workspace) to pull evidence automatically—critical given part-time security capacity.

---

## Phase 3: Validation & Audit Preparation (Days 61-90)
*Goal: Evidence completeness, control testing, auditor engagement*

| Week | Focus | Key Deliverables |
|:---|:---|:---|
| **9** | **Internal Audit** | Self-assessment against SOC 2 criteria; evidence spot-checks; identify missing artifacts; remediation sprint |
| | Risk assessment | Formal risk register with treatment plans; management review documented |
| **10** | **Compliance Operations** | Monthly vulnerability scan results; patch management metrics; backup restoration test documented; access review completion |
| | HR compliance | Training completion reports; policy attestations signed; role-based access matrix |
| **11** | **Auditor Selection & Readiness** | Engage CPA firm (recommend: smaller firms for startups—Armanino, Moss Adams, or regional specialists); provide system description draft; schedule fieldwork |
| | Final evidence push | 90 days of logs, tickets, approvals, scan results organized by control |
| **12** | **Pre-Audit Review** | Walkthrough with auditor; address preliminary findings; finalize system description; management assertion drafted |

---

## Resource Allocation Strategy

| Constraint | Mitigation |
|:---|:---|
| **Part-time security engineer (~20 hrs/week)** | Use GRC automation for 60%+ of evidence collection; buy templates; defer non-critical enhancements |
| **25-person team bandwidth** | Embed security tasks in existing rituals (access reviews in sprint planning, training during onboarding) |
| **Budget (~$50-80K total first year)** | GRC tool ($15K) + auditor ($25-40K) + pentest ($8-12K) + training/MDM ($5-10K) |

---

## Post-Day 90: Observation Period & Audit

| Timeline | Activity |
|:---|:---|
| **Months 4-6** | **Type II observation period continues**—maintain all controls; monthly evidence reviews; no regressions |
| **Month 4** | Auditor fieldwork begins (testing design and operating effectiveness) |
| **Month 5-6** | Address auditor findings; management letter; report drafting |
| **Month 6-7** | **SOC 2 Type II report issued** |

---

## Risk Adjustments

| Risk | Contingency |
|:---|:---|
| Engineering can't implement controls by Day 30 | Scope to Security criteria only; add Availability/Confidentiality in Year 2 |
| Key person dependency (part-time engineer leaves) | Document all processes; use managed security provider (Fractional CISO/MSSP) as backup |
| Customer demands report faster | Issue SOC 2 Type I first (Day 90) as bridge; Type II follows |

---

## Key Success Metrics

- [ ] 100% MFA enrollment by Day 21
- [ ] Zero critical vulnerabilities >30 days by Day 60
- [ ] 100% policy attestations by Day 45
- [ ] All 90 days of required evidence collected by Day 90
- [ ] Auditor engaged by Day 75

---

*This roadmap prioritizes velocity over perfection—appropriate for startup stage—while ensuring defensible audit outcomes.*