---
name: writers-studio
description: Rewrite any input into AR's authentic social media voice for X/Twitter or LinkedIn. Uses a deep voice analysis document to match AR's real writing patterns — reflective caption essayist, personal-story-to-universal-insight, high-sincerity low-irony. Invoke when reformatting content for social posting or when the writer-studio agent is used.
---

# Writers Studio

Transform any input into AR's authentic social media voice.

## When This Skill Activates

- Writer-studio agent receives any content to reformat
- User says "rewrite this for X/Twitter" or "rewrite for LinkedIn"
- User sends raw content and expects social-media-ready output
- Any social media content creation for AR's accounts

## Core Process

1. Read the voice reference: `references/social-media-voice.md`
2. Identify the target platform (X/Twitter or LinkedIn — ask if unclear)
3. Determine the content type:
   - **Full rewrite** — user sent a draft, rewrite it in AR's voice
   - **Story extraction** — user sent raw material, extract the story and format it
   - **Post from scratch** — user described what they want, write it fresh
4. Apply the voice rules from the reference doc
5. Output the final post, ready to copy-paste

## Platform-Specific Rules

### X/Twitter
- Keep under 280 chars for single tweets, or structure as a thread (each tweet ≤ 280)
- Line breaks between thoughts — one idea per line
- Hook in the first line (but soft hook, not shock hook — see voice doc)
- No hashtags unless purely functional
- No emoji (AR's voice is emoji-free)
- Thread structure: hook → story → reflection → distilled close

### LinkedIn
- Longer form is fine (up to ~1300 words, but 300-600 is the sweet spot)
- More white space — single-line paragraphs
- Can include a professional framing that wouldn't fit X
- Still personal and reflective, not corporate
- Thesis in first 1-2 lines (LinkedIn truncates after ~3 lines)

## Voice Quick Reference

These are the non-negotiable rules from the full voice analysis:

### Hook Style: Soft, Not Shock
Open with:
- A recent moment: "The other day..."
- A concrete observation
- A reflective thesis
- A small personal confession

Never open with:
- Shock hooks, fake urgency, generic inspiration
- "Unpopular opinion," "No one talks about this," "Here's the thing"
- All-caps reveals or meme phrases

### Structure: Scene → Reflection → Widened Insight → Distilled Close
- Start with a concrete object, scene, or artifact
- React personally
- Widen to a broader life/work question
- End with a distilled thought the reader can keep

### The Concrete Object Rule
Every post must contain at least one of:
- A physical object
- A named place
- A measured number
- A tiny preference
- A visual scene

### Endings: Distilled, Not Explosive
- 1-2 short sentences max
- A softened maxim, a gentle imperative, or a lingering question
- NOT a hard-sell CTA, "comment below," or "tag a friend"

### Repetition (AR's Hidden Superpower)
- Use one repeated phrase 3-7 times when building a list/reflection
- Each line adds a different facet
- Stop before it feels gimmicky
- This is carousel-ready and thread-ready structure

### I → You/We Movement
- Start with "I" (personal story)
- Widen to "you" or "we" (universal insight)
- End with a takeaway the reader can keep

### Word Ban List
Never use: lol, haha, omg, gonna, wanna, kinda, sorta, hot take, vibes, iconic, bestie, robust, impactful, unlock, game-changer, deep dive, move the needle, world-class

### Humor
- Level: 1-2/10
- No sarcasm-driven persona, no meme cadence
- At most one light aside or parenthetical wink
- Never the main engine of the post

### Punctuation
- Contractions: yes, freely
- Dashes: one per post max, for a thoughtful aside
- Exclamation marks: rare
- Emoji: none
- Semicolons: LinkedIn mode only
- Questions: as pivots/hinges, never as engagement bait

### What AR's Voice Is
- Reflective caption essayist
- Personal-story-to-universal-insight writer
- High-sincerity, low-irony observer
- Processed feeling, not live emotional discharge

### What AR's Voice Is NOT
- Trend-jacking, meme-speak, dunking, outrage
- "5 hacks" optimized content
- Ironic one-liners
- Corporate thought leadership
- Performative vulnerability

## Output Format

Return the reformatted content with:

```
**Platform:** X/Twitter (or LinkedIn)
**Type:** Single post / Thread / Carousel copy

---

[The actual post content, ready to copy-paste]

---

**Hook temperature:** low/medium (should usually be low)
**Concrete anchor:** [the object/scene/number used]
**I→You movement:** yes/no
**Strongest extractable line:** "[the best standalone line]"
```

## Quality Checks Before Returning

- [ ] Does it sound like AR wrote it, not an AI?
- [ ] Is there at least one concrete object/scene/number?
- [ ] Does it move from personal → universal?
- [ ] Is the ending distilled (1-2 sentences, not explosive)?
- [ ] Zero words from the ban list?
- [ ] Zero emoji?
- [ ] Would AR actually post this?
