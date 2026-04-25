I'll execute this pipeline step by step, passing context forward.

---

## STEP 1: ecc-blueprint — Atomic Decomposition with Dependencies

**Input:** "Rebuild admin dashboard from scratch" + constraints (legacy PHP/jQuery, 40 routes, 12 user types → React/TS + RBAC)

**Atomic decomposition:**

| ID | Component | Dependencies | Atomic? |
|:---|:---|:---|:---|
| 1.1 | Audit & document existing 40 routes | — | ✓ |
| 1.2 | Map 12 user types → RBAC permission matrix | 1.1 | ✓ |
| 1.3 | Design token system + component library foundation | — | ✓ |
| 1.4 | Build auth/RBAC hook/service layer | 1.2 | ✓ |
| 1.5 | Create route-guard + navigation shell | 1.4 | ✓ |
| 1.6 | Migrate routes 1-15 (high-traffic core) | 1.3, 1.5 | ✓ |
| 1.7 | Migrate routes 16-30 (secondary) | 1.6 | ✓ |
| 1.8 | Migrate routes 31-40 (edge/legacy) | 1.7 | ✓ |
| 1.9 | Data layer: API client + caching strategy | — | ✓ |
| 1.10 | Build shared data tables, forms, filters | 1.3, 1.9 | ✓ |
| 1.11 | Dark mode, a11y, responsive polish | 1.3 | ✓ |
| 1.12 | Feature flags for gradual rollout | 1.5 | ✓ |
| 1.13 | Parallel run: PHP fallback + React routing | 1.12 | ✓ |
| 1.14 | Admin training + cutover | 1.8, 1.13 | ✓ |

**Critical path:** 1.1 → 1.2 → 1.4 → 1.5 → 1.6 → 1.7 → 1.8 → 1.14

---

## STEP 2: phase-plan — 3-Sprint Timeline with Parallel Swimlanes

**Input:** 14 atomic components + critical path from Step 1

| | **SPRINT 1: FOUNDATION** | **SPRINT 2: CORE MIGRATION** | **SPRINT 3: COMPLETION + CUTOVER** |
|:---|:---|:---|:---|
| **🎨 UX/Design Swimlane** | 1.3 Design system tokens; component inventory; Figma specs for top 10 screens | Extend component library; audit visual parity on migrated routes; 1.11 a11y pass | Final polish; dark mode; responsive edge cases; micro-interactions |
| **🔐 Auth/Infra Swimlane** | 1.1 Route audit complete; 1.2 RBAC matrix v1; 1.4 auth service scaffold; 1.9 API client + React Query setup | 1.4 RBAC hooks hardened; 1.5 navigation shell + route guards; 1.12 feature flag system live; 1.13 parallel routing infra | 1.13 stress-test fallback paths; security audit; performance budget enforcement |
| **📄 Feature Swimlane** | — | **1.6 ROUTES 1-15** (dashboard home, user management, analytics, settings—highest daily use) | **1.7 ROUTES 16-30** (reports, integrations, bulk ops); **1.8 ROUTES 31-40** (legacy exports, deprecated tools → simplify or sunset) |
| **🧪 Quality/Release Swimlane** | Establish testing patterns (MSW, RTL, a11y); CI/CD for new stack; define "done" criteria | Integration tests for auth flows; route-level E2E for 1.6; bug bash | Full regression; admin training materials; 1.14 cutover playbook; rollback plan |

**Dependency graph insight:** Feature swimlane is blocked until Sprint 2, but Design + Auth/Infra run parallel in Sprint 1. Quality swimlane feeds forward testing infrastructure.

---

## STEP 3: pre-mortem — Reverse-Timeline Failure Analysis

**Input:** 3-sprint phase plan from Step 2; simulate "it's 2 weeks post-launch and we failed"

**Post-mortem headline:** *"Dashboard relaunch delayed 6 weeks; admin users reverted to old PHP; team burnout"*

| Failure Point | Root Cause | Probability | Mitigation |
|:---|:---|:---|:---|
| **Sprint 1 slippage: RBAC matrix (1.2) underestimated** | 8 years of organic PHP permissions = implicit logic, tribal knowledge; "12 user types" masks 40+ edge cases | **HIGH** | Start 1.2 immediately with stakeholder interviews; accept v1 matrix covers 80% cases, flag edge cases for Sprint 3 |
| **Sprint 2: Routes 1-15 scope creep** | "While we're here, let's redesign the analytics page" — familiar feature, temptation to improve not just migrate | **HIGH** | Enforce strict "parity first, enhance later" rule; enhancements go to backlog with feature flags |
| **Sprint 2-3 boundary: API contract mismatches** | PHP endpoints return inconsistent shapes; React expects strict TS contracts; integration bugs surface late | **MEDIUM** | 1.9 includes OpenAPI spec + MSW; contract tests in CI; pair with backend week of Sprint 1 |
| **Sprint 3: Routes 31-40 are actually 3 dead features + 7 critical ones** | Legacy route audit (1.1) was surface-level; "40 routes" assumed equal value | **MEDIUM** | Weight routes by analytics in Sprint 1; sunset agreement with stakeholders; target 35 routes not 40 |
| **Cutover: 1.13 parallel run never tested under real load** | Feature flags work in dev, but session handling between PHP/React auth diverges in production | **HIGH** | Week 2 Sprint 3: canary release to 2 admin types; forced rollback drill |
| **Hidden: Team velocity drops 40% learning TypeScript** | Assumed "React familiar" = "TS productive"; type gymnastics consume Sprint 2 | **MEDIUM** | Sprint 1: TS strictness starts loose; enable incremental strictness; staff 1 TS mentor |

**Most dangerous intersection:** Sprint 2 scope creep + RBAC complexity + API contract gaps = perfect storm blocking route migration.

---

## FINAL SYNTHESIZED ANSWER

### 3-Sprint Execution Plan: Admin Dashboard Rebuild

---

#### **SPRINT 1: FOUNDATION (Weeks 1-2)**
*Theme: De-risk everything that can block migration*

| Priority | Workstream | Deliverable | Anti-Failure Tactic |
|:---|:---|:---|:---|
| P0 | **Auth/Infra** | RBAC matrix v1 (80% coverage); auth service + React Query client; feature flag scaffold | Interview power users day 1; accept imperfect matrix |
| P0 | **Design** | Design tokens + 15 core components; Figma for top 10 screens | "Parity-first" contract with stakeholders |
| P1 | **Quality** | CI/CD pipeline; MSW + RTL patterns; loose TypeScript config | Staff TS mentor; no strict mode yet |
| P2 | **Discovery** | Route analytics: identify 3-5 routes for potential sunset | Don't assume 40 routes = 40 features |

**Sprint 1 success metric:** Can render authenticated shell with role-based nav for 1 user type.

---

#### **SPRINT 2: CORE MIGRATION (Weeks 3-4)**
*Theme: Ship the daily-work surface area*

| Priority | Workstream | Deliverable | Anti-Failure Tactic |
|:---|:---|:---|:---|
| P0 | **Feature** | Routes 1-15 live behind feature flags (dashboard, users, core ops) | "Pixel-perfect parity" enforcement; enhancements = backlog |
| P0 | **Auth/Infra** | Route guards + navigation shell production-hardened; parallel routing tested in staging | Weekly contract-test review with backend |
| P1 | **Quality** | E2E coverage for auth + 5 critical flows; first bug bash | |
| P1 | **Design** | Component library extended; a11y audit begins | |

**Sprint 2 success metric:** 5 admin users can complete 80% of daily tasks in new stack, with PHP fallback one click away.

---

#### **SPRINT 3: COMPLETION + CUTOVER (Weeks 5-6)**
*Theme: Close gaps, kill debt, ship confidently*

| Priority | Workstream | Deliverable | Anti-Failure Tactic |
|:---|:---|:---|:---|
| P0 | **Feature** | Routes 16-35 migrated; routes 36-40 sunset or simplified | Sunset agreement signed Sprint 1 |
| P0 | **Release** | Canary to 2 user types; forced rollback drill; full cutover | Rollback playbook tested, not just written |
| P1 | **Polish** | Dark mode; responsive; performance budget met | |
| P1 | **Enablement** | Admin training; documentation; monitoring/alerting | |

**Sprint 3 success metric:** 100% traffic on React; PHP admin deprecated; rollback window closes.

---

### Critical Risk Controls (from Pre-Mortem)

1. **RBAC matrix:** Start imperfect, iterate. Edge cases are Sprint 3 problems, not Sprint 1 blockers.
2. **Scope lock:** "Better" is the enemy of "migrated." Enhancement backlog is your friend.
3. **API contracts:** Backend pairing in Sprint 1; OpenAPI spec is non-negotiable.
4. **TypeScript velocity:** Start loose, tighten post-launch.
5. **Sunset courage:** 35 good routes beats 40 migrated including dead ones.

**Contingency:** If Sprint 2 routes 1-15 slip, immediately descope to routes 1-10 and extend parallel run into Sprint 3. Do not compress testing.