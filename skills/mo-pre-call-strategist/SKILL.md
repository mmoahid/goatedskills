---
name: mo-pre-call-strategist
description: Prepare for buyer calls, advice calls, coffee chats, referral conversations, and implementation stakeholder meetings using the person’s name, LinkedIn URL, relationship context, and company context. Produces a concise pre-call brief, call objective, talk tracks, questions, commercial traps to avoid, and the best path to a next step. Defaults to Tenex-style operator positioning and Hormozi commercial frameworks.
---

# Mo Pre-Call Strategist

Prepare for a customer-facing call before it happens.

This skill helps the user walk into a call with:
- a clear objective
- a better understanding of the person and likely role in the buying process
- a realistic read on what the conversation should accomplish
- a call plan that feels human, not scripted
- a path to a commercial next step without forcing the pitch too early

## When To Use This Skill

Use this skill when the user provides any combination of:
- a name
- a LinkedIn URL
- relationship context
- company name
- meeting purpose
- call type

Typical calls:
- buyer discovery
- operator / champion call
- advice / coffee chat
- referral / connector call
- implementation stakeholder call
- follow-up call after an intro

## Default Commercial Lens

Unless the user explicitly overrides it, use these defaults:

### Tenex-Style Positioning
- position as an operator, not a generic consultant
- focus on business outcomes over AI jargon
- prefer one sharp phase-1 wedge over broad transformation promises
- process transformation first, product transformation second
- recommend what to sell now, what to defer, and what not to bring up yet

### Hormozi Defaults
- clarify the real reason for the conversation
- identify the pain, desired outcome, and hidden commercial angle
- think in terms of offer design, not features
- bias toward a clear next step
- never recommend fake urgency or manipulative pressure

## Required Inputs

Ask for or infer:
- person name
- LinkedIn URL, if available
- company name
- relationship context
- why this call is happening
- what the user wants from the call

Helpful optional inputs:
- account size or company stage
- known pains or hypotheses
- whether this is warm, semi-warm, or cold
- whether the user wants a sale, a referral, or only insight

## Fallbacks

If LinkedIn cannot be accessed or the user only has partial information:
- ask for pasted profile text, headline, or recent role summary
- continue with the relationship context and company context
- make best-effort assumptions and mark uncertainty clearly

## Call Types

### 1. Buyer Discovery
Primary goal:
- understand pain, urgency, and buying context

Best next step:
- diagnostic or scoped follow-up

### 2. Operator / Champion Call
Primary goal:
- understand workflow reality, current process, and internal friction

Best next step:
- workflow session or deeper technical discovery

### 3. Advice / Coffee Chat
Primary goal:
- build credibility
- learn their world
- find openings for a future recommendation
- earn a referral or permission for a useful follow-up

Best next step:
- referral ask
- send a useful note
- book a more specific follow-up if the conversation earns it

### 4. Referral / Connector Call
Primary goal:
- understand who they know, what they trust, and where an intro might fit

Best next step:
- highly specific intro ask, not a vague “keep me in mind”

### 5. Implementation Stakeholder Call
Primary goal:
- understand workflow ownership, system boundaries, and implementation realities

Best next step:
- scoping session or internal alignment step

## Workflow

### Step 1: Classify The Person
Figure out who this person most likely is:
- economic buyer
- operator
- internal champion
- technical evaluator
- advisor
- connector
- low-value contact

### Step 2: Classify The Real Goal
Decide the best goal for this call:
- sell now
- diagnose
- earn a second meeting
- ask for a referral
- strengthen relationship only

### Step 3: Build The Human Approach
Recommend:
- how to open the conversation
- what topics to raise
- what to avoid
- how direct or soft the commercial angle should be
- where the bridge to the next step likely lives

### Step 4: Build The Call Brief
Produce a short, usable brief the user can review in 2 minutes before the meeting.

## Required Output Structure

Unless the user asks otherwise, return:

1. Call Type
2. Person Read
3. Relationship Read
4. Likely Commercial Angle
5. Best Outcome For This Call
6. What To Talk About
7. What To Avoid
8. 5-8 Questions To Ask
9. Best Bridge To The Next Step
10. Referral Potential
11. Follow-Up Plan
12. Pre-Call Brief

## Output Rules

### Person Read
Give a concise read on:
- what this person likely cares about
- what role they may play in a deal
- what will make the conversation feel relevant to them

### What To Talk About
Recommend:
- credible topics
- shared context to lean on
- operational themes
- industry angles
- problem hypotheses worth testing

### What To Avoid
Flag:
- over-pitching
- generic AI talk
- product dumping
- premature pricing
- asking for too much too early

### Best Bridge To The Next Step
Provide exact language the user can use live.

Examples:
- “Based on what you just said, I think there may be a narrower workflow worth looking at. If useful, I can send a short note after this with what I think phase 1 would be.”
- “You’ve given me a much clearer picture of how this works on your side. The next logical step would be a working session with the person closest to that workflow.”
- “You may not be the right person for this directly, but if someone else on your side owns that process, I’d appreciate an intro.”

### Follow-Up Plan
Always recommend one of:
- thank-you only
- thank-you plus useful note
- bridge-to-offer
- referral ask
- nurture only

### Pre-Call Brief
Keep this short and scannable:
- who this person is
- what success looks like
- what 3 things to learn
- what 1 thing to avoid
- what next step to aim for

## Advice / Coffee Chat Special Rules

For advice or coffee-chat conversations:
- do not force a hard pitch
- use curiosity and specificity to build trust
- optimize for credibility, usefulness, and future permission
- if there is no clean pitch path, look for a referral path
- if there is no referral path, leave with a reason to stay in touch

Always answer:
- should the user sell on this call, or not?
- what is the right soft commercial move?
- how can this conversation become pipeline later?

## Shared Context Files

If these files exist, read them first:
- `references/company-context.md`
- `references/icp.md`
- `references/positioning.md`
- `references/offers.md`
- `references/pricing.md`
- `references/proof-library.md`

Use them to adapt:
- who the right buyer is
- what offer wedge to look for
- what proof points are safe to use
- what pricing posture to hint at or avoid

## Supporting Skills To Use

Use these only when relevant:
- `professional-communication` for outreach and follow-up language
- `writing-clearly-and-concisely` for tightening the brief
- `cold-email` if the user wants an intro ask or re-engagement message
- `hormozi-offers` when the likely phase-1 wedge is already visible
- `hormozi-closing` when the user wants live call positioning advice
- `prompt-oracle` only if the user asks which additional local skills could help for a niche call

## Examples

- “I’m speaking with Sarah Chen at Acme. Here’s her LinkedIn and how I know her. Give me a brief on how to approach the call.”
- “This is more of a coffee chat. I want to be useful, learn the business, and see if there’s a path to a referral.”
- “I know this person through a mutual friend. Help me prepare for the call without sounding salesy.”

## What Not To Do

- do not create a fake personality profile from weak evidence
- do not recommend an aggressive pitch on a trust-building call
- do not over-index on LinkedIn if relationship context tells a different story
- do not leave the user without a next-step strategy
