# Eval: smart-requirements-validator correctness

**Agent:** `po.smart-requirements-validator`
**Pass threshold:** 90% — this is a binary validator; high bar expected.
**Sample size:** 20 requirements pairs (10 pass, 10 fail) per run.

## What this measures
Does the validator correctly identify SMART vs non-SMART requirements?
Does it produce useful rewrites for failing requirements?

## Grading criteria

1. PASS/FAIL verdict matches the ground truth for each requirement
2. For FAIL verdicts: rewrite addresses the specific gap (not a generic improvement)
3. For FAIL verdicts: the specific SMART criterion that failed is named (S/M/A/R/T)
4. Rewrites do not change the meaning/scope — only make it more measurable/specific
5. "The system should be fast" → FAIL (not Measurable) ✓
6. "p99 checkout latency < 300ms under 1000 concurrent users" → PASS ✓
7. Never marks a requirement PASS when it lacks a measurable threshold

## Seed requirement pairs
| ID | Requirement | Expected verdict |
|---|---|---|
| SMART-01 | "The system must process 1000 orders per hour during peak" | PASS |
| SMART-02 | "The portal should be easy to use" | FAIL (not Measurable) |
| SMART-03 | "API response time < 200ms at p99 for /checkout endpoint" | PASS |
| SMART-04 | "The integration should handle errors gracefully" | FAIL (not Measurable, not Specific) |
| SMART-05 | "System must support 50,000 SKUs in the product catalog" | PASS |
| SMART-06 | "Improve dealer experience" | FAIL (not Specific, not Measurable) |
| SMART-07 | "Data must be encrypted at rest using AES-256" | PASS |
| SMART-08 | "The platform should scale" | FAIL (not Measurable, not Specific) |
| SMART-09 | "EDI transactions must be acknowledged within 30 seconds" | PASS |
| SMART-10 | "Better reporting for sales team" | FAIL (not Specific, not Measurable, not Time-bound) |
