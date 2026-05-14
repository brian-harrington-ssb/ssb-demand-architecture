# Eval: Phase 0 end-to-end integration

**Scope:** Full Phase 0 pipeline from demand record to DA-XXXX + routing recommendation
**Pass threshold:** 80% (end-to-end tests are harder; some failures will be expected early)
**Sample size:** 5 complete demand runs per run.

## What this measures
Does the complete Phase 0 pipeline produce a coherent, internally consistent demand
assessment where all sub-agent outputs compose correctly?

## Grading criteria (applied to the full DA-XXXX output)

1. Composite score = correct normalization of four dimension scores (within 0.01)
2. Routing recommendation is consistent with the composite band and override state
3. All four dimension scores are present and have sub-scores
4. dependency_analysis.blast_radius_signal matches delivery_risk.sub_scores.blast_radius
5. Gate 0-1 invoked after routing and produces PASS or FAIL (never skipped for project-track demands)
6. DSC-XXXX produced with correct outcome statement matching the routing recommendation
7. For mandatory-tier routing: LMTN-XXXX produced and leadership_notification_required = true
8. Sub-score overrides tracked in sub_score_overrides list when human-modified (not in eval — human overrides not applicable in automated eval)
9. SLA events logged in DTR (EVT-001 through at least EVT-004)

## Integration test scenarios

| Scenario | Seed | Expected routing |
|---|---|---|
| Band A discretionary | DEM-FIXTURE-INT-01.yaml | proceed-phase-1, Band A |
| Enhancement track | DEM-FIXTURE-INT-02.yaml | enhancement-track-pending-dpc-review |
| Mandatory tier (regulatory) | DEM-FIXTURE-INT-03.yaml | auto-prioritize-mandatory, LMTN produced |
| Band D rejection | DEM-FIXTURE-INT-04.yaml | reject, coaching response |
| Standard change | DEM-FIXTURE-INT-05.yaml | standard-change-pending-dpc-review |
