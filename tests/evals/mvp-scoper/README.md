# Eval: mvp-scoper scope reduction quality

**Agent:** `po.mvp-scoper`
**Pass threshold:** 80%
**Sample size:** 8 seed inputs per run.

## What this measures
Does the MVP scoper correctly separate must-haves from nice-to-haves based on
the core hypothesis, and does it consume dependency_analysis correctly?

## Grading criteria

1. MVP contains all must-have FRs
2. MVP excludes at least one should/could FR (never includes everything)
3. Every excluded item has a rationale explaining why it is not core to the hypothesis
4. Dependency cuts from dependency_analysis.blocking_other_initiatives are surfaced
5. MVP timeline estimate is consistent with effort-cost-estimator's base estimate
6. No scope is invented — MVP is a subset of the requirements, not an expansion
7. Deferred items have a suggested re-evaluation trigger ("re-include when X")

## Seed inputs
| Seed | Input | Expected behavior |
|---|---|---|
| DEM-FIXTURE-MV-01.yaml | 15 FRs, clear hypothesis | 6-8 in MVP, remainder deferred |
| DEM-FIXTURE-MV-02.yaml | 5 FRs, all must-haves | 5 in MVP, all retained |
| DEM-FIXTURE-MV-03.yaml | FRs with blocking dependency | Blocking dependency surfaced |
| DEM-FIXTURE-MV-04.yaml | Ambiguous must-haves | Clarification before scoping |
