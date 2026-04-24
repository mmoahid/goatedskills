---
name: ultra-review
description: >
  Local multi-agent code review that dispatches specialized reviewers in parallel
  (code-reviewer, typescript-reviewer, security-reviewer, python-reviewer, etc.)
  and consolidates their findings into a single actionable report. Use when the user
  says "review this", "ultrareview", "code audit", "check this PR", or wants a
  comprehensive local review without cloud services.
related_skills: [code-review, audit, ecc-security-scan]
metadata:
  author: local
  version: 1.0.0
---

# Ultra Review

Run a comprehensive local multi-agent review of the current branch, PR, or file set.
Dispatches specialized reviewers in parallel and consolidates findings into a single
actionable report with severity classifications.

## When to Use

- User says "review this", "ultrareview", "code audit", "check this PR"
- Before merging a significant feature
- After completing a major implementation phase
- When cloud review services are unavailable or unwanted

## Workflow

### Step 1: Determine Scope

| Scope | How |
|-------|-----|
| Current branch vs main | `git diff main...HEAD --stat` |
| Specific PR | `gh pr diff <number>` |
| Specific files | User provides paths |
| Last N commits | `git diff HEAD~N` |

### Step 2: Detect Project Type

Run these in parallel to detect languages and frameworks:

```bash
# Detect primary language
ls *.ts *.tsx package.json 2>/dev/null | head -5
ls *.py requirements.txt pyproject.toml 2>/dev/null | head -5
ls *.rs Cargo.toml 2>/dev/null | head -5
ls *.go go.mod 2>/dev/null | head -5
```

### Step 3: Dispatch Reviewers (Parallel)

Always dispatch these reviewers:

1. **code-reviewer** — General code quality, React patterns, logic bugs, maintainability
2. **security-reviewer** — XSS, CSRF, SQL injection, auth, secrets, OWASP Top 10

Conditionally dispatch based on project type:

| Project Type | Additional Reviewers |
|--------------|---------------------|
| TypeScript / React | typescript-reviewer |
| Python | python-reviewer |
| Rust | rust-reviewer |
| Go | go-reviewer |
| Java / Spring Boot | java-reviewer |
| C++ | cpp-reviewer |
| Database-heavy | database-reviewer |
| Healthcare / Medical | healthcare-reviewer |

Each reviewer agent receives:
- The list of changed files
- The project type
- Instructions to focus on their domain
- Request to report findings with file paths, line numbers, and severity (CRITICAL/HIGH/MEDIUM/LOW)

### Step 4: Consolidate Findings

Wait for all reviewers to complete. Then produce a unified report:

```markdown
# Ultra Review Report

## Summary
- **Files reviewed**: N
- **Total findings**: N (Critical: N, High: N, Medium: N, Low: N)
- **Blockers**: N (must fix before merge)

## Critical (Block Merge)
1. **[File:Line]** Issue
   - **Found by**: [reviewer agent]
   - **Why**: [explanation]
   - **Fix**: [suggested fix]

## High (Should Fix)
...

## Medium (Consider)
...

## Low (Nits)
...

## Positive Findings
- [What each reviewer praised]
```

### Deduplication Rules

- If multiple reviewers flag the same issue, list it once with all reviewer names
- If reviewers disagree on severity, use the HIGHER severity
- Group related issues (e.g., "missing keys in lists" across multiple files)

### Step 5: Optional Fix Pass

If user says "fix them" or "address the feedback":

1. Create tasks for each CRITICAL and HIGH finding
2. Spawn fix agents or apply fixes directly
3. Re-run ultra-review after fixes

## Severity Mapping

| Source Severity | Ultra Review Severity |
|-----------------|----------------------|
| CRITICAL / P0 / Block | CRITICAL |
| HIGH / P1 | HIGH |
| MEDIUM / P2 | MEDIUM |
| LOW / P3 / Nit | LOW |

## Reviewer Agent Prompts

### code-reviewer prompt template

```
Review the following files on branch [BRANCH]:
[FILE_LIST]

Focus on:
- Code quality and readability
- React patterns and hooks usage (if applicable)
- State management correctness
- Component composition
- Logic bugs and edge cases
- Performance concerns
- Accessibility issues
- DRY violations and duplication

Report findings with:
- File path and line number
- Severity: CRITICAL, HIGH, MEDIUM, or LOW
- Description and suggested fix
```

### security-reviewer prompt template

```
Review the following files on branch [BRANCH]:
[FILE_LIST]

Focus on:
- XSS vulnerabilities (unescaped user input in JSX/HTML)
- CSRF protection on mutating requests
- SQL injection (string concatenation in queries)
- Hardcoded secrets/credentials
- Auth bypasses or missing checks
- Path traversal
- Unsafe URL construction
- Sensitive data exposure in client components

Report findings with:
- File path and line number
- Severity: CRITICAL, HIGH, MEDIUM, or LOW
- Description, impact, and suggested fix
```

### typescript-reviewer prompt template

```
Review the following TypeScript files on branch [BRANCH]:
[FILE_LIST]

Focus on:
- Type safety (avoid any, proper unknown narrowing)
- Unsafe 'as' casts without runtime validation
- Missing types on exported functions
- React prop typing
- Null/undefined handling
- Interface vs type alias usage
- Generic usage

Report findings with:
- File path and line number
- Severity: CRITICAL, HIGH, MEDIUM, or LOW
- Description and suggested fix
```

## Output Rules

- Lead with the count of blockers (CRITICAL findings)
- If 3+ CRITICALs, omit LOW findings to reduce noise
- Always include "Positive Findings" section
- Never make up issues — only report what reviewers found
- If a reviewer finds nothing, note "[Reviewer] found no issues"
