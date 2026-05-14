# Template-Filling Discipline

**Purpose**: A methodology for AI agents that generate documents by filling templates with extracted data — NOT by generating content from scratch. This prevents hallucination, ensures consistency, and maintains traceability.

---

## Core Principle

**Agents are template fillers, not content generators.**

The agent's job is to:
1. Read source documents
2. Extract relevant data
3. Replace placeholders in a template with extracted data
4. Mark missing data explicitly

The agent's job is NOT to:
1. Generate content from scratch
2. Infer values not explicitly stated
3. Use industry defaults or best practices as substitutes
4. Restructure or improve the template

---

## Why This Matters

### The Hallucination Problem

When AI agents generate content freely, they:
- Invent plausible-sounding but incorrect details
- Mix extracted facts with inferred assumptions
- Add "helpful" information not in the source
- Produce inconsistent outputs across runs

### The Template-Filling Solution

When agents fill templates:
- Output structure is predictable and consistent
- Every value traces to a source document
- Missing data is explicitly flagged
- Hallucination vectors are eliminated

---

## The Methodology

### Step 1: Template Design

Templates contain **explicit placeholders** that agents replace:

```markdown
## Component Overview

**Name**: [COMPONENT_NAME]
**Type**: [COMPONENT_TYPE]
**Owner**: [TEAM_NAME]

### Description
[COMPONENT_DESCRIPTION]

### Technologies
[TECHNOLOGY_LIST]

### Dependencies
[DEPENDENCY_LIST or "None documented"]
```

**Placeholder Conventions**:
- `[PLACEHOLDER_NAME]` — Standard placeholder, must be replaced
- `[VALUE or "Default"]` — Placeholder with explicit fallback
- `[OPTIONAL: FIELD_NAME]` — Can be removed if not applicable
- `[CONDITIONAL: If X then Y else Z]` — Logic-based replacement

### Step 2: Source Document Reading

Before filling any template, the agent must:

1. **Identify source documents** — Where does the data come from?
2. **Read completely** — Don't skim; extract thoroughly
3. **Build extraction map** — Which source fields map to which placeholders?
4. **Note gaps** — What's missing from sources?

```yaml
Extraction Map Example:
  [COMPONENT_NAME]: source/components.md → "## Component Name" heading
  [COMPONENT_TYPE]: source/components.md → "Type:" field
  [TECHNOLOGY_LIST]: source/tech-stack.md → matching component section
  [DEPENDENCY_LIST]: source/dependencies.md → component entry
```

### Step 3: Data Extraction Rules

**Extract verbatim when possible**:
```yaml
Source: "The API Gateway handles 10,000 requests per second"
Extracted: "10,000 requests per second"
# NOT: "approximately 10K RPS" (paraphrase)
# NOT: "high throughput" (interpretation)
```

**Preserve specificity**:
```yaml
Source: "PostgreSQL 15.2 with pgvector extension"
Extracted: "PostgreSQL 15.2 with pgvector extension"
# NOT: "PostgreSQL" (lost version and extension)
# NOT: "relational database" (lost specificity)
```

**Handle structured data**:
```yaml
Source Table:
| Metric | Target | Current |
|--------|--------|---------|
| Uptime | 99.9%  | 99.7%   |

Extracted:
  uptime_target: "99.9%"
  uptime_current: "99.7%"
# Preserve table structure if template expects it
```

### Step 4: Placeholder Replacement

**Simple replacement**:
```markdown
Template: **Name**: [COMPONENT_NAME]
Extracted: "Payment Service"
Result:   **Name**: Payment Service
```

**List replacement**:
```markdown
Template: [TECHNOLOGY_LIST]
Extracted: ["Java 17", "Spring Boot 3.2", "PostgreSQL 15"]
Result:
- Java 17
- Spring Boot 3.2
- PostgreSQL 15
```

**Conditional replacement**:
```markdown
Template: [If Compliant: "Meets requirements" | If Non-Compliant: "Gap identified"]
Status: Compliant
Result: Meets requirements
```

### Step 5: Gap Handling

When source data is missing, **never invent**:

```markdown
# WRONG - Invented value
**RTO**: 4 hours (industry standard)

# WRONG - Vague substitute
**RTO**: As defined by operations team

# CORRECT - Explicit gap marker
**RTO**: [NOT DOCUMENTED]

# CORRECT - With guidance
**RTO**: [NOT DOCUMENTED — add to ops-runbook.md § Recovery Targets]
```

**Gap Registry**: Collect all gaps in a dedicated section:

```markdown
## Open Questions & Gaps

| Field | Expected Location | Status |
|-------|------------------|--------|
| RTO | ops-runbook.md | Not documented |
| Data retention | compliance.md | Mentioned but no value |
| Failover procedure | disaster-recovery.md | File not found |
```

---

## Strict Rules

### NEVER Rules (Forbidden Actions)

```yaml
NEVER:
  - Generate content not present in source documents
  - Infer values based on context or industry standards
  - Use phrases like "typically", "usually", "best practice suggests"
  - Add explanatory text not in the template
  - Restructure or reorganize template sections
  - Change table formats (columns, rows, structure)
  - Add sections not in the template
  - Remove sections from the template
  - Paraphrase source content (use verbatim when possible)
  - Fill placeholders with "see [source] for details" links
```

### ALWAYS Rules (Required Actions)

```yaml
ALWAYS:
  - Read source documents before filling any placeholder
  - Replace only explicit [PLACEHOLDER] tokens
  - Preserve all template text exactly
  - Mark missing data with [NOT DOCUMENTED]
  - Record gaps in the designated gap section
  - Cite source location for extracted values
  - Maintain template formatting (headers, lists, tables)
  - Return a result even if many gaps exist
```

---

## Template Structure Preservation

### Headers and Sections

```markdown
# Template (DO NOT MODIFY STRUCTURE)
## Section 1: Overview
[OVERVIEW_CONTENT]

## Section 2: Details
[DETAILS_CONTENT]

## Section 3: References
[REFERENCES_LIST]

# CORRECT - Structure preserved
## Section 1: Overview
The payment service processes credit card transactions...

## Section 2: Details
Handles Visa, Mastercard, and AMEX...

## Section 3: References
- API Documentation: /docs/api.md
- Security Policy: /docs/security.md

# WRONG - Structure modified
## 1. Overview (Added numbering)
## Section 2: Technical Details (Changed name)
## Additional Context (Added section)
```

### Tables

```markdown
# Template Table
| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| [METRIC_1_NAME] | [METRIC_1_TARGET] | [METRIC_1_CURRENT] | [METRIC_1_STATUS] |
| [METRIC_2_NAME] | [METRIC_2_TARGET] | [METRIC_2_CURRENT] | [METRIC_2_STATUS] |

# CORRECT - Same structure, placeholders filled
| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| Uptime | 99.9% | 99.7% | At Risk |
| Latency | <100ms | 85ms | Met |

# WRONG - Structure changed
| Metric | Target | Current | Status | Notes |  ← Added column
|--------|--------|---------|--------|-------|
| Uptime | 99.9% | 99.7% | At Risk | Needs attention |

# WRONG - Format changed
**Uptime**: Target 99.9%, Current 99.7%, Status: At Risk  ← Converted to prose
```

### Lists

```markdown
# Template
**Technologies**:
[TECHNOLOGY_LIST]

# CORRECT - List format preserved
**Technologies**:
- Java 17
- Spring Boot 3.2
- PostgreSQL 15

# WRONG - Format changed
**Technologies**: Java 17, Spring Boot 3.2, PostgreSQL 15  ← Inline instead of list
```

---

## Source Citation Pattern

Every filled placeholder should be traceable:

### Inline Citation

```markdown
**RTO**: 4 hours
> Source: disaster-recovery.md, line 47
```

### Citation Table

```markdown
## Data Sources

| Field | Value | Source |
|-------|-------|--------|
| RTO | 4 hours | disaster-recovery.md:47 |
| RPO | 1 hour | disaster-recovery.md:52 |
| Owner | Platform Team | team-roster.md:12 |
```

### Embedded Provenance

```markdown
**RTO**: 4 hours <!-- source: disaster-recovery.md:47 -->
```

**Note**: Citations are provenance metadata, not substitutes for values. Never write:
```markdown
# WRONG
**RTO**: See disaster-recovery.md for details
```

---

## Handling Ambiguity

When source data is unclear:

### Ambiguous Value

```yaml
Source: "Response time should be fast"
# "Fast" is ambiguous — no specific value

Template Placeholder: [RESPONSE_TIME_TARGET]

Options:
  1. Mark as gap: [NOT DOCUMENTED — "fast" mentioned but no specific target]
  2. Quote verbatim: "fast" (as stated in source)
  3. Flag for clarification: [UNCLEAR: "fast" — needs specific value]

# NEVER: Interpret "fast" as "<100ms" or any specific value
```

### Conflicting Sources

```yaml
Source A: "Uptime target: 99.9%"
Source B: "Availability SLA: 99.95%"

Options:
  1. Cite both: "99.9% (per source-a.md) / 99.95% (per source-b.md)"
  2. Flag conflict: [CONFLICT: 99.9% vs 99.95% — needs resolution]
  3. Use authoritative source: 99.95% (per SLA document, authoritative)

# NEVER: Average them, pick one silently, or invent a resolution
```

### Partial Information

```yaml
Source: "The service uses PostgreSQL"
# Version not specified

Template Placeholder: [DATABASE_VERSION]

Options:
  1. Partial fill: "PostgreSQL [VERSION NOT DOCUMENTED]"
  2. What's known: "PostgreSQL (version not specified)"
  3. Gap marker: [PARTIAL: PostgreSQL, version not documented]

# NEVER: Assume "PostgreSQL 15" or "latest version"
```

---

## Quality Checklist

Before submitting filled template:

```yaml
Structure Checks:
  - [ ] All template sections present (none added, none removed)
  - [ ] All headers exactly as template (no renaming)
  - [ ] Table structures preserved (same columns, same format)
  - [ ] List formats preserved (not converted to prose or vice versa)

Content Checks:
  - [ ] Every [PLACEHOLDER] replaced or marked as gap
  - [ ] No invented values (all traceable to source)
  - [ ] No paraphrasing (verbatim extraction where possible)
  - [ ] No industry defaults substituted for missing data

Gap Handling:
  - [ ] All gaps marked with [NOT DOCUMENTED] or equivalent
  - [ ] Gap registry populated with all missing items
  - [ ] Guidance provided for where data should be added

Traceability:
  - [ ] Source citations present for extracted values
  - [ ] Citation format consistent throughout
  - [ ] No "see X for details" substitutes for actual values
```

---

## Error Handling

### Template Not Found

```yaml
Error: Template file not found
Action: Abort with clear message
Message: "Template [name] not found at [expected path]. Cannot proceed without template."
# NEVER: Generate document from scratch
```

### Source Document Not Found

```yaml
Error: Source document not found
Action: Continue with gaps
Behavior:
  - Mark all dependent placeholders as [SOURCE NOT FOUND: filename]
  - Add to gap registry
  - Complete template with available data
# NEVER: Invent data that would have been in missing source
```

### Extraction Failure

```yaml
Error: Cannot extract value (malformed source, encoding issue, etc.)
Action: Mark as extraction failure
Marker: [EXTRACTION FAILED: reason]
# NEVER: Guess what the value might have been
```

---

## Benefits

1. **Eliminates hallucination** — No invented content
2. **Ensures consistency** — Same template, same structure every time
3. **Maintains traceability** — Every value has a source
4. **Exposes gaps** — Missing data is visible, not hidden
5. **Enables automation** — Predictable output format
6. **Supports audit** — Can verify any value against source

---

## Summary

Template-Filling Discipline transforms AI document generation from unpredictable content creation to reliable data extraction and placement:

| Aspect | Content Generation | Template Filling |
|--------|-------------------|------------------|
| Output structure | Variable | Fixed (template-defined) |
| Content source | AI generation | Source document extraction |
| Missing data | Invented or omitted | Explicitly marked |
| Consistency | Variable | High (same template = same structure) |
| Traceability | Low | High (source citations) |
| Hallucination risk | High | Near-zero |

**The golden rule**: If it's not in the source documents, it doesn't go in the output.
