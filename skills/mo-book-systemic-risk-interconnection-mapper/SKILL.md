---
name: mo-book-systemic-risk-interconnection-mapper
description: >
  Map cascading risks across economic, societal, geopolitical, environmental,
  and technological domains. Use when evaluating a business, strategy, market,
  crisis, supply chain, or policy environment where second-order and third-order
  effects matter. Covers risk node mapping, contagion corridors, critical hubs,
  leading indicators, and mitigation prioritization.
metadata:
  author: itsAR-VR
  version: 1.0.0
related_skills:
  - mo-book-crisis-scenario-stress-testing
  - mo-book-supply-chain-resilience-evaluator
  - mo-book-stakeholder-decision-scorecard
  - mo-book-surveillance-privacy-tradeoff

---

# Systemic Risk Interconnection Mapper

Use this skill to turn a flat list of risks into a connected system.

The source worldview comes from *COVID-19: The Great Reset*: major shocks are best understood through **interdependence**, **velocity**, and **complexity**. The goal is not to produce a generic risk register. The goal is to surface where one failure amplifies another and where small disruptions can turn into strategic problems.

## When to Use
- A business depends on many tools, partners, channels, or policy conditions
- A market is exposed to macro volatility
- A founder wants to know where fragility actually lives
- A team is planning around crisis, regulation, supply chain, trust, or platform risk
- A user asks for systemic risk, second-order effects, or cross-domain analysis

## Core Questions
1. What are the top 10-15 risks in this system?
2. Which risks amplify or trigger other risks?
3. Which nodes are critical hubs or single points of failure?
4. Which cascades happen fastest?
5. Which mitigations reduce multiple risks at once?

## Inputs
Gather as many of these as possible:
- business model summary
- key customers and channels
- supplier / dependency map
- technology stack and platform dependencies
- regulatory exposure
- geographic exposure
- revenue concentration
- staffing / founder concentration risks
- time horizon: 3, 12, and 36 months

## Risk Domains
Always classify risks across these five buckets:
- **Economic**: pricing pressure, liquidity, demand compression, margin erosion
- **Societal**: trust, labor stress, adoption friction, inequality backlash
- **Geopolitical**: trade restrictions, regional instability, national policy shifts
- **Environmental**: climate, energy, logistics, physical disruption
- **Technological**: vendor lock-in, platform dependence, automation failure, cyber risk

## Workflow

### Step 1: Build the node list
Create a node for each meaningful risk or dependency.

Use this shape:
- node name
- domain
- likelihood: low / medium / high
- impact: low / medium / high
- velocity: slow / medium / fast
- owner if known

### Step 2: Draw the edges
For each node, ask:
- What does this directly worsen?
- What becomes more fragile if this fails?
- How long would the effect take to show up?

Create an edge only if there is a believable causal or amplifying relationship.

### Step 3: Find critical hubs
A critical hub is a node with one or more of these properties:
- many downstream effects
- short time-to-impact
- hard to replace
- low observability until failure

### Step 4: Rank risk corridors
A corridor is a multi-step chain like:
`platform dependency -> workflow outage -> service failure -> churn -> cash pressure`

Rank corridors by:
- combined impact
- speed
- reversibility
- detectability

### Step 5: Identify leverage actions
Prioritize actions that reduce multiple downstream risks.
Examples:
- diversifying channels
- reducing single-person dependency
- adding observability
- introducing operational guardrails
- creating backup suppliers / vendors

## Output Format

### Executive Summary
- top 3 systemic risks
- top 2 cascade corridors
- top 3 leverage actions

### Risk Map Table
| Node | Domain | Likelihood | Impact | Velocity | Critical hub? | Notes |
|---|---|---|---|---|---|---|

### Cascade Corridors
| Corridor | Why it matters | Time window | Mitigation |
|---|---|---|---|

### Leading Indicators
| Indicator | What it signals | Threshold | Owner |
|---|---|---|---|

### Immediate Actions
- 3 actions max
- each action needs owner and expected effect

## Common Failure Modes
- Listing risks without linking them
- Stopping at first-order effects
- Treating all risks as equal-speed
- Ignoring concentration risk
- Confusing volume of risks with clarity of priorities

## Example Triggers
- "Map the systemic risks in this business"
- "What could break this company in a cascade?"
- "Where are the second-order effects here?"
- "Give me the critical fragility points"

## Quality Bar
A strong output:
- names the actual hubs
- explains the fastest dangerous corridor
- proposes leverage moves, not random controls
- distinguishes slow-burn risks from fast shocks

## Related Skills
- `mo-book-crisis-scenario-stress-testing`
- `mo-book-supply-chain-resilience-evaluator`
- `mo-book-stakeholder-decision-scorecard`
