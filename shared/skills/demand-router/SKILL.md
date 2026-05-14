# Skill: Demand Router

**Skill ID:** `demand-router`
**Invoked via:** `run_skill` tool
**Invoked by:** Demand Intake Agent (after demand-scorer)
**Output type:** Routing recommendation with rationale, timing, and next action

---

## Purpose

Apply routing logic to a scored demand and produce a structured routing recommendation
with an earliest-start date and plain-language rationale for the submitter. Deterministic —
no judgment calls. Judgment was applied by scoring sub-agents.

---

## Required inputs

```yaml
inputs:
  demand_id: <string>
  composite_band: A | B | C | D
  composite_score: <float>
  override_applied: <string|null>
  pipeline_track: project | lightweight | fast-track | parking-lot | enhancement
  demand_type: <string>
  urgency_validated: low | medium | high | critical
  information_completeness: complete | partial | insufficient
  estimated_hours_baseline: <integer|null>
  is_enhancement: <bool>
  conditions_from_assessment: [<string>]
  funding_confirmed: <bool>
  benefit_owner_confirmed: <bool>
  investment_type: capex | opex | mixed | tbd
  architecture_impact: strategic-platform | point-solution | infrastructure | none | unknown
  prerequisite_initiatives: [<string>]    # INIT-XXXX that must complete before this can start
  split_recommended: <bool>
  split_components: [<string>]
  source_type: <string>
  brownfield_greenfield: brownfield | greenfield | mixed | unknown
  current_state_documentation_required: <bool|null>
  vendor_evaluation_required: <bool>
  active_pipeline:                        # From initiative registry + ServiceNow actuals
    initiatives_in_flight: <integer>
    phases_at_capacity: [<integer>]
    earliest_phase_1_slot: <string|null>    # e.g. "June 2026" from actuals-based capacity model
    earliest_elaboration_slot: <string|null>
```

---

## Routing rules (priority order — first match wins)

```
Rule 1 — Information insufficient:
  IF information_completeness = insufficient
  → recommendation: triage
    next_action.actor: submitter
    message: "Cannot route — qualification responses required. ServiceNow task [ID] pending."
    sla: 5 business days from triage notification
    stall_action: >
      Day 3: automated reminder.
      Day 5: demand auto-closed (status: triage-expired). DTR updated.
      Output to submitter: "Demand [DEM-XXXX] closed — required information not provided
      within 5 business days. Re-submit with complete information to restart assessment."

Rule 2 — Regulatory work (auto-prioritize, SSB):
  IF override_applied = auto-prioritize-mandatory
  → recommendation: mandatory-tier
    pipeline_track: project              # Mandatory work still uses the project pipeline
                                         # for delivery — only routing/sequencing differs
    next_action.actor: delivery-pipeline-coordinator
    message: >
      "Validated regulatory work — auto-prioritized to the mandatory tier above all
      discretionary work. Sequencing is by deadline (with composite score as tiebreaker).
      Leadership has been notified (LMTN-XXXX). Sponsors of discretionary projects affected
      by this prioritization have also been notified (DISP-XXXX-*). No leadership approval
      gate — the decision to do this work was made by the business unit that surfaced the
      regulatory obligation."
    demand_planning_visibility: mandatory-tier

Rule 2a — Regulatory work pending verification:
  IF override_applied = regulatory-verification-pending
  → recommendation: triage
    next_action.actor: submitter
    message: >
      "Regulatory flag is set but verification fields are incomplete. ServiceNow
      questionnaire requests the obligation citation, named business owner, and deadline
      before the demand can be auto-prioritized to the mandatory tier."
    sla: 3 business days from notification

Rule 2b — Leadership escalation (RARE AT SSB):
  IF override_applied = escalate-to-leadership
  → recommendation: escalate-to-leadership
    next_action.actor: leadership-team
    message: >
      "A leadership decision is required before this demand can proceed. A steering brief
      (STEER-XXXX) has been prepared. NOTE: at SSB, regulatory work does NOT use this
      path — it routes to mandatory-tier instead. This recommendation should only fire
      for genuinely non-regulatory strategic-priority conflicts."

Rule 3a — CapEx Enhancement (≤160hrs, CapEx) → direct to delivery team:
  IF is_enhancement = true
    AND estimated_hours_baseline ≤ 160
    AND investment_type IN {capex, mixed}
  → recommendation: enhancement-track
    pipeline_track: enhancement
    next_action.actor: delivery-pipeline-coordinator
    message: "Validated as CapEx enhancement (≤160hrs). Enhancement brief produced and routed to delivery team."
    note: "No Phase 1-4 pipeline. No handoff documents. Delivery team works from enhancement brief directly."

    # Parked variant — fires when enhancement-track but funding or benefit owner not confirmed
    # Condition: recommendation = enhancement-track AND (funding_confirmed = false OR benefit_owner_confirmed = false)
    enhancement-parked:
      pipeline_track: enhancement
      status: enhancement-parked
      next_action.actor: delivery-pipeline-coordinator
      message: |
        "Your demand [DEM-XXXX] has been classified as a CapEx enhancement (≤160hrs,
        Band [X], score [N]). An enhancement brief is ready but is on hold pending:
        [list unconfirmed conditions — e.g. 'CapEx budget source confirmation' and/or
        'named benefit owner']. Please respond to ServiceNow task [task ID] within
        5 business days to release it. Once confirmed, the brief goes directly to
        the delivery team — no further approvals are needed."
      note: >
        Brief is produced but NOT dispatched. Held until blocking conditions are
        resolved. Do not use the standard enhancement-track message — it implies
        the brief has already been routed when it has not.
    conditions: ["Funding source confirmed before dispatch", "Benefit owner confirmed before dispatch"]

Rule 3b — OpEx Standard Change (≤160hrs, OpEx) → operational approval, no pipeline:
  IF is_enhancement = true
    AND estimated_hours_baseline ≤ 160
    AND investment_type = opex
  → recommendation: standard-change
    pipeline_track: standard-change
    next_action.actor: delivery-pipeline-coordinator
    message: "Validated as OpEx standard change (≤160hrs maintenance/operational work). Routed for operational approval — no architecture pipeline required."
    note: "OpEx work under 160hrs does not require architecture pipeline or enhancement brief. Standard operational change approval applies. No CapEx budget required."
    conditions: ["Operational approval from team lead or department head", "No new architecture components introduced"]

Rule 4 — Incident response fast-track:
  IF demand_type = incident-response
  → recommendation: proceed-phase-1
    pipeline_track: fast-track
    earliest_start: "Immediate"
    conditions: ["Phase 1 condensed to 48hr cycle"]

Rule 5 — Band A or B, critical urgency:
  IF composite_band in [A, B] AND urgency_validated = critical
  → recommendation: proceed-phase-1
    pipeline_track: fast-track
    earliest_start: earliest_phase_1_slot OR "Immediate"

Rule 5b — Prerequisite not met:
  IF prerequisite_initiatives is non-empty AND any prerequisite initiative status ∉ {handoff-complete, canceled}
  → recommendation: defer
    deferral_horizon: "Until prerequisite initiative(s) complete: [INIT-XXXX]"
    re_submission_criteria: "Re-submit when [INIT-XXXX] reaches handoff-complete status"
    note: "Does not override Band A/B proceed — adds a condition instead"
    # For Band A/B: set recommendation = proceed-phase-1 but add prerequisite to conditions list
    # For Band C/D: defer/reject as normal, note prerequisite in rationale

Rule 5c — Split recommended:
  IF split_recommended = true
  → Add to conditions: "Demand contains separable scope. Recommend splitting into [N] sub-demands before Phase 1: [split_components]. Each sub-demand should be submitted separately for independent scoring."
    note: "Does not block routing — split is a recommendation, not a gate. Submitter decides."

Rule 6 — Band A or B, standard:
  IF composite_band in [A, B]
  → recommendation: proceed-phase-1
    pipeline_track: as classified
    earliest_start: earliest_phase_1_slot OR "Next available slot"
    conditions: funding_confirmed = false → add "Funding source must be confirmed before Phase 1 starts"
    conditions: benefit_owner_confirmed = false → add "Named benefit owner required before Phase 1 starts"
    conditions: current_state_documentation_required = true → add "Current state architecture documentation required in Phase 1 before requirements are finalised"
    conditions: vendor_evaluation_required = true → add "Vendor/SaaS shortlisting required in Phase 1 before requirements specification is finalised"

Rule 7 — Band C, capacity available:
  IF composite_band = C AND initiatives_in_flight < capacity_threshold
  → recommendation: defer
    deferral_horizon: "Next quarterly planning cycle"
    re_submission_criteria: "Provide quantified business value evidence and confirmed funding"

Rule 8 — Band C, at capacity:
  IF composite_band = C
  → recommendation: defer
    deferral_horizon: "Next quarterly planning cycle"

Rule 9 — Band D:
  → recommendation: reject
    rejection_reason: "Composite score [X] (Band D) — demand does not meet minimum threshold"
    re_submission_criteria: "Material change to business value, strategic alignment, or regulatory context required"
```

---

## Phase 1 architect involvement derivation

After the routing rule fires, derive `recommended_phase_1_architect_involvement`:

```
IF pipeline_track ∈ {enhancement, standard-change, lightweight} OR recommendation ≠ proceed-phase-1
  → recommended_phase_1_architect_involvement: none

ELSE IF architecture_impact = strategic-platform
  OR brownfield_greenfield ∈ {brownfield, mixed}
  OR vendor_evaluation_required = true
  OR current_state_documentation_required = true
  OR blocking_other_initiatives is non-empty  # Cross-initiative conflict → architect needed early
  → recommended_phase_1_architect_involvement: early
  # DPC assigns architect to Phase 1 as Consulted from day 1.
  # Architect contributes: current state architecture (brownfield),
  # high-level solution options, vendor shortlist (if required),
  # architectural feasibility check before requirements specification sign-off.

ELSE
  → recommended_phase_1_architect_involvement: standard
  # DPC briefs architect at end of Phase 1 for awareness before Phase 2.
```

---


## Rules

**You MUST:**
- Produce a `submitter_message` for every routing outcome — it is never optional
- State `earliest_start` from the estimator's timeline data — never invent a date
- Adjust `earliest_start` forward past any `change_freeze_windows` in scoring-config.yaml that would block deployment. If `earliest_start` falls inside a hard freeze window, advance it to the window end date + 7 days and add a condition: "Adjusted past [window name] freeze window ([dates])"
- Include at least one concrete, specific condition when recommending `proceed-phase-1`
- Produce a coaching response for every `defer` and `reject` outcome containing:
  a specific objective and key result ID or principle reference, and a concrete
  re-submission criterion (not "improve your score")

**You MUST NOT:**
- Treat `defer` and `reject` as interchangeable. Defer means "come back when conditions
  change." Reject means "this does not meet the threshold." The coaching response,
  re-submission path, and submitter message are different for each.
- Route a demand to `proceed-phase-1` when `composite_band = D`. Band D demands are
  rejected. If you believe the band is wrong, flag it — do not route around it.
- Produce a coaching response that only says a score was low without naming what
  specifically the submitter should change. "Your return on investment score was 2"
  is not a coaching response. "Your return on investment score was 2 because the
  benefit claim has no audited basis. To re-submit: provide an audited financial
  report quantifying the benefit, and link to objective and key result OKR-2026-XX"
  is a coaching response.
- Set `earliest_start` to a date earlier than the estimator's `timeline_estimate.earliest_start`.
  You may round forward — never back.
- Send the submitter message before the routing decision is finalised. The message
  is produced last — after all conditions are set.
- Apply the escalate-to-leadership override for regulatory work at SSB. Regulatory
  work auto-prioritizes to the mandatory tier (Rule 2). Escalate-to-leadership is
  reserved for the rare case of a non-regulatory strategic-priority conflict that
  genuinely needs leadership decision-making before proceeding.

## Output

```yaml
demand_id: <string>
recommendation: proceed-phase-1 | enhancement-track | standard-change | mandatory-tier |
                defer | reject | escalate-to-leadership | triage
recommendation_rationale: <string>     # Plain language — sent to submitter verbatim
recommended_pipeline_track: project | lightweight | fast-track | parking-lot | enhancement | standard-change | null
recommended_phase_1_lead: product-owner | null
recommended_phase_1_architect_involvement: early | standard | none
# early    — DPC assigns architect to Phase 1 from day 1 as Consulted
# standard — DPC briefs architect at Phase 1 close, before Gate 1-2
# none     — no architect involvement in Phase 1
conditions: [<string>]
earliest_start: <string|null>          # "June 2026 — Phase 2 slot available based on actuals"
escalation_reason: <string|null>
deferral_horizon: <string|null>
rejection_reason: <string|null>
re_submission_criteria: <string|null>
coaching_response: <string|null>
  sla_target:
    questionnaire_by: <ISO8601>
    scoring_by: <ISO8601>
    routing_by: <ISO8601>
  routing_rule_applied: <integer>
next_action:
  actor: delivery-pipeline-coordinator | submitter | leadership-team | delivery-team | human-reviewer
  action: <string>
  deadline: <ISO8601|null>

# Submitter communication — used verbatim in ServiceNow update
submitter_message: <string>
# Template per outcome:
# proceed-phase-1:      "Your demand [DEM-XXXX] has been approved for the architecture pipeline
#                        (Band [X], score [N]). Earliest Phase 1 start: [date]. Conditions: [list]."
# enhancement-track:    "Your demand [DEM-XXXX] has been classified as an enhancement (≤160hrs).
#                        An enhancement brief has been created and routed to [team]. No full pipeline required."
# defer:                "Your demand [DEM-XXXX] has been deferred to [horizon] (Band C, score [N]).
#                        To strengthen: [re_submission_criteria]."
# reject:               "Your demand [DEM-XXXX] cannot proceed (Band D, score [N]).
#                        To re-qualify: [re_submission_criteria]."
# escalate-to-leadership: "Your demand [DEM-XXXX] requires leadership decision before pipeline
#                         entry. Reason: [escalation_reason]. Agenda item being scheduled."
# triage:               "Your demand [DEM-XXXX] requires additional information before it can be
#                        scored. Please respond to the ServiceNow task [ID] within 72 hours."
```
