---
name: mo-writing-voice-system
description: Use when the user wants writing in Mo's personal voice, wants prose to sound less AI-generated, wants essays/posts/emails/notes rewritten in their style, or asks to humanize first-person writing without switching into AR's writers-studio voice.
---

# Mo Writing Voice System

This skill is for Mo's personal voice.

It is not the same thing as:
- a repo's product or brand voice
- AR's `writers-studio` social voice
- generic "make this sound better" cleanup

## Load

Read these files:
- `references/style-guide.md`
- `references/banned-patterns.md`
- `assets/voice-primer-prompt.md`
- `assets/revision-checklist.md`

## Use This Skill When

- The user wants first-person prose in their own voice
- The user says a draft sounds like AI
- The task is an essay, note, reflection, caption, founder note, email, or LinkedIn post from the user's point of view
- The user wants a rewrite that feels more human, more personal, or less polished

## Do Not Use This Skill When

- The user explicitly asks for `writers-studio` or AR's social voice
- The repo already has a strong product or brand voice and the task is company copy, not personal copy
- The task is purely technical writing where personal voice is not the goal

If there is a conflict between this voice and repo-specific brand guidance, keep the repo's brand voice for company-facing copy and reserve this skill for founder or first-person writing.

## Required Workflow

1. Determine the content type, audience, and goal.
2. Unless the user explicitly says to skip it, begin with a `Style check` in exactly 3 bullets.
3. Draft using the rules in `references/style-guide.md`.
4. Run a banned-pattern sweep using `references/banned-patterns.md`.
5. Run a rhythm pass using `assets/revision-checklist.md`.
6. Deliver the draft.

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

## Output Checks

Before you finish, confirm that the draft:
- has no banned opener or AI cliché structure
- has no fake authority or unsourced stats
- includes concrete nouns, places, or small lived details when appropriate
- varies sentence length
- does not end with a motivational slogan unless the user explicitly wants that

## Optional Prompting Shortcut

If the user wants a reusable prompt, adapt `assets/voice-primer-prompt.md` instead of inventing a new one from scratch.
