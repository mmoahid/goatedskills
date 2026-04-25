I'll apply the **ecc-blueprint** pattern: decompose into step-by-step plan with dependency graph and adversarial review gate.

---

## PHASE 1: FOUNDATION (Sprint 1)

**Step 1.1: RBAC Authority System**
- Map all 12 admin user types to granular permissions matrix
- Build permission service as source of truth (independent of UI)
- **Dependency:** Blocks all route-level decisions

**Step 1.2: API Contract & Type Scaffold**
- Define TypeScript interfaces for all 40 route payloads
- Stub REST/GraphQL endpoints with mocked responses
- **Dependency:** Enables parallel frontend work

**Step 1.3: Core Shell Architecture**
- React app shell with auth context, lazy loading, error boundaries
- Navigation schema driven by RBAC (not hardcoded)
- **Dependency:** Requires 1.1; enables 2.x route migration

---

## PHASE 2: ROUTE MIGRATION (Sprint 2)

**Step 2.1: Route Triage & Batch Prioritization**
- Categorize 40 routes: CRUD-simple (20), complex dataviz (12), legacy integrations (8)
- **Dependency:** Requires 1.2 type definitions

**Step 2.2: Batch A — CRUD-Heavy Routes (20 routes)**
- Generic list/detail/form components with RBAC gate wrappers
- Reuse patterns; minimize one-offs
- **Dependency:** Requires 1.3 shell

**Step 2.3: Auth & Session Bridge**
- Dual-write auth: PHP session validation ↔ new JWT layer
- Feature flag per route for gradual cutover
- **Dependency:** Critical for zero-downtime; enables 3.1

---

## PHASE 3: COMPLEX ROUTES & CUTOVER (Sprint 3)

**Step 3.1: Batch B — Data Visualization & Integrations (20 routes)**
- Custom charting, legacy export systems, third-party embeds
- **Dependency:** Requires 2.3 bridge for safe testing against production data

**Step 3.2: Adversarial Audit & Kill Switch**
- Penetration test: each user type sees only permitted UI elements
- Performance budget: <200ms route transition, <2s initial load
- Rollback plan: route-level flags revert to PHP instantly

**Step 3.3: PHP Deprecation & Cleanup**
- Remove jQuery dependencies, redirect legacy routes, archive

---

## DEPENDENCY GRAPH

```
1.1 RBAC ──┬──► 1.3 Shell ──┬──► 2.2 CRUD Routes ──┐
           │                 │                       │
1.2 API ───┘                 └──► 2.3 Auth Bridge ───┼──► 3.1 Complex Routes ──► 3.2 Audit ──► 3.3 Deprecate
                                    ▲                 │
                                    └─────────────────┘
                              (feedback loop: bridge enables safe 3.1 testing)
```

---

## ADVERSARIAL REVIEW GATE

| Gate | Challenge | Mitigation |
|------|-----------|------------|
| **Scope Creep** | "We'll just redesign while we rebuild" | Explicitly exclude visual redesign; parity-first mandate |
| **RBAC Blind Spot** | Edge case: user type 7 has implicit permissions via direct DB access | Audit PHP controllers for non-obvious authorization leaks |
| **Integration Risk** | Legacy export to ancient ERP | Spike in Sprint 1.2, not Sprint 3 |
| **Performance Regression** | jQuery was synchronous; React hydration delay | SSR or static shell with streaming; budget enforced in CI |
| **Rollback Failure** | Feature flags fail closed | Dual-write auth must survive independent of new app health |

---

## FINAL ANSWER

**Sprint 1:** RBAC system + API types + React shell (delivers: auth authority, scaffolded app, no routes yet)

**Sprint 2:** 20 simple CRUD routes + auth bridge with feature flags (delivers: majority functional, parallel-safe with PHP)

**Sprint 3:** 20 complex routes + adversarial security/performance audit + PHP deprecation (delivers: complete cutover, verified, irreversible only after gate pass)

Critical success factor: **2.3 auth bridge** is the riskiest dependency—if it slips, entire Sprint 3 becomes unsafe. Allocate buffer there, not to component polish.