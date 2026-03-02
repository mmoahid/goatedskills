---
name: hormozi-book-brain
description: Query a Google Drive book folder (PDF/EPUB) and answer questions with exact, verifiable quotes and citations. Use when the user asks questions across the Hormozi books and wants strict quote-backed answers.
---

# Hormozi Book Brain

Use this skill when the user asks questions about books stored in the shared Drive folder and wants exact quotes.

## Behavior Contract
- Never guess.
- Never provide an answer without at least one exact quote.
- If no reliable quote is found, say so plainly and ask a narrower query.
- Keep explanations simple and short.
- Always include citation fields:
  - `book`
  - `location` (page for PDF, section+offset for EPUB)
  - `quote` (verbatim)

## One-time setup
Run:

```bash
~/.openclaw/skills/hormozi-book-brain/scripts/setup.sh
```

## Build / refresh index from Drive
Run:

```bash
~/.openclaw/skills/hormozi-book-brain/.venv/bin/python \
  ~/.openclaw/skills/hormozi-book-brain/scripts/ingest_drive.py \
  --drive-url "<GOOGLE_DRIVE_FOLDER_URL>"
```

Default database output:
`~/.openclaw/skills/hormozi-book-brain/data/books.db`

## Ask a question
Run:

```bash
~/.openclaw/skills/hormozi-book-brain/.venv/bin/python \
  ~/.openclaw/skills/hormozi-book-brain/scripts/ask.py \
  --question "What does Alex say about guarantees?"
```

## Response format to user
1. One plain-language answer sentence.
2. `Evidence:` list with exact quotes and citations.

## Notes
- This system is extractive-first (quote-locked), not generative-first.
- Drive access must remain valid for refreshes.
