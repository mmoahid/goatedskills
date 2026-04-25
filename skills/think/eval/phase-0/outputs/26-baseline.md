## Rebuild: Admin Dashboard (3-Sprint Plan)

### Pre-Sprint: Discovery & Foundation (1–2 weeks before Sprint 1)

| Task | Output |
|------|--------|
| Audit all 40 routes—group by frequency, complexity, business criticality | Prioritized matrix (P0/P1/P2) |
| Map 12 user types to actual permission patterns | Consolidated role list (likely 4–6 true roles + exceptions) |
| Define RBAC model: roles → permissions → resource actions | Schema + policy engine contract |
| Set up: React 18+, TypeScript strict, Vite, React Query, shadcn/ui or equivalent, React Router v6 | Scaffolded repo, CI/CD, staging env |

---

## Sprint 1: Skeleton + Auth + Highest-Traffic Routes

**Goal:** Prove the architecture. Ship something real users can log into.

| Workstream | Deliverable |
|------------|-------------|
| **Auth & RBAC** | Login flow; `<ProtectedRoute>` with role/permission guards; hook: `usePermission(resource, action)` |
| **Layout shell** | Responsive nav, collapsible sidebar, header with user context, breadcrumb |
| **P0 Routes (likely 3–5 of the 40)** | Identify via audit: e.g., Dashboard home, User list, Order/transaction search. Build end-to-end with real APIs. |
| **API contract** | Decide: REST with OpenAPI, or GraphQL. Build typed client (e.g., `orval`, `RTK Query` codegen). |

**Definition of Done:** An admin user can log in, see navigation scoped to their role, and complete core daily tasks. Old system still runs for everything else.

**Risk mitigation:** Feature-flag the new shell; parallel deployment possible.

---

## Sprint 2: RBAC-First UI + Bulk of Routes

**Goal:** Make the new system the primary tool for most admins.

| Workstream | Deliverable |
|------------|-------------|
| **Permission-driven UI components** | `<Can>` component; conditional render buttons, tabs, table columns based on permissions—not roles directly |
| **P1 Routes (likely 15–20 routes)** | Bulk CRUD, reporting views, moderate complexity workflows |
| **Data layer hardening** | Caching strategy (React Query staleness, invalidation), optimistic updates, error boundaries |
| **User type migration** | Map legacy 12 types → new RBAC roles; backfill script; admin UI for role assignment |

**Definition of Done:** 60–70% of admin traffic can run on new system. Old system handles edge cases only.

**Key decision:** If legacy PHP APIs are slow/fragile, wrap or proxy rather than rewrite now.

---

## Sprint 3: Remaining Routes + Cutover

**Goal:** Sunset the old dashboard.

| Workstream | Deliverable |
|------------|-------------|
| **P2 Routes (remaining 15–20)** | Low-traffic, complex, or deprecated features. Evaluate: rebuild, embed via iframe, or drop? |
| **Data migration & parity testing** | Side-by-side audit: same inputs, same outputs. Automated where possible. |
| **Performance & a11y pass** | Core Web Vitals, keyboard nav, screen reader labels (admin tools often skip this—don't) |
| **Runbook & rollback plan** | DB state is shared, so rollback = route traffic back to PHP; document which routes are "new-only" |

**Definition of Done:** 100% traffic on React. PHP dashboard decommissioned or frozen read-only.

---

## Cross-Cutting Concerns (All Sprints)

| Concern | Approach |
|---------|----------|
| **State management** | React Query for server state; Zustand or URL state for UI; avoid Redux unless complex client-side workflows emerge |
| **Testing** | MSW for API mocking; Playwright for critical user flows; unit tests for permission logic |
| **Styling** | Design tokens from day one; dark mode if admins work nights |
| **Observability** | Log role+permission denials; track route adoption rates to validate cutover timing |

---

## What This Plan Deliberately Avoids

- **Big-bang rewrite:** Risk of 3 sprints with nothing shippable
- **Role-based UI (not permission-based):** "Admin sees button" hardcodes the 12 types; you'll repeat this migration
- **Rewriting APIs prematurely:** If PHP endpoints work, adapter pattern buys focus on frontend architecture

Want me to expand the RBAC schema, route prioritization rubric, or cutover rollback mechanics?