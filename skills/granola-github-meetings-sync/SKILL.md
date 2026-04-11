---
name: granola-github-meetings-sync
description: >
  Refresh a GitHub-backed Granola meetings folder before answering questions
  about meetings, notes, recaps, latest files, or counts. Use when the user
  asks about Granola meetings that are mirrored into a repo folder by Zap or
  another sync process, especially requests like "what was my latest meeting,"
  "summarize the last call," "how many meeting files are there," or "what got
  uploaded." Covers path-scoped git refresh, local-overwrite safeguards,
  timestamp-based latest-meeting detection, and transcript/notes filtering. For
  direct Granola MCP retrieval, see granola-transcript.
metadata:
  author: openai
  version: 1.0.0
related_skills: [granola-transcript, skill-creator, push-skills]
---

# granola-github-meetings-sync

## Purpose

Use a repo folder that is continuously updated from Granola into GitHub as the
source of truth for meeting questions, while avoiding repo-wide pulls that could
disturb unrelated local work.

This skill exists for setups where:

- Granola notes are exported into GitHub by Zap or another automation
- the local repo can become stale between questions
- the user wants the agent to refresh only the meetings path, not the whole repo

## Default Operating Rule

When the user asks about Granola or meeting notes:

1. Treat the GitHub-backed Granola folder as canonical.
2. Refresh only that folder from remote.
3. Answer from the refreshed folder.
4. Do not run a repo-wide `git pull` unless the user explicitly asks.

## Default Path Convention

Unless the repo or user says otherwise, assume the canonical path is:

```bash
docs/meetings/granola
```

Default remote source:

```bash
origin/main
```

If the repo has a documented override in `AGENTS.md`, `MEMORY.md`, or another
repo-local context file, follow that override.

## Safe Refresh Workflow

### Step 1: Check for local changes inside the meetings path

```bash
git status --short -- docs/meetings/granola
```

- If there are local changes inside the Granola folder, stop and warn the user
  before refreshing.
- If there are no local changes inside the folder, continue.

### Step 2: Fetch remote state

```bash
git fetch origin
```

### Step 3: Refresh only the meetings path

```bash
git restore --source origin/main -- docs/meetings/granola
```

This is the core safety rule.

- It updates only the Granola meetings folder.
- It does not run a repo-wide pull.
- It does not touch unrelated files elsewhere in the repo.

## Hard Guardrails

- Do **not** run `git pull` for meeting lookups unless the user explicitly asks.
- Do **not** refresh the whole repo just because meeting data might be stale.
- Do **not** overwrite local edits inside the Granola folder without warning.
- Do **not** decide the "latest meeting" using filesystem modified time alone.
- Do **not** mix repo-wide meeting folders and Granola-specific folders unless
  the user asks for that broader scope.

## How To Identify The Latest Meeting

After refreshing the Granola folder, sort using the meeting’s internal timestamp,
not file mtime.

Preferred metadata field:

```text
- Calendar Event Time:
```

Fallback only if needed:

```text
- Date:
```

Use a command pattern like:

```bash
find docs/meetings/granola -type f -name '*.md' | while read -r f; do
  ts=$(rg -m1 '^- Calendar Event Time:' "$f" | sed 's/^- Calendar Event Time: //')
  if [ -z "$ts" ]; then
    ts=$(rg -m1 '^- Date:' "$f" | sed 's/^- Date: //')
  fi
  title=$(rg -m1 '^# ' "$f" | sed 's/^# //')
  printf '%s\t%s\t%s\n' "$ts" "$f" "$title"
done | sort | tail -20
```

## Notes vs Transcripts

When answering "what was the latest meeting" or "summarize the latest meeting":

- Prefer the note file inside the Granola folder
- Avoid transcript-only files unless the note is missing
- Exclude duplicate transcript artifacts when the user wants the meeting itself,
  not every file tied to that meeting

## Recommended Filters

For "latest meeting note" style requests:

- search only within `docs/meetings/granola`
- prefer files ending in `.md`
- sort by internal meeting time
- use the human title from the first `#` heading

For count/listing requests:

- refresh the folder first
- count files inside the Granola folder only unless the user asks for a broader
  `docs/meetings` count

## Output Expectations

When reporting the latest meeting, return:

- title
- internal meeting time
- absolute repo file path
- short note that the answer came from the refreshed GitHub-backed Granola folder

When summarizing, return:

- meeting title
- one-paragraph summary
- 3-6 key points
- action items if present

## Example

### Example: User asks "what was the latest meeting that I had?"

Actions:

1. Check for local changes in `docs/meetings/granola`
2. Run `git fetch origin`
3. Run `git restore --source origin/main -- docs/meetings/granola`
4. Sort Granola notes by internal meeting time
5. Return the latest meeting title and file

### Example: User asks "how many Granola meetings are there?"

Actions:

1. Refresh only the Granola folder
2. Count files under `docs/meetings/granola`
3. Report the total

## Troubleshooting

### Local Granola notes would be overwritten

- **Cause:** There are local edits inside the meetings path
- **Fix:** Stop and warn before running `git restore`

### User says the answer is stale

- **Cause:** The local repo path was not refreshed before answering
- **Fix:** Re-run the path-scoped fetch + restore workflow, then re-evaluate

### Latest file is not the latest meeting

- **Cause:** Filesystem mtime was used instead of internal meeting metadata
- **Fix:** Re-sort by `Calendar Event Time` or fallback `Date`

### Repo uses a different meetings path

- **Cause:** The repo is not using `docs/meetings/granola`
- **Fix:** Check repo-local docs and switch the canonical path accordingly

## Related Skills

- **granola-transcript**: Direct Granola retrieval through MCP-style access
- **push-skills**: Publish this skill to the shared goatedskills repo
- **skill-creator**: Update or extend this workflow later
