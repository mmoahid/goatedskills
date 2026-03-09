---
name: code-review
description: >
  Automated code review for pull requests using specialized review patterns.
  Analyzes code for quality, security, performance, and best practices. Use when
  the user asks to review code, review a PR, audit code quality, check for security
  issues, or says "review this," "code audit," or "check this PR." For refactoring
  existing code, see code-refactoring. For running coding agents, see coding-agent.
metadata:
  author: anthropic-community
  version: 1.1.0
source: anthropics/claude-code
license: Apache-2.0
---

# Code Review

## Workflow

### Step 1: Understand the Change
- Read the PR description or diff summary
- Identify what category of change it is (feature, bugfix, refactor, config)

### Step 2: Run Category Reviews
Apply the relevant review categories below in this order:
1. Security (always)
2. Code Quality (always)
3. Performance (when applicable)
4. Testing (when tests are included)

### Step 3: Format and Deliver
Use the Review Output Format below. Organize by severity.

---

## Review Categories

### 1. Security Review
Check for:
- SQL injection vulnerabilities
- XSS (Cross-Site Scripting)
- Command injection
- Insecure deserialization
- Hardcoded secrets/credentials
- Improper authentication/authorization
- Insecure direct object references

### 2. Performance Review
Check for:
- N+1 queries
- Missing database indexes
- Unnecessary re-renders (React)
- Memory leaks
- Blocking operations in async code
- Missing caching opportunities
- Large bundle sizes

### 3. Code Quality Review
Check for:
- Code duplication (DRY violations)
- Functions doing too much (SRP violations)
- Deep nesting / complex conditionals
- Magic numbers/strings
- Poor naming
- Missing error handling
- Incomplete type coverage

### 4. Testing Review
Check for:
- Missing test coverage for new code
- Tests that don't test behavior
- Flaky test patterns
- Missing edge cases
- Mocked external dependencies

## Review Output Format

```markdown
## Code Review Summary

### 🔴 Critical (Must Fix)
- **[File:Line]** [Issue description]
  - **Why:** [Explanation]
  - **Fix:** [Suggested fix]

### 🟡 Suggestions (Should Consider)
- **[File:Line]** [Issue description]
  - **Why:** [Explanation]
  - **Fix:** [Suggested fix]

### 🟢 Nits (Optional)
- **[File:Line]** [Minor suggestion]

### ✅ What's Good
- [Positive feedback on good patterns]
```

## Common Patterns to Flag

### Security
```javascript
// BAD: SQL injection
const query = `SELECT * FROM users WHERE id = ${userId}`;

// GOOD: Parameterized query
const query = 'SELECT * FROM users WHERE id = $1';
await db.query(query, [userId]);
```

### Performance
```javascript
// BAD: N+1 query
users.forEach(async user => {
  const posts = await getPosts(user.id);
});

// GOOD: Batch query
const userIds = users.map(u => u.id);
const posts = await getPostsForUsers(userIds);
```

### Error Handling
```javascript
// BAD: Swallowing errors
try {
  await riskyOperation();
} catch (e) {}

// GOOD: Handle or propagate
try {
  await riskyOperation();
} catch (e) {
  logger.error('Operation failed', { error: e });
  throw new AppError('Operation failed', { cause: e });
}
```

## Review Checklist

- [ ] No hardcoded secrets
- [ ] Input validation present
- [ ] Error handling complete
- [ ] Types/interfaces defined
- [ ] Tests added for new code
- [ ] No obvious performance issues
- [ ] Code is readable and documented
- [ ] Breaking changes documented

---

## Examples

### Example: User asks to review a PR

**User says:** "Review PR #42 on our repo"

**Actions:**
1. Fetch the PR diff with `gh pr diff 42`
2. Analyze each changed file against security, quality, and performance checks
3. Format findings using the review output format
4. Post results or report back

**Result:** Structured review with critical issues, suggestions, and positive feedback.

---

## Troubleshooting

### Review is too noisy (too many nits)
- **Cause:** Reviewing auto-generated code, formatting changes, or lock files
- **Fix:** Skip auto-generated files. Focus on logic changes, not formatting.

### Can't determine if a change is safe without runtime context
- **Cause:** Change depends on database state, external service, or config
- **Fix:** Flag as "needs manual verification" with specific concerns noted.

### False positive security warning
- **Cause:** Pattern-matching flagged safe code (e.g., parameterized query looks like injection)
- **Fix:** Read the full context. Note in review: "Verified safe because [reason]."

---

## Related Skills

- **code-refactoring**: For improving code structure after review
- **coding-agent**: For running automated code review agents
- **github**: For PR operations (commenting, merging)
