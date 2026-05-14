# Traceability Matrix Methodology

**Purpose**: A structured approach for mapping source requirements to downstream artifacts, detecting coverage gaps, and producing actionable deviation reports. Answers: "Did we cover everything we were asked for?"

---

## The Problem

When requirements flow from one artifact to another (e.g., business requirements → technical architecture), drift occurs:

```yaml
Common Failures:
  - Requirements assumed "obvious" and never documented
  - Requirements misinterpreted during translation
  - Requirements partially addressed but incomplete
  - New requirements added without traceability
  - Old requirements removed without acknowledgment
```

Without explicit traceability, gaps remain invisible until late-stage discovery (testing, deployment, customer feedback).

---

## Core Concepts

### Source Document

The **authoritative requirements** — what must be delivered:

```yaml
Source Examples:
  - Product Owner Specification
  - Business Requirements Document
  - User Story collection
  - Contract/SLA requirements
  - Regulatory requirements
```

### Target Document

The **implementation response** — how requirements are addressed:

```yaml
Target Examples:
  - Technical Architecture
  - Design Document
  - Implementation Plan
  - Test Plan
  - Operational Runbook
```

### Requirement

A **traceable unit** extracted from the source document:

```yaml
Requirement Properties:
  id: Unique identifier (e.g., REQ-001, UC-01-F1)
  text: The requirement statement
  source: Where in the source doc (section, line)
  type: Category (functional, performance, security, etc.)
  phase: Delivery phase if applicable
```

### Coverage Status

How well the target document addresses each requirement:

| Status | Symbol | Meaning |
|--------|--------|---------|
| Covered | ✅ | Fully addressed with evidence |
| Partial | ⚠️ | Mentioned but incomplete |
| Not Covered | ❌ | No evidence found |

---

## The Methodology

### Step 1: Extract Requirements from Source

**Identify traceable units** in the source document:

```yaml
Extraction Sources:
  Structured Documents:
    - Each numbered requirement → 1 traceable unit
    - Each user story → 1+ traceable units (acceptance criteria)
    - Each use case → N traceable units (flows, edge cases)

  Semi-Structured Documents:
    - Each bullet point under requirements → 1 traceable unit
    - Each row in requirements table → 1 traceable unit

  Unstructured Documents:
    - Each "must", "shall", "should" statement → 1 traceable unit
    - Each acceptance criterion → 1 traceable unit
```

**Requirement decomposition** for complex use cases:

| Requirement Source | What becomes a traceable unit |
|--------------------|------------------------------|
| Primary Flow | Each step with system behavior |
| Alternative Flows | Each alternative scenario |
| Edge Cases | Each edge case with handling |
| Preconditions | System state requirements |
| Postconditions | State changes to support |
| Success Metrics | Performance/quality targets |

**Example extraction**:

```yaml
Use Case: UC-01: Place Order

Primary Flow:
  1. User adds items to cart           → REQ: Cart functionality
  2. User proceeds to checkout         → REQ: Checkout initiation
  3. User enters payment details       → REQ: Payment input
  4. System validates payment          → REQ: Payment validation
  5. System creates order              → REQ: Order creation
  6. System sends confirmation email   → REQ: Email notification

Alternative Flows:
  - A1: Payment fails → retry          → REQ: Payment retry flow
  - A2: Item out of stock → notify     → REQ: Inventory validation

Edge Cases:
  - E1: Session timeout → preserve cart → REQ: Session recovery

Total: 10 traceable requirements from 1 use case
```

### Step 2: Map Requirements to Target Sections

**Create a section mapping** — where would each requirement type be addressed?

```yaml
Section Mapping:
  | Requirement Type | Target Sections |
  |-----------------|-----------------|
  | Functional behavior | System Overview, Components |
  | Data operations | Data Flow, Storage |
  | External integrations | Integration Points |
  | Authentication | Security Architecture |
  | Performance targets | Scalability & Performance |
  | Error handling | Components, Operations |
  | Monitoring | Operational Considerations |
```

### Step 3: Search for Coverage Evidence

For each requirement, search target documents for coverage:

```yaml
Search Process:
  1. Identify primary target section (from mapping)
  2. Search for semantic matches (not just lexical)
  3. If found: extract evidence (quote + location)
  4. If partial: note what's present vs missing
  5. If not found: search secondary sections
  6. If still not found: mark as gap
```

**Semantic vs Lexical matching**:

```yaml
# Source requirement
"User configures notification schedule"

# Target document
"Cron-based scheduling for push notifications"

# Lexical match: FAIL (different words)
# Semantic match: PASS (same capability)

Coverage: ✅ Covered (via cron scheduling)
```

### Step 4: Classify Coverage Status

**Coverage classification criteria**:

```yaml
✅ Covered:
  - Target explicitly addresses this requirement
  - Evidence can be quoted (max 100 chars)
  - No ambiguity about coverage

⚠️ Partial:
  - Target mentions related concepts
  - Some aspect is missing or unclear
  - Evidence shows what's present
  - Gap describes what's missing

❌ Not Covered:
  - No evidence in any target section
  - Requirement is completely unaddressed
  - Note suggested section for future coverage
```

**Evidence format**:

```yaml
Covered:
  evidence: "Section 5.3: 'Orders table stores cart items with status tracking'"

Partial:
  evidence: "Section 5.3 mentions order storage"
  gap: "No cart persistence during session timeout"

Not Covered:
  suggested_section: "Section 5.3 - Data Model"
```

### Step 5: Handle "What" vs "How" Distinction

**Source defines WHAT** (capabilities, outcomes, constraints).
**Target defines HOW** (implementation, technology, design).

```yaml
Evaluation Rule:
  - Evaluate the business capability, not implementation path
  - Never flag a gap because target uses different technology
  - Do flag a gap when capability itself is missing

Example:
  Source: "Integrate with Push Gateway via FCM"
  Target: "Push notifications via APNs and custom service"

  WRONG: ❌ Not Covered (FCM not used)
  RIGHT: ✅ Covered (push notification capability exists)
         Evidence: "Covered via APNs (differs from source's FCM path)"
```

### Step 6: Compute Statistics

**Summary metrics**:

```yaml
Total Requirements: N (sum of all extracted requirements)

Coverage Counts:
  Covered: X
  Partial: Y
  Not Covered: Z

Coverage Percentages:
  Covered%: (X / N) × 100
  Partial%: (Y / N) × 100
  Not Covered%: (Z / N) × 100
```

**Percentage rounding (largest-remainder method)**:

When multiple integer percentages must sum to 100%:

```yaml
1. Compute exact: pᵢ = 100 × countᵢ / total
2. Floor each: fᵢ = floor(pᵢ)
3. Track remainders: rᵢ = pᵢ − fᵢ
4. Compute deficit: D = 100 − Σ fᵢ
5. Add +1 to top D rows by remainder
6. Tie-break: larger count first

Example:
  Covered: 7 reqs → 58.33% → floor 58 → remainder 0.33
  Partial: 2 reqs → 16.67% → floor 16 → remainder 0.67  ← gets +1
  Not Covered: 3 reqs → 25.00% → floor 25 → remainder 0.00

  Deficit: 100 - (58+16+25) = 1
  Final: 58% + 17% + 25% = 100% ✓
```

**Per-grouping breakdown** (by phase, by use case, etc.):

```yaml
Phase 1:
  Requirements: 20
  Covered: 15 (75%)
  Partial: 3 (15%)
  Not Covered: 2 (10%)

Phase 2:
  Requirements: 10
  Covered: 7 (70%)
  Partial: 2 (20%)
  Not Covered: 1 (10%)
```

**Self-check before reporting**:

```yaml
Validation Checklist:
  - [ ] Global: Covered% + Partial% + NotCovered% == 100%
  - [ ] Each breakdown row sums to 100%
  - [ ] Counts reconcile: Covered + Partial + NotCovered == Total
  - [ ] No 99% or 101% totals (rounding errors)
```

### Step 7: Generate Traceability Report

**Report structure**:

```markdown
# Requirements Traceability Report

**Source**: [source document name]
**Target**: [target document name]
**Target Version**: [version if available]
**Date**: YYYY-MM-DD

## Summary

| Metric | Count | % |
|--------|-------|---|
| Total Requirements | N | — |
| ✅ Covered | N | N% |
| ⚠️ Partial | N | N% |
| ❌ Not Covered | N | N% |

### Coverage by Phase

| Phase | Requirements | Covered | Partial | Gaps | Coverage |
|-------|-------------|---------|---------|------|----------|
| Phase 1 | N | N | N | N | N% |
| Phase 2 | N | N | N | N | N% |

---

## [Source Unit 1]: [Name]

**Coverage**: N/N requirements (N%)

| Requirement | Coverage Evidence | Status |
|-------------|------------------|--------|
| [text] | [evidence] | ✅ |
| [text] | [evidence + gap] | ⚠️ |
| [text] | — | ❌ |

(repeat for each source unit)

---

## Gap Report

### ❌ Not Covered

| Source | Requirement | Type | Suggested Section |
|--------|-------------|------|-------------------|
| [unit] | [text] | [type] | [section] |

### ⚠️ Partial

| Source | Requirement | Evidence | Gap |
|--------|-------------|----------|-----|
| [unit] | [text] | [what's there] | [what's missing] |
```

---

## Advanced Patterns

### Bidirectional Traceability

**Forward traceability**: Source → Target (did we build what was asked?)
**Backward traceability**: Target → Source (why did we build this?)

```yaml
Forward Traceability:
  Direction: Requirements → Architecture
  Question: "Is every requirement covered?"
  Output: Gap report for unaddressed requirements

Backward Traceability:
  Direction: Architecture → Requirements
  Question: "Is every architectural element justified?"
  Output: Orphan report for unjustified elements
```

### Multi-Level Traceability

**Trace across multiple artifacts**:

```yaml
Traceability Chain:
  Business Requirements
    ↓ traced to
  Technical Architecture
    ↓ traced to
  Detailed Design
    ↓ traced to
  Test Cases
    ↓ traced to
  Code Modules

Full Traceability Matrix:
  | Req ID | Architecture | Design | Tests | Code |
  |--------|-------------|--------|-------|------|
  | REQ-01 | S3.2 | DD-4.1 | TC-001 | mod/order.js |
```

### Coverage Thresholds

**Define acceptable coverage levels**:

```yaml
Thresholds:
  Critical Requirements:
    Minimum: 100% Covered
    Partial: Not acceptable

  High Priority:
    Minimum: 90% Covered
    Partial: Up to 10% acceptable

  Normal Priority:
    Minimum: 80% Covered + Partial
    Gaps: Up to 20% acceptable
```

### Delta Traceability

**Track coverage changes over time**:

```yaml
Version Comparison:
  | Metric | v1.0 | v1.1 | Delta |
  |--------|------|------|-------|
  | Total Reqs | 50 | 55 | +5 new |
  | Covered | 40 (80%) | 48 (87%) | +7% |
  | Partial | 5 (10%) | 4 (7%) | -3% |
  | Gaps | 5 (10%) | 3 (6%) | -4% |

New Requirements (v1.1):
  - REQ-51: [text] — ✅ Covered
  - REQ-52: [text] — ❌ Not Covered (new gap)
```

---

## Common Mistakes

### Mistake 1: Lexical Matching Only

```yaml
# WRONG - Pure text search
Source: "User receives email confirmation"
Target: (search for "email confirmation")
Result: ❌ Not found

# RIGHT - Semantic understanding
Source: "User receives email confirmation"
Target: "SMTP notification service sends order-placed event"
Result: ✅ Covered (email notification exists)
```

### Mistake 2: Confusing What vs How

```yaml
# WRONG - Flagging implementation difference as gap
Source: "Cache user sessions in Redis"
Target: "Session data stored in Memcached"
Result: ❌ Gap (no Redis)

# RIGHT - Evaluating capability
Source: "Cache user sessions"
Target: "Session data stored in Memcached"
Result: ✅ Covered (session caching exists)
```

### Mistake 3: Incomplete Extraction

```yaml
# WRONG - Only extracting happy path
Use Case: Place Order
Extracted: 5 requirements (primary flow only)
Missed: Alternative flows, edge cases, metrics

# RIGHT - Full decomposition
Use Case: Place Order
Extracted: 15 requirements
  - Primary flow: 5
  - Alternative flows: 4
  - Edge cases: 3
  - Preconditions: 1
  - Success metrics: 2
```

### Mistake 4: Vague Evidence

```yaml
# WRONG - Unverifiable claim
Requirement: "System handles 1000 concurrent users"
Evidence: "Scalability is addressed"
Status: ✅ Covered

# RIGHT - Specific citation
Requirement: "System handles 1000 concurrent users"
Evidence: "Section 10.2: 'Auto-scaling from 2 to 20 pods, each handling 100 connections'"
Status: ✅ Covered
```

---

## Quality Checklist

```yaml
Extraction Quality:
  - [ ] All source document sections scanned
  - [ ] Complex items decomposed into traceable units
  - [ ] Requirement IDs assigned and unique
  - [ ] Requirement types categorized

Mapping Quality:
  - [ ] Section mapping defined before search
  - [ ] Semantic matching applied (not just text)
  - [ ] Secondary sections searched for gaps
  - [ ] "What vs How" rule applied

Evidence Quality:
  - [ ] All Covered items have quoted evidence
  - [ ] All Partial items have gap descriptions
  - [ ] All Not Covered items have suggested sections
  - [ ] Citations are verifiable (section + line)

Statistics Quality:
  - [ ] Counts reconcile (C + P + NC == Total)
  - [ ] Percentages sum to 100% (largest-remainder)
  - [ ] Per-group breakdowns consistent
  - [ ] No rounding errors (99%, 101%)

Report Quality:
  - [ ] Summary provides at-a-glance status
  - [ ] Detail tables are complete
  - [ ] Gap report is actionable
  - [ ] Report renders in target platforms
```

---

## Integration Points

### With Requirements Elicitation

```yaml
Flow:
  Elicitation → Source Document → Traceability Check

If Traceability Fails:
  - Gaps feed back to elicitation for clarification
  - "Was this requirement intentionally omitted?"
  - "Is this a new requirement to add?"
```

### With Document Generation

```yaml
Flow:
  Traceability Report → Gap Report → Document Update

Gap Resolution:
  - Each Not Covered item → add to target document
  - Each Partial item → complete in target document
  - Re-run traceability after updates
```

### With Compliance Checking

```yaml
Complementary Checks:
  Traceability: "Did we cover what was asked?"
  Compliance: "Did we follow the rules?"

Combined View:
  | Requirement | Coverage | Compliance |
  |-------------|----------|------------|
  | REQ-01 | ✅ | ✅ |
  | REQ-02 | ✅ | ⚠️ (missing encryption) |
  | REQ-03 | ❌ | — (not implemented) |
```

---

## Summary

Traceability Matrix Methodology ensures requirements flow correctly from source to target:

| Aspect | Without Traceability | With Traceability |
|--------|---------------------|-------------------|
| Gap detection | Late (testing, production) | Early (design phase) |
| Coverage visibility | Unknown | Quantified |
| Deviation tracking | Manual audits | Automated reports |
| Accountability | "I assumed..." | Evidence-based |
| Change impact | Hidden | Traceable |

**Key principles**:
1. Extract all traceable units (decompose complex items)
2. Map requirements to target sections
3. Search semantically, not just lexically
4. Evaluate "what" capability, not "how" implementation
5. Provide evidence for all classifications
6. Compute accurate statistics (largest-remainder for percentages)
7. Generate actionable gap reports

**The golden question**: "Can we prove that every requirement from the source is addressed in the target?"
