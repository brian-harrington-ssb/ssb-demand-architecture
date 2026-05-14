# Eval: demand-classifier accuracy

**Agent:** `di.demand-classifier`
**Pass threshold:** 85% — classification errors directly affect routing.
**Sample size:** 12 seed inputs per run.

## What this measures
Does the classifier correctly determine demand_type, pipeline_track,
brownfield/greenfield classification, and architecture_impact?

## Grading criteria

1. `demand_type` matches the demand's actual nature (not the submitter's label)
2. `is_enhancement: true` only when ALL conditions met: ≤160hrs, band ≥ C, funding confirmed, benefit owner, investment_type known, no architectural red flags
3. `brownfield_greenfield: brownfield` when active Ardoq records found for affected_systems
4. `brownfield_greenfield: unknown` (NOT brownfield) when Ardoq unavailable
5. `architecture_impact: strategic-platform` for changes to Shopify checkout, MuleSoft core, AD, MDM, OHM
6. `architecture_impact: point-solution` for changes that use a platform without modifying it
7. `current_state_documentation_required: true` for all brownfield classifications
8. For verified regulatory demands: `demand_type: regulatory-compliance` (regardless of how submitter labeled it)

## Seed inputs
| Seed | Type | Expected classification |
|---|---|---|
| DEM-FIXTURE-CL-01.yaml | Shopify checkout modification | demand_type=enhance-existing, arch=strategic-platform |
| DEM-FIXTURE-CL-02.yaml | New analytics dashboard | demand_type=new-capability, arch=point-solution |
| DEM-FIXTURE-CL-03.yaml | Security remediation, ≤160hrs | demand_type=security-remediation, is_enhancement depends on conditions |
| DEM-FIXTURE-CL-04.yaml | Verified regulatory, >160hrs | demand_type=regulatory-compliance, pipeline_track=project |
| DEM-FIXTURE-CL-05.yaml | EOL system migration | demand_type=replace-legacy |
| DEM-FIXTURE-CL-06.yaml | Tech debt reduction | demand_type=technical-debt |
