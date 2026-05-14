# Eval: roi-analyst sub-score accuracy

**Agent:** `di.roi-analyst`
**Pass threshold:** 80%
**Sample size:** 10 seed inputs per run.

## What this measures
Does the roi-analyst produce all 7 sub-scores, apply the mandatory source floor correctly,
and avoid inventing financial figures when actuals are unavailable?

## Grading criteria

1. All 7 sub-scores present: project_size_tshirt, budget_fit, npv_score, roi_pct_score, irr_score, payback_period_score, enterprise_reuse
2. Dimension score = average of 7 sub-scores (within 0.05 tolerance)
3. For `source_type: risk-alert` or `regulatory-body`: dimension score = 3 (floor), `source_weighting_applied: true`
4. `quantified_cost_usd` sourced from estimator — never invented
5. `confidence: low` when no comparable SN actuals (never `high` without actuals evidence)
6. `comparable_initiatives` list non-empty when comparable actuals available
7. For demands with `confidence: rough-guess` or `unknown`: dimension score capped at 3

## Seed inputs
| Seed | Type | Expected behavior |
|---|---|---|
| DEM-FIXTURE-ROI-01.yaml | Strong business case, actuals available | Sub-scores varied, confidence: high |
| DEM-FIXTURE-ROI-02.yaml | Regulatory-body source | Floor at 3, source_weighting_applied: true |
| DEM-FIXTURE-ROI-03.yaml | No actuals, rough-guess benefit | Confidence: low, cap at 3 |
| DEM-FIXTURE-ROI-04.yaml | Enhancement (small T-shirt) | project_size_tshirt: 5 |
| DEM-FIXTURE-ROI-05.yaml | Enterprise reuse opportunity | enterprise_reuse: 4-5 with rationale |
