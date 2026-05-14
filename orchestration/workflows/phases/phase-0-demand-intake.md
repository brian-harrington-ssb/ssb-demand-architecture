# Phase 0 workflow: Demand intake — project or enhancement classification

**Trigger:** A ServiceNow **Demand** record is received. All submissions enter ServiceNow as **Ideas** first — a human (the submitter's manager or the Delivery Pipeline Coordinator) promotes an Idea to a Demand record before this pipeline starts. The pipeline does not process Idea records directly.
**Lead agent:** Demand Intake Agent
**Primary output:** Every demand is classified as one of:
- **Project** (>160hrs) → full 5-phase pipeline
- **CapEx Enhancement** (≤160hrs, CapEx/Mixed) → brief direct to delivery team, no pipeline
- **OpEx Standard Change** (≤160hrs, OpEx) → operational approval only, no pipeline, no brief
- **Escalate-to-leadership** → Steering Brief produced, demand held for leadership decision

Secondary routing for Projects: proceed-to-phase-1 / defer / reject
**Human checkpoints:** (1) Band A/B routing approval before Phase 1; (2) DPC review
for enhancement classifications (24hr pullback window); (3) DPC review for triage
intervention if submitter is silent past T+72hrs
**Gate:** gate-0-1

---

## Intake sources and entry paths

## How Ideas become Demands

All submissions start as **ServiceNow Ideas**. The pipeline does not process Ideas — they
are a pre-pipeline step that happens entirely within ServiceNow before the architecture
agent suite is involved.

| Stage | Who | What happens |
|---|---|---|
| **Idea submitted** | Anyone | Submitter creates an Idea record in ServiceNow. Free-form description of an opportunity or problem. |
| **Idea reviewed** | Submitter's manager or Delivery Pipeline Coordinator | Reviews the Idea. If it has enough shape to score, promotes it to a Demand record in ServiceNow. If not, works with the submitter to develop it further — outside this pipeline. |
| **Demand created** | Manager / Delivery Pipeline Coordinator (ServiceNow action) | ServiceNow Idea is promoted to a Demand record. This is the trigger for Phase 0. |

**The pipeline starts here — at the Demand record, not the Idea.**

The Idea record remains in ServiceNow and is linked to the Demand via `servicenow_idea_id`
on the demand record schema. This gives full traceability from original idea to delivery.

## Demand entry paths (once a Demand record exists)

| Source | Entry mechanism | Special handling |
|---|---|---|
| ServiceNow Demand (promoted from Idea) | Standard path — DPC or manager promotes Idea → Demand | Most common. `source.type: servicenow-demand`, `servicenow_idea_id` linked. |
| IT team (direct demand) | Portal / Slack / email — DPC creates Demand directly | `source.type: it-team`. Used when the work is already well-defined. |
| Regulatory notification | Formal notice | Auto-set `regulatory_flag: true`; questionnaire requests obligation citation, business owner, and deadline. DPC creates Demand directly. Auto-prioritizes to mandatory tier once verification fields are complete. |
| Automated monitoring | Azure Monitor / Datadog / SIEM webhook | Auto-create Demand record. Source weighting (regulatory-body/risk-alert) may apply. No Idea precursor. NOTE at SSB: incident-response fast-tracking is dropped — incidents go to the incident queue, not Phase 0. If this monitoring webhook fires for an actual incident, route to the incident queue instead. |
| Risk alert | Risk register threshold breach | Auto-create; attach risk ID; risk-alert rules apply. No Idea precursor. |
| Executive / direct mandate | Direct instruction | Delivery Pipeline Coordinator creates Demand directly. Flag for human reviewer notification regardless of band. |

**ServiceNow automation note:**
When a ServiceNow Idea is promoted to a Demand, that action will eventually trigger
this workflow automatically via ServiceNow webhook. Until webhooks are implemented, the Delivery Pipeline Coordinator
monitors the ServiceNow Demand queue and kicks off Phase 0 manually when a new
Demand record appears. The qualification questionnaire is sent back as a ServiceNow Task on
the Demand record. Both `servicenow_record_id` (the Demand) and `servicenow_idea_id`
(the originating Idea) are captured on the demand record for full traceability.

---

## Steps

> **Step numbering note:** This workflow uses Steps 0–13. The Demand Intake Agent
> (`agents/demand-intake/AGENT.md`) describes the same process using Steps 1–14
> (its Step 1 = workflow Step 0, etc.). Both are correct — the workflow includes
> Step 0 (record creation) as an explicit step; the agent treats it as implicit setup.
> When cross-referencing, subtract 1 from the agent step number to get the workflow step.

### Step 0 — Demand record + track record creation

Record `sla.questionnaire_target = submitted_at + 24hrs` immediately.

Create `demand-record` (status: `received`) and `demand-track-record`
(EVT-001: submitted). Both created regardless of demand quality — every
submission is recorded permanently.

### Step 1 — Demand record validation

The pipeline only receives **Demand** records — Ideas are handled in ServiceNow before
reaching this point. Confirm the incoming record is a valid Demand:

- Verify `source.type ≠ servicenow-idea` (if an Idea record is received directly, 
  return it to the Delivery Pipeline Coordinator with a note: "This is a ServiceNow Idea record. Please promote 
  it to a Demand in ServiceNow before submitting to the pipeline.")
- Confirm `servicenow_record_id` is present and links to a valid SN Demand record
- Set `intake_type: demand` on the demand record
- Optionally capture `servicenow_idea_id` if the Demand was promoted from an Idea
  (provides traceability back to the original submission)

Proceed to Step 2 (completeness check).

### Step 2 — Completeness check

Is `demand.business_problem`, `demand.desired_outcome`, and `source.submitted_by`
all present?

**If partial** (business_problem and desired_outcome present but some secondary fields missing — e.g. no affected_systems, no benefit_owner, no desired_completion_date, or `expected_benefit.confidence: unknown`):
- Set `information_completeness: partial`, `status: under-assessment`
- Do not stop — scoring proceeds with partial information
- For every missing secondary field, create a targeted question in the qualification questionnaire (Step 5)
- Record each assumption made due to missing information in `assessment_quality.assumptions`
- Scoring sub-agents must note their confidence as ≤ medium when operating on partial information
- The demand assessment `assessment_quality.missing_information` must explicitly list every field that was absent

**If insufficient** (business_problem OR desired_outcome OR submitted_by missing):
- Set `information_completeness: insufficient`, `status: qualifying`
- Triage — list exactly what is missing
- Create ServiceNow task with **5 business day response deadline**
- Track record EVT-002: `triage — awaiting information`
- Stop — do not proceed to scoring

**Completeness triage stall handling:**
- Day 3: automated reminder ServiceNow task sent
- Day 5: demand auto-closed — `status: triage-expired`
- Output: DTR updated (EVT: triage-expired), ServiceNow record closed with message:
  "Demand [DEM-XXXX] has been closed — required information not received within 5 business days.
  Re-submit with complete business problem, desired outcome, and submitter name."
- Coaching note included: which fields were missing and what good answers look like.

### Step 3 — Duplicate and overlap check

Search `shared/artifacts/demands/` and `shared/artifacts/initiatives/` using
semantic similarity (not just title matching).

**Exact duplicate found:**
- Reject immediately, link to existing record
- Track record: `rejected — duplicate`
- Update ServiceNow with rejection message
- **Stop**

**Overlap found (not duplicate):**
- Note in `dependency-impact-analyzer.overlap_detected` for the delivery-risk-assessor's
  blast_radius sub-score and for orchestrator's prerequisite-chain detection
- Continue — overlap informs scoring, does not block it

### Step 4 — Regulatory pre-screening

Cross-check `demand.affected_systems` against compliance obligation register.
Auto-populate `delivery_risk.compliance_frameworks_implicated`. Do not rely
on submitter's `regulatory_flag` alone.

### Step 4b — Investment type, architecture impact, and brownfield/greenfield classification

Assign default `investment_type` and `architecture_impact` from `scoring-config.yaml`
based on demand type and affected systems. Flag both for confirmation with the submitter
— include in the qualification questionnaire if unclear.

**Brownfield/greenfield classification (di.demand-classifier Step 7 also confirms this):**
- For demands where `affected_systems` can be checked against Ardoq now → classify
  brownfield/greenfield/mixed per the rules in `di.demand-classifier`
- For demands where affected systems are not yet confirmed → set `brownfield_greenfield: unknown`
  Phase 1 will confirm once `affected_systems` is validated

When `brownfield_greenfield ∈ {brownfield, mixed}`: set `current_state_documentation_required: true`.
This flag travels with the demand assessment to Phase 1 where it triggers the current state
architecture documentation step and early architect assignment.

**Vendor evaluation (from qualification questionnaire):**
Set `vendor_evaluation_required: true` if the submitter confirmed vendor/SaaS options
should be evaluated. Capture `vendor_evaluation_context` from their response.

### Step 4c — Prerequisite chain check

Query initiative registry for active initiatives modifying the same affected systems.
Flag any demand that cannot logically start until another initiative completes. Set
`prerequisite_initiatives` list. This feeds into `earliest_start` calculation in Step 10.

### Step 4d — Source weighting check

Determine whether source type modifies the scoring process:
- `regulatory-body` / `risk-alert` → ROI floor = 3; check for leadership escalation override
- `executive` → flag for human reviewer notification regardless of band
- `automated-monitoring` / `risk-alert` → skip questionnaire (Step 5); score immediately

### Step 5 — Qualification questionnaire (blocking)

Generate targeted questions from the gaps in the demand record. Send as a
ServiceNow Task on the originating SN record. Set status: `qualifying`.

Always include: pre-mortem question, benefit owner question, funding confirmation.
Generate other questions only for genuinely missing fields — do not ask for
information already present.

Track record EVT-003: `qualification-sent`.
Record `sla.questionnaire_sent_at` timestamp. Record `sla.scoring_target = qualification_received_at + 48hrs` when responses arrive.

**Wait for responses before proceeding to Step 6.** SLA clock pauses here.
- 72hrs no response: send reminder ServiceNow Task to submitter
- 5 business days no response: `status: qualifying-stalled` — escalate to DPC
- 8 business days no response: demand auto-closed — `status: qualification-expired`
  Output: DTR updated (EVT: qualification-expired), ServiceNow closed with message:
  "Demand [DEM-XXXX] has been closed — qualification questionnaire not completed within 8 business days.
  Re-submit and complete the qualification questionnaire promptly to avoid re-closure."
  Delivery Pipeline Coordinator notified with submitter details in case follow-up is warranted.

Once responses received: track record EVT-004: `qualification-received`. Update demand record with responses.

### Step 6 — Estimation then parallel scoring

**Step 6a — Effort & cost estimation (runs first)**
Invoke `di.effort-cost-estimator` with demand record + qualification responses.
It queries ServiceNow actuals and produces:
- `preliminary_estimate` block (effort, cost, TCO — all three scenarios)
- `timeline_estimate` block (earliest start, go-live range, phase breakdown)

**Must complete before scoring sub-agents start.**

**Step 6b — Parallel scoring (four sub-agents simultaneously)**
Invoke concurrently, passing the estimator output blocks as inputs:
- `di.roi-analyst` — receives `preliminary_estimate`; scores ROI (benefit plausibility + payback)
- `di.strategic-alignment-scorer` — reads OKRs, roadmap, principles; checks portfolio balance
- `di.delivery-risk-assessor` — receives `timeline_estimate`; scores delivery risk (capacity, tech, regulatory, precedent)
- `di.dependency-impact-analyzer` — semantic overlap detection; blast radius; impacted teams

**All four must complete before Step 7.**

ity; produces earliest_phase_1_start
- `di.dependency-impact-analyzer` — semantic overlap detection; blast radius

**All four must complete before Step 7.**

### Step 6b — Split detection

`di.dependency-impact-analyzer` flags split recommendations during scoring.
After all four sub-agents complete, check if `split_recommended: true` was returned.
If yes: note in demand assessment and include in submitter message — but do not block
routing. The submitter decides whether to split and re-submit.

### Step 7 — Classification

Invoke `di.demand-classifier` with all four scoring outputs.
Validates enhancement hours against ServiceNow actuals if applicable.
Returns: demand type, pipeline track, is_enhancement flag.

### Step 8 — Composite scoring

Run `demand-scorer` skill:
- Compute composite score and band
- Apply override rules (triage → auto-prioritize-mandatory (verified regulatory) /
  regulatory-verification-pending → enhancement-track-pending-dpc-review /
  standard-change-pending-dpc-review). NOTE: incident-response and roadmap-promotion
  overrides dropped at SSB; urgency-fast-track deferred (data-only).
- Set high-value flag and demand planning visibility
- Produce scoring summary

### Step 8b — SLA milestone record

Record `sla.scoring_complete_at`. Compute `sla.routing_target = scoring_complete_at + 72hrs`.
If any SLA milestone was missed: set `sla.sla_breached: true`, record reason, notify DPC.

### Step 9 — Routing

Run `demand-router` skill:
- Apply routing rules in priority order
- Pass `brownfield_greenfield`, `current_state_documentation_required`, and
  `vendor_evaluation_required` as inputs — these feed the conditions list and
  the `recommended_phase_1_architect_involvement` derivation
- Produce recommendation with earliest_start date (from actuals-based capacity model)
- Derive `recommended_phase_1_architect_involvement` (early | standard | none)
- Generate submitter_message (verbatim text for ServiceNow update)

### Step 9b — Coaching response (deferred and rejected only)

For every demand routed as `defer` or `reject`:
1. Identify the lowest-scoring dimension and the specific reason
2. Name the exact objective and key result IDs the demand could link to if it addressed the gap
3. Name the principles that would support it if linked
4. State concrete re-submission criteria — what specifically must change
5. Include this as `coaching_response` on the demand assessment
6. Include in the ServiceNow submitter message

Generic rejections ("your score was too low") are not acceptable. Every rejection
must give the submitter a clear path to a different outcome.

### Step 9c — Vendor engagement (when vendor_evaluation_required: true)

When `classification.vendor_evaluation_required: true`, invoke
`di.vendor-engagement-coordinator` in parallel with assessment assembly:
1. Produce Vendor Briefing Pack (VBP-XXXX)
2. Create ServiceNow tasks for Sourcing, Legal, and Security teams with due dates
   derived from `routing.earliest_start`
3. Run `it-leader-notify` skill for security IT leader and infrastructure IT leader

This step runs in parallel — do not hold assessment assembly for VBP completion.
The VBP artifact is linked to the demand assessment before it is dispatched.

### Step 9d — IT leader notifications

Run `it-leader-notify` skill for:
- `architecture_impact: strategic-platform` → notify it-operations-technical-debt IT leader + EA
- `override_applied: auto-prioritize-mandatory` (verified regulatory work) → notify
  security IT leader + legal lead. Informational only — no approval requested.
- `vendor_evaluation_required: true` → already handled in Step 9c
- Band A/B demands → notify Delivery Pipeline Coordinator-assigned program sponsor for awareness

These are informational — the pipeline does not pause for responses.

### Step 10 — Assessment assembly

**Project demands:** Assemble `demand-assessment` (DA-XXXX). Status: `draft`.
The DA must include:
- `classification.brownfield_greenfield`
- `classification.current_state_documentation_required`
- `classification.vendor_evaluation_required`
- `routing.recommended_phase_1_architect_involvement`

These four fields are consumed by Phase 1 Step 1 (DA-XXXX read) and by the Delivery Pipeline Coordinator
when creating the initiative record and assigning Phase 1 resources.

**CapEx Enhancement demands (≤160hrs, CapEx/Mixed):** Assemble `enhancement-brief` (ENH-XXXX). Status: `draft`.
CapEx budget approval required before dispatch. Set budget confirmation SLA:
- Create ServiceNow task to benefit owner + finance lead: "Confirm CapEx budget for ENH-XXXX by [date: 5 business days]"
- Day 3: automated reminder
- Day 5 no confirmation: DPC notified — `status: budget-pending`
- Day 10 no confirmation: brief auto-parked — `status: enhancement-parked`
  Output: DTR updated (EVT: enhancement-parked), submitter + benefit owner notified:
  "Enhancement brief [ENH-XXXX] has been parked pending CapEx budget confirmation.
  Brief will be dispatched within 2 business days of budget confirmation. Contact [Delivery Pipeline Coordinator] to unpark."
  Brief is not discarded — it is held and dispatched immediately on confirmation.

**OpEx Standard Change demands (≤160hrs, OpEx):** Update demand record only — `status: standard-change`, `pipeline_track: standard-change`. No brief produced. Route to operational approver via ServiceNow Task.

**Mandatory-tier demands (auto-prioritized regulatory work, SSB-specific):** Insert into mandatory tier. Sequence by deadline (composite score as tiebreaker). Produce `leadership-mandatory-tier-notification` (LMTN-XXXX) — informational, not approval. Produce `displacement-notification` (DISP-XXXX-{sponsor}) — one per affected discretionary project sponsor. Invoke `portfolio-budget-cut` skill to recompute funded/unfunded list and identify displacement. Demand status: `mandatory-tier-active`. Track record EVT: `auto-prioritized-mandatory-tier`, `leadership-notification-sent`, `displacement-notifications-sent`.

**Escalate-to-leadership demands (RARE AT SSB):** Assemble `steering-brief` (STEER-XXXX). Demand status: `escalated`. Brief scheduled for leadership review meeting. NOTE: this path is rarely used at SSB — regulatory work routes to mandatory-tier instead. If it fires, the DPC should review whether the situation genuinely warrants a leadership decision.

Track record EVT-005: `assessed`.

### Step 11 — High-value flag + demand planning

If `high_value_flag: true`:
- Add entry to `shared/artifacts/demands/demand-planning.md`
- Track record EVT: `demand-planning-added`

Demand planning register gives leadership and the Delivery Pipeline Coordinator early visibility of
significant demands before they formally enter Phase 1.

### Step 12 — Human review (Band A/B standard pipeline demands only)

Present demand assessment to designated reviewer with:
- One-page assessment summary
- Composite scorecard with dimension breakdown
- Routing recommendation and rationale
- Earliest start date with basis
- Conditions list
- Portfolio balance flag (if set)

**Human can:**
- **Approve** → proceed to Gate 0-1 ✓
- **Override routing** → must provide written rationale; logged to track record ✓
- **Request more information** → demand returns to qualifying; track record updated.
  **Max 2 info-request cycles.** Third cycle: Delivery Pipeline Coordinator escalates to program sponsor.
  If still unresolved: demand auto-deferred, DTR updated (EVT: human-review-info-loop-escalated),
  coaching response sent to submitter. ✓
- **Reject** → human rejection overrides scoring; must provide rationale ✓

**Human reviewer SLA (dead end fix — no indefinite hold):**
- Decision expected within **3 business days** of presentation
- Day 3 no response: automated reminder sent
- Day 5 no response: Delivery Pipeline Coordinator escalates to reviewer's manager
- Day 8 no response: Delivery Pipeline Coordinator reassigns to alternate reviewer
  Output: DTR updated (EVT: reviewer-reassigned), submitter notified of delay
  Maximum 8-day pause — if no alternate available, program sponsor decides routing ✓

**Escalate-to-leadership routing:** Prepare STEER-XXXX and schedule for next
leadership review meeting. Set leadership review SLA:
- Leadership decision expected within **10 business days** of STEER-XXXX submission
- Day 7: Delivery Pipeline Coordinator sends reminder to leadership contact
- Day 10: DPC escalates to program sponsor — STEER-XXXX marked `status: decision-overdue`
  Output: ITN-XXXX staleness notification to program sponsor with options:
  (a) Schedule urgent decision meeting, (b) Return demand to submitter as deferred,
  (c) Formally decline with documented rationale
- Day 20: If still no decision — demand auto-deferred to next quarterly cycle
  Output: DTR updated (EVT: leadership-timeout-deferred), submitter notified:
  "Your demand [DEM-XXXX] has been deferred to the next quarterly planning cycle pending
  leadership scheduling. It will be re-presented at that time."

**Enhancement track:** No human review gate — brief is dispatched to delivery
team immediately after assembly (subject to funding_confirmed and benefit_owner_confirmed).

### Step 12b — SLA final record

Record `sla.routing_decision_at`. Compute `sla.total_phase_0_hours`. Log final SLA
status to track record.

### Step 13 — Gate 0-1 (automated, standard pipeline only)

Delivery Pipeline Coordinator invokes gate-0-1.

**If PASS:**
1. Delivery Pipeline Coordinator creates initiative record (INIT-XXXX) linked to DEM-XXXX.
2. DPC invokes `dpc.phase-report-generator` with all Phase 0 artifacts, gate result, and recipient list.
   Default recipients: benefit owner, Delivery Pipeline Coordinator, EA (if strategic-platform or Band A/B), domain IT leads already notified.
   The phase report (PHSR-XXXX) is dispatched before Phase 1 kick-off begins.
3. Update ServiceNow with `submitter_message` from router output.
4. Track record EVT-final: `routed` with routing outcome, human approval details, and report dispatched.

**If FAIL** → return specific gaps to Demand Intake Agent.

---

## Required outputs and format rules

See `agents/demand-intake/AGENT.md — ## Required outputs` for the full artifact
checklist and self-check prompt. Summary:

| # | Artifact | Format | Primary audience |
|---|---|---|---|
| 1 | Demand record (DEM-XXXX) | `.yaml` | DPC / pipeline agents |
| 2 | Scoring sub-agent outputs | `.md` | Architects / DPC |
| 3 | Demand assessment (DA-XXXX) | `.yaml` | DPC / gate agent |
| 4 | Demand track record (DTR-XXXX) | `.yaml` | DPC / audit |
| 5 | Gate 0→1 result | `.md` | DPC / reviewers |
| 6 | Communications log | `.md` | DPC / audit |
| 7 | **Demand summary card (DSC-XXXX)** | `.html` | **Benefit owner / submitter** — plain language, no scoring mechanics |
| 8 | Phase 0 executive report (PHSR-XXXX) | `.html` | IT leadership / DPC / EA |

**Format rule:** Reports and briefs are always `.html`. Structured data is always
`.yaml`. Logs and checklists are `.md`. Never `.docx`, `.pdf`, or plain text.

The Demand Intake Agent runs a Step 15 self-check before signalling completion —
every item in the checklist must be ticked before Phase 0 is declared done.

---

## Demand planning register

`shared/artifacts/demands/demand-planning.md` — rolling view of high-value
demands, their band, estimated start, and value stream. Updated in Step 11.
Reviewed by leadership and Delivery Pipeline Coordinator at each quarterly planning cycle to sequence
Phase 1 starts and pre-allocate team capacity.

---

## Demand backlog

`shared/artifacts/demands/backlog.md` — deferred and parked demands.
Re-assessed each quarterly cycle. Re-assessment triggers a new scoring run
(Steps 6–10) using current OKRs, roadmap, and capacity data.

**Per-cycle output (every quarter for every deferred demand):**
- Re-scoring run produces updated DA-XXXX (new version)
- Submitter receives ServiceNow update with current band, what changed, and re-submission criteria
- DTR updated (EVT: quarterly-re-assessed) with new score and outcome
- If promoted: submitter notified, Delivery Pipeline Coordinator routes to Phase 1 ✓
- If still deferred: submitter notified with updated coaching (what specifically to address)
- If 3rd consecutive deferral: auto-rejected — DTR updated (EVT: auto-rejected-defer-limit),
  submitter notified with final coaching response and clear re-submission criteria

**Band D auto-reject (2nd consecutive):**
- DTR updated (EVT: auto-rejected-band-d-limit)
- Submitter receives final coaching response
- ServiceNow record closed with specific guidance on what material change would reopen consideration

---

## Phase 0 SLA reference

| Milestone | Target | From |
|---|---|---|
| Qualification questionnaire sent | 24 hrs | Demand received |
| Qualification responses received | Submitter-driven | Questionnaire sent (SLA paused) |
| Scoring complete | 48 hrs | Responses received |
| Routing decision | 72 hrs | Scoring complete |
| Total Phase 0 | 5 business days | Demand received to routing actioned |

**SLA pauses during:** qualification response wait · human reviewer wait (Band A/B) · leadership review wait · stalled qualification (>5 days)

**On breach:** notify Delivery Pipeline Coordinator immediately · log to track record · include breach reason and elapsed time

---

## Investment type and financial routing

After Phase 0, `investment_type` on the demand assessment determines the financial approval path outside the pipeline:

| Investment type | Approval path |
|---|---|
| `capex` | Capital budget approval required before Phase 1 starts |
| `opex` | Operational budget confirmation — faster approval path |
| `mixed` | Split approval: CapEx component requires capital approval; OpEx component can proceed |
| `tbd` | Phase 1 EA Business Requirements Lead to confirm in requirements phase |

---

## Architecture impact and team pre-allocation

`architecture_impact` on the demand assessment signals to the DPC which architect profile Phase 2 needs:

| Architecture impact | Phase 2 team signal |
|---|---|
| `strategic-platform` | Senior Solution Architect; EA involvement from Phase 2 start |
| `point-solution` | Standard Solution Architect |
| `infrastructure` | Technical Architect as co-lead in Phase 2 |
| `none` | Lightweight Phase 2; abbreviated C4 scope |

| Brownfield/Greenfield | Phase 1 resource signal |
|---|---|
| `brownfield` | `recommended_phase_1_architect_involvement: early`. DPC assigns architect to Phase 1 as Consulted from day 1. Current state documentation required before requirements finalised. |
| `greenfield` | `recommended_phase_1_architect_involvement: standard` (unless strategic-platform or vendor eval). DPC briefs architect at Phase 1 close. |
| `mixed` | `recommended_phase_1_architect_involvement: early`. Brownfield component needs current state doc. Greenfield component proceeds normally. |
| `unknown` | Phase 1 confirms affected systems and re-classifies. DPC holds architect assignment until classification resolved. |

| Vendor evaluation | Phase 1 resource signal |
|---|---|
| `vendor_evaluation_required: true` | `recommended_phase_1_architect_involvement: early`. Vendor shortlisting step added to Phase 1 before requirements specification is finalised. |
| `vendor_evaluation_required: false` | Standard Phase 1 flow. |
