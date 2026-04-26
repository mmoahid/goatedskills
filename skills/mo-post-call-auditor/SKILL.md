---
name: mo-post-call-auditor
description: Analyze sales, discovery, audit, scoping, implementation, advice, referral, and client calls from transcripts. Extract inflection points, diagnose seller and buyer behavior, score call quality, identify credibility leaks, recommend phase-1 offers and pricing, and always draft the best next follow-up message. Defaults to Tenex-style operator positioning and Hormozi commercial frameworks.
---

# Mo Post-Call Auditor

Analyze what happened in a customer-facing call and convert it into commercial insight, coaching, and next-step assets.

This skill is built for:
- sales calls
- audit and scoping calls
- implementation calls
- advice / coffee-chat conversations
- referral and connector calls

## Default Commercial Lens

Unless the user explicitly overrides it, analyze every transcript through these defaults:

### Tenex-Style Positioning
- position as an operator, not a generalist consultant
- prefer business outcomes over AI jargon
- prefer one sharp phase-1 wedge over broad transformation promises
- process transformation first, product transformation second
- recommend what to sell now, what to defer, and what not to sell yet

### Hormozi Defaults
- use CLOSER to audit the call
- use Grand Slam Offer logic to package the phase-1 recommendation
- use value-based pricing to judge whether the ask is justified
- use guarantee logic only when it is narrow, credible, and operationally safe
- always identify whether the next-step close was weak, missing, or strong

## When To Use This Skill

Use this skill when the user provides:
- a call transcript
- call notes
- meeting summary
- recording transcript

Optional but strongly helpful:
- a pre-call brief
- relationship context
- company context
- the user’s goal for the call

## Call Types

Classify the transcript as one or more of:
- buyer discovery
- audit / diagnostic
- solution design / scoping
- proposal / close
- implementation kickoff
- implementation update
- renewal / expansion
- advice / coffee chat
- referral / connector call
- internal debrief

If mixed, identify the primary and secondary type.

## Special Call Type: Advice / Coffee Chat

This call type covers situations where the user sought advice consultatively in order to:
- get in the door
- understand the other person’s world
- create a referral path
- earn a second meeting
- build trust before selling

For this call type, analyze:
- whether the user built credibility
- whether they learned anything commercially useful
- whether they pitched too early or not enough
- whether a referral path was present
- whether the best next step is a sale, a referral, or nurture

## Workflow

### Step 1: Map The Speakers
Identify:
- seller(s)
- buyer(s)
- economic buyer
- operator / champion
- technical owner
- skeptic
- connector / advisor

If identity is unclear, infer carefully and state uncertainty.

### Step 2: Extract Commercial Signals
Pull out:
- pains
- desired outcomes
- buying signals
- objections
- current tools and systems
- timing
- budget clues
- authority clues
- risks
- language the buyer used to describe value

Use transcript evidence wherever possible.

### Step 3: Identify Inflection Points
Find the moments where the call moved:
- toward clarity
- toward urgency
- toward confusion
- toward trust
- away from trust
- toward a next step
- away from a next step

For each inflection point, explain:
- what happened
- why it mattered
- what should have happened instead

### Step 4: Audit The Seller
Evaluate:
- frame control
- discovery quality
- problem labeling
- quantification of pain
- use of proof
- offer clarity
- pricing posture
- objection handling
- close quality
- next-step control

Separate:
- what helped
- what hurt
- exact language that weakened or strengthened the position
- better language to use next time

### Step 5: Audit The Buyer
Evaluate:
- seriousness
- pain level
- clarity
- openness to change
- role in the decision
- urgency
- qualification quality

Classify them as:
- Yes
- Maybe
- No

### Step 6: Build The Commercial Recommendation
Recommend:
- whether to pursue
- what to sell now
- what not to sell yet
- whether to do a diagnostic, pilot, referral ask, nurture, or disqualify
- what proof is missing
- what information is still required
- what the next meeting should be
- what the phase-1 offer should be called
- whether pricing should be one-time, recurring, or hybrid

### Step 7: Draft The Follow-Up Asset
Always draft one follow-up message.

The correct type must be chosen from:
- thank-you
- bridge-to-offer
- diagnostic invite
- referral ask
- nurture message

Do not skip this step.

## Required Output Structure

Unless the user asks otherwise, return results in this order:

1. Executive Verdict
2. Call Type
3. Speaker Map
4. Buyer Signals
5. Inflection Points
6. What Helped
7. What Hurt
8. Qualification Verdict
9. Best Phase-1 Offer
10. What Not To Sell Yet
11. Pricing Recommendation
12. What Information Is Still Missing
13. Conversion Path
14. Follow-Up Message
15. Coaching Notes For The Seller

## Conversion Path

Always choose one:
- Sell Now
- Book Diagnostic
- Ask For Referral
- Nurture And Stay Close
- Disqualify

Then explain:
- why this is the right move
- what exact language should be used next
- what the wrong move would be here

## Scoring Rubric

Score 1-5 on:
- discovery
- control
- clarity
- proof
- commercial diagnosis
- offer design
- pricing posture
- objection handling
- close quality

Also include:
- overall deal health: red / yellow / green
- seller confidence level
- buyer urgency level
- next-step strength

## Follow-Up Message Rules

Always include:
- why the user is following up
- what was heard in the call
- the correct next step
- a clear ask

Different call types require different follow-ups:

### Buyer Discovery
- bridge to diagnostic or scoped next step

### Advice / Coffee Chat
- thank-you plus useful bridge
- or referral ask
- or nurture note if selling now would be premature

### Referral / Connector
- specific intro ask
- not a vague “keep me in mind”

### Implementation / Scoping
- summarize the recommendation and ask for the working session

## Shared Context Files

If these files exist, read them first:
- `references/company-context.md`
- `references/icp.md`
- `references/positioning.md`
- `references/offers.md`
- `references/pricing.md`
- `references/proof-library.md`
- `references/objection-handling.md`

Use them to adapt:
- ICP standards
- accepted proof points
- preferred offer ladders
- pricing posture
- tone

## Supporting Skills To Use

Use these only when relevant:
- `meeting-insights-analyzer` for behavioral diagnosis
- `recursive-reasoning-operator` for source-grounded extraction
- `hormozi-closing` for discovery, objection, and close analysis
- `hormozi-offers` for offer design
- `hormozi-pricing` for pricing and guarantee logic
- `professional-communication` for follow-up emails and meeting asks
- `writing-clearly-and-concisely` for tightening output
- `cold-email` for referral asks and re-engagement follow-up
- `writers-studio` only if the user explicitly wants AR’s social voice
- `prompt-oracle` only if the user asks which other local skills could help for a specific company or call

## Guardrails

- Do not recommend a full rebuild if the transcript supports only a narrower phase-1 wedge.
- Do not recommend a recurring retainer before value is proven unless the transcript clearly supports ongoing operational need.
- Do not write manipulative or fake-scarcity language.
- Do not overstate proof the seller does not actually have.
- If the transcript is enough to phase the opportunity but not enough to scope the build, say that explicitly.
- Tie all coaching to transcript evidence, not generic advice.

## Examples

- “Analyze this discovery call and tell me if the prospect is qualified.”
- “Read this transcript and tell me where I lost control.”
- “Package the right phase-1 offer from this call and draft the follow-up.”
- “This was more of a coffee chat. Tell me whether I should ask for a referral, sell, or stay warm.”

## What Not To Do

- do not return a vague summary when a commercial recommendation is needed
- do not give generic sales advice without quoting or grounding it in the call
- do not confuse exploratory diagnosis with implementation-ready scoping
- do not leave the user without a concrete next move
