---
name: mo-writing-voice-system
description: Use when the user wants writing in Mo's personal voice, wants prose to sound less AI-generated, wants essays/posts/emails/notes rewritten in their style, or asks to humanize first-person writing without switching into AR's writers-studio voice. Also used by the writer-studio agent as the mandatory voice layer for all Mo-attributed content.
related_skills: [writers-studio, humanizer, style-forensics-extractor, writing-clearly-and-concisely, copywriting]
---

# Mo Writing Voice System

This skill is for Mo's personal voice.

It is not the same thing as:
- a repo's product or brand voice
- AR's `writers-studio` social voice
- generic "make this sound better" cleanup

## Load

Read these files before doing any drafting or revision:
- `references/style-guide.md`
- `references/banned-patterns.md`
- `assets/voice-primer-prompt.md`
- `assets/revision-checklist.md`

## Writer-Studio Integration

When this skill is invoked from inside the writer-studio agent, it operates as a **mandatory voice layer**, not an optional pass. The writer-studio pipeline must:

1. Load all four files above before producing any draft or rewrite.
2. Run the full Required Workflow (below) on every piece of Mo-attributed content.
3. Treat the voice primer as a system-level context block, not an afterthought.
4. Return a voice confidence score (1-5) alongside each draft, where:
   - 5 = indistinguishable from the source corpus
   - 3 = mostly correct but needs one more pass
   - 1 = sounds like LinkedIn, start over
5. If the score is below 4, run another revision cycle automatically before delivering.

### Trigger Conditions Inside Writer-Studio
The writer-studio agent should activate this skill whenever:
- The requester is Mo (@lazytyper)
- The content type is: essay, LinkedIn post, founder note, email, caption, reflection, personal story, newsletter section, or first-person blog post
- The task says "in Mo's voice", "personal voice", "humanize this", "sounds like AI", or "make it less polished"

### Interaction With Humanizer Pass
The Mo voice system runs **after** the content draft and **before** the humanizer pass:
1. Draft (using voice primer + style guide)
2. Banned-pattern sweep
3. Rhythm pass (revision checklist)
4. Voice confidence score check — loop if < 4
5. Humanizer pass (final cleanup layer)

The humanizer pass should not overwrite Mo voice elements. If it introduces em dashes, AI fingerprint words, or corporate structures, the banned-pattern sweep must catch and remove them.

## Use This Skill When

- The user wants first-person prose in their own voice
- The user says a draft sounds like AI
- The task is an essay, note, reflection, caption, founder note, email, or LinkedIn post from the user's point of view
- The user wants a rewrite that feels more human, more personal, or less polished
- Writer-studio is processing Mo-attributed content (see above)

## Do Not Use This Skill When

- The user explicitly asks for `writers-studio` or AR's social voice
- The repo already has a strong product or brand voice and the task is company copy, not personal copy
- The task is purely technical writing where personal voice is not the goal

If there is a conflict between this voice and repo-specific brand guidance, keep the repo's brand voice for company-facing copy and reserve this skill for founder or first-person writing.

## Required Workflow

1. Determine the content type, audience, and goal.
2. Load and internalize the full style guide, banned-pattern list, voice primer, and revision checklist.
3. Unless the user explicitly says to skip it, begin with a `Style check` in exactly 3 bullets summarizing Mo's voice for this piece.
4. Draft using the rules in `references/style-guide.md`.
5. Run a banned-pattern sweep using `references/banned-patterns.md`.
6. Run a rhythm pass using `assets/revision-checklist.md`.
7. Score voice confidence (1-5). If below 4, revise and re-score before delivering.
8. Deliver the draft with the final voice score noted.

## Drafting Rules

- Default to first person when the piece is personal.
- Sound like someone thinking on the page, not presenting a polished thesis from a podium.
- Use concrete details before abstract meaning.
- Keep some natural unevenness in the rhythm.
- Prefer commas, colons, or periods over em dashes.
- Do not invent authority, percentages, studies, or consensus.
- Avoid corporate language, TED-talk endings, and AI cliché structures.

## Sandwich Workflow

For higher-stakes writing, prefer this split:
- AI handles outline, structure, cleanup, and alternate versions.
- The user supplies the opening, closing, or core paragraph where the emotional truth lives.

If the user has already written strong opening or closing lines, preserve them when possible.

## Voice Confidence Scoring Rubric

| Score | What It Means |
|-------|---------------|
| 5 | Indistinguishable from the source corpus. Reflective, specific, unevenly rhythmed, emotionally honest. No AI fingerprints. |
| 4 | Mostly correct. Small polish issues or one or two phrases that feel slightly imported. Deliverable after one minor fix. |
| 3 | Right structure, wrong texture. Sentences are too even, details are generic, or transitions feel corporate. Needs another pass. |
| 2 | Recognizable effort but still sounds like advice content, a blog, or lightly humanized AI output. Major revision needed. |
| 1 | Sounds like LinkedIn, a productivity newsletter, or a ghostwritten thought-leadership post. Start over with the voice primer. |

## Output Checks

Before you finish, confirm that the draft:
- has no banned opener or AI cliché structure
- has no fake authority or unsourced stats
- includes concrete nouns, places, or small lived details when appropriate
- varies sentence length
- does not end with a motivational slogan unless the user explicitly wants that
- received a voice confidence score of 4 or 5

## Optional Prompting Shortcut

If the user wants a reusable prompt, adapt `assets/voice-primer-prompt.md` instead of inventing a new one from scratch.
