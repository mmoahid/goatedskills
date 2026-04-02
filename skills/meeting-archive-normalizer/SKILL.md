---
name: meeting-archive-normalizer
description: >
  Normalize mixed meeting artifacts from Granola, manual transcripts, and legacy
  files into one canonical archive with preserved provenance. Use when the user
  asks to organize meeting folders, figure out where meetings came from, unify
  Granola and non-Granola notes, build a canonical meeting index, or stop
  meeting retrieval misses. Covers source tracing, duplicate isolation,
  canonical wrapper generation, `all/` lookup archives, `granola/` raw exports,
  `legacy/` preservation, and rebuild scripts. For direct Granola retrieval,
  see granola-transcript. For path-scoped refresh of a GitHub-backed Granola
  folder, see granola-github-meetings-sync.
metadata:
  author: openai
  version: 1.0.0
related_skills: [granola-github-meetings-sync, granola-transcript, skill-creator, push-skills]
---

# meeting-archive-normalizer

## Purpose

Use this skill when a repo's meeting history has become fragmented across:

- raw Granola exports
- manually written notes from pasted transcripts
- old named summary files
- duplicate ` 2` / ` 3` copies
- partial import manifests that are not exhaustive

The goal is to produce one business-facing archive that is easy to search,
while preserving raw source provenance and avoiding destructive cleanup.

## When To Use

Activate this skill when the user asks any of the following:

- "Where are these meetings coming from?"
- "Organize the meetings folder"
- "Put all our meetings in one place"
- "Make this exhaustive"
- "Why did the agent miss that meeting?"
- "Create one canonical archive"

## Canonical Archive Model

The preferred structure is:

```text
docs/meetings/
  all/       ← canonical business-facing archive and index
  granola/   ← raw Granola exports
  legacy/    ← older named artifacts, duplicates, old manifests
```

Rules:

- `all/` is the only lookup layer humans and agents should use first.
- `granola/` preserves raw source files exactly as synced/exported.
- `legacy/` keeps backward-compatibility files and duplicate copies out of the
  canonical search surface.
- Never rely on a historical import manifest as exhaustive.
- Never rely on meeting titles alone for retrieval.

## Non-Negotiable Design Constraints

Your normalization logic must be collectively exhaustive and must not leave
loopholes in retrieval.

That means:

1. Every real meeting must appear exactly once in the canonical `all/` archive.
2. Raw source files must remain traceable.
3. Duplicate files must not silently overwrite one another.
4. Same-title meetings on the same date must still get unique canonical paths.
5. Old import manifests must be treated as hints, not source of truth.
6. Generic titles like `Kensho Catch Up` must still be discoverable.
7. Retrieval must prefer canonical wrappers, not raw provenance folders.

## Workflow

### Step 1: Audit what exists

Inspect the meeting tree before changing anything:

```bash
find docs/meetings -maxdepth 2 -type d | sort
find docs/meetings -maxdepth 1 -type f | sort
rg -n "Source:|Granola meeting ID|Meeting Note ID|Calendar Event Time|Participants:" docs/meetings -g '*.md'
```

Classify files into:

- raw Granola exports
- user-provided transcript artifacts
- promoted summaries/transcripts
- duplicate copies
- index/manifest files

### Step 2: Trace provenance before reorganizing

Use file headers, not assumptions.

Strong signals:

- `- Meeting Note ID:` → raw Granola export
- `- Granola meeting ID:` → Granola-derived promoted artifact
- `- Source: user-provided transcript` → manual or agent-authored from pasted transcript

Do not guess that a file came from Granola just because the topic matches.

### Step 3: Separate canonical lookup from provenance

Create the canonical folder structure first:

```bash
mkdir -p docs/meetings/all docs/meetings/granola docs/meetings/legacy
```

Then move loose root-level meeting files into `legacy/` instead of deleting
them. Preserve provenance until the canonical archive is proven correct.

### Step 4: Generate canonical wrappers

For each real meeting, create exactly one wrapper file in `docs/meetings/all/`.

Each wrapper should contain:

- title
- normalized date
- source type
- canonical source path
- meeting ID if available
- participants if available
- short summary
- related artifacts list

Recommended filename pattern:

```text
YYYY-MM-DD--slugified-title--stable-id.md
```

Use:

- meeting ID prefix for Granola exports
- normalized group key for manual transcript clusters

This prevents collisions for same-title meetings.

### Step 5: Generate an exhaustive index

Create `docs/meetings/all/INDEX.md` with columns like:

- Date
- Title
- Source
- Wrapper
- Canonical source

This file is the search entrypoint for business users and agents.

### Step 6: Add a rebuild script

Do not make the canonical archive a one-off manual cleanup.

Add a script such as:

```text
scripts/rebuild_meeting_archive.py
```

The script should:

- scan raw/provenance folders
- classify records by source
- group related manual artifacts
- regenerate `all/` wrappers
- regenerate `all/INDEX.md`
- create stable unique filenames

### Step 7: Update repo memory

Record the archive rules in repo memory:

- which folder is canonical
- which folders are provenance-only
- what command rebuilds the archive
- what retrieval rule future agents must follow

## Retrieval Rules After Normalization

Once the archive exists, use this order:

1. `docs/meetings/all/INDEX.md`
2. canonical wrapper in `docs/meetings/all/`
3. raw source file referenced by the wrapper

Do not start in `legacy/`.
Do not start in raw `granola/` unless the wrapper points there.

## Retrieval Guardrails

- Do not answer meeting questions from a partial manifest.
- Do not infer "latest meeting" from filesystem modified time.
- Do not deduplicate by title alone.
- Do not delete legacy files until canonical coverage is confirmed.
- Do not mix canonical lookup files with raw source files in the same folder.

## Recommended Validation

Before declaring the archive complete:

```bash
find docs/meetings/all -maxdepth 1 -type f -name '*.md' | wc -l
find docs/meetings/granola -maxdepth 1 -type f -name '*.md' | wc -l
find docs/meetings/legacy -maxdepth 1 -type f -name '*.md' | wc -l
sed -n '1,80p' docs/meetings/all/INDEX.md
```

Check specifically that:

- known critical meetings exist in `all/`
- duplicate-title meetings have unique files
- manual transcript meetings are included
- raw Granola provenance is still present

## Example

### Example: mixed meetings folder with Granola + manual notes

**Problem**
- root `docs/meetings/` contains user-authored notes, old Granola summaries,
  duplicate files, and import manifests
- raw Granola exports live under `docs/meetings/granola/`
- agents miss meetings with generic titles

**Actions**
1. Audit sources using metadata lines
2. Move root-level meeting files into `legacy/`
3. Create `all/` wrappers for every real meeting
4. Build `all/INDEX.md`
5. Add `scripts/rebuild_meeting_archive.py`
6. Update repo memory to enforce `all/` as canonical

**Result**
- one business-facing archive
- raw source preserved
- future retrieval starts from a complete index

## Troubleshooting

### A meeting exists in raw Granola but not in the canonical index

- **Cause:** rebuild logic only trusted old named artifacts or a partial manifest
- **Fix:** scan the full raw Granola folder and regenerate wrappers

### Two meetings overwrite each other in `all/`

- **Cause:** filename used only date + title
- **Fix:** append stable source ID or group key to wrapper filename

### Business users still search in the wrong folder

- **Cause:** no README or canonical index pointer
- **Fix:** add `docs/meetings/README.md` and make it point to `all/INDEX.md`

### Manual transcript meetings disappear from the normalized archive

- **Cause:** logic only handled Granola metadata
- **Fix:** explicitly group files tagged `Source: user-provided transcript`

## Related Skills

- **granola-github-meetings-sync**: Refresh a GitHub-backed raw Granola folder
- **granola-transcript**: Retrieve meetings directly from Granola tooling
- **push-skills**: Publish this skill to goatedskills
