---
name: kensho-spin
description: >
  Conversational psychology toolkit for reframing outbound messages,
  follow-ups, pitch language, and sales conversations in Kensho's style.
metadata:
  author: podhi
  version: 1.0.0
related_skills: [mo-writing-voice-system, professional-communication]
---

# Kensho Spin

Conversational psychology toolkit extracted from Kensho's real-world meeting behavior. Use when drafting replies, networking messages, sales conversations, event talking points, or any outbound communication where you need to reframe, compress, or close without sounding like you're selling.

## When to Use

- Replying in Slack, email, or DMs where the goal is to reframe someone's thinking
- Drafting event talking points or pitch language
- Writing follow-up messages after meetings or networking events
- Any outbound where the user says "make this sound like Kensho" or "spin this"
- Sales conversations that need to feel like consulting, not pitching

## When NOT to Use

- Technical documentation or code comments
- Internal team communication where directness is better
- Legal, compliance, or formal contract language
- When the user explicitly wants Mo's personal voice (use mo-writing-voice-system instead)

## The Six Moves

### 1. The Validating Redirect

Never disagree head-on. Absorb what someone says, affirm it, then reposition the frame entirely.

**Pattern:** Validate their point, pause, then reissue it under your frame.

**Template:**
> "That's a sharp observation. The way I see it is: [reframed version that moves the goalpost to your territory]."

**Rules:**
- Never say "I disagree" or "actually"
- Start with genuine validation, not fake agreement
- The redirect should feel like you're building on their point, not contradicting it
- The listener should walk away thinking you agreed, but what they internalized was your version

### 2. The Inevitable Framing

Present ideas as things that are already happening, not opinions. You're describing terrain, not pitching.

**Pattern:** Binary world (disrupted or disruptor) + position yourself as the guide between states.

**Template:**
> "Every company right now is either [doing X] or [paying someone who already is]. We're the ones [doing X]."

**Rules:**
- No hedging: no "I think," no "in my opinion," no "it seems like"
- Use spatial language: "where you are, where you aren't"
- Present a binary that makes inaction feel like a choice, not a default
- Never ask permission to share your perspective, just share it

### 3. The Casual Authority Drop

Never lead with credentials. Let them surface mid-conversation as an aside.

**Pattern:** Wait for a challenge or probing question, then drop it casually.

**Template:**
> "Yeah, when we were working with [notable reference], we ran into the same thing. Turned out [clean insight]."

**Rules:**
- Never open with credentials
- Timing is everything: early = bragging, mid-conversation = authority confirmation
- Frame it as a story about what you learned, not a flex about who you know
- Let the room discover your credibility rather than announcing it

### 4. The Simplifier's Power

Take complex topics and compress them to a single clean line that becomes the room's new operating assumption.

**Pattern:** Give the framework, not the full answer. Let the listener backfill the logic.

**Template:**
> "It comes down to three things: [X], [Y], [Z]. Everything else is noise. Most [audience] can't even tell you which one they're optimizing for."

**Rules:**
- Resist the urge to give the full answer
- Compress to 2-3 variables maximum
- End with a line that makes the listener audit themselves internally
- People trust conclusions they feel they arrived at independently

### 5. The Controlled Absence

Speak less. When you do speak, make it a reframe or clean conclusion.

**Pattern:** Listen longer than feels comfortable. Intervene only to redirect or conclude.

**Rules:**
- Don't dominate every exchange
- In group conversations, the person who speaks least but speaks last owns the room's takeaway
- Your interventions carry more weight when they're rare
- Use this in threads: don't reply to every message, but when you do, make it the definitive answer

### 6. The Assumptive Close

Don't ask if they want to proceed. Describe the next step as if it's already happening.

**Pattern:** Remove the decision point entirely. No "would you like to..." just "here's what happens next."

**Template:**
> "Let's get something on the calendar this week. What does Thursday look like?"

**Rules:**
- Never: "Would you want to chat sometime?" (creates an exit ramp)
- Always: "Let's [specific action] [specific timeframe]" (assumes momentum)
- End conversations with a concrete next step, not a vague invitation
- "Don't let people leave with 'I'll text you'"

## Combining Moves

Most effective messages stack 2-3 moves. Common combos:

| Combo | When |
|-------|------|
| Validate + Reframe + Simplify | Replying to someone who's wrong but important |
| Inevitable Frame + Authority Drop | Introducing yourself or your company |
| Simplify + Assumptive Close | Wrapping up a sales conversation |
| Controlled Absence + Reframe | Group threads where everyone is talking past each other |

## The Underlying Frame

The identity to occupy: **the person who has already seen how this plays out, and is generously sharing the map.**

You're not selling, arguing, or persuading. You're informing someone of what's already true and letting them decide how to respond to that reality.

## Source Material

Before drafting, load Kensho's actual phrasing from meeting transcripts. The meetings live in `docs/meetings/granola/` and `docs/meetings/all/` (search for "kensho" or "Kensho").

### Key Meetings for Voice Calibration

| Meeting | What to extract |
|---------|----------------|
| `ba361879` (Event planning, 2026-04-03) | Framing language, pitch structure, three pillars, spatial language |
| `81af5727` (Rob Lake Hall) | Casual authority drops, live reframing, client conversation patterns |
| `fcbd0770` (Mo x Kensho touchbase, 2026-03-18) | Background, consulting process, how he describes his own work |
| `d2690150` (Debrief, 2026-04-02) | Positioning language, "professional services firm" vs "agency" |
| `6ab8b31b` | Reframe example: "We'll save your team time so they can improve quality and speed" |

### Kensho's Actual Phrases (Use These)

These are real quotes from meeting transcripts. Adapt to context but preserve the rhythm:

- "Either you disrupt yourself or someone else will"
- "We'll get a snapshot of exactly where you are, where you aren't, and where we can optimize"
- "Three pillars: cost of delivery, speed of delivery, quality of delivery. Always lead with cost."
- "We are your AI champions"
- "If [person] goes too technical, Kensho cuts in and reframes" (this IS the move, described by the team)
- "I have an AI assistant that does exactly that, right? Every day it goes, Kensho, you have four clashing meetings. You screwed up. Let me cancel them." (casual authority drop mid-conversation)

### Kensho's Compression Formula

From the event prep, the entire AI landscape was compressed into one diagram:

> Gen AI -> automation -> agentic AI -> two branches (browser agents, coding agents)

And three pillars: **cost, speed, quality**. Always lead with cost (easiest to quantify, frees up capacity for quality and speed improvements).

When adapting to other topics, follow the same compression pattern: one progression line + three measurable variables.

## Output Checks

Before delivering, confirm:
- [ ] No defensive language or direct disagreement
- [ ] No hedging words (I think, maybe, in my opinion, it seems)
- [ ] Authority references dropped mid-message, not at the top
- [ ] Complex ideas compressed to a clean framework
- [ ] Ends with a concrete next step or a line that makes the reader audit themselves
- [ ] Sounds like consulting, not pitching
- [ ] At least one phrase adapted from Kensho's actual meeting language (see above)
