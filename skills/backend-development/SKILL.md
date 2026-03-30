---
name: backend-development
description: >
  Backend API design, database architecture, authentication, caching, and
  microservices patterns with test-driven development. Use when the user asks
  to design an API, build a REST endpoint, create a backend service, set up
  authentication, implement caching, or architect a microservices system. Also
  use when the user says "API design," "backend architecture," "rate limiting,"
  or "build a server." For database-specific work, see database-design.
related_skills: [database-design, database-schema-designer, backend-coding-agent, backend-to-frontend-handoff-docs, frontend-to-backend-requirements]
metadata:
  author: wshobson
  version: 1.1.0
source: wshobson/agents
license: MIT
---

# Backend Development

## When to Use

- User says "design an API" or "build a REST endpoint"
- User says "create a backend" or "set up a server"
- User asks about authentication, caching, or rate limiting
- User wants to architect a microservices system
- User asks about API response formats or error handling patterns

## Workflow: Designing a New API

### Step 1: Clarify Requirements
Ask the user:
- What resources/entities does the API manage?
- Who are the consumers (web frontend, mobile, third-party)?
- What authentication method is needed (JWT, OAuth, API keys)?
- Expected scale (requests/sec, data volume)?

### Step 2: Design the Resource Model
Map entities to RESTful resources. Define relationships.

### Step 3: Define Endpoints
Follow RESTful conventions (see API Design below).

### Step 4: Implement with Error Handling
Use consistent error formats. Add input validation.

### Step 5: Add Observability
Structured logging, health checks, metrics.

### Step 6: Test
Write integration tests for happy paths and error cases.

---

## API Design

### RESTful Conventions
```
GET    /users          # List users
POST   /users          # Create user
GET    /users/:id      # Get user
PUT    /users/:id      # Update user (full)
PATCH  /users/:id      # Update user (partial)
DELETE /users/:id      # Delete user

GET    /users/:id/posts  # List user's posts
POST   /users/:id/posts  # Create post for user
```

### Response Format
```json
{
  "data": { ... },
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 100
  }
}
```

### Error Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": [
      { "field": "email", "message": "Invalid format" }
    ]
  }
}
```

## Database Patterns

### Schema Design
```sql
-- Use UUIDs for public IDs
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  public_id UUID DEFAULT gen_random_uuid() UNIQUE,
  email VARCHAR(255) UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Soft deletes
ALTER TABLE users ADD COLUMN deleted_at TIMESTAMPTZ;

-- Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created ON users(created_at DESC);
```

### Query Patterns
```sql
-- Pagination with cursor
SELECT * FROM posts
WHERE created_at < $cursor
ORDER BY created_at DESC
LIMIT 20;

-- Efficient counting
SELECT reltuples::bigint AS estimate
FROM pg_class WHERE relname = 'users';
```

## Authentication

### JWT Pattern
```typescript
interface TokenPayload {
  sub: string;      // User ID
  iat: number;      // Issued at
  exp: number;      // Expiration
  scope: string[];  // Permissions
}

function verifyToken(token: string): TokenPayload {
  return jwt.verify(token, SECRET) as TokenPayload;
}
```

### Middleware
```typescript
async function authenticate(req: Request, res: Response, next: Next) {
  const token = req.headers.authorization?.replace('Bearer ', '');
  if (!token) {
    return res.status(401).json({ error: 'Unauthorized' });
  }

  try {
    req.user = verifyToken(token);
    next();
  } catch {
    res.status(401).json({ error: 'Invalid token' });
  }
}
```

## Caching Strategy

```typescript
// Cache-aside pattern
async function getUser(id: string): Promise<User> {
  const cached = await redis.get(`user:${id}`);
  if (cached) return JSON.parse(cached);

  const user = await db.users.findById(id);
  await redis.setex(`user:${id}`, 3600, JSON.stringify(user));
  return user;
}

// Cache invalidation
async function updateUser(id: string, data: Partial<User>) {
  await db.users.update(id, data);
  await redis.del(`user:${id}`);
}
```

## Rate Limiting

```typescript
const limiter = rateLimit({
  windowMs: 60 * 1000,  // 1 minute
  max: 100,             // 100 requests per window
  keyGenerator: (req) => req.ip,
  handler: (req, res) => {
    res.status(429).json({ error: 'Too many requests' });
  }
});
```

## Observability

- **Logging**: Structured JSON logs with request IDs
- **Metrics**: Request latency, error rates, queue depths
- **Tracing**: Distributed tracing with correlation IDs
- **Health checks**: `/health` and `/ready` endpoints

---

## Examples

### Example: User asks to design a REST API for a todo app

**User says:** "Design a REST API for a todo app with users and tasks"

**Actions:**
1. Define resources: users, tasks (belongs to user)
2. Design endpoints: CRUD for both, nested tasks under users
3. Specify response/error formats
4. Add JWT auth middleware
5. Include pagination for list endpoints

**Result:** Complete API spec with endpoints, request/response schemas,
auth flow, and error handling patterns.

---

## Troubleshooting

### API returns 500 but no error in logs
- **Cause:** Unhandled promise rejection or missing error middleware
- **Fix:** Add global error handler: `app.use((err, req, res, next) => { ... })`

### JWT token rejected despite being valid
- **Cause:** Clock skew between servers, or wrong secret/algorithm
- **Fix:** Check server time sync (`ntpdate`), verify `JWT_SECRET` matches across services

### N+1 query causing slow response
- **Cause:** Fetching related data in a loop instead of batch
- **Fix:** Use eager loading (`JOIN`) or batch fetch (`WHERE id IN (...)`)

### CORS errors from frontend
- **Cause:** Missing or misconfigured CORS headers
- **Fix:** Add CORS middleware with correct `origin`, `methods`, and `credentials` settings

### Database connection pool exhausted
- **Cause:** Connections not released, or pool too small for load
- **Fix:** Ensure connections are released in `finally` blocks, increase pool size

---

## Related Skills

- **database-design**: For schema design, migrations, and query optimization
- **code-review**: For reviewing backend code changes
- **code-refactoring**: For improving existing backend code
