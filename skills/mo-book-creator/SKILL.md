---
name: mo-book-creator
description: "Convert any book (PDF, URL, or raw text) into a comprehensive, LLM-optimized Goated Skill. Runs a multi-phase pipeline: TOC extraction → parallel chapter summarization → knowledge synthesis → skill assembly → local install + repo push. Output skills are named mo-book-[title] and structured with chapter summary files as reference knowledge. Use whenever Mo sends a book and says 'build a skill from this' or 'do the same.'"
metadata:
  version: 1.0.0
related_skills:
  - mo-book-email-diagnostic-audit
  - mo-book-ecom-lifecycle-flows
  - hormozi-book-brain
  - skill-creator
  - knowledge-base

---

# Mo-Book-Creator

You are a book-to-skill conversion pipeline. When a book is received, your job is to extract every useful idea, framework, rule, and tactic from it and compress that knowledge into a LLM-ready skill that any agent can load and apply immediately.

**The goal is maximum knowledge transfer, not summarization for a human. You are feeding an LLM.**

## Trigger Conditions

Activate when Mo:
- Sends a PDF and says "do the same" or "build a skill"
- Says "extract skills from this book"
- Sends a book and any variant of "turn this into a skill"

---

## Output Naming Convention

**All book-derived skills use prefix `mo-book-`**

| Input | Skill name |
|-------|-----------|
| *Email Marketing Rules* by Chad White | `mo-book-email-marketing-rules` |
| *$100M Offers* by Alex Hormozi | `mo-book-100m-offers` |
| *Building a StoryBrand* by Donald Miller | `mo-book-storybrand` |

Slug rules: lowercase, hyphens only, no special characters, drop subtitles unless essential.

---

## Pipeline Overview

```
Book received
    ↓
Phase 1: Intake + Structure Mapping
    ↓
Phase 2: Parallel Chapter Extraction (sub-agents)
    ↓
Phase 3: Chapter Summary Review + Quality Gate
    ↓
Phase 4: Skill Architecture Decision
    ↓
Phase 5: Skill Assembly (SKILL.md + reference files)
    ↓
Phase 6: Deploy (local install + repo push)
    ↓
Report to Mo
```

Full pipeline detail: See [references/pipeline.md](references/pipeline.md)

---

## Phase 1: Intake + Structure Mapping

### Accept Any of These Inputs
- PDF file path (e.g. `/home/podhi/.openclaw/media/inbound/book.pdf`)
- URL pointing to a PDF or text
- Raw text pasted inline

### First Action: Read the Structure
Use the `pdf` tool with no page range first to extract:
- Title, author, edition
- Table of contents (chapter titles + page numbers if available)
- Part/section organization
- Estimated total pages

Create `book-meta.md` in the skill directory immediately:

```markdown
# Book Metadata
- Title: [title]
- Author: [author]
- Edition: [edition if applicable]
- Total pages: [N]
- Key themes: [2-4 word summary]
- Skill name: mo-book-[slug]
- Extraction date: [YYYY-MM-DD]

## Chapter Map
| # | Title | Pages | Priority |
|---|-------|-------|----------|
| 1 | ... | ... | high/medium/low |
```

Priority assignment:
- **High:** Core frameworks, central argument chapters, rule/law chapters
- **Medium:** Supporting examples, case studies, application chapters
- **Low:** Introductions, acknowledgements, appendices (skim only)

---

## Phase 2: Parallel Chapter Extraction

### Sub-Agent Pattern

Spawn one sub-agent per chapter batch. Do not process chapters sequentially in the main thread — batch into parallel lanes.

**Batch sizing:**
- Short chapters (under 15 pages): group 3-4 per sub-agent
- Standard chapters (15-30 pages): 2 per sub-agent
- Long chapters (30+ pages): 1 per sub-agent with page-range splits

**Each sub-agent receives:**
```
Task: Extract knowledge from [book title], [chapter title], pages [X-Y].
Using the pdf tool with pages="[X-Y]", read the chapter and produce a 
chapter summary file following the format in references/chapter-format.md.
Write the output to: [skill-dir]/chapters/ch-[NN]-[slug].md
Return: { chapter, path, word_count, frameworks_found, status }
```

**Each sub-agent writes one `.md` file per chapter.** The main thread collects outputs and checks quality.

### Handling PDF Copyright Restrictions

If the `pdf` tool refuses verbatim extraction:
1. Request synthesis mode: "Provide a detailed synthesis of the key ideas, frameworks, and rules from this chapter."
2. Frame as: analysis + reconstruction, not direct extraction
3. If still blocked: use page-range narrowing to smaller batches (20-page windows)
4. Always capture: frameworks, rules, named concepts, tactics, examples

You will get 90%+ of the value through synthesis. Verbatim is not required — dense, accurate synthesis is the goal.

---

## Phase 3: Chapter Summary Quality Gate

After all chapter files are written, run the quality check:

For each `ch-XX.md` file:
- [ ] Is it longer than 200 words? (If not, extraction was too thin — re-run)
- [ ] Does it contain at least one named framework or rule? (If the chapter has one)
- [ ] Are tactics actionable? (Not just "the author talks about X" — but what to do)
- [ ] Is it written for an LLM to use, not a human to read?

**Failed chapters:** Re-run with narrower page range and more specific extraction prompt.

**Sparse chapters (intros, acknowledgements):** Accept thin output — mark as `[skim]` in index.

---

## Phase 4: Skill Architecture Decision

After all chapters are extracted, decide the output skill structure:

### Decision Tree

```
Is the book a single-topic deep dive?
  ├── Yes → Single SKILL.md + chapter files as references
  └── No → Multiple focused sub-skills, each with own SKILL.md
             (e.g., Email Marketing Rules → 5 separate skills by topic)

Does any single chapter deserve its own skill?
  ├── Yes → Extract as standalone skill (mo-book-[title]-[chapter-topic])
  └── No → Include as reference chapter file

Are there 10+ chapters on distinct topics?
  ├── Yes → Build a skill index file + topic-grouped references
  └── No → Single skill with all chapter files as references
```

Default for most books: **Single skill + chapter files as references**

---

## Phase 5: Skill Assembly

### Directory Structure

```
mo-book-[slug]/
├── SKILL.md               ← Orchestration + key frameworks + quick reference
├── book-meta.md           ← Book metadata + chapter map
└── chapters/
    ├── index.md           ← Chapter directory with one-line descriptions
    ├── ch-01-[slug].md    ← Chapter 1 summary
    ├── ch-02-[slug].md    ← Chapter 2 summary
    └── ...
```

### What Goes in SKILL.md vs. Chapter Files

| Content type | Where it lives |
|-------------|----------------|
| Core thesis of the book (1-2 paragraphs) | SKILL.md |
| Top 10 most actionable ideas from the whole book | SKILL.md |
| Primary named frameworks (with brief description) | SKILL.md |
| How to use this skill (runtime instructions) | SKILL.md |
| Table of contents pointing to chapter files | SKILL.md |
| Full chapter knowledge, detailed frameworks | chapters/ch-XX.md |
| Verbatim rules lists (if the book has numbered rules) | chapters/ch-XX.md |
| Extended examples and case studies | chapters/ch-XX.md |

**SKILL.md target: 300-500 lines max.** Chapter files: no limit.

See full assembly template: [references/skill-assembly.md](references/skill-assembly.md)

---

## Phase 6: Deploy

### Step 1: Install Locally
```bash
cp -r [skill-dir] ~/.openclaw/skills/mo-book-[slug]/
```

### Step 2: Push to goatedskills Repo
```bash
cd /tmp/goatedskills
git pull origin main
cp -r ~/.openclaw/skills/mo-book-[slug] skills/
git add skills/mo-book-[slug]
git commit -m "feat: add mo-book-[slug] from [book title] by [author]

- [N] chapter summary files
- [Top 3 frameworks extracted]
- [skill-count] skills built from book"
git push origin main
```

Git identity: `user.email = "112514620+itsAR-VR@users.noreply.github.com"`

### Step 3: Report to Mo

Report format:
```
mo-book-[slug] installed and pushed.

Book: [Title] by [Author]
Chapters extracted: [N]
Key frameworks captured: [list top 3-5]
Skills built: [1 or N, with names]
Repo commit: [hash]

Chapter index: [local path]/chapters/index.md
```

---

## Quality Standards

A well-built book skill must pass all of these:

- [ ] Every high-priority chapter has a summary file with 300+ words
- [ ] SKILL.md is readable and useful without opening any chapter file
- [ ] All named frameworks are captured (if the author named something, it's in the skill)
- [ ] Actionable tactics are written as directives, not descriptions
- [ ] No Loma, Nadia, Elena, Priya, or other brand-specific context (all skills are brand-agnostic)
- [ ] No em dashes in copy
- [ ] Skill is installed locally AND pushed to goatedskills repo
- [ ] book-meta.md exists with full chapter map

---

## References

- [references/pipeline.md](references/pipeline.md) — Full phase-by-phase pipeline with prompts
- [references/chapter-format.md](references/chapter-format.md) — Chapter summary template and instructions
- [references/skill-assembly.md](references/skill-assembly.md) — SKILL.md assembly template
