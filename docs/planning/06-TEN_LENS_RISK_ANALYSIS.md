# Ten-Lens Risk Analysis Framework

**Purpose**: A comprehensive architectural risk assessment methodology covering runtime risk, security, and strategic sustainability. Ten focused analyzes that produce actionable risk reports.

---

## Overview

The Ten-Lens Framework assesses architecture through **two groups** of analysis:

### Group A: Runtime & Security (HIGH Priority)

| # | Lens | Question Answered |
|---|------|-------------------|
| 1 | **SPOF** | Where are single points of failure? |
| 2 | **Blast Radius** | If X fails, what else breaks? |
| 3 | **Bottleneck** | Where are throughput chokepoints? |
| 4 | **Cost Hotspots** | Where is money concentrated? |
| 5 | **STRIDE** | What are the security threats? |

### Group B: Strategic & Sustainability

| # | Lens | Question Answered |
|---|------|-------------------|
| 6 | **Vendor Lock-in** | How portable is this architecture? |
| 7 | **Latency Budget** | Can we meet SLOs hop-by-hop? |
| 8 | **Tech Debt / EOL** | What's aging or deprecated? |
| 9 | **Coupling** | How tangled are the dependencies? |
| 10 | **Data Sensitivity** | Where does sensitive data flow? |

---

## Lens 1: Single Points of Failure (SPOF)

### Purpose
Identify components whose failure causes system-wide outage or significant degradation.

### Classification

| Severity | Definition | Example |
|----------|------------|---------|
| **Critical** | Failure = full system outage | Single database, single auth provider |
| **Major** | Failure = significant feature loss | Payment processor, search service |
| **Minor** | Failure = degraded experience | Recommendation engine, analytics |

### Analysis Method

1. **List all components** from architecture documentation
2. **For each component, ask**:
   - If this fails completely, what happens?
   - Is there a replica/fallback?
   - Is failover automatic or manual?
3. **Classify** by severity
4. **Identify** mitigation options

### Detection Patterns

```yaml
SPOF Indicators:
  - "single instance" or "one server"
  - No mention of replicas or failover
  - Centralized components (single gateway, single database)
  - Third-party services without fallback
  - Stateful components without HA
```

### Report Format

```markdown
## SPOF Analysis Report

**Date**: YYYY-MM-DD
**Architecture Version**: X.Y.Z

### Critical SPOFs (Full Outage Risk)

| Component | Impact | Current State | Recommendation |
|-----------|--------|---------------|----------------|
| Primary DB | All data access fails | Single instance | Add read replica + automatic failover |
| Auth Service | All users locked out | Single provider | Add backup auth provider |

### Major SPOFs (Feature Loss Risk)

| Component | Impact | Current State | Recommendation |
|-----------|--------|---------------|----------------|
| Payment Gateway | Checkout fails | Single provider | Add fallback provider |

### Minor SPOFs (Degradation Risk)

| Component | Impact | Current State | Recommendation |
|-----------|--------|---------------|----------------|
| Search Service | Search unavailable | Single instance | Add caching fallback |

### Summary
- Critical SPOFs: 2
- Major SPOFs: 1
- Minor SPOFs: 1
- Risk Level: HIGH
```

---

## Lens 2: Blast Radius

### Purpose
Assess downstream cascade impact when a component fails.

### Analysis Method

1. **Build dependency graph** from architecture docs
2. **For each component, trace**:
   - What calls this component?
   - What does this component call?
   - What shares resources with this component?
3. **Calculate blast radius**:
   - Direct dependents (1 hop)
   - Indirect dependents (2+ hops)
   - Shared resource impact

### Blast Radius Categories

| Category | Definition | Example |
|----------|------------|---------|
| **Contained** | Failure affects only the component | Isolated microservice with circuit breaker |
| **Local** | Failure affects 1-3 direct dependents | Service with few consumers |
| **Widespread** | Failure affects many components | Shared database, message broker |
| **Total** | Failure affects entire system | Core gateway, authentication |

### Detection Patterns

```yaml
High Blast Radius Indicators:
  - Component appears in many dependency lists
  - Shared database or cache
  - Central message broker
  - API gateway or service mesh control plane
  - Authentication/authorization service
```

### Report Format

```markdown
## Blast Radius Analysis Report

### Component Impact Matrix

| Component | Direct Deps | Indirect Deps | Blast Radius | Risk |
|-----------|-------------|---------------|--------------|------|
| Auth Service | 12 | 45 | Total | CRITICAL |
| Order DB | 3 | 8 | Widespread | HIGH |
| Payment Service | 2 | 4 | Local | MEDIUM |
| Email Service | 0 | 0 | Contained | LOW |

### Highest Blast Radius Components

1. **Auth Service** (Total)
   - Direct: API Gateway, Order Service, User Service... (12 total)
   - Cascade: All authenticated endpoints fail
   - Mitigation: Token caching, graceful degradation

2. **Order Database** (Widespread)
   - Direct: Order Service, Reporting, Analytics
   - Cascade: Order history, checkout, reports fail
   - Mitigation: Read replicas, cache layer
```

---

## Lens 3: Bottleneck Analysis

### Purpose
Identify throughput chokepoints and capacity constraints.

### Analysis Method

1. **Map data flows** through architecture
2. **For each component, assess**:
   - Documented throughput/capacity
   - Scaling strategy (horizontal/vertical)
   - Current utilization if known
3. **Identify limiting factors**:
   - Cannot scale horizontally
   - Resource-intensive operations
   - Contention points (locks, queues)

### Bottleneck Types

| Type | Description | Example |
|------|-------------|---------|
| **Compute** | CPU-bound processing | Image processing, encryption |
| **I/O** | Disk or network bound | Large file uploads, bulk queries |
| **Contention** | Lock or queue contention | Database locks, message ordering |
| **External** | Third-party rate limits | Payment API, email service |
| **Design** | Architectural constraints | Synchronous chains, no caching |

### Detection Patterns

```yaml
Bottleneck Indicators:
  - Single-threaded or non-parallel processing
  - No caching mentioned
  - Synchronous call chains
  - No rate limiting on inbound
  - Database without read replicas
  - External APIs without retry/circuit breaker
```

### Report Format

```markdown
## Bottleneck Analysis Report

### Identified Bottlenecks

| Component | Type | Constraint | Current Capacity | Required | Gap |
|-----------|------|------------|------------------|----------|-----|
| Order DB | I/O | Write throughput | 1,000 TPS | 5,000 TPS | 4x |
| Image Processor | Compute | Single instance | 100 img/min | 1,000 img/min | 10x |
| Payment API | External | Vendor rate limit | 500 req/min | 2,000 req/min | 4x |

### Recommendations

1. **Order DB**: Implement write-behind caching, consider sharding
2. **Image Processor**: Horizontal scaling with worker pool
3. **Payment API**: Request batching, queue smoothing, secondary provider
```

---

## Lens 4: Cost Hotspots

### Purpose
Identify where infrastructure costs are concentrated (Pareto analysis).

### Analysis Method

1. **Inventory all cost-bearing components**:
   - Compute (servers, containers, functions)
   - Storage (databases, object storage, backups)
   - Network (data transfer, CDN, load balancers)
   - Licenses (software, SaaS)
   - Services (managed services, third-party APIs)
2. **Estimate or gather costs**
3. **Rank by cost** (Pareto: 80/20 rule)
4. **Assess value vs cost**

### Cost Categories

| Category | What to Look For |
|----------|------------------|
| **Over-provisioned** | Resources sized for peak, running at low utilization |
| **Under-optimized** | Missing reserved instances, spot instances, tiering |
| **Redundant** | Duplicate services, unused resources |
| **Inefficient** | Poor architecture choices driving cost |

### Detection Patterns

```yaml
Cost Hotspot Indicators:
  - Large instance sizes (m5.4xlarge, etc.)
  - High-availability where not required
  - Full replicas for read-light workloads
  - Premium tiers for non-critical services
  - No mention of cost optimization (reserved, spot)
```

### Report Format

```markdown
## Cost Hotspot Analysis Report

### Pareto Analysis (Top 80% of Cost)

| Rank | Component | Est. Monthly Cost | % of Total | Cumulative |
|------|-----------|-------------------|------------|------------|
| 1 | Production Database | $8,000 | 35% | 35% |
| 2 | Kubernetes Cluster | $5,000 | 22% | 57% |
| 3 | Data Transfer | $3,000 | 13% | 70% |
| 4 | CDN | $2,500 | 11% | 81% |

### Optimization Opportunities

| Component | Current | Opportunity | Savings | Effort |
|-----------|---------|-------------|---------|--------|
| Database | On-demand | Reserved Instance | $2,400/yr | Low |
| Kubernetes | 24/7 dev | Scale down nights | $1,500/yr | Medium |
| Data Transfer | No CDN caching | Aggressive caching | $1,000/yr | Low |

### Summary
- Total Monthly: ~$23,000
- Identified Savings: $4,900/year (17%)
- Top 4 components = 81% of cost
```

---

## Lens 5: STRIDE Threat Model

### Purpose
Identify security threats per trust boundary using the STRIDE methodology.

### STRIDE Categories

| Threat | Definition | Example |
|--------|------------|---------|
| **S**poofing | Pretending to be someone else | Session hijacking, credential theft |
| **T**ampering | Modifying data or code | SQL injection, man-in-the-middle |
| **R**epudiation | Denying actions without proof | Missing audit logs |
| **I**nformation Disclosure | Exposing confidential data | Data leak, verbose errors |
| **D**enial of Service | Making system unavailable | DDoS, resource exhaustion |
| **E**levation of Privilege | Gaining unauthorized access | Privilege escalation, broken access control |

### Analysis Method

1. **Identify trust boundaries**:
   - External → Internal
   - Between services
   - Between security zones
2. **For each boundary, assess each STRIDE category**
3. **Identify existing controls**
4. **Assess residual risk**

### Report Format

```markdown
## STRIDE Threat Model Report

### Trust Boundary: Internet → API Gateway

| Threat | Scenario | Existing Controls | Residual Risk | Recommendation |
|--------|----------|-------------------|---------------|----------------|
| Spoofing | Stolen JWT token | Token expiry (1hr) | Medium | Add token binding |
| Tampering | Modified request | TLS, input validation | Low | None |
| Repudiation | Deny action | Audit logging | Low | None |
| Info Disclosure | Error messages | Generic errors | Low | None |
| DoS | Request flood | Rate limiting | Medium | Add WAF |
| Elevation | Admin access | RBAC, MFA | Low | None |

### Trust Boundary: API Gateway → Internal Services

| Threat | Scenario | Existing Controls | Residual Risk | Recommendation |
|--------|----------|-------------------|---------------|----------------|
| Spoofing | Service impersonation | None documented | HIGH | Add mTLS |
| Tampering | Request modification | None documented | HIGH | Add signing |
...

### High-Risk Findings

1. **No mTLS between services** (Spoofing, Tampering)
   - Risk: Internal service impersonation
   - Recommendation: Implement service mesh with mTLS

2. **Rate limiting only at edge** (DoS)
   - Risk: Internal amplification attacks
   - Recommendation: Per-service rate limits
```

---

## Lens 6: Vendor Lock-in

### Purpose
Assess portability risk and exit costs for vendor-specific dependencies.

### Lock-in Categories

| Level | Definition | Example |
|-------|------------|---------|
| **None** | Fully portable | Standard protocols, open-source |
| **Low** | Minor migration effort | Standard APIs with vendor extensions |
| **Medium** | Significant migration effort | Proprietary features, data formats |
| **High** | Major rewrite required | Deep platform integration |
| **Critical** | Business-critical dependency | No viable alternative exists |

### Analysis Method

1. **List all vendor dependencies**
2. **Assess for each**:
   - Open standard alternative exists?
   - Data export capability?
   - Migration effort estimate?
   - Business impact if vendor fails?
3. **Calculate exit cost**

### Report Format

```markdown
## Vendor Lock-in Analysis Report

### Vendor Dependency Inventory

| Vendor | Component | Lock-in Level | Exit Cost | Alternative |
|--------|-----------|---------------|-----------|-------------|
| AWS | Lambda Functions | Medium | $50K | GCP Functions, Azure Functions |
| AWS | DynamoDB | High | $150K | MongoDB, Cassandra |
| Auth0 | Authentication | Medium | $30K | Okta, Cognito, self-hosted |
| Stripe | Payments | Low | $10K | Adyen, Braintree |

### High Lock-in Components

1. **DynamoDB** (High)
   - Proprietary data model
   - No direct export to standard format
   - Query patterns tied to DynamoDB specifics
   - Recommendation: Abstract with repository pattern

2. **Lambda + Step Functions** (Medium-High)
   - State machine format proprietary
   - Cold start characteristics unique
   - Recommendation: Document business logic separately

### Risk Summary
- Total Exit Cost (all vendors): ~$240K
- Critical Lock-in: 0 components
- High Lock-in: 2 components
- Concentration Risk: 65% AWS dependency
```

---

## Lens 7: Latency Budget

### Purpose
Decompose end-to-end SLOs into per-hop budgets to verify feasibility.

### Analysis Method

1. **Identify end-to-end SLOs** (e.g., "page load < 2s")
2. **Map request flow** through all components
3. **Allocate latency budget** per hop
4. **Compare to documented/measured latency**
5. **Identify over-budget hops**

### Budget Allocation Principles

```yaml
Allocation Strategy:
  - Client rendering: 10-20% of budget
  - Network (round trips): 10-30% of budget
  - Processing: 50-70% of budget
  - Buffer/margin: 10-20% of budget

Example (2000ms total budget):
  - Client rendering: 300ms (15%)
  - Network latency: 400ms (20%)
  - API Gateway: 50ms (2.5%)
  - Auth check: 100ms (5%)
  - Business logic: 600ms (30%)
  - Database queries: 400ms (20%)
  - Buffer: 150ms (7.5%)
```

### Report Format

```markdown
## Latency Budget Analysis Report

### Flow: Customer Checkout

**End-to-End SLO**: 3000ms (p95)

| Hop | Budget | Documented | Status |
|-----|--------|------------|--------|
| Client → CDN | 100ms | 80ms | ✅ OK |
| CDN → API Gateway | 50ms | 40ms | ✅ OK |
| Auth validation | 100ms | 150ms | ⚠️ OVER (+50ms) |
| Order Service | 200ms | 180ms | ✅ OK |
| Inventory Check | 150ms | 300ms | ❌ OVER (+150ms) |
| Payment Processing | 500ms | 450ms | ✅ OK |
| Order DB Write | 100ms | 80ms | ✅ OK |
| Response to Client | 100ms | 90ms | ✅ OK |
| **Buffer** | 300ms | — | — |
| **Total** | 1600ms | 1370ms (+200ms over-budget hops) | ⚠️ AT RISK |

### Over-Budget Hops

1. **Auth Validation** (+50ms)
   - Budget: 100ms, Actual: 150ms
   - Cause: Token validation calls external IdP
   - Recommendation: Cache token validation

2. **Inventory Check** (+150ms)
   - Budget: 150ms, Actual: 300ms
   - Cause: Synchronous call to legacy inventory system
   - Recommendation: Cache inventory, async refresh
```

---

## Lens 8: Tech Debt / End-of-Life

### Purpose
Assess technology currency and identify deprecated or aging components.

### Categories

| Category | Definition | Action |
|----------|------------|--------|
| **Current** | Actively supported, recent version | Monitor |
| **Aging** | Supported but not latest | Plan upgrade |
| **Approaching EOL** | < 6 months to end-of-life | Prioritize upgrade |
| **Past EOL** | No longer supported | Urgent upgrade |
| **Deprecated** | Marked for removal by vendor | Replace |

### Analysis Method

1. **Extract technology inventory** from architecture docs
2. **For each technology + version**:
   - Look up EOL date (endoflife.date, vendor docs)
   - Assess current support status
   - Check for security vulnerabilities
3. **Classify and prioritize**

### Report Format

```markdown
## Tech Debt / EOL Analysis Report

### Technology Currency Assessment

| Technology | Version | Status | EOL Date | Risk | Priority |
|------------|---------|--------|----------|------|----------|
| Java | 17 | Current | 2030-09 | LOW | Monitor |
| Spring Boot | 3.0 | Aging | 2024-11 | MEDIUM | Plan upgrade |
| Node.js | 16 | Past EOL | 2023-09 | HIGH | Urgent |
| PostgreSQL | 12 | Approaching | 2024-11 | HIGH | Prioritize |
| React | 18 | Current | — | LOW | Monitor |

### Urgent Actions (Past EOL / Approaching EOL)

1. **Node.js 16** (Past EOL)
   - EOL: September 2023
   - Security: No more patches
   - Action: Upgrade to Node.js 20 LTS
   - Effort: Medium (test compatibility)

2. **PostgreSQL 12** (Approaching EOL)
   - EOL: November 2024
   - Action: Upgrade to PostgreSQL 15
   - Effort: Medium (test migrations)

### Debt Summary
- Past EOL: 1 component (HIGH RISK)
- Approaching EOL: 1 component
- Aging: 3 components
- Current: 5 components
```

---

## Lens 9: Coupling Analysis

### Purpose
Assess component interdependencies, identify tight coupling and circular dependencies.

### Metrics

| Metric | Definition | Healthy Range |
|--------|------------|---------------|
| **Fan-out** | Number of outgoing dependencies | < 5 |
| **Fan-in** | Number of incoming dependencies | Context-dependent |
| **Instability** | Fan-out / (Fan-in + Fan-out) | 0.3-0.7 |
| **Cycles** | Circular dependency chains | 0 |

### Analysis Method

1. **Build dependency matrix** from architecture docs
2. **Calculate metrics** for each component
3. **Detect cycles** (A → B → C → A)
4. **Identify problematic patterns**:
   - High fan-out (component knows too much)
   - Mutual dependencies (A ↔ B)
   - Dependency cycles

### Report Format

```markdown
## Coupling Analysis Report

### Component Dependency Metrics

| Component | Fan-out | Fan-in | Instability | Cycles |
|-----------|---------|--------|-------------|--------|
| API Gateway | 8 | 1 | 0.89 | 0 |
| Order Service | 5 | 3 | 0.63 | 1 |
| User Service | 3 | 4 | 0.43 | 1 |
| Notification Service | 1 | 5 | 0.17 | 0 |

### High Fan-out Components (Knows Too Much)

1. **API Gateway** (Fan-out: 8)
   - Depends on: Auth, Users, Orders, Products, Payments, Inventory, Search, Analytics
   - Risk: Changes ripple to gateway
   - Recommendation: Introduce BFF pattern

### Circular Dependencies

1. **Order Service ↔ User Service**
   - Order → User (get user details)
   - User → Order (get user's orders)
   - Risk: Deployment coupling, cascading failures
   - Recommendation: Extract shared data to events

### Coupling Summary
- Highly coupled (>5 fan-out): 2 components
- Circular dependencies: 1 cycle
- Overall coupling: MEDIUM-HIGH
```

---

## Lens 10: Data Sensitivity

### Purpose
Map sensitive data flows and identify protection gaps.

### Data Classifications

| Classification | Definition | Examples |
|----------------|------------|----------|
| **Public** | No protection needed | Marketing content, public APIs |
| **Internal** | Company confidential | Internal docs, analytics |
| **Confidential** | Business sensitive | Financial data, contracts |
| **PII** | Personally identifiable | Names, emails, addresses |
| **Sensitive PII** | High-risk personal data | SSN, health records, financial |
| **Regulated** | Subject to compliance | PCI (credit cards), HIPAA (health) |

### Analysis Method

1. **Identify data types** handled by each component
2. **Map data flows** between components
3. **Assess protection** at each point:
   - Encryption at rest?
   - Encryption in transit?
   - Access controls?
   - Audit logging?
4. **Identify gaps** where protection doesn't match classification

### Report Format

```markdown
## Data Sensitivity Analysis Report

### Data Flow Map

| Data Type | Classification | Source | Destination | Encrypted Transit | Encrypted Rest | Gap |
|-----------|---------------|--------|-------------|-------------------|----------------|-----|
| Credit Card | Regulated (PCI) | Checkout | Payment Service | ✅ TLS 1.3 | ✅ AES-256 | None |
| Password | Sensitive PII | Login | Auth Service | ✅ TLS 1.3 | ✅ bcrypt | None |
| Email Address | PII | Signup | User DB | ✅ TLS 1.3 | ❌ Plaintext | **GAP** |
| Order History | Confidential | User | Analytics | ✅ TLS 1.3 | ✅ Encrypted | None |

### Protection Gaps

1. **Email addresses stored in plaintext**
   - Location: User Database
   - Risk: PII exposure if DB breached
   - Recommendation: Encrypt at rest or tokenize

2. **Analytics receives PII**
   - Data: User email in order history
   - Risk: PII in analytics system
   - Recommendation: Anonymize before sending to analytics

### Compliance Mapping

| Regulation | Applicable Data | Status | Gaps |
|------------|-----------------|--------|------|
| GDPR | All PII | Partial | Email encryption, retention policy |
| PCI-DSS | Credit card data | Compliant | None |
```

---

## Running the Analyzes

### Individual Analysis

Run a single lens when investigating specific concern:

```yaml
Use Cases:
  - "Find my SPOFs" → Run Lens 1
  - "What's the blast radius of the database?" → Run Lens 2
  - "Where are the bottlenecks?" → Run Lens 3
  - "Threat model the checkout flow" → Run Lens 5
```

### Group Analysis

Run a group for focused assessment:

```yaml
Group A (Runtime/Security):
  Trigger: Pre-release review, incident review
  Lenses: SPOF, Blast Radius, Bottleneck, Cost, STRIDE

Group B (Strategic):
  Trigger: Annual review, budget planning
  Lenses: Vendor Lock-in, Latency, Tech Debt, Coupling, Data Sensitivity
```

### Full Analysis

Run all 10 lenses for comprehensive assessment:

```yaml
Full Analysis:
  Trigger: Major release, architecture audit, new architect onboarding
  Output: Complete risk portfolio with prioritized findings
```

---

## Summary

The Ten-Lens Framework provides comprehensive architectural risk assessment:

| Lens | Primary Question | Risk Category |
|------|------------------|---------------|
| SPOF | What fails the whole system? | Availability |
| Blast Radius | What cascades from failure? | Resilience |
| Bottleneck | What limits throughput? | Performance |
| Cost Hotspots | Where's money concentrated? | Financial |
| STRIDE | What are security threats? | Security |
| Vendor Lock-in | How portable is this? | Strategic |
| Latency Budget | Can we meet SLOs? | Performance |
| Tech Debt | What's aging? | Sustainability |
| Coupling | How tangled is it? | Maintainability |
| Data Sensitivity | Where does PII flow? | Compliance |

Each lens produces an actionable report with findings, risk ratings, and recommendations.
