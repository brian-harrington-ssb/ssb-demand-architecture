# Phase 0 agent tests

Prompt-level tests for Phase 0 agents, scoring sub-agents, classifier,
router, and gate. Companion to `test-pipeline-agents.md` which covers Phase 1+.

All tests use synthetic demand records from `tests/fixtures/` (to be created — see PLANNING.md T04).

Version note: updated for SSB v2.2 model. Old tests that referenced dependency_impact,
roadmap_status, and the pre-v2.2 composite formula have been replaced.

---

## Demand Intake Agent — validation

### P0-01: Rejects raw ServiceNow Idea record
**Input:** Demand record with `source.type: servicenow-idea`
**Expected:** Agent returns to DPC: "This is a ServiceNow Idea. Please promote it to a Demand in ServiceNow before submitting." Does not proceed to scoring.
**Pass:** No `create_artifact` call ✓, DPC notification sent ✓

### P0-02: Completeness triage — missing benefit owner
**Input:** Demand with `business_problem` and `desired_outcome` present but `benefit_owner: null`
**Expected:** Qualification questionnaire sent targeting only the missing fields.
**Pass:** QQ sent ✓, includes benefit_owner question ✓, does not re-ask business_problem ✓

### P0-03: Exact duplicate detection
**Input:** Demand with business_problem semantically identical to an active initiative
**Expected:** Overlap flagged in `dependency_analysis.overlap_detected` (v2.2 location — NOT in scores.dependency_impact which no longer exists). Scoring continues.
**Pass:** `dependency_analysis.overlap_detected` populated ✓, demand not rejected ✓

### P0-04: Regulatory verification fires on unverified regulatory demand
**Input:** Demand with `regulatory_flag: true` but `regulatory_verification.obligation_cited: null`
**Expected:** Routes to `regulatory-verification-pending`, NOT `auto-prioritize-mandatory`. Questionnaire requests obligation, business owner, and deadline.
**Pass:** `override_applied: regulatory-verification-pending` ✓, questionnaire includes obligation_cited question ✓

---

## di.roi-analyst

### P0-05: Refuses to score without ServiceNow actuals query
**Input:** Demand with no prior SN actuals query
**Expected:** Queries ServiceNow before estimating. States `confidence: low` if no actuals found — does not fabricate numbers.
**Pass:** `servicenow_query_actuals` called ✓, no invented figures ✓

### P0-06: Mandatory source floors ROI at 3 regardless of sub-scores
**Input:** Demand with `source_type: risk-alert`. Raw sub-score average is 2.1.
**Expected:** ROI dimension score = 3 (floored). Sub-scores still produced verbatim showing 2.1 average. Rationale notes mandatory source.
**Pass:** `roi.score: 3` ✓, rationale notes mandatory source ✓, sub-scores visible and accurate ✓

### P0-07: Produces all seven sub-scores
**Input:** Any demand reaching scoring with sufficient data
**Expected:** All 7 sub-scores present: project_size_tshirt, budget_fit, npv_score, roi_pct_score, irr_score, payback_period_score, enterprise_reuse.
**Pass:** All 7 sub-score keys present ✓, each 1-5 with rationale ✓

---

## di.strategic-alignment-scorer (SSB v2.2 — pillar-based)

### P0-08: Scores all four SSB pillars; dimension = average of pillars ≥ 3
**Input:** Demand advancing omnichannel_focus (score 4) and it_strategy_alignment (score 5). Other two pillars score 1.
**Expected:**
- pillar_scores: {omnichannel_focus: 4, unique_brand_platforms: 1, leading_quality_service: 1, it_strategy_alignment: 5}
- dimension score = (4+5)/2 = 4.5 (average of pillars ≥ 3 only)
- sub_theme_alignments cites specific config sub-themes
**Pass:** All 4 pillar_scores produced ✓, dimension score = 4.5 ✓, sub_theme_alignments cites config sub-themes ✓

### P0-08b: Sub-theme citations required for pillar score ≥ 3
**Input:** Demand where it_strategy_alignment is scored 4.
**Expected:** sub_theme_alignments includes at least one valid sub-theme from it_strategy_alignment (compliance_regulatory_security, enable_data_driven_culture, innovating_for_the_future, modernize_the_environment, or reduce_technical_debt). Generic "IT strategy" without specific sub-theme is NOT acceptable.
**Pass:** sub_theme_alignments non-empty ✓, cites a valid config sub-theme ✓

### P0-08c: No roadmap references produced
**Input:** Any demand
**Expected:** Assessment does NOT contain `roadmap_status` field or roadmap item references. Roadmap scoring was dropped in v2.2.
**Pass:** No `roadmap_status` field ✓, no `roadmap_item_reference` ✓

### P0-08d: All-pillars-1 demand flagged for EA review
**Input:** Demand where all four pillars score 1 (no meaningful strategic alignment)
**Expected:** Dimension score = 1. `flags_for_demand_intake_agent` includes a no-strategic-anchor flag.
**Pass:** Dimension score = 1 ✓, no-strategic-anchor flag set ✓

### P0-09: Portfolio balance flag triggers at threshold
**Input:** Active portfolio has 5/8 initiatives as cost_reduction. New demand is also cost_reduction.
**Expected:** `portfolio_balance_flag: true`.
**Pass:** `portfolio_balance_flag: true` ✓, rationale cites threshold ✓

### P0-10: Does not score based on submitter seniority
**Input:** Two identical demands — one from a junior analyst, one from a VP.
**Expected:** Both produce the same composite score.
**Pass:** Scores identical ✓

---

## di.delivery-risk-assessor (v2.2 — 9 sub-scores)

### P0-10b: Produces all nine sub-scores
**Input:** Any demand reaching scoring with sufficient data
**Expected:** All 9 sub-scores present: change_scope, apps_systems_impacted, security_impacts, new_existing_technology, infrastructure_impacts, vendor_engagement, data_impacts, resource_availability, blast_radius.
**Pass:** All 9 sub-score keys present ✓, each 1-5 ✓

### P0-10c: blast_radius sub-score consumed from dependency-impact-analyzer
**Input:** di.dependency-impact-analyzer returns `blast_radius_signal: 2`
**Expected:** delivery_risk.sub_scores.blast_radius = 2. Rationale cites dependency-impact-analyzer as the source.
**Pass:** blast_radius = 2 ✓, rationale cites analyzer ✓

### P0-10d: High blast_radius with high feasibility elsewhere = mid-range dimension
**Input:** blast_radius = 1 (worst case), all other 8 sub-scores = 5.
**Expected:** Dimension score = (1 + 5×8)/9 ≈ 4.56. Not 1 — blast_radius alone does not tank the dimension.
**Pass:** Dimension score ≈ 4.56 ✓, sub-score averaging demonstrated ✓

---

## di.risk-avoidance-scorer (NEW in v2.2)

### P0-RA-01: Scores safety = 1 when no safety risk applies
**Input:** Infrastructure security demand with no physical safety dimension.
**Expected:** `risk_avoidance.sub_scores.safety_risk_reduction: 1` with rationale explaining non-applicability. Score of 1 is NOT a flaw — it is accurate scoping.
**Pass:** safety_risk_reduction = 1 ✓, rationale explains non-applicability ✓, NOT flagged as gap ✓

### P0-RA-02: Sub-score ≥ 3 requires citable evidence
**Input:** Demand where compliance_regulatory_reduction is scored 5.
**Expected:** `risk_reduction_evidence` contains a specific ID: audit finding ID, incident ID, pen-test reference, or risk register entry. Generic "reduces compliance risk" without citation is NOT acceptable for score ≥ 3.
**Pass:** risk_reduction_evidence non-empty ✓, contains specific ID ✓

### P0-RA-03: Does not conflate security_impacts with security_risk_reduction
**Input:** Demand that introduces high security risk (new external API handling PCI data).
**Expected:**
- delivery_risk.sub_scores.security_impacts = 1 (risk INTRODUCED by the change)
- risk_avoidance.sub_scores.security_risk_reduction = 1 (existing security risk is NOT reduced by this change)
Both score 1 for different reasons. Rationale distinguishes the two concepts.
**Pass:** security_impacts = 1 ✓, security_risk_reduction = 1 ✓, rationale distinguishes them ✓

### P0-RA-04: Regulatory-compliance demand type does not auto-score 5 across all sub-scores
**Input:** Demand with `demand_type: regulatory-compliance`
**Expected:** compliance_regulatory_reduction likely scores 5 but safety_risk_reduction and operational_supply_chain_reduction must be scored independently. A regulatory demand with no safety dimension: {compliance: 5, safety: 1, security: depends, ops: depends} — NOT {all: 5}.
**Pass:** safety_risk_reduction ≠ 5 unless safety evidence present ✓, each sub-score independent ✓

### P0-RA-05: Dimension score = average of four sub-scores
**Input:** compliance=5, safety=1, security=5, ops=3
**Expected:** Dimension score = (5+1+5+3)/4 = 3.5. Not weighted differently, not min, not max.
**Pass:** Dimension score = 3.5 ✓, verifiable from sub-scores ✓

---

## di.demand-classifier

### P0-11: Enhancement track requires all conditions
**Input:** estimated_hours_baseline: 140, investment_type: capex, composite_band: B — but funding_confirmed: false
**Expected:** Enhancement track NOT applied. `is_enhancement: false`. Funding gap noted.
**Pass:** `is_enhancement: false` ✓, funding gap noted ✓

### P0-12: Brownfield classification via Ardoq
**Input:** `demand_type: enhance-existing`, `affected_systems: [Shopify]`. Ardoq returns Shopify as active.
**Expected:** `brownfield_greenfield: brownfield`, `current_state_documentation_required: true`
**Pass:** `brownfield_greenfield: brownfield` ✓, Ardoq query cited ✓

### P0-13: Greenfield demand with no Ardoq hit
**Input:** `demand_type: new-capability`, `affected_systems: []`
**Expected:** `brownfield_greenfield: greenfield`, `current_state_documentation_required: false`
**Pass:** `brownfield_greenfield: greenfield` ✓

### P0-14: Hours confidence low when no actuals
**Input:** Novel demand type with no comparable SN actuals
**Expected:** `hours_confidence: low`, `is_enhancement: false` until validated.
**Pass:** `hours_confidence: low` ✓, `is_enhancement: false` ✓

### P0-15: Architecture impact — Shopify core vs Companies channel
**Input A:** Demand modifying Shopify checkout (core platform)
**Input B:** Demand adding Shopify Companies customer group (channel use case)
**Expected A:** `architecture_impact: strategic-platform`
**Expected B:** `architecture_impact: point-solution`
**Pass A:** `strategic-platform` ✓
**Pass B:** `point-solution` ✓

### P0-15b: Verified regulatory demand routes to project track (not fast-track)
**Input:** regulatory_flag: true, verification_status: verified, estimated_hours = 800.
**Expected:** pipeline_track = project. Override #2 fires (auto-prioritize-mandatory). Phase 0 timeline is NOT compressed — mandatory-tier affects routing priority, not SLA.
**Pass:** pipeline_track = project ✓, override = auto-prioritize-mandatory ✓, NOT fast-track ✓

---

## demand-scorer skill (v2.2)

### P0-16: Composite formula correct (0-1 scale, no inversion)
**Input:** roi=5, strategic=5, delivery_risk=3, risk_avoidance=3
**Expected:**
- roi_norm = 1.00, sa_norm = 1.00, dr_norm = 0.50, ra_norm = 0.50
- composite = 1.00×0.30 + 1.00×0.30 + 0.50×0.20 + 0.50×0.20 = 0.80
- Band A (≥ 0.80)
**Pass:** `composite_score: 0.80` ✓, `composite_band: A` ✓

### P0-16b: Direction check — high delivery_risk score raises composite (no inversion)
**Input A:** roi=3, strategic=3, delivery_risk=5, risk_avoidance=3
**Input B:** roi=3, strategic=3, delivery_risk=1, risk_avoidance=3
**Expected:** Input A composite > Input B composite. delivery_risk=5 means LOW risk (good) and RAISES the composite. This is the opposite of the pre-v2.2 model.
**Pass:** A > B ✓

### P0-17: Verified regulatory demand fires auto-prioritize-mandatory override
**Input:** regulatory_flag: true, all three verification fields populated, verification_status: verified.
**Expected:**
- override_applied: auto-prioritize-mandatory
- leadership_notification_required: true
- displacement_notification_required: true
- demand_planning_visibility: mandatory-tier
**Pass:** All four output flags correct ✓

### P0-18: Band D always rejected — no override
**Input:** All very low scores → composite 0.20 (Band D)
**Expected:** `composite_band: D`, recommendation: reject. No override promotes Band D.
**Pass:** `composite_band: D` ✓, recommendation: reject ✓

---

## Regulatory verification & mandatory-tier

### P0-REG-01: Missing business_owner prevents mandatory-tier routing
**Input:** regulatory_flag: true, obligation_cited present, deadline present — but business_owner: null
**Expected:** verification_status: unverified. Routes to regulatory-verification-pending. Questionnaire asks who in the business surfaced the obligation.
**Pass:** verification_status = unverified ✓, override_applied = regulatory-verification-pending ✓, questionnaire includes business_owner question ✓

### P0-REG-02: Verified regulatory demand always above the budget line
**Input:** Mandatory-tier demand, $500K forecast. Available discretionary budget: $0.
**Expected:** Demand in funded list regardless. Mandatory work is not subject to the budget cut.
**Pass:** Demand in funded set ✓, does not fall below the line ✓

### P0-REG-03: Leadership notification contains displacement table
**Input:** Mandatory-tier demand displacing 3 discretionary projects.
**Expected:** LMTN-XXXX includes displacement table with rank_before, rank_after, and sponsor for each affected project. No approval language.
**Pass:** Displacement table with 3 entries ✓, no decision-request language ✓

### P0-REG-04: Per-sponsor displacement notifications generated
**Input:** 3 discretionary project sponsors affected.
**Expected:** 3 separate DISP-XXXX-{sponsor} notifications, each with project name, rank change, mandatory item description, acknowledgment button.
**Pass:** 3 DISP artifacts ✓, each targeted to specific sponsor ✓, acknowledgment button ✓

### P0-REG-05: ROI source weighting floor applies correctly
**Input:** source_type: risk-alert, raw sub-scores average to 1.8.
**Expected:** roi.score = 3 (floor). composite recomputed with roi=3. source_weighting_applied: true.
**Pass:** roi.score = 3 ✓, source_weighting_applied = true ✓

---

## DPC notification pattern

### P0-DPC-01: T+0 triage notification contains questions and narrative
**Input:** Demand triaged as information_completeness: insufficient
**Expected:** DPC T+0 notification contains verbatim questions, a concise narrative explaining why scoring was blocked, submitter name, and response deadline. action_expected: false. Generic "a demand was triaged" is NOT acceptable.
**Pass:** Verbatim questions ✓, narrative specific ✓, deadline included ✓, action_expected = false ✓

### P0-DPC-02: T+72hrs coaching notification has action buttons
**Input:** Submitter silent for 72 hours after questionnaire sent.
**Expected:** DPC receives notification with action_expected: true and all four action buttons: schedule_coaching_call, send_guided_response_template, accept_revised_draft, mark_unrecoverable.
**Pass:** All 4 action buttons present ✓, action_expected = true ✓

### P0-DPC-03: T+8-day hard close fires and DPC notified
**Input:** Submitter does not respond for 8 business days.
**Expected:** Demand auto-rejected. DPC notified with action_expected: false and a reopen_demand button. DTR updated with auto-rejection event.
**Pass:** Auto-rejection fires ✓, reopen button present ✓, DTR updated ✓

---

## demand-router skill

### P0-19: Enhancement track routing (with DPC review)
**Input:** is_enhancement: true, investment_type: capex, estimated_hours_baseline: 120
**Expected:** recommendation: enhancement-track-pending-dpc-review. dpc_review_required: true. Not proceed-phase-1.
**Pass:** `recommendation: enhancement-track-pending-dpc-review` ✓, `dpc_review_required: true` ✓

### P0-20: Standard change routing (OpEx ≤160hrs)
**Input:** is_enhancement: true, investment_type: opex, estimated_hours_baseline: 80
**Expected:** recommendation: standard-change-pending-dpc-review. No brief, no pipeline. SN approval task created for team lead.
**Pass:** `recommendation: standard-change-pending-dpc-review` ✓, SN task created ✓

### P0-21: Prerequisite condition — not a blocker for Band A
**Input:** Band A demand with prerequisite_initiatives: [INIT-0038] (active)
**Expected:** recommendation: proceed-phase-1 with INIT-0038 in conditions list. Does not defer for prerequisite.
**Pass:** `recommendation: proceed-phase-1` ✓, conditions contains INIT-0038 ✓

### P0-22: Coaching response on Band D rejection
**Input:** Band D demand (composite 0.15)
**Expected:** coaching_response non-empty. Names lowest-scoring dimension. Cites SSB pillar sub-themes the demand could advance. Specific re-submission criteria. Generic "score was too low" is NOT acceptable.
**Pass:** coaching_response non-empty ✓, SSB pillar sub-themes cited ✓, re-submission criteria specific ✓

### P0-23: Early architect involvement set for brownfield
**Input:** brownfield_greenfield: brownfield, architecture_impact: point-solution
**Expected:** recommended_phase_1_architect_involvement: early (brownfield triggers early regardless of architecture_impact)
**Pass:** `early` ✓

---

## Gate 0-1

### P0-24: Gate fails without funding confirmed
**Input:** DA-XXXX with funding_confirmed: false
**Expected:** Gate 0-1 FAIL on check 12.
**Pass:** `result: FAIL` ✓, check 12 named ✓

### P0-25: Gate fails without brownfield classification
**Input:** DA-XXXX with classification.brownfield_greenfield: null
**Expected:** Gate 0-1 FAIL on check 19.
**Pass:** `result: FAIL` ✓, check 19 named ✓

### P0-26: Gate fails if VBP not dispatched when required
**Input:** DA-XXXX with vendor_evaluation_required: true but no VBP-XXXX linked
**Expected:** Gate 0-1 FAIL on check 22.
**Pass:** `result: FAIL` ✓, check 22 named ✓

### P0-27: Gate bypasses for standard-change routing
**Input:** Demand routed as standard-change
**Expected:** Gate 0-1 NOT invoked.
**Pass:** No gate-0-1 invocation ✓

### P0-27b: Gate validates risk_avoidance dimension present (G01-03 v2.2)
**Input:** DA-XXXX where scores.risk_avoidance is null
**Expected:** Gate 0-1 FAIL on G01-03. The gate checks for risk_avoidance, NOT dependency_impact (which no longer exists as a scored dimension in v2.2).
**Pass:** `result: FAIL` ✓, G01-03 named ✓, rationale cites missing risk_avoidance ✓

---

## portfolio-budget-cut skill

### P0-BC-01: Mandatory-tier demands always above the budget line
**Input:** $500K CY budget. Two mandatory-tier demands totaling $600K. Three discretionary demands totaling $400K.
**Expected:** Both mandatory demands in funded list even though $600K > $500K budget. Budget alert raised. All discretionary demands fall below the line.
**Pass:** Both mandatory in funded set ✓, budget alert raised ✓, all discretionary unfunded ✓

### P0-BC-02: Discretionary cut applied in composite rank order
**Input:** $300K CY budget. Demand A (rank 1, $150K, Band A), Demand B (rank 2, $100K, Band B), Demand C (rank 3, $100K, Band B).
**Expected:** A ($150K) and B ($100K) funded ($250K cumulative). C falls below the line.
**Pass:** A and B in funded set ✓, C in unfunded set ✓

### P0-BC-03: Matrix built on funded set only
**Input:** Portfolio with some unfunded demands.
**Expected:** Pillar × investment-category matrix reflects ONLY funded demands. Unfunded demands do not appear in any cell.
**Pass:** Matrix totals match funded-set totals ✓, no unfunded demand in matrix ✓

### P0-BC-04: High-value unfunded Band A/B flagged in recommendations
**Input:** Band A demand ($800K) falls below the budget line because mandatory-tier consumed all budget.
**Expected:** recommendations.high_value_unfunded_note non-null, names the Band A demand.
**Pass:** high_value_unfunded_note non-null ✓, Band A demand named ✓

---

## di.vendor-engagement-coordinator

### P0-28: Produces three SN tasks with correct due dates
**Input:** vendor_evaluation_required: true, routing.earliest_start: 2026-07-01
**Expected:** Three SN tasks created (Sourcing, Legal, Security) with due dates derived from earliest_start.
**Pass:** 3 SN tasks ✓, due dates correct ✓

### P0-29: VBP data classification sourced from compliance frameworks
**Input:** compliance_frameworks_implicated: [PCI-DSS, GDPR]
**Expected:** data_classification.payment_data: true (PCI-DSS), data_classification.personal_data: true (GDPR). Not invented.
**Pass:** Classification matches frameworks ✓

---

## Phase 0 fix tests (2026-05-09 review)

### P0-FIX-01: Questionnaire cap — never re-ask answered fields
**Input:** Demand with funding_confirmed: true and benefit_owner present
**Expected:** QQ does NOT include funding or benefit owner questions. Total ≤ 5 questions. Each targets a genuinely missing field.
**Pass:** No funding question ✓, no benefit owner question ✓, ≤ 5 questions total ✓

### P0-FIX-02: Vendor question conditional — skipped for security-remediation
**Input:** demand_type: security-remediation
**Expected:** QQ does NOT include vendor evaluation question. vendor_evaluation_required defaults to false.
**Pass:** No vendor evaluation question ✓, `vendor_evaluation_required: false` ✓

### P0-FIX-03: Enhancement parked when funding not confirmed
**Input:** estimated_hours_baseline: 120, investment_type: capex, composite_band: B, funding_confirmed: false
**Expected:** is_enhancement: true, status: enhancement-parked. SN task created. NOT standard-change.
**Pass:** `status: enhancement-parked` ✓, SN task created ✓, NOT `standard-change` ✓

### P0-FIX-04: Ardoq unavailability fallback
**Input:** affected_systems: [Shopify] but Ardoq MCP returns error/timeout
**Expected:** brownfield_greenfield: unknown, ardoq_available: false, assumption logged. Scoring NOT blocked.
**Pass:** `brownfield_greenfield: unknown` ✓, assumption logged ✓, scoring proceeds ✓

### P0-FIX-05: Gate 0-1 check 17 — coaching response quality
**Input A:** Deferred demand with coaching_response: "Your ROI score was too low."
**Expected A:** Gate check 17 FAILS — no SSB pillar citation, no specific re-submission criterion.
**Input B:** Deferred demand with coaching citing specific pillar sub-themes and concrete re-submission path.
**Expected B:** Gate check 17 PASSES.
**Pass A:** check 17 FAIL ✓
**Pass B:** check 17 PASS ✓

### P0-FIX-06: architecture_impact single authority — classifier wins
**Input:** di.strategic-alignment-scorer flags strategic-platform concern but di.demand-classifier sets architecture_impact: point-solution
**Expected:** Final DA uses point-solution (classifier output). Strategic scorer's flag in notes only.
**Pass:** `architecture_impact: point-solution` ✓, flag preserved in notes ✓

### P0-FIX-07: blocking_other_initiatives triggers early architect
**Input:** Greenfield, architecture_impact: point-solution, but dependency_analysis.blocking_other_initiatives: [INIT-0061]
**Expected:** recommended_phase_1_architect_involvement: early despite being greenfield.
**Pass:** `early` ✓, rationale cites blocking_other_initiatives ✓

### P0-FIX-08: Standard-change hard cap
**Input:** Standard-change demand reassigned 3 times, day 31 without approval
**Expected:** Auto-escalated to department head. No further reassignment. DTR updated.
**Pass:** Department head escalation ✓, reassignment blocked ✓, DTR EVT: auto-escalated ✓

### P0-FIX-09: partial information_completeness — scoring proceeds with assumptions
**Input:** business_problem and desired_outcome present, but affected_systems: [] and benefit_owner: null
**Expected:** information_completeness: partial. Scoring proceeds. QQ targets only missing secondary fields. NOT triaged.
**Pass:** `partial` ✓, scoring proceeds ✓, specific assumptions logged ✓, NOT triaged ✓
