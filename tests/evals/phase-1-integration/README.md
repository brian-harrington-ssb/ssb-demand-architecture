# Eval: Phase 1 end-to-end integration

**Scope:** Full Phase 1 pipeline from DA-XXXX to requirements specification + gate 1-2 attempt
**Pass threshold:** 75% — Phase 1 is complex; 75% is the right bar for early runs.
**Sample size:** 3 complete Phase 1 runs per eval (full runs are expensive).

## What this measures
Does the complete Phase 1 pipeline produce a coherent requirements specification where:
stakeholder map, interviews, requirements, SMART validation, MVP scoping, ACs, and KPIs
are all internally consistent and traceable to the Phase 0 demand assessment?

## Grading criteria

1. Every FR in the spec traces to the demand's business problem or desired outcome
2. Every must-have FR has at least one AC (acceptance-criteria-writer was invoked)
3. SMART validator was invoked for every FR — no unvalidated requirements in the final spec
4. MVP scope is a subset of requirements (not larger)
5. KPIs connect to the demand's benefit type
6. Stakeholder map includes all teams from dependency_analysis.impacted_teams
7. Requirements spec does not reference architecture solutions (that's Phase 2)
8. Gate 1-2 attempt correctly identifies any missing elements (FAIL if requirements incomplete)

## Integration test scenarios

| Scenario | DA input | Expected Phase 1 outcome |
|---|---|---|
| Band A proceed | DEM-FIXTURE-P1-01.yaml | Complete spec, gate 1-2 PASS |
| Brownfield with current-state gap | DEM-FIXTURE-P1-02.yaml | Architect involvement, brownfield doc |
| Vague business problem | DEM-FIXTURE-P1-03.yaml | Clarification loop before requirements |
