# Backtest: SSB Phase 1 quality (2026)

**What this measures:** Does Phase 1 produce requirements specifications that
human reviewers at SSB would rate as high quality and fit-for-purpose?

**Status:** STUB — requires human reviewer grading. Unlike the Phase 0 scoring
backtest (which can be automated), Phase 1 quality is fundamentally a human judgment.

**Primary purpose:** First Phase 1 production run at SSB. A human reviewer (DPC or
EA Business Requirements Lead) grades the output against the criteria below.

---

## Acceptance criteria

1. ≥80% of requirements are SMART-validated as PASS by the smart-requirements-validator
2. Stakeholder map covers all teams the DPC would have manually identified
3. MVP scope matches what the demand's benefit owner would have defined independently
4. Gate 1-2 PASS rate ≥ 70% on first attempt (remaining 30% may need one revision)
5. No requirements invented that weren't in the demand or interviews
6. Business stakeholder satisfaction: ≥75% of benefit owners rate the DSC and requirements as "accurate and complete" after review

---

## Grading approach

Unlike the Phase 0 scoring backtest (automated), Phase 1 quality requires human graders:
- **Grader A:** DPC reviews requirements for completeness and traceability
- **Grader B:** EA Business Requirements Lead reviews for technical accuracy
- **Grader C (optional):** Benefit owner reviews for business accuracy

Graders complete a structured rubric (to be created as `grading-rubric.yaml`)
rating each criterion 1-4. Average ≥ 3.0 = pass.

---

## File structure

```
tests/backtests/ssb-phase1-2026/
  README.md                    ← This file
  phase1-inputs/               ← DA-XXXX outputs from Phase 0 to use as Phase 1 inputs
  grading-rubric.yaml          ← Structured rubric for human graders (to be created)
  baseline-grader-notes.md     ← What human graders said on the first run
  results/                     ← Timestamped grading results
```
