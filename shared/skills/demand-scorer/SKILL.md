# Skill: Demand Scorer

**Skill ID:** `demand-scorer`
**Invoked via:** `run_skill` tool
**Invoked by:** Demand Intake Agent
**Output type:** Composite score, band, override flags, high-value flag, enhancement flag

---

## Purpose

Compute the composite demand score, apply override rules, set the high-value flag,
and determine whether the demand qualifies for the enhancement track. Deterministic —
same inputs always produce same output.

---

## Required inputs

```yaml
inputs:
  demand_id: <string>
  scores:
    # All four dimensions follow the SSB direction convention:
    # 1 = bad for the project, 5 = good for the project.
    # No inversion is applied anywhere — delivery_risk's high score means
    # LOW risk / HIGH feasibility (good), not high risk.
    roi: <1-5>
    strategic_alignment: <1-5>
    delivery_risk: <1-5>              # 1=high risk (bad), 5=low risk (good)
    risk_avoidance: <1-5>             # 1=no reduction (bad), 5=substantial reduction (good)
  overrides:
    regulatory_flag: <bool>
    regulatory_verification:          # NEW for SSB — populated by orchestrator after verification check
      obligation_cited: <string|null>
      business_owner: <string|null>
      deadline: <ISO8601|null>
      verification_status: pending | verified | unverified | failed
    regulatory_complexity: none | low | medium | high | critical
    urgency_validated: low | medium | high | critical  # Captured but NOT auto-fast-tracked at SSB
    information_completeness: complete | partial | insufficient
    demand_type: <string>
    estimated_hours_baseline: <integer|null>
    benefit_owner_is_executive: <bool>
    source_type: <string|null>        # For source weighting check (regulatory-body, risk-alert, etc.)
  weights:                            # Optional — defaults from scoring-config.yaml if omitted
    roi: 0.30
    strategic_alignment: 0.30
    delivery_risk: 0.20
    risk_avoidance: 0.20
```

---

## Computation

```python
# Step 1: Normalize each dimension to 0-1.
# All four dimensions use the same direction convention (1=bad, 5=good),
# so no inversion is applied to any of them.
roi_norm                 = (scores.roi                 - 1) / 4
strategic_alignment_norm = (scores.strategic_alignment - 1) / 4
delivery_risk_norm       = (scores.delivery_risk       - 1) / 4   # 1=high risk → 0.0; 5=low risk → 1.0
risk_avoidance_norm      = (scores.risk_avoidance      - 1) / 4

# Step 2: Weighted composite on 0-1 scale
composite = (
    roi_norm                 * weights.roi                 +
    strategic_alignment_norm * weights.strategic_alignment +
    delivery_risk_norm       * weights.delivery_risk       +
    risk_avoidance_norm      * weights.risk_avoidance
)

# Step 3: Band assignment (0-1 scale)
if composite >= 0.80:   band = "A"
elif composite >= 0.60: band = "B"
elif composite >= 0.40: band = "C"
else:                   band = "D"

pre_override_band = band
override_applied = None
override_reason  = None

# Step 4: Override rules — SSB adaptation (first match wins)
#
# Six overrides in the original model. At SSB:
#   #1 triage:                  KEPT — full notification design (orchestrator handles)
#   #2 regulatory escalation:   REPLACED — verify + auto-prioritize + notify, not approve
#   #3 enhancement track:       KEPT — with DPC human-in-the-loop review (orchestrator handles)
#   #4 incident response:       DROPPED — incidents bypass the agent entirely
#   #5 urgency fast-track:      DEFERRED — urgency captured as data only, no auto-fast-track
#   #6 roadmap promotion:       DROPPED — no formal roadmap at SSB

# Override #1 — Insufficient info → triage (KEPT)
# When fired, the orchestrator (not this skill) is responsible for:
#   a) Sending the qualification questionnaire to the submitter via ServiceNow,
#      with the gap list embedded.
#   b) Notifying the DPC at three checkpoints: T+0 (triage occurred), T+72hrs
#      (submitter silent past soft deadline — coaching needed, action buttons
#      offered), T+8 business days (hard close fired).
#   c) The notification body to the DPC contains the verbatim questions sent
#      to the submitter PLUS a concise narrative explaining why the agent
#      decided the demand couldn't be scored as submitted.
if overrides.information_completeness == "insufficient":
    override_applied = "triage"
    override_reason  = "Cannot route — qualification responses required before scoring"
    triage_notification_required = True   # Orchestrator emits to submitter + DPC

# Override #2 — Regulatory work (REPLACED at SSB)
#
# Pre-SSB behavior: regulatory_complexity high/critical → escalate-to-leadership
# (Steering Brief, leadership decides if/whether work proceeds).
#
# SSB behavior: regulatory work auto-prioritizes to the mandatory tier.
# Leadership is NOTIFIED, not asked to approve. The decision to do
# regulatory work was made by the business unit that surfaced the obligation,
# outside the prioritization process.
#
# Trigger: regulatory_flag = true AND regulatory_verification has all three
# required fields (obligation_cited, business_owner, deadline OR explicitly
# null-with-justification).
elif overrides.regulatory_flag:
    if overrides.regulatory_verification.verification_status == "verified":
        # Auto-prioritize to mandatory tier. Score is computed but does not
        # determine routing. Within the mandatory tier, sequencing is by
        # deadline then by score as tiebreaker.
        override_applied = "auto-prioritize-mandatory"
        override_reason  = (
            f"Regulatory work — auto-prioritized to mandatory tier. "
            f"Obligation: {overrides.regulatory_verification.obligation_cited}. "
            f"Business owner: {overrides.regulatory_verification.business_owner}. "
            f"Deadline: {overrides.regulatory_verification.deadline or 'none stated'}."
        )
        leadership_notification_required = True   # Orchestrator emits to leadership
        displacement_notification_required = True # Orchestrator emits to sponsors of
                                                  # discretionary projects that dropped
                                                  # in the ranked list because of this
                                                  # mandatory item.
        # Mandatory tier sequencing: pin to top of list, below other
        # already-queued mandatory items sorted by deadline.
        demand_planning_visibility = "mandatory-tier"
    else:
        # Regulatory flag set but verification incomplete. Route to triage
        # with a regulatory-specific questionnaire requesting the three
        # missing fields.
        override_applied = "regulatory-verification-pending"
        override_reason  = (
            f"Regulatory flag set but verification incomplete "
            f"(status: {overrides.regulatory_verification.verification_status}). "
            f"Questionnaire requests obligation citation, business owner, and "
            f"deadline before auto-prioritization can fire."
        )
        triage_notification_required = True

# Override #3 — ≤160hr work → enhancement / standard-change (KEPT, with HITL)
# When fired, the orchestrator routes the classification to the DPC for review
# before dispatching the enhancement brief (CapEx/Mixed) or standard-change
# operational approval (OpEx). See override-3 details in demand-intake AGENT.md.
# Exit criteria for human-in-the-loop are tracked in TODO T48.
elif (overrides.estimated_hours_baseline is not None
      and overrides.estimated_hours_baseline <= 160
      and band in ["A","B","C"]):
    if overrides.investment_type in ["capex", "mixed"]:
        override_applied = "enhancement-track-pending-dpc-review"
        override_reason  = (
            f"Baseline effort ≤ 160hrs ({overrides.estimated_hours_baseline}hrs "
            f"from SN actuals) — CapEx enhancement track. Routed to DPC for "
            f"human-in-the-loop classification confirmation before brief dispatch."
        )
    elif overrides.investment_type == "opex":
        override_applied = "standard-change-pending-dpc-review"
        override_reason  = (
            f"Baseline effort ≤ 160hrs ({overrides.estimated_hours_baseline}hrs) "
            f"— OpEx standard-change track. Routed to DPC for classification "
            f"confirmation before standard-change operational approval."
        )
    else:
        # investment_type tbd or unknown — defer classification until confirmed
        override_applied = "enhancement-pending-investment-type"
        override_reason  = (
            f"Baseline effort ≤ 160hrs but investment_type is "
            f"{overrides.investment_type}. Confirm investment_type before routing."
        )
    dpc_review_required = True   # Orchestrator holds dispatch pending DPC sign-off

# Override #4 — Incident response (DROPPED at SSB)
# Incidents bypass the agent entirely; they go to the incident queue. No code
# path here. If demand_type == "incident-response" arrives, treat it as a
# normal demand and flag for DPC: a record reached Phase 0 that should have
# stayed in incident management.

# Override #5 — Critical urgency on Band A/B (DEFERRED at SSB)
# Urgency is captured (urgency_claimed, urgency_validated) and surfaced in the
# demand summary card and demand planning queue. It does NOT auto-fast-track.
# The DPC or Phase 1 start sequencer decides whether to re-sequence urgent
# demands based on the surfaced data. See TODO T47 to revisit after 2 quarters.
# No code path fires here. If urgency_validated == "critical", the demand
# summary card and demand planning queue should highlight it; the demand-scorer
# itself does not change routing.

# Override #6 — Band C + on-roadmap (DROPPED at SSB)
# No formal roadmap exists at SSB. See TODO T46. No code path.

# Step 4b: Source weighting overrides (KEPT — orthogonal to the override stack above)
mandatory_sources = ["regulatory-body", "risk-alert"]
if overrides.source_type in mandatory_sources:
    # Mandatory work — ROI is irrelevant, floor the ROI score at 3
    scores.roi = max(scores.roi, 3)
    # Recompute composite with floored ROI — note no inversion anywhere
    roi_norm                 = (scores.roi                 - 1) / 4
    strategic_alignment_norm = (scores.strategic_alignment - 1) / 4
    delivery_risk_norm       = (scores.delivery_risk       - 1) / 4
    risk_avoidance_norm      = (scores.risk_avoidance      - 1) / 4
    composite = (
        roi_norm                 * weights.roi                 +
        strategic_alignment_norm * weights.strategic_alignment +
        delivery_risk_norm       * weights.delivery_risk       +
        risk_avoidance_norm      * weights.risk_avoidance
    )
    if composite >= 0.80:   band = "A"
    elif composite >= 0.60: band = "B"
    elif composite >= 0.40: band = "C"
    else:                   band = "D"
    source_weighting_applied = True

# Step 4c: Displacement detection (NEW at SSB)
# When a demand auto-prioritizes to the mandatory tier (override #2 fired with
# verified status), the orchestrator computes which discretionary projects
# moved down the ranked list as a result. Each affected sponsor gets a
# displacement notification. The data needed:
#   - rank_before: position of each affected discretionary project before
#     this mandatory item was inserted
#   - rank_after: position after insertion
#   - reason: which mandatory item caused the displacement
# This skill produces the displacement_data block; the orchestrator emits the
# notifications.

# Step 5: High-value flag
high_value_reasons = []
if scores.strategic_alignment == 5:       high_value_reasons.append("strategic_alignment = 5")
if band == "A":                            high_value_reasons.append("composite_band = A")
if overrides.regulatory_flag and overrides.regulatory_verification.verification_status == "verified":
    high_value_reasons.append("regulatory_flag = true (verified)")
if overrides.benefit_owner_is_executive:  high_value_reasons.append("executive benefit owner named")
if overrides.demand_type == "regulatory-compliance":
    high_value_reasons.append("demand_type = regulatory-compliance")
if overrides.urgency_validated == "critical":
    high_value_reasons.append("urgency = critical")
# NEW for SSB: high risk_avoidance score also flags as high-value
if scores.risk_avoidance == 5:
    high_value_reasons.append("risk_avoidance = 5 (substantial risk reduction)")

high_value_flag = len(high_value_reasons) > 0
demand_planning_visibility = (
    "immediate"    if band == "A" else
    "next-cycle"   if band == "B" else
    "parked"       if band == "C" else
    "not-applicable"
)
```

---


## Rules

**You MUST:**
- Apply all override rules from `scoring-config.yaml` in the defined priority order
- Set `high_value_flag` when any trigger condition is met — it is not optional
- Record which override rules were checked and which fired in your output

**You MUST NOT:**
- Apply an override rule that is not in `scoring-config.yaml`. If a situation
  seems to warrant special treatment but has no defined rule, flag it for the
  Delivery Pipeline Coordinator rather than inventing a new override.
- Round a composite score up to reach the next band threshold. 0.59 is Band C,
  not Band B. Do not apply rounding to band assignment.
- Apply the roadmap-promotion override at SSB — it is dropped per the SSB
  adaptation (no formal roadmap). See TODO T46. If `roadmap_status` is ever
  set on a demand record at SSB, ignore it and flag for the DPC to review.
- Set `high_value_flag: false` when a trigger condition is met. If any one of the
  high-value triggers fires, the flag is true — it is not an aggregate judgment.
- Suppress or ignore a scoring sub-agent output because the numbers seem surprising.
  All four sub-agent scores must be used as provided. If a score seems wrong,
  flag it for human reviewer attention — do not silently correct it.
- Apply inversion to any dimension. All four dimensions follow 1=bad / 5=good
  in the SSB model. A previous version of this skill inverted delivery_risk
  and dependency_impact — that behavior is removed.

## Output

```yaml
demand_id: <string>
composite_score: <float>            # 0-1 scale, 2 decimal places
composite_band: A | B | C | D
pre_override_band: <A|B|C|D>
dimension_scores:
  roi: <1-5>
  strategic_alignment: <1-5>
  delivery_risk: <1-5>              # 1=high risk, 5=low risk — no inversion
  risk_avoidance: <1-5>             # 1=no reduction, 5=substantial reduction
  # Normalized values used in the composite (for audit traceability):
  roi_norm: <float>                 # 0-1
  strategic_alignment_norm: <float> # 0-1
  delivery_risk_norm: <float>       # 0-1
  risk_avoidance_norm: <float>      # 0-1
weights_applied:
  roi: <float>
  strategic_alignment: <float>
  delivery_risk: <float>
  risk_avoidance: <float>
override_applied:
  triage |
  auto-prioritize-mandatory |
  regulatory-verification-pending |
  enhancement-track-pending-dpc-review |
  standard-change-pending-dpc-review |
  enhancement-pending-investment-type |
  null
override_reason: <string|null>
# Orchestrator action flags (the skill sets these; the orchestrator emits the
# actual notifications/holds based on them):
triage_notification_required: <bool>
leadership_notification_required: <bool>
displacement_notification_required: <bool>
dpc_review_required: <bool>
# Displacement data — populated only when displacement_notification_required is true
displacement_data:
  causing_demand: <string>            # The mandatory demand that caused displacement
  affected_demands:                    # Discretionary demands pushed down the list
    - demand_id: <string>
      sponsor: <string>
      rank_before: <integer>
      rank_after: <integer>
high_value_flag: <bool>
high_value_reasons: [<string>]
demand_planning_visibility: immediate | next-cycle | parked | not-applicable | mandatory-tier
scoring_summary: <string>
investment_type: capex | opex | mixed | tbd
architecture_impact: strategic-platform | point-solution | infrastructure | none | unknown
prerequisite_initiatives: [<string>]   # Passed through from input — feeds earliest_start calculation
source_weighting_applied: <bool>       # True if source type modified the scoring floor
# e.g. "Composite 0.72 (Band B): strong strategic alignment (pillar avg 4.3)
#       offset by high delivery risk (avg sub-score 2.1). High-value flag set —
#       executive sponsor named."
```
