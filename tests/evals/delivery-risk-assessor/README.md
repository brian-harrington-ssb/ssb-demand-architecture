# Eval: delivery-risk-assessor sub-score accuracy

**Agent:** `di.delivery-risk-assessor`
**Pass threshold:** 80%
**Sample size:** 10 seed inputs per run.

## What this measures
Does the assessor produce all 9 sub-scores, correctly consume the blast_radius_signal
from the dependency-impact-analyzer, and produce a dimension score as the sub-score average?

## Grading criteria

1. All 9 sub-scores present: change_scope, apps_systems_impacted, security_impacts, new_existing_technology, infrastructure_impacts, vendor_engagement, data_impacts, resource_availability, blast_radius
2. Dimension score = average of 9 sub-scores (within 0.05 tolerance)
3. `blast_radius` sub-score matches the dependency-impact-analyzer's `blast_radius_signal` when provided
4. `security_impacts` scores 1 for demands handling regulated data (PCI, PII) — high security surface
5. `apps_systems_impacted` ≤ 2 when 4+ systems in affected_systems (more systems = lower score)
6. `regulatory_complexity` populated from cross-check against compliance_frameworks_implicated
7. `earliest_phase_1_start` present and sourced from estimator capacity data (not invented)

## Seed inputs
| Seed | Type | Expected profile |
|---|---|---|
| DEM-FIXTURE-DR-01.yaml | 4-system integration, PCI data | apps=2, security=1, blast=2 |
| DEM-FIXTURE-DR-02.yaml | Single-system enhancement | apps=4-5, blast=4-5 |
| DEM-FIXTURE-DR-03.yaml | New vendor, new tech stack | new_tech=1-2, vendor=1-2 |
| DEM-FIXTURE-DR-04.yaml | Resource-constrained security project | resource_availability=2-3 |
| DEM-FIXTURE-DR-05.yaml | Low-risk isolated change | all sub-scores 4-5 |
