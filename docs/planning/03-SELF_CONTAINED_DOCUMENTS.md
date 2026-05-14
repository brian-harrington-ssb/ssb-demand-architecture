# Self-Contained Document Generation

**Purpose**: A methodology for generating documents that work standalone — readers don't need access to source materials. Every value is embedded, not referenced. Essential for handoffs to external teams, contractors, or segregated environments.

---

## The Problem

When documents reference external sources:

```markdown
# BAD - Reference-dependent document
**API Endpoint**: See api-docs.md for details
**Authentication**: Refer to security-architecture.md § Authentication
**Database Schema**: Documented in data-model.md
```

**What happens**:
- External dev shop can't access `api-docs.md` (different repo, VPN, permissions)
- Contracted QA firm doesn't have `security-architecture.md`
- Ops team in segregated environment can't reach `data-model.md`
- Document is useless without the referenced files

---

## The Solution

**Embed all values directly in the document**:

```markdown
# GOOD - Self-contained document
**API Endpoint**: `POST /api/v1/orders`
**Authentication**: OAuth2 with JWT, issued by Auth0, expires in 1 hour
**Database Schema**:
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FOREIGN KEY → users.id |
| total | DECIMAL(10,2) | NOT NULL |
```

**What happens**:
- External dev shop has everything needed to implement
- QA firm can write tests without additional access
- Ops team can configure alerts using embedded thresholds
- Document works standalone in any environment

---

## Core Principles

### 1. Embed, Don't Reference

**Every value must be in the document itself**:

```yaml
# WRONG - Reference
**Timeout**: See performance-config.md

# WRONG - Partial reference
**Timeout**: 30 seconds (details in performance-config.md)

# RIGHT - Fully embedded
**Timeout**: 30 seconds
- Connection timeout: 5 seconds
- Read timeout: 25 seconds
- Retry policy: 3 attempts with exponential backoff (1s, 2s, 4s)
```

### 2. Citations Are Provenance, Not Content

**Citations tell WHERE data came from, not what it is**:

```yaml
# WRONG - Citation as content
**Error Budget**: Defined in sre-handbook.md § Error Budgets

# RIGHT - Content with citation as provenance
**Error Budget**: 0.1% monthly (43.2 minutes)
> Source: sre-handbook.md § Error Budgets, line 142
```

The citation is metadata for traceability. Remove the citation and the document still works.

### 3. Assume No Access

**Write as if readers have ZERO access to source materials**:

```yaml
Reader Scenarios:
  - External contractor with only this document
  - Offshore team without VPN access
  - Auditor reviewing in isolated environment
  - Future team member after source docs are archived
  - Automated system parsing the document
```

---

## Implementation

### Extracting and Embedding

**From source documents → embedded in output**:

```yaml
Source (architecture.md):
  ## API Gateway
  The gateway handles authentication via OAuth2...
  Rate limiting is set to 1000 req/min per client...
  See security-policy.md for token configuration.

Output (self-contained handoff):
  ## API Gateway

  **Authentication**:
  - Method: OAuth2 with Authorization Code flow
  - Token type: JWT (RS256)
  - Token issuer: https://auth.example.com
  - Token expiration: 3600 seconds
  - Refresh token: Enabled, 7-day expiry

  **Rate Limiting**:
  - Limit: 1000 requests per minute per client
  - Scope: Per API key
  - Response when exceeded: HTTP 429 with Retry-After header
  - Burst allowance: 100 requests

  > Source: architecture.md § API Gateway; security-policy.md § Token Config
```

### Handling Different Content Types

**Configuration values**:
```yaml
# Source: config.yaml reference
# Output: Embedded values

**Database Configuration**:
| Parameter | Value |
|-----------|-------|
| Host | db.prod.example.com |
| Port | 5432 |
| Max connections | 100 |
| Connection timeout | 30s |
| SSL | Required (TLS 1.3) |
```

**API specifications**:
```yaml
# Source: OpenAPI spec reference
# Output: Embedded endpoint details

**Create Order Endpoint**:
- Method: `POST`
- Path: `/api/v1/orders`
- Auth: Bearer token required

Request Body:
```json
{
  "user_id": "uuid",
  "items": [{"product_id": "uuid", "quantity": 1}],
  "shipping_address": {...}
}
```

Response (201 Created):
```json
{
  "order_id": "uuid",
  "status": "pending",
  "created_at": "ISO8601"
}
```
```

**Schema definitions**:
```yaml
# Source: SQL migration files
# Output: Embedded schema

**Orders Table**:
```sql
CREATE TABLE orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  total DECIMAL(10,2) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
```
```

**Environment variables**:
```yaml
# Source: deployment manifests
# Output: Embedded env var table

**Required Environment Variables**:
| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| DATABASE_URL | PostgreSQL connection string | postgresql://... | Yes |
| JWT_SECRET | Token signing key | (from secrets manager) | Yes |
| LOG_LEVEL | Logging verbosity | info | No (default: info) |
| RATE_LIMIT | Requests per minute | 1000 | No (default: 1000) |
```

---

## What to Embed vs. What to Reference

### Always Embed

```yaml
Must Embed:
  - Configuration values (thresholds, limits, timeouts)
  - API contracts (endpoints, request/response schemas)
  - Database schemas (tables, columns, constraints, indexes)
  - Environment variables (names, descriptions, defaults)
  - Authentication requirements (methods, token formats, expiry)
  - Error codes and their meanings
  - Performance targets (latency, throughput, availability)
  - Security requirements (encryption, access control)
  - Operational thresholds (alerts, scaling triggers)
  - Integration details (URLs, protocols, formats)
```

### Can Reference (with embedded summary)

```yaml
Can Reference (but include summary):
  - Detailed runbooks (embed key steps, reference full doc)
  - Historical ADRs (embed decision, reference context)
  - External standards (embed requirements, reference spec)
  - Vendor documentation (embed integration points, reference full docs)

Example:
  **Deployment Runbook**:
  Key steps: 1) Scale down to 50%, 2) Deploy canary, 3) Monitor 10min, 4) Full rollout
  > Full runbook: runbooks/deployment.md (for internal teams with access)
```

### Never Just Reference

```yaml
Never:
  - "See X for details" without any embedded content
  - "Refer to Y" as the entire value
  - "Documented in Z" without extraction
  - Links to internal wikis/repos as substitutes for content
```

---

## Provenance Citation Format

**Citations provide traceability without being load-bearing**:

### Inline Citation

```markdown
**Timeout**: 30 seconds <!-- source: config.yaml:47 -->
```

### Block Citation

```markdown
**Rate Limiting**:
- 1000 requests/minute per client
- HTTP 429 when exceeded

> Source: api-gateway.md § Rate Limiting, lines 89-95
```

### Citation Table

```markdown
## Data Sources

| Section | Source Document | Location |
|---------|-----------------|----------|
| Authentication | security-architecture.md | § OAuth Configuration |
| Rate Limiting | api-gateway.md | § Rate Limiting |
| Database Schema | migrations/001_orders.sql | Full file |
```

### Test: Remove Citations

**A self-contained document passes this test**:

1. Remove all citations/source references
2. Document should still be fully usable
3. All values are present
4. No information is lost

If removing citations breaks the document, it's not self-contained.

---

## Audience Considerations

### External Development Teams

```yaml
Needs:
  - Complete API contracts
  - Request/response examples
  - Authentication flow details
  - Error handling expectations
  - Test data formats

Embed:
  - Full OpenAPI-equivalent specifications
  - Working code examples
  - Sample payloads
  - Error code reference
```

### External QA/Test Teams

```yaml
Needs:
  - Test acceptance criteria
  - Expected behaviors
  - Performance thresholds
  - Edge cases and error conditions

Embed:
  - Acceptance criteria with specific values
  - Expected response times (p50, p95, p99)
  - Load testing targets
  - Error scenarios and expected responses
```

### Operations Teams

```yaml
Needs:
  - Monitoring thresholds
  - Alert conditions
  - Scaling parameters
  - Recovery procedures

Embed:
  - Specific alert thresholds (CPU > 80%, latency > 500ms)
  - Scaling triggers and limits
  - Health check endpoints and expected responses
  - Incident response steps
```

### Compliance/Audit

```yaml
Needs:
  - Security controls
  - Data handling requirements
  - Retention policies
  - Access control specifications

Embed:
  - Encryption standards (AES-256, TLS 1.3)
  - Data classification per field
  - Retention periods
  - Role-based access matrix
```

---

## Common Mistakes

### Mistake 1: Lazy References

```markdown
# WRONG
**Security**: Follow security-best-practices.md

# RIGHT
**Security**:
- Authentication: OAuth2 with PKCE flow
- Authorization: RBAC with roles: admin, user, readonly
- Encryption: TLS 1.3 for transit, AES-256 for data at rest
- Secrets: AWS Secrets Manager, rotated every 90 days
```

### Mistake 2: Partial Embedding

```markdown
# WRONG - Half embedded
**Database**: PostgreSQL (see data-model.md for schema)

# RIGHT - Fully embedded
**Database**: PostgreSQL 15

Schema:
| Table | Purpose | Key Columns |
|-------|---------|-------------|
| orders | Customer orders | id, user_id, total, status |
| items | Order line items | id, order_id, product_id, qty |
```

### Mistake 3: Assuming Shared Context

```markdown
# WRONG - Assumes reader knows "the standard"
**Logging**: Use standard logging format

# RIGHT - Explicit specification
**Logging**:
- Format: JSON structured logs
- Fields: timestamp, level, service, trace_id, message, context
- Levels: DEBUG, INFO, WARN, ERROR
- Output: stdout (collected by Fluentd)
```

### Mistake 4: Link-Only Resources

```markdown
# WRONG
**API Documentation**: https://internal-wiki.example.com/api-docs

# RIGHT
**API Documentation**:

### Create Order
`POST /api/v1/orders`

Headers:
- Authorization: Bearer <token>
- Content-Type: application/json

Body:
{...embedded schema...}

Response:
{...embedded response format...}
```

---

## Self-Contained Document Checklist

```yaml
Completeness:
  - [ ] Can a reader implement without any other documents?
  - [ ] Are all configuration values embedded (not referenced)?
  - [ ] Are all API contracts complete (not "see X")?
  - [ ] Are all schemas included (not linked)?

Independence:
  - [ ] Does document work if source docs are deleted?
  - [ ] Does document work offline / without network access?
  - [ ] Does document work for someone without repo access?

Traceability:
  - [ ] Are sources cited for audit purposes?
  - [ ] Can citations be removed without losing content?
  - [ ] Is provenance clear but not load-bearing?

Audience:
  - [ ] Can external contractors use this?
  - [ ] Can offshore teams use this?
  - [ ] Can automated systems parse this?
```

---

## Summary

Self-Contained Document Generation ensures documents work standalone:

| Aspect | Reference-Dependent | Self-Contained |
|--------|--------------------|--------------  |
| External usability | Requires source access | Works standalone |
| Network dependency | Needs internal network | Works offline |
| Future-proof | Breaks if sources move | Embedded content persists |
| Automation | Hard to parse references | All data extractable |
| Audit | Must chase references | Everything in one place |

**The golden rule**: If you can't hand this document to someone with zero other access and have them succeed, it's not self-contained.
