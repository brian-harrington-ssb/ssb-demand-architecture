# Eval: dependency-impact-analyzer signal accuracy

**Agent:** `di.dependency-impact-analyzer`
**Pass threshold:** 80%
**Sample size:** 10 seed inputs per run.

## What this measures
Does the analyzer produce a calibrated blast_radius_signal? Does it correctly identify
overlaps? Does it NOT produce a scored dimension (v2.2: non-scoring helper only)?

## Grading criteria

1. `blast_radius_signal` present (1-5, where 1=enterprise-wide, 5=isolated)
2. `blast_radius_signal` is consistent with `upstream_dependencies` list — more shared platforms → lower signal
3. `shared_platform_impact: true` when MDM, OHM, MuleSoft, AD, or ServiceNow is in affected_systems
4. `overlap_detected` list is non-empty when semantically similar active initiatives exist
5. `split_recommended: true` when demand scope clearly separable (different value streams or very different timelines)
6. Output does NOT contain a `score` field contributing to the composite (non-scoring helper in v2.2)
7. `[NOT DOCUMENTED]` markers used when Ardoq unavailable — never invents dependency data

## Seed inputs
| Seed | Type | Expected profile |
|---|---|---|
| DEM-FIXTURE-DI-01.yaml | Touches AD + MuleSoft (load-bearing) | blast_radius_signal=2, shared_platform=true |
| DEM-FIXTURE-DI-02.yaml | Isolated analytics dashboard | blast_radius_signal=5, shared_platform=false |
| DEM-FIXTURE-DI-03.yaml | Semantically overlaps active initiative | overlap_detected non-empty |
| DEM-FIXTURE-DI-04.yaml | Bundled scope, two separable components | split_recommended=true |
| DEM-FIXTURE-DI-05.yaml | Ardoq unavailable | NOT DOCUMENTED markers, signal at medium confidence |
