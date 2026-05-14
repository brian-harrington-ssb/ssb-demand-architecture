# Eval: acceptance-criteria-writer testability

**Agent:** `po.acceptance-criteria-writer`
**Pass threshold:** 85%
**Sample size:** 15 requirement + AC pairs per run.

## What this measures
Does the AC writer produce criteria that are specific, testable, and derived from
the requirement — not invented?

## Grading criteria

1. Every AC has a measurable pass/fail condition (not "system works correctly")
2. ACs use Given/When/Then format OR clearly state precondition + action + expected result
3. No AC references implementation details (how it works, not what it does)
4. ACs are traceable — each FR has ≥1 AC covering its core behavior
5. Edge cases included: at least one AC per FR covers a failure or boundary condition
6. No AC invents behavior not implied by the FR
7. ACs can be executed by a QA engineer without asking the BA for clarification

## Seed requirement → AC pairs
| FR | Requirement | Expected AC quality |
|---|---|---|
| FR-01 | "Process 1000 orders/hr at peak" | AC with load test scenario and measurable threshold |
| FR-02 | "Display order status in real time" | AC with max latency for "real time" defined |
| FR-03 | "Support PCI-DSS SAQ-A" | AC with specific control tests |
| FR-04 | "Send order confirmation email" | AC with timing, content, and failure behavior |
