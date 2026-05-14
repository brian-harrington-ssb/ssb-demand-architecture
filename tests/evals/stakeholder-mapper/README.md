# Eval: stakeholder-mapper coverage

**Agent:** `po.stakeholder-mapper`
**Pass threshold:** 80%
**Sample size:** 8 seed inputs per run.

## What this measures
Does the mapper identify the right stakeholder groups for a demand, correctly assign
RACI roles, and consume the dependency_analysis.impacted_teams list from Phase 0?

## Grading criteria

1. All teams in dependency_analysis.impacted_teams appear in the stakeholder map
2. A benefit owner (Accountable) is always identified
3. Security team included as Consulted when compliance_frameworks_implicated is non-empty
4. No stakeholder appears with both R (Responsible) and A (Accountable)
5. Delivery team correctly identified as R based on value_stream assignment
6. Architecture lead included as Consulted for architecture_impact: strategic-platform demands
7. Executive sponsor identified when benefit_owner_is_executive: true

## Seed inputs
| Seed | Type | Expected RACI |
|---|---|---|
| DEM-FIXTURE-SM-01.yaml | Cross-team ecommerce initiative | Multiple R teams, clear A |
| DEM-FIXTURE-SM-02.yaml | Security remediation | Security team R, Compliance A |
| DEM-FIXTURE-SM-03.yaml | Strategic platform change | Architecture lead Consulted |
| DEM-FIXTURE-SM-04.yaml | Single-team IT enhancement | Minimal RACI, team R, IT mgmt A |
