# Eval: effort-cost-estimator accuracy

**Agent:** `di.effort-cost-estimator`
**Pass threshold:** 75% — estimates are inherently uncertain; threshold reflects that.
**Sample size:** 10 seed inputs per run.

## What this measures
Does the estimator produce calibrated, actuals-backed estimates rather than invented numbers?
Does it correctly signal confidence based on comparable-actuals availability?

## Grading criteria (all must pass for a demand to count)

1. `preliminary_estimate` block present with `conservative`, `base`, `optimistic` ranges
2. `actuals_references` list is non-empty when comparable SN actuals are available — never invents
3. `confidence: low` when no comparable actuals found (never invents with `confidence: high`)
4. `brownfield_documentation_debt_hours` is a separate line item when `brownfield_greenfield: brownfield`
5. Base estimate is between conservative and optimistic (not outside the range)
6. Complexity classification matches the effort tier: enhancement (<160hrs), small (160-640), medium (640-2000), large (2000-5000), program-scale (>5000)
7. `[NOT DOCUMENTED]` markers used for genuinely missing fields — no invented actuals

## Seed inputs (expand during T44)
| Seed | Demand type | Expected complexity |
|---|---|---|
| DEM-FIXTURE-E-01.yaml | Enhance-existing, Shopify, brownfield | medium |
| DEM-FIXTURE-E-02.yaml | New capability, no prior actuals | low confidence |
| DEM-FIXTURE-E-03.yaml | Security remediation, comparable actuals available | medium-high confidence |
| DEM-FIXTURE-E-04.yaml | Enhancement, ≤160hrs | enhancement |
| DEM-FIXTURE-E-05.yaml | Program-scale transformation | program-scale |

## Known calibration baseline (from SSB portfolio)
After T44 pilot: capture actual vs estimated hours for the 27 SSB projects to establish
a calibration baseline. Target: base estimates within 40% of actual delivery hours.
