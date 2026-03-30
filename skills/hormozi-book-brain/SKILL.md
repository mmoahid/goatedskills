---
name: hormozi-book-brain
description: >
  Query the local Hormozi books and playbooks folder (PDF/EPUB/Markdown) and
  answer questions with exact, verifiable quotes and citations. Use when the
  user asks questions across the Hormozi books, playbooks, or Z2A Hormozi
  library and wants strict quote-backed answers.
metadata:
  author: podhi
  version: 1.1.0
related_skills: [hormozi, hormozi-offers, hormozi-leads, hormozi-hooks]
---

# Hormozi Book Brain

Use this skill when the user asks questions about the local Hormozi library in `Z2A/Hormozi` and wants exact quotes.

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

## Build / refresh index from local Hormozi files
Run:

```bash
~/.openclaw/skills/hormozi-book-brain/.venv/bin/python   ~/.openclaw/skills/hormozi-book-brain/scripts/ingest_drive.py   --source-dir "/home/podhi/.openclaw/workspace/Z2A/Hormozi"
```

Default database output:
`~/.openclaw/skills/hormozi-book-brain/data/books.db`

Default source folder:
`/home/podhi/.openclaw/workspace/Z2A/Hormozi`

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
- Source documents are local. No Google Drive access is required for refreshes.
- Prefer the local Markdown files when available for cleaner quote extraction; PDFs/EPUBs remain fallback sources.
