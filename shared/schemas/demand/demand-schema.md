# Demand schema

Defines artifact types, scoring model, and routing rules for Phase 0.

> **Field reference:** For plain-language explanations of every classification value,
> status code, and data element in this schema, see
> `shared/artifacts/demands/scoring-legend.md`. That document covers composite score
> bands, demand_type, pipeline_track, investment_type, architecture_impact,
> brownfield_greenfield, urgency, SLA fields, and all boolean flags.

## Primary Phase 0 output: Project or Enhancement

Every demand that clears scoring is classified as one of two things:

| Classification | Condition | What happens next |
|---|---|---|
| **CapEx Enhancement** | ≤160hrs validated AND investment_type ∈ {capex, mixed} AND band ≥ C | Enhancement brief → delivery team direct. No pipeline. CapEx budget approval required before dispatch. |
| **OpEx Standard Change** | ≤160hrs validated AND investment_type = opex AND band ≥ C | Standard operational change approval. No pipeline, no brief. Team lead or dept head approves. |
| **Project** | >160hrs validated OR enhancement not confirmed | Full 5-phase pipeline. Routes as proceed / defer / reject / escalate-to-leadership. |
| **Steering Brief** | escalate-to-leadership triggered | Leadership awareness document produced. Demand held pending leadership decision. |

This is the first and most important classification decision in Phase 0.

---

## Artifact types

```yaml
type: <enum>
  demand-record          # Raw intake — as submitted
  demand-assessment      # Scored, classified, routed (full pipeline demands)
  demand-track-record    # Permanent audit trail — never deleted
  enhancement-brief      # Lightweight brief for ≤160hr demands — no Phase 1-4
  demand-planning-entry       # High-value flag entry for demand planning register
  demand-split-recommendation # Produced when classifier detects bundled scope
  steering-brief              # Single-page leadership awareness doc for escalate-to-leadership demands
  vendor-briefing-pack        # VBP-XXXX — produced when vendor_evaluation_required; dispatches sourcing/legal/security tasks
  it-leader-notification      # ITN-XXXX — keeps domain IT leaders informed at key pipeline points
  phase-report                # PHSR-XXXX — phase completion report after every gate (IT leadership / DPC / EA)
  demand-summary-card         # DSC-XXXX — one-page plain-language summary (benefit owner / submitter); always produced at Phase 0 close; no scoring mechanics, no YAML, max 400 words
```

---

## Demand record schema

Created the moment a demand arrives — before qualification or scoring.

```yaml
id: DEM-<NNNN>
type: demand-record
status: received | qualifying | under-assessment | assessed | routed |
        deferred | rejected | escalated | enhancement-dispatched |
        triage-expired | qualification-expired | enhancement-parked |
        standard-change-approved | standard-change-rejected | gate-blocked |
        leadership-timeout-deferred | auto-rejected
# Note: 'idea' and 'idea-expired' are ServiceNow statuses, not pipeline statuses.
# The pipeline only receives records that are already in Demand status in ServiceNow.
version: <semver>
created_at: <ISO8601>
updated_at: <ISO8601>

source:
  type: business-stakeholder | it-team | regulatory-body | customer | vendor |
        automated-monitoring | risk-alert | executive | servicenow-idea | servicenow-demand
  submitted_by: <string>
  submitted_via: portal | email | slack | api | alert | meeting | servicenow
  submitted_at: <ISO8601>
  urgency_claimed: low | medium | high | critical
  servicenow_record_id: <string|null>       # The SN Demand record ID
  servicenow_idea_id: <string|null>          # The originating SN Idea record ID (if promoted from Idea)
  servicenow_category: <string|null>

intake_type: demand
# All records entering the pipeline are Demands — promoted from ServiceNow Ideas
# by the submitter's manager or DPC before Phase 0 starts.
# The originating Idea record is linked via servicenow_idea_id for traceability.

servicenow_idea_record:
  idea_id: <string|null>              # SN Idea record ID (if promoted from Idea)
  idea_submitted_at: <ISO8601|null>   # When the original Idea was submitted
  promoted_by: <string|null>          # Who promoted the Idea to a Demand
  promoted_at: <ISO8601|null>         # When the promotion happened

demand:
  title: <string>
  description: <string>
  business_problem: <string|null>
  desired_outcome: <string|null>
  # Sizing note: submitters provide the BUSINESS side (benefit, deadline, cost of inaction).
  # Submitters do NOT provide IT-side estimates (effort hours, delivery cost, TCO).
  # Phase 0 derives the IT delivery baseline from ServiceNow historicals (di.roi-analyst).
  # Phase 1/2 refine; delivery team owns the final estimate at handoff.
  desired_completion_date: <ISO8601|null>          # When the submitter wants this delivered
  cost_of_inaction_qualitative: <string|null>      # What happens if SSB does not act
  expected_benefit:
    # Submitter-provided benefit case. They know the business value side.
    type: revenue-uplift | cost-savings | cost-avoidance | risk-reduction | compliance | mixed | unknown
    # revenue-uplift  — net new revenue (e.g. new sales channel, new product)
    # cost-savings    — direct reduction of an existing cost (e.g. avoided deductions, reduced spend)
    # cost-avoidance  — prevented future cost increase (e.g. avoided EOL upgrade, avoided headcount add)
    # risk-reduction  — reduces probability or impact of a quantifiable risk (e.g. customer churn, account loss)
    # compliance      — required to maintain or achieve regulatory/contractual position
    # mixed           — multiple benefit types (describe in narrative)
    # unknown         — submitter cannot characterise — Phase 1 to confirm
    annual_value_usd_low: <float|null>             # Submitter's rough lower bound, if known. Plausibility-checked by ROI analyst.
    annual_value_usd_high: <float|null>            # Submitter's rough upper bound, if known.
    confidence: stated | estimated | rough-guess | unknown
    # stated      — backed by audited data (e.g. existing deduction reports, actual revenue per account)
    # estimated   — submitter has done their own analysis with reasonable basis
    # rough-guess — submitter has a feel for the magnitude but no analysis behind it
    # unknown     — submitter cannot put a number on it
    narrative: <string|null>                        # Free text — what the benefit is and why this magnitude
    basis: <string|null>                            # What evidence supports the figures (e.g. "audited 2025 deduction report")
  affected_systems: [<string>]            # Matched against Ardoq application records
  affected_business_units: [<string>]
  value_stream: order-delivery-experience | digital-commerce-operations | enterprise-content-experience | financial-visibility-cost-control | analytics-kpi-trust | enterprise-integration-data-sync | returns-exception-handling | it-operations-technical-debt | idea-to-execution-lifecycle | unknown
  regulatory_flag: <bool>
  regulatory_verification:
    # Required when regulatory_flag = true. Verified by the agent during qualification.
    # If any of the three named fields is missing, the demand is tagged
    # `regulatory_unverified` and the questionnaire requests them.
    obligation_cited: <string|null>          # Specific law, regulation, framework, or finding
                                             # (e.g. "SOX §404", "GDPR Art. 32", "Internal Audit Finding IA-2025-014")
    business_owner: <string|null>            # Person IN THE BUSINESS who surfaced the obligation
                                             # (not the IT submitter relaying it)
    deadline: <ISO8601|null>                 # External deadline if one exists; null = no hard date
    verification_status: pending | verified | unverified | failed
                                             # pending = not yet checked
                                             # verified = all three fields present and plausible
                                             # unverified = some fields missing; questionnaire pending
                                             # failed = checked and one or more fields could not be confirmed
  investment_type: capex | opex | mixed | tbd  # CapEx = new capability/asset; OpEx = maintenance/enhancement
  architecture_impact: strategic-platform | point-solution | infrastructure | none | unknown
  prerequisite_initiatives: [<string>]      # INIT-XXXX that must complete before this demand can start
  prerequisite_demands: [<string>]          # DEM-XXXX that must be routed first
  vendor_evaluation_required: <bool|null>   # True when solution options include SaaS/vendor evaluation
  vendor_evaluation_context: <string|null>  # Brief note on what type of vendor evaluation is needed
  funding_source: <string|null>           # Required before Phase 1 can start
  benefit_owner: <string|null>            # Named person accountable for post-go-live benefit
  attachments: [<string>]

qualification:
  # Sent to ServiceNow submitter — blocking step before scoring
  questionnaire_sent_at: <ISO8601|null>
  questionnaire_servicenow_task_id: <string|null>
  responses_received_at: <ISO8601|null>
  responses:
    business_outcome: <string|null>              # What specifically needs to happen?
    cost_of_inaction: <string|null>              # What happens if SSB does not act? (qualitative)
    affected_systems_confirmed: [<string>]
    compliance_drivers: <string|null>
    business_deadline_reason: <string|null>      # Why is desired_completion_date the deadline?
    benefit_type_confirmed: <string|null>         # Confirmed benefit type (matches expected_benefit.type)
    benefit_magnitude_confirmed: <string|null>    # E.g. "$300K-$500K/yr in cost savings, audited 2025 data"
    pre_mortem: <string|null>                    # Most likely reason this initiative fails?
    funding_confirmed: <bool|null>
    benefit_owner_confirmed: <string|null>
    # Submitter provides the BUSINESS side: benefit type, magnitude, deadline driver, cost of inaction.
    # Submitter is never asked for IT effort, delivery cost, or final TCO.
    # IT-side estimates are derived by di.roi-analyst from ServiceNow historicals.

automated_trigger:
  alert_id: <string|null>
  alert_source: <string|null>                    # e.g. "ServiceNow", "Azure Monitor", "Datadog"
  alert_severity: <string|null>
  alert_description: <string|null>

linked_initiative: <string|null>
linked_enhancement: <string|null>
```

---

## Demand assessment schema

Full assessment for standard pipeline demands. Enhancement-track produces an `enhancement-brief` instead.

```yaml
id: DA-<NNNN>
type: demand-assessment
demand_id: DEM-<NNNN>
status: draft | under-review | approved | rejected
assessed_by: demand-intake
assessed_at: <ISO8601>
reviewed_by: <string|null>
reviewed_at: <ISO8601|null>

scores:
  roi:
    score: <1-5>                                 # Dimension score = average of sub_scores
    confidence: high | medium | low
    rationale: <string>
    sub_scores:                                  # Hybrid pattern: agent drafts, human can override
      project_size_tshirt: <1-5>                 # 1=XXL, 5=Small/Enhancement
      budget_fit: <1-5>                          # 1=not in budget, 5=fully covered
      npv_score: <1-5>                           # 1=no/negative NPV, 5=substantially above investment
      roi_pct_score: <1-5>                       # 1=no/negative ROI, 5=>20%
      irr_score: <1-5>                           # 1=no/negative IRR, 5=>20%
      payback_period_score: <1-5>                # 1=no calc/>4yrs, 5=<1yr
      enterprise_reuse: <1-5>                    # 1=isolated use case, 5=high reuse potential
    sub_score_overrides: [<string>]              # Names of sub_scores changed by human reviewer
    quantified_benefit_usd:                      # Always USD
      low: <float|null>
      base: <float|null>
      high: <float|null>
    quantified_cost_usd:                         # Always USD
      low: <float|null>
      base: <float|null>
      high: <float|null>
    payback_period_months: <integer|null>
    actuals_references: [<string>]               # ServiceNow project IDs used for sizing
    comparable_initiatives: [<string>]           # INIT-XXXX or SN IDs of similar past projects

  strategic_alignment:
    score: <1-5>                                 # Dimension score = average of pillar_scores
                                                 # where the demand has meaningful alignment
    confidence: high | medium | low
    rationale: <string>
    pillar_scores:                               # 1-5 per SSB pillar (1=no alignment, 5=multiple sub-themes)
      omnichannel_focus: <1-5>
      unique_brand_platforms: <1-5>
      leading_quality_service: <1-5>
      it_strategy_alignment: <1-5>
    sub_theme_alignments: [<string>]             # Which specific sub-themes the demand advances
                                                 # (e.g. "omni_d2c_ecommerce", "reduce_technical_debt")
    sub_score_overrides: [<string>]              # Pillar scores changed by human reviewer
    aligned_okrs: [<string>]
    aligned_principles: [<string>]
    capability_impact: creates | enhances | duplicates | none
    value_stream: <string>
    portfolio_balance_flag: <bool>               # Demand tips portfolio out of strategic balance

  delivery_risk:
    score: <1-5>                                 # Dimension score = average of sub_scores
                                                 # 1=high risk / low feasibility (bad)
                                                 # 5=low risk / high feasibility (good)
                                                 # Same direction as the other 3 dimensions —
                                                 # NO inversion in the composite formula.
    confidence: high | medium | low
    rationale: <string>
    sub_scores:                                  # All scored 1=high risk, 5=low risk
      change_scope: <1-5>                        # 1=transformational, 5=no change/existing capabilities
      apps_systems_impacted: <1-5>               # 1=4+ systems, 5=no additional apps impacted
      security_impacts: <1-5>                    # 1=regulated data/critical, 5=minor impacts
      new_existing_technology: <1-5>             # 1=new platforms/vendors, 5=using existing
      infrastructure_impacts: <1-5>              # 1=new infrastructure required, 5=minor updates
      vendor_engagement: <1-5>                   # 1=new vendor(s), 5=none/minor existing vendor
      data_impacts: <1-5>                        # 1=new data components, 5=minor changes
      resource_availability: <1-5>               # 1=>80% outsourced, 5=no resource limitations
      blast_radius: <1-5>                        # 1=touches load-bearing shared systems with many
                                                 # downstream consumers, 5=isolated/contained.
                                                 # Informed by Ardoq dependency graph where available.
    sub_score_overrides: [<string>]
    risk_factors: [<string>]
    pre_mortem: <string|null>                    # From qualification questionnaire
    team_capacity_available: <bool|null>
    earliest_phase_1_start: <string|null>        # e.g. "July 2026" based on capacity + actuals
    technology_readiness: proven | emerging | experimental | unknown
    regulatory_complexity: none | low | medium | high | critical
    compliance_frameworks_implicated: [<string>] # Auto-detected from affected systems

  risk_avoidance:
    score: <1-5>                                 # Dimension score = average of sub_scores
                                                 # 1=no risk reduction, 5=substantially reduces multiple risks
    confidence: high | medium | low
    rationale: <string>
    sub_scores:                                  # All scored 1=no/minimal reduction, 5=substantial reduction
      compliance_regulatory_reduction: <1-5>     # Reduces compliance/regulatory risk
      safety_risk_reduction: <1-5>               # Reduces safety risk
      security_risk_reduction: <1-5>             # Reduces security risk (separate from security_impacts
                                                 # in delivery_risk: that's risk of the change itself)
      operational_supply_chain_reduction: <1-5>  # Reduces operational/supply chain risk
    sub_score_overrides: [<string>]
    risk_reduction_evidence: [<string>]          # Specific risks reduced; cite finding/audit/incident IDs
                                                 # where available

# Non-scoring outputs from di.dependency-impact-analyzer.
# Parallel to `scores` (not weighted into the composite). Phase 1 agents
# (product-owner, mvp-scoper, stakeholder-interviewer) read this block to
# understand the demand's blast radius, overlaps, and capability impact.
dependency_analysis:
  blast_radius_signal: <1-5>                     # Feeds delivery_risk.sub_scores.blast_radius
                                                 # 1=enterprise-wide (bad), 5=isolated (good)
  upstream_dependencies: [<string>]              # Systems this demand depends on
  downstream_dependencies: [<string>]            # Systems that depend on this demand
  shared_platform_impact: <bool>                 # True if a shared platform (MDM, OHM, MuleSoft, etc.)
                                                 # is touched
  cross_team_coordination_required: <bool>
  blocking_other_initiatives: [<string>]         # INIT-XXXX that cannot proceed until this demand is done
  overlap_detected: [<string>]                   # DEM-XXXX or INIT-XXXX with overlapping scope
                                                 # (semantic, not title-match)
  impacted_teams: [<string>]                     # Teams that need to coordinate on this demand
  raci_summary: <string|null>                    # Brief RACI rollup; full RACI in stakeholder-raci output
  split_recommended: <bool>                      # True if scope should be split into sub-demands
  split_components: [<string>]                   # Description of each separable component if split recommended

composite_score: <float>
composite_band: A | B | C | D

high_value_flag: <bool>
high_value_reasons: [<string>]                   # e.g. "strategic_alignment = 5"
demand_planning_visibility: immediate | next-cycle | parked | not-applicable

classification:
  demand_type:
    # SSB internal code    [Enterprise initiative type]
    # new-capability       [Brownfield Integration]
    # enhance-existing     [Brownfield Integration]
    # replace-legacy       [Modernization]
    # vendor-change        [Modernization]
    # regulatory-compliance [Compliance & Regulatory]
    # security-remediation [Compliance & Regulatory]
    # technical-debt       [Decommissioning & Sunset]
    # cost-optimization    [Cost Optimization]
    # innovation           [Discovery & Assessment]
    # incident-response    [Incident Response]
    # See shared/artifacts/demands/scoring-legend.md for full definitions.
    new-capability | enhance-existing | replace-legacy | regulatory-compliance |
    technical-debt | security-remediation | cost-optimization | innovation |
    incident-response | vendor-change
  complexity: low | medium | high | very-high
  estimated_hours_baseline: <integer|null>       # Baseline estimate from ServiceNow historicals (di.roi-analyst).
                                                 # Phase 0 directional sizing only — Phase 1/2 refine via solution design.
                                                 # Final estimate is owned by the delivery team at handoff.
  is_enhancement: <bool>                         # True if ≤160hrs validated
  pipeline_track: project | lightweight | fast-track | parking-lot | enhancement | standard-change
  # project = full 5-phase pipeline
  # enhancement = CapEx ≤160hrs → direct to delivery team
  # standard-change = OpEx ≤160hrs → operational approval only
  urgency_validated: low | medium | high | critical
  brownfield_greenfield: brownfield | greenfield | mixed | unknown
  # brownfield — modifies existing running systems (enhance-existing, replace-legacy,
  #              technical-debt, cost-optimization, security-remediation, vendor-change
  #              with active affected_systems in Ardoq)
  # greenfield  — new capability with no existing system modification (new-capability,
  #              innovation with no affected_systems)
  # mixed       — introduces new capability AND modifies existing systems
  # unknown     — affected_systems not yet confirmed; resolve in Phase 1
  current_state_documentation_required: <bool>
  # True when brownfield or mixed — Phase 1 must document current state architecture
  # before requirements are finalised. Architect involvement required in Phase 1.
  split_recommended: <bool>               # True when demand contains separable scope with different bands
  split_components: [<string>]            # Description of separable sub-demands if split_recommended

impacted_teams:
  # Populated by di.dependency-impact-analyzer from Ardoq system-to-team mapping
  # and cross-checked against active initiatives.
  # This is the Phase 0 team impact view — who is affected, who leads them,
  # and what RACI role they play. Surfaced in DSC, PHSR, and ITN notifications.
  - team_name: <string>               # e.g. "eCommerce IT", "Integration IT", "Supply Chain IT"
    team_lead: <string|null>          # Name from Ardoq or DPC knowledge base — null if unknown
    systems_owned: [<string>]         # Which affected_systems this team owns
    raci: R | A | C | I
    # R = Responsible  — doing the build/config work
    # A = Accountable  — decision authority (usually benefit owner or IT lead)
    # C = Consulted    — input required before architectural decisions are made
    # I = Informed     — kept in the loop, no blocking role
    impact_level: high | medium | low
    # high   = team owns a system being materially changed
    # medium = team owns an integration point or shared dependency
    # low    = team is a downstream consumer or observer
    notified: <bool>
    notification_id: <string|null>    # ITN-XXXX if notified
    notes: <string|null>              # Coordination notes, constraints, known risks

routing:
  recommendation: proceed-phase-1 | enhancement-track | standard-change | defer | reject |
                  escalate-to-leadership | triage
  recommendation_rationale: <string>
  recommended_pipeline_track: project | lightweight | fast-track | parking-lot | enhancement | standard-change | null
  # project = full 5-phase pipeline
  recommended_phase_1_lead: product-owner | null
  recommended_phase_1_architect_involvement: early | standard | none
  # early    — architect assigned to Phase 1 from day 1 as Consulted
  #            (brownfield, strategic-platform, vendor_evaluation_required)
  # standard — architect briefed at end of Phase 1 before Gate 1-2
  #            (greenfield point-solution)
  # none     — no architect in Phase 1 (lightweight/enhancement track)
  conditions: [<string>]
  earliest_start: <string|null>                  # e.g. "June 2026 — Phase 2 capacity frees"
  escalation_reason: <string|null>
  deferral_horizon: <string|null>
  rejection_reason: <string|null>
  re_submission_criteria: <string|null>
  coaching_response: <string|null>        # Structured feedback for rejected/deferred: which scores were low and why, relevant OKRs/principles the submitter could link to

assessment_quality:
  information_completeness: complete | partial | insufficient
  missing_information: [<string>]
  assumptions: [<string>]
  recommended_clarifications: [<string>]
  funding_confirmed: <bool>
  benefit_owner_confirmed: <bool>

# ── SLA tracking ─────────────────────────────────────────────────────────
sla:
  questionnaire_sent_within_hours: <integer|null>    # Target: 24hrs from submission
  scoring_completed_within_hours: <integer|null>     # Target: 48hrs from qualification received
  routing_decision_within_hours: <integer|null>      # Target: 72hrs from scoring complete
  total_phase_0_hours: <integer|null>                # Actual hours from submitted to routed
  sla_breached: <bool>
  sla_breach_reason: <string|null>
```

---

## Enhancement brief schema

Produced for ≤160hr demands. Goes directly to the delivery team — no Phases 1–4, no handoff documents.

```yaml
id: ENH-<NNNN>
type: enhancement-brief
demand_id: DEM-<NNNN>
status: draft | approved | dispatched | complete
created_at: <ISO8601>
dispatched_at: <ISO8601|null>
dispatched_to: <string|null>

brief:
  title: <string>
  business_problem: <string>
  desired_outcome: <string>
  affected_systems: [<string>]             # Ardoq application names
  estimated_hours_baseline: <integer>      # Baseline from SN actuals — must be ≤ 160 for enhancement track.
                                           # Delivery team confirms final estimate before starting work.
  actuals_basis: <string>                  # ServiceNow actuals that anchored this baseline
  acceptance_criteria: [<string>]          # Simple bullets — no GWT required at this stage
  constraints: [<string>]
  out_of_scope: [<string>]
  desired_completion_date: <ISO8601|null>  # From submitter — desired date, not a commitment
  submitter: <string>
  benefit_owner: <string>
  funding_source: <string>

validation:
  hours_validated_against_actuals: <bool>
  comparable_sn_records: [<string>]        # ServiceNow project IDs used to validate ≤160hrs
  reviewer: <string|null>
  reviewed_at: <ISO8601|null>
```

---

## Scoring model

### Weights — SSB four-dimension model

| Dimension | Weight | Source agent | Direction (1-5) |
|---|---|---|---|
| ROI (Financial Impact) | 30% | `di.roi-analyst` | 1=weak case, 5=compelling |
| Strategic alignment | 30% | `di.strategic-alignment-scorer` | 1=misaligned, 5=multi-pillar |
| Delivery risk (Execution Feasibility) | 20% | `di.delivery-risk-assessor` | 1=high risk, 5=low risk |
| Risk avoidance | 20% | `di.risk-avoidance-scorer` (new) | 1=no reduction, 5=substantial reduction |

All four dimensions use the same direction convention: **1 = bad for the
project, 5 = good for the project.** No inversion in the composite formula.

### Composite

Each dimension produces a 1-5 score (rolled up from sub-scores — see the scores
block in the demand-assessment schema above). Sub-scores are produced by the
sub-agent and may be overridden by a human reviewer (hybrid pattern); each
dimension's `score` is recomputed as the average of its sub-scores after any
overrides.

**Direction convention:** All four dimension scores follow the same direction.
**1 = bad (low alignment, low ROI, high delivery risk, no risk reduction).
5 = good (high alignment, high ROI, low delivery risk, substantial risk reduction).**
For `delivery_risk` specifically: a high score means LOW delivery risk
(execution is feasible), and a low score means HIGH delivery risk (execution
is hard). No inversion is applied in the composite formula.

Each dimension's 1-5 score is normalized to 0-1 before weighting:

```
roi_norm                 = (roi.score                 - 1) / 4
strategic_alignment_norm = (strategic_alignment.score - 1) / 4
delivery_risk_norm       = (delivery_risk.score       - 1) / 4    # 1=high risk → 0.0
                                                                  # 5=low risk → 1.0
risk_avoidance_norm      = (risk_avoidance.score      - 1) / 4

composite = roi_norm                 × 0.30
          + strategic_alignment_norm × 0.30
          + delivery_risk_norm       × 0.20
          + risk_avoidance_norm      × 0.20
```

Composite is on a **0-1 scale**.

### Band thresholds (0-1 scale)

| Band | Score | Default routing |
|---|---|---|
| A | ≥ 0.80 | Proceed Phase 1 (or enhancement-track if ≤160hrs) |
| B | 0.60–0.79 | Proceed Phase 1 (or enhancement-track if ≤160hrs) |
| C | 0.40–0.59 | Defer / triage |
| D | < 0.40 | Reject |

### Override rules — SSB model (priority order — first match wins)

The override stack at SSB differs from the pre-adaptation model. See
`scoring-config.yaml` → `overrides` for the full configuration of each rule.

| # | Trigger | Action | Notes |
|---|---|---|---|
| 1 | `information_completeness: insufficient` | **triage** | Questionnaire to submitter (gap list verbatim) + DPC notifications at T+0, T+72hrs, T+8 business days |
| 2 | `regulatory_flag: true` AND `regulatory_verification.verification_status: verified` | **auto-prioritize-mandatory** | Routes to mandatory tier. Leadership *notified* (not asked to approve). Affected discretionary project sponsors *notified* (displacement transparency). |
| 2a | `regulatory_flag: true` AND verification incomplete | **regulatory-verification-pending** | Regulatory-specific questionnaire requests obligation citation, business owner, and deadline before #2 can fire. |
| 3 | `estimated_hours_baseline ≤ 160` AND `band ≥ C` AND `investment_type ∈ {capex, mixed}` | **enhancement-track-pending-dpc-review** | Brief drafted; DPC reviews within 24hr pullback window. Auto-dispatches if no pullback. |
| 3b | `estimated_hours_baseline ≤ 160` AND `band ≥ C` AND `investment_type = opex` | **standard-change-pending-dpc-review** | Operational approval path; DPC reviews classification. |
| — | `demand_type: incident-response` | _(N/A at SSB — dropped)_ | Incidents bypass the agent. If one arrives, flag DPC. |
| — | `urgency_validated: critical` AND `band ∈ {A, B}` | _(N/A at SSB — data only)_ | Urgency captured and surfaced in summary card and demand planning queue; does NOT auto-fast-track. Revisit in TODO T47. |
| — | `band = C` AND on-roadmap | _(N/A at SSB — dropped)_ | No formal roadmap. Revisit in TODO T46. |

### Source weighting (orthogonal to override stack)

When `source_type ∈ {regulatory-body, risk-alert}`:
- `roi.score` is floored at 3 (ROI scoring bypassed for mandatory sources)
- Composite is recomputed with the floored ROI
- `source_weighting_applied: true` recorded in the output

### Orchestrator action flags

The demand-scorer skill sets these flags; the orchestrator emits the actual
notifications and holds based on them:

- `triage_notification_required` — orchestrator emits submitter questionnaire + DPC notification
- `leadership_notification_required` — orchestrator emits leadership notification (notify, not approve)
- `displacement_notification_required` — orchestrator emits per-sponsor notifications to affected discretionary project owners
- `dpc_review_required` — orchestrator holds enhancement dispatch pending DPC sign-off (or 24hr pullback window expires)

### High-value flag triggers (any one sufficient)

- `strategic_alignment.score = 5`
- `composite_band = A`
- `regulatory_flag: true` _and_ `regulatory_verification.verification_status = verified`
- Named executive in `benefit_owner`
- `demand_type: regulatory-compliance`
- `urgency_validated: critical`

---

## Demand track record schema

```yaml
id: DTR-<NNNN>
type: demand-track-record
demand_id: DEM-<NNNN>
initiative_id: <string|null>
enhancement_id: <string|null>
created_at: <ISO8601>
last_updated: <ISO8601>

history:
  - event_id: EVT-001
    event_type: submitted | qualification-sent | qualification-received |
                duplicate-check | overlap-detected | assessed | routed | deferred |
                rejected | escalated-to-leadership | enhancement-dispatched | re-submitted |
                score-revised | promoted | fast-tracked | parked | high-value-flagged |
                demand-planning-added | initiative-created | initiative-completed |
                triage-expired | qualification-expired |
                enhancement-parked | enhancement-dispatched |
                standard-change-approval-overdue | standard-change-rejected |
                quarterly-re-assessed | auto-rejected-defer-limit | auto-rejected-band-d-limit |
                human-review-info-loop-escalated | reviewer-reassigned |
                leadership-timeout-deferred | gate-retry-limit-reached
    occurred_at: <ISO8601>
    performed_by: <string>
    summary: <string>
    assessment_snapshot_id: <string|null>
    routing_outcome: <string|null>
    notes: <string|null>

current_status: <string>
total_assessment_cycles: <integer>
re_submission_count: <integer>
first_submitted: <ISO8601>
days_in_assessment: <integer>
```


---

## Steering brief schema

Produced for every `escalate-to-leadership` demand. Single-page leadership
awareness document. Demand is held in `status: escalated` pending the
leadership decision recorded here.

```yaml
id: STEER-<NNNN>
type: steering-brief
demand_id: DEM-<NNNN>
status: draft | submitted | decision-pending | decided
created_at: <ISO8601>
submitted_to_leadership_at: <ISO8601|null>
decision_at: <ISO8601|null>
decision: approved | deferred | declined | null
decision_by: <string|null>
decision_notes: <string|null>

brief:
  title: <string>
  escalation_reason: <string>          # One sentence — why leadership must decide
  decision_required: <string>          # One sentence — what leadership is being asked
  ask: <string>                        # One paragraph — the explicit ask
  why_leadership: [<string>]           # 2–4 bullets explaining the escalation
  demand_summary: <string>             # 3–4 sentences max, business language
  composite_band: A | B | C | D
  composite_score: <float>
  portfolio_context: [<string>]        # Roadmap status, conflicts, balance flag
  options:
    approve:  {description: <string>, implication: <string>}
    defer:    {description: <string>, implication: <string>}
    decline:  {description: <string>, implication: <string>}
  preliminary_cost:
    sourced_from_actuals: <bool>
    actuals_sn_records: [<string>]
    confidence: high | medium | low
    it_delivery_usd:
      conservative: <float|null>
      base: <float|null>
      optimistic: <float|null>
    total_3yr_usd:
      conservative: <float|null>
      base: <float|null>
      optimistic: <float|null>
    payback_months:
      conservative: <integer|null>
      base: <integer|null>
    cost_caveat: <string|null>          # One sentence on what could change this

  preliminary_timeline:
    sourced_from_actuals: <bool>
    actuals_sn_records: [<string>]
    confidence: high | medium | low
    earliest_start: <string|null>
    go_live:
      conservative: <string|null>       # e.g. "Q1 2027"
      base: <string|null>               # e.g. "Q4 2026"
      optimistic: <string|null>         # e.g. "Q3 2026"
    total_weeks:
      conservative: <integer|null>
      base: <integer|null>
      optimistic: <integer|null>
    phase_breakdown:
      elaboration_weeks: <integer|null>
      design_weeks: <integer|null>
      build_test_weeks: <integer|null>
      deploy_weeks: <integer|null>
      hypercare_weeks: <integer|null>
    capacity_constraints: [<string>]
    timeline_caveat: <string|null>

  recommended_next_step: <string>
  word_count: <integer>                 # Must be ≤ 750

investment_type: capex | opex | mixed | tbd
architecture_impact: strategic-platform | point-solution | infrastructure | none | unknown
```

When leadership records a decision on the steering brief:
- `approved` → demand-intake re-activates scoring; DPC creates initiative record
- `deferred` → demand returns to backlog with leadership deferral noted; re-assessed next cycle
- `declined` → demand rejected with leadership authority; coaching response sent to submitter

---

## Re-submission rules

A rejected or deferred demand may re-submit when there is a material change in: business value, strategic alignment, regulatory context, or funding.

- Rejected Band D **twice** without material change → auto-rejected, no new scoring run
- Deferred for **three** consecutive quarterly cycles → auto-rejected
- All re-submissions tracked via `re_submission_count`

## Demand source weighting

Source type affects the scoring floor and which checks apply:

| Source type | Scoring behavior |
|---|---|
| `regulatory-body` / `risk-alert` | Bypass ROI scoring — mandatory regardless of ROI. Set `roi.score = 3` as floor. Escalate to leadership if `regulatory_complexity ≥ high`. |
| `executive` | No floor override — scored normally. Flag for human reviewer notification regardless of band. |
| `automated-monitoring` | Score immediately without qualification questionnaire (no human submitter to ask). Note assumption in `assessment_quality.assumptions`. |
| `servicenow-idea` | Should not reach the pipeline. If received, return to DPC — record must be promoted to Demand in ServiceNow before pipeline processing. |
| `business-stakeholder` / `it-team` / `customer` / `vendor` | Standard flow — full qualification questionnaire + scoring. |

## Phase 0 SLA

| Step | Target | Measured from |
|---|---|---|
| Qualification questionnaire sent | 24 hours | Demand received |
| Scoring complete | 48 hours | Qualification responses received |
| Routing decision | 72 hours | Scoring complete |
| Total Phase 0 | 5 business days | Demand received to routing actioned |

SLA clock pauses during: human qualification response wait, human review wait (Band A/B), and leadership review wait (escalations).
Tracked in `sla` block on the demand assessment. Breaches logged to track record.


## Brownfield documentation debt fields

Added as part of Phase 0 brownfield awareness (v2.0.10):

```yaml
scoring:
  brownfield_documentation_debt_hours: <integer>
    # Hours added for current-state documentation of existing systems.
    # brownfield: +15% of base, mixed: +8%, unknown: +10%, greenfield: 0%
  brownfield_documentation_debt_pct: <integer>
    # Percentage rate applied. Shown as named line item in DA-XXXX and PHSR.
```

## Value stream fit field

Sub-dimension of strategic alignment (v2.0.10):

```yaml
scoring:
  strategic_alignment:
    value_stream_fit: aligned | adjacent | misaligned
      # aligned    = demand is in same value stream as linked OKR (no adjustment)
      # adjacent   = related value stream (−0.3 applied to dimension score)
      # misaligned = different value stream (−0.5 applied to dimension score)
    value_stream_fit_confidence: confirmed | inferred
      # inferred when OKR register (T01) not yet populated
```
