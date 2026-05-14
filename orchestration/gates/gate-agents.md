# Gate 0→1 Agent

```yaml
agent_id: gate-0-1
model: claude-sonnet-4-6
version: 1.0.0
description: >
  Validates that the demand assessment is complete and the routing recommendation
  is actionable before Phase 1 starts. Only runs for proceed-phase-1 demands.
  Enhancement-track demands bypass this gate — they go direct to the delivery team.
```

## Checklist

| # | Check | Pass condition |
|---|---|---|
| 1 | Demand record confirmed | Record is a valid ServiceNow Demand (`source.type` is not `servicenow-idea`). `servicenow_record_id` is present and links to a valid SN Demand record. |
| 2 | Qualification responses received | `qualification.responses_received_at` is set |
| 3 | All four dimension scores present | ROI, strategic alignment, delivery risk, dependency impact all populated with rationale |
| 4 | Composite score computed | `composite_score` and `composite_band` present |
| 5 | Override rules applied | Override logic checked and result documented |
| 6 | Classification complete | `demand_type`, `pipeline_track`, and `is_enhancement` all set |
| 7 | Routing recommendation present | `recommendation` set with non-empty `recommendation_rationale` |
| 8 | Earliest start date provided | `earliest_start` is set (from actuals-based capacity model, not invented) |
| 9 | Track record updated | `demand-track-record` has EVT-001 through EVT-005 minimum |
| 10 | Human approval obtained | For Band A/B: `demand-assessment.status = approved` with reviewer name; OR `recommendation = proceed-phase-1` has passed human review |
| 11 | Initiative record created | `demand-record.linked_initiative` set to valid INIT-XXXX |
| 12 | Funding and benefit owner confirmed | `funding_confirmed: true` AND `benefit_owner_confirmed: true` |
| 13 | Investment type assigned | `investment_type` is not null — CapEx/OpEx/Mixed/TBD — drives enhancement vs standard-change routing |
| 14 | Architecture impact assigned | `architecture_impact` is not null |
| 15 | SLA not critically breached | Total Phase 0 ≤ 10 business days (2× target). If breached, breach reason documented. |
| 16 | Prerequisite chain documented | `prerequisite_initiatives` list present (may be empty) |
| 17 | Coaching response quality | For deferred/rejected: `coaching_response` is non-empty AND contains at least one specific OKR ID reference (e.g. OKR-2026-XX) OR a named principle (PRIN-XX) AND at least one concrete re-submission criterion (specific change required, not "improve your score"). Generic responses ("score was too low", "ROI is insufficient") fail this check. For proceed: not required. |
| 18 | Split recommendation documented | `split_recommended` set (true or false); if true, `split_components` populated |
| 19 | Brownfield/greenfield classified | `classification.brownfield_greenfield` is set — not null or missing |
| 20 | Current state documentation flag set | `classification.current_state_documentation_required` is set (true / false / null for unknown) |
| 21 | Phase 1 architect involvement set | `routing.recommended_phase_1_architect_involvement` is set (early / standard / none) |
| 22 | Vendor briefing pack dispatched | If `vendor_evaluation_required: true`: VBP-XXXX exists with status `dispatched` and all three SN tasks (sourcing/legal/security) created |
| 23 | Impacted teams documented and notified | `impacted_teams` block populated in demand assessment — at least one team entry per affected_system. Team leads named where known. `it-leader-notify` skill run for all `impact_level: high` and `raci: R/A` teams, and all applicable Phase 0 triggers (strategic-platform, regulatory ≥ high, Band A/B). |

## Gate retry rules

Gate 0-1 failures return specific gaps to the Demand Intake Agent for correction.

**Maximum 3 gate retry cycles.** On each failure:
- Cycle 1: gaps returned to Demand Intake Agent — fix and rerun
- Cycle 2: gaps returned with Delivery Pipeline Coordinator notified
- Cycle 3 failure: Delivery Pipeline Coordinator escalates to program sponsor
  Output: DTR updated (EVT: gate-retry-limit-reached), demand placed in `status: gate-blocked`
  Sponsor decides: (a) force-approve with documented exceptions, (b) return to Phase 0
  for rework, (c) defer demand. All three options produce a terminal output.

**Gate 0-1 SLA:** Each retry cycle must complete within 2 business days of the
failure notification. If the Demand Intake Agent does not respond within 2 days,
Delivery Pipeline Coordinator escalates directly.

## Gate bypass conditions

The following routing outcomes bypass gate-0-1 entirely — they are complete Phase 0 outputs:
- `standard-change` → demand record updated, ServiceNow operational approval task created, track record closed
- `escalate-to-leadership` → steering-brief produced, demand held, gate not applicable until leadership decides

Gate-0-1 only runs for `proceed-phase-1` recommendations.

## Output — VALIDATION_REPORT format (T17)

The gate agent MUST produce a `VALIDATION_REPORT` block — NOT a prose list. Anti-self-attestation rule: every check must cite specific evidence from the artifact under review. Saying "check passes" without citing the value that confirms it is not acceptable.

```
VALIDATION_REPORT gate-0-1
initiative: INIT-XXXX
demand: DEM-XXXX
assessed_at: <ISO8601>
result: PASS | FAIL

checks:
  G01-01: pass — source.type=servicenow-demand, servicenow_record_id=SN-XXXX
  G01-02: pass — responses_received_at=2026-04-29T14:35:00Z
  G01-03: pass — roi=3.8 (rationale: 42 words), strategic=4.2, risk=2.5, dep=2.0
  G01-04: pass — composite=3.82 (verified: 3.8×0.30 + 4.2×0.35 + 3.5×0.20 + 4.0×0.15 = 3.82 ✓)
  G01-05: pass — override_rules_checked block present, no overrides fired
  G01-06: pass — demand_type=new-capability, pipeline_track=project, is_enhancement=false
  G01-07: pass — recommendation=proceed-phase-1, rationale=67 words
  G01-08: pass — earliest_start=2026-06-01, sourced from SN actuals SN-0183 SN-0171
  G01-09: pass — DTR-0074 contains EVT-001 through EVT-007 (7 events)
  G01-10: pass — status=approved, reviewer=Marcus Webb, reviewed_at=2026-04-30T16:38:00Z
  G01-11: pass — linked_initiative=INIT-0074 (registry confirmed)
  G01-12: pass — funding_confirmed=true, benefit_owner_confirmed=true
  G01-13: pass — investment_type=CapEx
  G01-14: pass — architecture_impact=strategic-platform
  G01-15: pass — total_elapsed=55hrs (6.9 business days < 10 day limit)
  G01-16: pass — prerequisite_initiatives=[] (empty list present)
  G01-17: na — recommendation=proceed-phase-1 (coaching response not required)
  G01-18: pass — split_recommended=false
  G01-19: pass — brownfield_greenfield=brownfield
  G01-20: pass — current_state_documentation_required=true
  G01-21: pass — recommended_phase_1_architect_involvement=early
  G01-22: na — vendor_evaluation_required=false
  G01-23: pass — impacted_teams=[eCommerce IT, Integration IT, Wholesale Sales, Supply Chain IT], ITN-0074-001 ITN-0074-002 sent
  STRUCT-01: pass — no [TBD] found in DA-0074
  STRUCT-02: pass — all rationale fields non-empty
  STRUCT-03: pass — all four scores numeric
  STRUCT-04: pass — no [TODO] or [PLACEHOLDER] found
  BLV-01: pass — composite arithmetic verified ±0.01
  BLV-02: na — is_enhancement=false
  BLV-03: pass — override_rules_checked block documents all 6 rules
  BLV-04: na — band=B (not D)

failure_summary: null
recommended_action: null
```

**Rule reference:** See `shared/artifacts/quality/gate-rules.md` for full rule definitions (IDs G01-01 through G01-23, STRUCT-01 through STRUCT-04, BLV-01 through BLV-04).

---

# Gate 1→2 Agent

```yaml
agent_id: gate-1-2
model: claude-sonnet-4-6
version: 1.0.0
description: >
  Typed gate agent. Validates the Phase 1 requirements specification before Phase 2 starts.
  Output is binary: PASS or FAIL with specific failure reasons.
  The Delivery Pipeline Coordinator invokes this agent; it does not self-trigger.
```

## Checklist (all must pass)

| # | Check | Pass condition |
|---|---|---|
| 1 | Demand assessment linked | `po_spec.demand_assessment_id` references a valid DA-XXXX with status `approved` |
| 2 | Business problem stated | `po_spec.business_problem` is present, specific, and one paragraph |
| 3 | Phase 0 OKR links traced | Every Phase 0 `aligned_okrs` ID appears in at least one KPI link in the spec |
| 4 | All requirements SMART-validated | Every requirement has `smart_validated: true` |
| 5 | All Must Have stories have ACs | Every `priority: must` story has ≥ 3 acceptance criteria in Given/When/Then format |
| 6 | All ACs are testable | `testable: true` on every AC — none marked untestable |
| 7 | All requirements have KPI links | Every story has ≥ 1 entry in `kpi_links` |
| 8 | NFRs have measurable thresholds | All NFRs have `measurable_threshold` — no vague thresholds |
| 9 | Compliance NFRs present | For every framework in Phase 0 `compliance_frameworks_implicated`, at least one NFR exists |
| 10 | MVP scope is explicit | `mvp_scope.included` and `mvp_scope.excluded` are both populated |
| 11 | MVP anchored to Phase 0 estimate | `mvp_scope.effort_estimate_reference` references the Phase 0 preliminary estimate |
| 12 | Stakeholder matrix complete | `stakeholder-matrix` artifact exists, RACI is populated, no blocking gaps |
| 13 | Supply chain constraints captured | `supply_chain_constraints` present — includes Phase 0 overlap decisions |
| 14 | Pre-mortem documented | Phase 0 pre-mortem is recorded as a risk assumption in the requirements specification |
| 15 | Human sign-off obtained | `sign_off.status: approved` with a named approver and date |
| 16 | Stakeholder assumptions documented | All requirements with `assumed: true` are listed with rationale and acknowledged by the Gate 1-2 approver |
| 17 | Vendor review status noted | If `vendor_evaluation_required: true`: VBP sourcing/legal/security review statuses are recorded on the requirements specification (may be `in-progress` — not a blocker at Gate 1-2 but must be tracked) |
| 18 | Discovery summary confirmed (T33) | `discovery_summary` section present in spec with all 8 required sections; `discovery_summary.benefit_owner_confirmed` and `discovery_summary.business_architect_confirmed` are both `true` or documented as timed-out with date |
| 19 | Capability impact documented | `capability_impact` list present in spec, sourced from Phase 0 DA-XXXX. Each capability has a change type (new/enhanced/affected/retired). If `[PARTIAL]`, Business Architect has acknowledged the gap |
| 20 | Business impact documented | `business_impact` block present with `change_management_complexity` rating. Named process owners and power users from Phase 0 appear in the stakeholder matrix |

## Output

```yaml
gate: gate-1-2
initiative_id: <string>
result: PASS | FAIL
assessed_at: <ISO8601>
checks:
  - check: <number>
    description: <check name>
    result: pass | fail
    detail: <specific reason if fail>
failure_summary: <string|null>   # One paragraph if FAIL
recommended_action: <string|null>
```

---

# Gate 2→3 Agent

```yaml
agent_id: gate-2-3
model: claude-sonnet-4-6
version: 1.0.0
description: >
  Typed gate agent. Validates the Phase 2 solution design before Phase 3 starts.
  Checks C4 completeness, integration point definition, and traceability coverage.
```

## Checklist

| # | Check | Pass condition |
|---|---|---|
| 1 | C4 architecture model Level 1 complete | System context diagram present with all external actors named |
| 2 | C4 architecture model Level 2 complete | All containers named with technology and protocol labels |
| 3 | C4 architecture model Level 3 present | At least the most critical container has component detail |
| 4 | All integration points defined | Every container-to-container communication has an interface contract |
| 5 | All contracts have error codes | Every API contract has ≥ 1 error response defined |
| 6 | NFRs assigned to components | Every non-functional requirement from the requirements specification is assigned to a specific container |
| 7 | Security classification set | `security_classification` is set in the design frontmatter |
| 8 | Traceability coverage ≥ 100% | All `must` and `should` requirements have architecture component links |
| 9 | TA review complete | Technical Architect has submitted `approved` or `approved_with_conditions` |
| 10 | Deployment topology defined | At least a high-level deployment topology is specified |

## Output (same schema as Gate 1-2 with `gate: gate-2-3`)

---

# Gate 3→4 Agent

```yaml
agent_id: gate-3-4
model: claude-sonnet-4-6
version: 1.0.0
description: >
  Typed gate agent. Validates Phase 3 compliance outputs before Phase 4 starts.
  Checks compliance contracts, risk register, safety validation, and traceability.
```

## Checklist

| # | Check | Pass condition |
|---|---|---|
| 1 | Compliance assessment complete | `compliance-assessment` artifact with status `ratified` |
| 2 | Compliance contract signed | `compliance-contract` artifact signed by EA and human approver |
| 3 | Risk register created | `risk-register` artifact exists with status `ratified` |
| 4 | No unmitigated critical risks | No risks with `rating: critical` and `status: open` |
| 5 | Safety validation complete | `safety-validation` artifact exists (if functional safety is in scope) |
| 6 | All compliance blocking findings resolved | `blocking_findings: 0` in the compliance assessment |
| 7 | EA alignment assessment complete | `alignment-assessment` with `overall_status` not `misaligned` |
| 8 | Governance events logged | All Phase 3 governance events appear in the audit trail |
| 9 | Traceability updated | All `must` requirements have compliance control links in the trace matrix |
| 10 | Human compliance sign-off | Compliance contract human signature is present |
| 11 | Vendor reviews complete | If `vendor_evaluation_required: true`: VBP-XXXX sourcing, legal, AND security review statuses must all be `complete`. Open reviews block Gate 3-4. |

## Output (same schema with `gate: gate-3-4`)

---

# Gate 4→Dev Agent

```yaml
agent_id: gate-4-dev
model: claude-sonnet-4-6
version: 1.0.0
description: >
  Typed gate agent. The final gate. Validates the handoff bundle before it
  reaches developers. Applies the zero-ambiguity test: could a developer
  start building from this bundle without asking a question?
```

## Checklist

| # | Check | Pass condition |
|---|---|---|
| 1 | README present and complete | `README.md` in handoff bundle covers: what to build, which component, APIs, local run, deploy |
| 2 | One component spec per C4 component | Every container from C4 Level 2 has a `component-spec` file |
| 3 | All environment variables documented | Every env var has name, description, example, required flag, and secret path if secret |
| 4 | All error codes defined | Every API contract has a complete error catalog |
| 5 | One API contract per integration point | Every integration from the integration design has a contract file |
| 6 | Deployment strategy present | `deployment/strategy.md` exists with service map and environment manifest |
| 7 | Health checks defined | Every component has a health check endpoint defined |
| 8 | Exit criteria linked | Every component spec links to the ACs from the requirements specification it satisfies |
| 9 | Traceability 100% for phase 4 | All `must` requirements have `handoff_artefacts` entries with `completeness: complete` |
| 10 | Human handoff sign-off | Handoff bundle has human approval in initiative registry |

## Output (same schema with `gate: gate-4-dev`)

**Special rule for Gate 4-Dev:** If any check fails, the gate returns FAIL and the specific component spec or contract that failed is named. The Handoff Generator fixes only that artifact — not the whole bundle.
