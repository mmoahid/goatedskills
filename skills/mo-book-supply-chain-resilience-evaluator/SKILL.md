---
name: mo-book-supply-chain-resilience-evaluator
description: >
  Evaluate supply chain and operational resilience under disruption. Use when a
  business depends on suppliers, external platforms, logistics partners,
  contract operators, or multi-step delivery flows. Covers concentration risk,
  tier mapping, inventory posture, alternative sourcing, lead-time fragility,
  and resilience action planning.
metadata:
  author: itsAR-VR
  version: 1.0.0
related_skills:
  - mo-book-crisis-scenario-stress-testing
  - mo-book-systemic-risk-interconnection-mapper
  - mo-book-stakeholder-decision-scorecard

---

# Supply Chain Resilience Evaluator

Use this skill to shift a system from pure efficiency thinking toward resilience thinking.

The source worldview comes from *COVID-19: The Great Reset*: highly optimized systems often look strong until disruption reveals how brittle they are. The job here is to surface hidden dependency risk and redesign for recovery speed.

## When to Use
- physical goods business
- logistics-heavy operation
- marketplace / vendor / partner dependency
- agency or services business with delivery bottlenecks
- any system with critical upstream dependencies

## Inputs
- key suppliers / vendors / partners
- single-source dependencies
- regions / geographies involved
- lead times
- buffer / inventory / backlog posture
- operational bottlenecks
- alternative options and switching friction

## Diagnostic Questions
1. What is single-sourced?
2. What is geographically concentrated?
3. What has long lead time and low substitutability?
4. What bottleneck would stop delivery fastest?
5. What can be replaced quickly vs slowly?
6. Where do we lack visibility below tier 1?
7. Are we over-optimized for cost at the expense of recovery?

## Workflow

### Step 1: Map the dependency chain
List every critical dependency, including software, logistics, people, and suppliers.

### Step 2: Score fragility
Score each dependency on:
- criticality
- substitutability
- time to replace
- concentration
- observability

### Step 3: Find recovery bottlenecks
Identify what would prevent fast recovery:
- no alternate supplier
- no process documentation
- no cross-training
- long qualification cycles
- contractual lock-in

### Step 4: Design resilience moves
Typical moves:
- dual sourcing
- backup vendors
- higher safety buffers
- standardization of inputs
- better visibility / telemetry
- cross-training and SOP hardening

## Output Format

### Executive Summary
- overall resilience: weak / moderate / strong
- top 3 bottlenecks
- most urgent redesign move

### Dependency Table
| Dependency | Type | Criticality | Replaceability | Lead time risk | Notes |
|---|---|---|---|---|---|

### Bottleneck Table
| Bottleneck | Why it matters | Recovery blocker | Mitigation |
|---|---|---|---|

### Resilience Moves
| Action | Impact | Cost / complexity | Priority | Owner |
|---|---|---|---|---|

## Common Failure Modes
- seeing only tier-1 dependencies
- treating inventory or slack as waste only
- assuming alternate vendors are truly ready when they are not
- optimizing for unit cost while ignoring recovery cost
- not documenting emergency fallback flows

## Example Triggers
- "Evaluate the resilience of this business"
- "Where are the supply chain weak points?"
- "What breaks if one vendor fails?"
- "How do we make this operation more anti-fragile?"

## Quality Bar
A strong output:
- identifies concentration risk clearly
- separates replaceable from non-replaceable dependencies
- focuses on recovery speed, not just prevention
- prioritizes a few resilience moves with leverage

## Related Skills
- `mo-book-systemic-risk-interconnection-mapper`
- `mo-book-crisis-scenario-stress-testing`
