# Weighted Scoring Methodology

**Purpose**: A structured approach for evaluating documents, artifacts, or assessments where different sections/criteria have different importance. Enables objective readiness decisions with clear thresholds.

---

## The Problem

Simple pass/fail or equal-weight scoring fails to capture reality:

```yaml
Equal-Weight Problem:
  Section A (Critical): 100% complete
  Section B (Nice-to-have): 0% complete
  Average: 50%

  Reality: Document is 90% ready (Section A matters most)
  Equal-weight says: 50% — misleading
```

**Weighted scoring** assigns importance multipliers so critical sections count more.

---

## Core Concepts

### Weights

Each section/criterion has a **weight** reflecting its importance:

```yaml
Section Weights:
  Critical Requirements: 2.5    # Most important
  Business Context: 1.0         # Important
  Nice-to-have Details: 0.5     # Least important
```

### Completeness

Each section has a **completeness score** (0-100%):

```yaml
Section Completeness:
  Critical Requirements: 80%
  Business Context: 100%
  Nice-to-have Details: 50%
```

### Weighted Score

**Formula**: `Sum of (weight × completeness) / Sum of weights × 10`

```yaml
Calculation:
  Critical:    2.5 × 0.80 = 2.00
  Context:     1.0 × 1.00 = 1.00
  Nice-to-have: 0.5 × 0.50 = 0.25

  Total weighted: 2.00 + 1.00 + 0.25 = 3.25
  Total weights: 2.5 + 1.0 + 0.5 = 4.0

  Score: (3.25 / 4.0) × 10 = 8.125 / 10
```

---

## Implementation

### Step 1: Define Sections and Weights

**Identify all evaluable sections**:

```yaml
Document Sections:
  1. Executive Summary
  2. Business Context
  3. Requirements
  4. Use Cases
  5. Constraints
  6. Success Metrics
  7. Assumptions
  8. Glossary
```

**Assign weights based on importance**:

```yaml
Weight Assignment Criteria:
  - Impact on downstream work (higher = more weight)
  - Frequency of use by consumers (higher = more weight)
  - Difficulty to recover if missing (higher = more weight)
  - Regulatory/compliance implications (higher = more weight)

Example Weights:
  | Section | Weight | Rationale |
  |---------|--------|-----------|
  | Use Cases | 2.5 | Drives all downstream design |
  | Constraints | 2.0 | Hard boundaries, expensive to miss |
  | Requirements | 1.5 | Core scope definition |
  | Business Context | 1.0 | Important but recoverable |
  | Success Metrics | 1.0 | Defines done, but can clarify later |
  | Executive Summary | 0.5 | Derived from other sections |
  | Assumptions | 0.5 | Helpful but not blocking |
  | Glossary | 0.5 | Reference material |
  | **Total** | **10.0** | |
```

**Note**: Total weight = 10.0 makes mental math easy (score is directly on 10-point scale).

### Step 2: Define Completeness Criteria

**Per-section evaluation criteria**:

```yaml
Use Cases (Weight: 2.5):
  100%: All use cases have actor, preconditions, main flow,
        alternative flows, postconditions, error handling
  75%: Main flows complete, some alternative flows missing
  50%: Main flows present, minimal error handling
  25%: Use cases listed but not detailed
  0%: No use cases documented

Constraints (Weight: 2.0):
  100%: Budget, timeline, technical, regulatory, team constraints
        all documented with specific values
  75%: Most constraints documented, some missing values
  50%: Constraints mentioned but not quantified
  25%: Only obvious constraints listed
  0%: No constraints documented
```

**Completeness rubric pattern**:

```yaml
Completeness Levels:
  100%: Exemplary — exceeds expectations, comprehensive
  75%: Good — meets expectations, minor gaps
  50%: Adequate — core content present, notable gaps
  25%: Minimal — mentioned but insufficient
  0%: Missing — not addressed
```

### Step 3: Evaluate Each Section

**Score each section against its criteria**:

```yaml
Evaluation Results:
  | Section | Weight | Completeness | Weighted |
  |---------|--------|--------------|----------|
  | Use Cases | 2.5 | 80% | 2.00 |
  | Constraints | 2.0 | 100% | 2.00 |
  | Requirements | 1.5 | 90% | 1.35 |
  | Business Context | 1.0 | 100% | 1.00 |
  | Success Metrics | 1.0 | 60% | 0.60 |
  | Executive Summary | 0.5 | 100% | 0.50 |
  | Assumptions | 0.5 | 50% | 0.25 |
  | Glossary | 0.5 | 0% | 0.00 |
  | **Totals** | **10.0** | — | **7.70** |
```

### Step 4: Calculate Final Score

```yaml
Final Score: 7.70 / 10

Interpretation:
  - Overall: Good, with gaps
  - Strong: Constraints (100%), Business Context (100%), Requirements (90%)
  - Gaps: Success Metrics (60%), Assumptions (50%), Glossary (0%)
```

### Step 5: Apply Threshold

**Define readiness thresholds**:

```yaml
Thresholds:
  ≥ 7.5: Ready — proceed to next phase
  6.0-7.4: Conditional — address critical gaps first
  < 6.0: Not Ready — significant work needed
```

**Decision**:
```yaml
Score: 7.70
Threshold: ≥ 7.5
Decision: Ready — proceed to next phase
```

---

## Gap Analysis

### Identify Highest-Impact Gaps

**Prioritize by potential score improvement**:

```yaml
Gap Impact Analysis:
  | Section | Current | If Fixed | Delta | Priority |
  |---------|---------|----------|-------|----------|
  | Glossary | 0% (0.00) | 100% (0.50) | +0.50 | Low (low weight) |
  | Assumptions | 50% (0.25) | 100% (0.50) | +0.25 | Low |
  | Success Metrics | 60% (0.60) | 100% (1.00) | +0.40 | Medium |
  | Use Cases | 80% (2.00) | 100% (2.50) | +0.50 | High (high weight) |
```

**Recommendation**: Fix Use Cases first — same effort yields highest score improvement due to weight.

### Generate Gap Report

```yaml
Gap Report:
  Current Score: 7.70 / 10
  Threshold: 7.50
  Status: Passed (marginal)

  High Priority Gaps (weight ≥ 1.5):
    - Use Cases (80%): Missing alternative flows for UC-3, UC-5
    - Success Metrics (60%): No baseline values, no measurement method

  Lower Priority Gaps:
    - Assumptions (50%): Only 3 of 7 assumptions documented
    - Glossary (0%): No glossary present

  If all gaps addressed:
    Projected Score: 10.0 / 10
```

---

## Scoring Variations

### Binary Scoring (Pass/Fail per criterion)

```yaml
Binary Approach:
  - Each criterion: Pass (100%) or Fail (0%)
  - No partial credit
  - Useful for compliance checklists

Example:
  | Criterion | Weight | Pass/Fail | Weighted |
  |-----------|--------|-----------|----------|
  | Auth documented | 2.0 | Pass (100%) | 2.0 |
  | Encryption specified | 2.0 | Fail (0%) | 0.0 |
  | Logging defined | 1.0 | Pass (100%) | 1.0 |
```

### Tiered Scoring (Discrete levels)

```yaml
Tiered Approach:
  - Each criterion: Not Met (0), Partial (50), Met (100)
  - Three levels instead of continuous
  - Easier to evaluate consistently

Example:
  | Criterion | Weight | Level | % | Weighted |
  |-----------|--------|-------|---|----------|
  | Use Cases | 2.5 | Met | 100% | 2.50 |
  | Constraints | 2.0 | Partial | 50% | 1.00 |
  | Context | 1.0 | Met | 100% | 1.00 |
```

### Continuous Scoring (Percentage)

```yaml
Continuous Approach:
  - Each criterion: 0-100% in any increment
  - Most granular
  - Requires detailed rubrics to ensure consistency

Example:
  | Criterion | Weight | % | Weighted |
  |-----------|--------|---|----------|
  | Use Cases | 2.5 | 85% | 2.125 |
  | Constraints | 2.0 | 70% | 1.400 |
  | Context | 1.0 | 95% | 0.950 |
```

---

## Threshold Design

### Single Threshold

```yaml
Simple Threshold:
  ≥ 7.5: Ready
  < 7.5: Not Ready
```

### Tiered Thresholds

```yaml
Tiered Thresholds:
  ≥ 9.0: Excellent — exemplary, reference quality
  ≥ 7.5: Good — ready for next phase
  ≥ 6.0: Acceptable — proceed with documented gaps
  ≥ 4.0: Needs Work — address major gaps before proceeding
  < 4.0: Insufficient — significant rework required
```

### Conditional Thresholds

```yaml
Conditional Thresholds:
  Pass Conditions (ALL must be true):
    - Overall score ≥ 7.5
    - No high-weight section below 50%
    - No more than 2 sections at 0%

  Example:
    Score: 7.8 ✓
    High-weight minimums: All ≥ 50% ✓
    Zero sections: 1 (Glossary) ✓

    Result: Pass
```

### Blocking Criteria

```yaml
Blocking Rules:
  Even with high overall score, FAIL if:
    - Any weight ≥ 2.0 section is at 0%
    - Critical section X is below 60%
    - Required field Y is missing

  Example:
    Score: 8.5 (normally Pass)
    But: Use Cases at 0%
    Result: FAIL (blocking criterion)
```

---

## Calibration

### Weight Calibration

**Ensure weights reflect actual importance**:

```yaml
Calibration Questions:
  - If this section were missing, how badly would downstream suffer?
  - How often do consumers reference this section?
  - What's the cost of getting this wrong?
  - Can this be recovered later, or is it foundational?

Adjustment Triggers:
  - Downstream consistently requests info from "low weight" sections → increase weight
  - "High weight" sections rarely referenced → decrease weight
  - New requirements emerge → add section with appropriate weight
```

### Threshold Calibration

**Ensure thresholds match real-world readiness**:

```yaml
Calibration Process:
  1. Score 10-20 historical documents
  2. Compare scores to actual outcomes (success/failure in next phase)
  3. Adjust threshold if:
     - Many "pass" documents failed in practice → raise threshold
     - Many "fail" documents would have succeeded → lower threshold

Target:
  - False positive rate < 10% (pass but shouldn't have)
  - False negative rate < 5% (fail but should have passed)
```

---

## Reporting

### Score Summary

```yaml
Score Summary:
  Document: Product Requirements v2.1
  Evaluated: 2024-03-15
  Evaluator: AI Agent

  Overall Score: 7.85 / 10
  Status: Ready (threshold: 7.5)

  Section Breakdown:
    ████████░░ Use Cases: 80% (weight: 2.5)
    ██████████ Constraints: 100% (weight: 2.0)
    █████████░ Requirements: 90% (weight: 1.5)
    ██████████ Business Context: 100% (weight: 1.0)
    ██████░░░░ Success Metrics: 60% (weight: 1.0)
    ██████████ Executive Summary: 100% (weight: 0.5)
    █████░░░░░ Assumptions: 50% (weight: 0.5)
    ░░░░░░░░░░ Glossary: 0% (weight: 0.5)
```

### Gap Report

```yaml
Gap Report:
  Priority 1 (High-weight, low-completeness):
    - Use Cases (80%): Add alternative flows for UC-3, UC-5, UC-7

  Priority 2 (Medium impact):
    - Success Metrics (60%): Add baselines and measurement methods
    - Assumptions (50%): Document remaining 4 assumptions

  Priority 3 (Low weight):
    - Glossary (0%): Create glossary with 10+ terms

  Projected Score if Fixed:
    Priority 1 only: 8.35 / 10 (+0.50)
    Priority 1+2: 9.00 / 10 (+1.15)
    All: 10.0 / 10 (+2.15)
```

### Trend Report

```yaml
Trend Report (Document versions):
  | Version | Date | Score | Status |
  |---------|------|-------|--------|
  | v1.0 | 2024-01-10 | 5.2 | Not Ready |
  | v1.1 | 2024-01-20 | 6.8 | Conditional |
  | v2.0 | 2024-02-15 | 7.5 | Ready |
  | v2.1 | 2024-03-15 | 7.85 | Ready |

  Improvement: +2.65 points over 4 versions
```

---

## Integration with Workflows

### Gate Decision

```yaml
Workflow Gate:
  Input: Document for evaluation

  Process:
    1. Evaluate each section
    2. Calculate weighted score
    3. Check thresholds
    4. Check blocking criteria

  Output:
    - Pass → Proceed to next phase
    - Conditional → Proceed with gap remediation plan
    - Fail → Return for rework with gap report
```

### Feedback Loop

```yaml
Gap Loop:
  1. Evaluate document → Score 6.8 (Conditional)
  2. Generate gap report → Top gaps identified
  3. Author addresses gaps
  4. Re-evaluate → Score 7.6 (Ready)
  5. Proceed

  Max Iterations: 3
  Escalation: If still failing after 3 iterations → human review
```

---

## Summary

Weighted Scoring Methodology enables objective, repeatable document evaluation:

| Aspect | Simple Scoring | Weighted Scoring |
|--------|----------------|------------------|
| Section importance | Equal | Differentiated by weight |
| Gap prioritization | None | By weight × gap size |
| Threshold decisions | Arbitrary | Calibrated to outcomes |
| Feedback | "Needs work" | Specific, prioritized gaps |
| Consistency | Evaluator-dependent | Rubric-driven |

**Key benefits**:
1. Critical sections count more
2. Gap reports are prioritized
3. Thresholds reflect real readiness
4. Decisions are defensible and repeatable
