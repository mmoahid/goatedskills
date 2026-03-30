---
name: mo-book-surveillance-privacy-tradeoff
description: >
  Evaluate surveillance, tracking, identity, monitoring, or compliance systems
  against privacy, trust, legitimacy, and proportionality concerns. Use when a
  product, workflow, or policy collects behavioral or sensitive data for safety,
  compliance, optimization, or enforcement. Covers necessity, proportionality,
  safeguards, sunset rules, public trust, and harm assessment.
metadata:
  author: itsAR-VR
  version: 1.0.0
related_skills:
  - mo-book-stakeholder-decision-scorecard
  - mo-book-crisis-scenario-stress-testing
  - mo-book-systemic-risk-interconnection-mapper

---

# Surveillance vs Privacy Tradeoff

Use this skill when a system could create value through monitoring, tracing, logging, or identity controls, but may also create trust, legitimacy, or abuse risk.

The source worldview comes from *COVID-19: The Great Reset*: crisis can normalize surveillance faster than institutions build the safeguards to govern it. The job is to evaluate not only effectiveness, but proportionality and long-term legitimacy.

## When to Use
- contact tracing or safety systems
- employee monitoring
- product analytics with sensitive data
- AI ops monitoring and audit trails
- identity, fraud, or compliance systems
- any decision involving more data collection in exchange for control or efficiency

## Inputs
- purpose of the system
- data collected
- who can access it
- retention duration
- legal / regulatory context
- harms if the system is wrong
- alternative designs

## Core Questions
1. Is the objective legitimate and specific?
2. Is this the least intrusive effective option?
3. What data is actually necessary?
4. Who can see it and for how long?
5. What happens if the system is wrong?
6. What abuse or mission-creep path becomes possible?
7. Is there oversight, review, and sunset logic?
8. How will this affect trust and compliance?

## Workflow

### Step 1: Define the purpose narrowly
A vague purpose is a red flag.

### Step 2: Apply necessity and proportionality
Ask:
- could we achieve the goal with less data?
- could we decentralize it?
- could we shorten retention?

### Step 3: Map harms
Consider harms to:
- individuals
- vulnerable groups
- trust / legitimacy
- organizational reputation
- future governance norms

### Step 4: Evaluate safeguards
Check for:
- data minimization
- access controls
- audit logs
- review cadence
- appeal / redress path
- sunset clause

### Step 5: Recommend the verdict
Use one of:
- acceptable
- acceptable with conditions
- not acceptable as designed

## Output Format

### Executive Summary
- verdict
- key risk
- key mitigation

### Tradeoff Table
| Dimension | Assessment | Notes |
|---|---|---|
| Necessity |  |  |
| Proportionality |  |  |
| Trust impact |  |  |
| Abuse risk |  |  |
| Governance quality |  |  |

### Required Safeguards
| Safeguard | Why it matters | Status |
|---|---|---|

### Recommendation
- go / conditional go / redesign / reject
- conditions that must be met before launch

## Common Failure Modes
- collecting more data "just in case"
- using emergency logic as permanent logic
- centralizing sensitive data without oversight
- no sunset or review mechanism
- optimizing compliance while destroying trust

## Example Triggers
- "Is this monitoring system justified?"
- "Evaluate the privacy tradeoff here"
- "Are these guardrails enough?"
- "What would make this system legitimate?"

## Quality Bar
A strong output:
- distinguishes usefulness from legitimacy
- names concrete harm paths
- recommends precise safeguards, not generic ethics language

## Related Skills
- `mo-book-stakeholder-decision-scorecard`
- `mo-book-systemic-risk-interconnection-mapper`
