# Changelog

All notable changes to the SSB Architecture Agent Suite are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [2.2.0] — 2026-05-13 — SSB adaptation

Reshapes the Phase 0 prioritization model to match SSB's existing process. Same four
weighted dimensions and 30/30/20/20 weights as SSB's current Excel tool. Same
strategic pillars and twelve sub-themes. Same 0–1 composite scale. Same enhancement
threshold (≤160hrs). The change is in how the agent reasons about each dimension,
how the overrides flow, and how the outputs reach humans.

### Changed — scoring model

- **Dimensions:** Replaced `dependency_impact` (15% weight) with `risk_avoidance`
  (20%). Strategic alignment weight reduced from 35% to 30%. Final weights:
  ROI 30% / strategic_alignment 30% / delivery_risk 20% / risk_avoidance 20%.
- **Direction convention:** All four dimensions now use **1=bad, 5=good**.
  Removed the inversion that was previously applied to `delivery_risk` and
  `dependency_impact` in the composite formula. For `delivery_risk`, a high
  score now means LOW delivery risk (high feasibility) — same as the variable's
  "execution feasibility" framing in SSB's PowerPoint. Optional rename of the
  variable to `execution_feasibility` is captured in TODO T51.
- **Bands:** Restated from 1.0–5.0 scale to 0–1 scale to match SSB's existing
  composite. A ≥ 0.80, B ≥ 0.60, C ≥ 0.40, D < 0.40.
- **Sub-scores (hybrid pattern):** Each dimension now has explicit 1–5 sub-scores
  matching SSB's PowerPoint rubric — ROI: 7 sub-scores, strategic_alignment:
  4 pillar_scores, delivery_risk: 9 sub-scores including new `blast_radius`,
  risk_avoidance: 4 sub-scores. Dimension score is the average. Sub-scores are
  agent-drafted; humans can override individual sub-scores via `sub_score_overrides`.
- **Strategic pillars:** Replaced generic OKR-anchored rubric with SSB's four
  pillars (omnichannel_focus, unique_brand_platforms, leading_quality_service,
  it_strategy_alignment) and twelve sub-themes. Loaded from
  `scoring-config.yaml → ssb_strategic_pillars`.

### Added — new sub-agent

- **`di.risk-avoidance-scorer`** (new) — scores business risk reduction across
  compliance/regulatory, safety, security, and operational/supply chain
  sub-dimensions. Requires citable evidence (audit findings, incident IDs,
  risk register entries) for any sub-score ≥ 3.

### Changed — sub-agent roles

- **`di.dependency-impact-analyzer`** — demoted from scoring sub-agent to
  non-scoring helper. Still runs in the parallel batch but no longer contributes
  to the composite. Its `blast_radius_signal` feeds the delivery-risk-assessor's
  `blast_radius` sub-score; its overlap/prerequisite outputs feed the orchestrator.
- **`di.strategic-alignment-scorer`** — rubric rewritten around SSB pillars;
  roadmap-status concepts removed.
- **`di.delivery-risk-assessor`** — rubric extended with 9 explicit sub-scores
  matching SSB's PowerPoint criteria plus a new `blast_radius` sub-score.
- **`di.roi-analyst`** — rubric extended with 7 explicit sub-scores (T-shirt
  size, budget fit, NPV, ROI %, IRR, payback period, enterprise reuse).
- **`di.steering-brief-generator`** — kept, but marked as rarely-invoked at SSB.
  Regulatory work now uses the mandatory-tier path with leadership notification,
  not a steering brief.

### Changed — override mechanics

Six original override rules reshaped for SSB operating model:

- **#1 Triage** (kept) — full notification design specified. Submitter gets a
  ServiceNow questionnaire with the gap list verbatim. DPC gets three
  differentiated checkpoints (T+0 informational, T+72hrs coaching with action
  buttons, T+8 business days closure).
- **#2 Regulatory** (replaced) — was "escalate to leadership for approval";
  now "verify three required fields (obligation, business owner, deadline) and
  auto-prioritize to mandatory tier". Leadership is **notified, not asked to
  approve**. Affected discretionary sponsors are notified (displacement transparency).
- **#3 Enhancement track** (kept) — `≤160hrs` threshold matches SSB's current
  practice. DPC reviews the agent's classification in a 24-hour post-dispatch
  pullback window. Exit criteria for autonomous operation captured in TODO T48.
- **#4 Incident response** (dropped) — incidents bypass the agent at SSB.
- **#5 Critical urgency** (deferred) — urgency captured as `urgency_claimed`
  and `urgency_validated`, surfaced in summary card and demand planning queue.
  Does not auto-fast-track. Revisit after 2 quarters per TODO T47.
- **#6 Roadmap promotion** (dropped) — no formal roadmap at SSB. Re-evaluate
  if a roadmap is established per TODO T46.

### Added — new artifacts

- **`leadership-mandatory-tier-notification` (LMTN-XXXX)** — one-page HTML
  summary delivered to leadership the same day a regulatory demand auto-prioritizes.
  Informational, no decision asked. Includes named obligation, business owner,
  deadline, scoring summary, and displacement table.
- **`displacement-notification` (DISP-XXXX-{sponsor})** — markdown notification
  to each sponsor whose discretionary project moved on the ranked list because
  of a mandatory-tier insertion. Personal tone, 150 words max, includes a
  mandatory acknowledgment.

### Added — new skill

- **`portfolio-budget-cut`** — produces above/below-the-line cut, pillar ×
  investment-category matrix, and portfolio balance flags. Replaces the broken
  Excel `Project Ranking` and `Alignment Analysis` sheets. Invoked quarterly by
  DPC, automatically after each mandatory-tier insertion, or ad-hoc by leadership.

### Added — schema fields

- `regulatory_verification` block on demand records (obligation_cited,
  business_owner, deadline, verification_status)
- `urgency_claimed` and `urgency_validated` fields (captured but not auto-acted-on)
- `dependency_analysis` block on demand assessments (parallel to `scores`;
  holds dependency-impact-analyzer's non-scoring outputs for Phase 1 consumers)
- `sub_scores` and `sub_score_overrides` blocks on each scoring dimension

### Removed

- `roadmap_status` field on `scores.strategic_alignment`
- Override mechanics for incident-response fast-track and roadmap promotion

### File and content sweep — American English

- Directory renames: `shared/artefacts/` → `shared/artifacts/`;
  `agents/.../dependency-impact-analyser/` → `agents/.../dependency-impact-analyzer/`
- File rename: `ADR-0006-programme-vs-demand-layer.md` → `ADR-0006-program-vs-demand-layer.md`
- Content substitutions across 66 text files: analyser→analyzer, artefact→artifact,
  optimisation→optimization, programme→program, behaviour→behavior,
  organisation→organization, prioritisation→prioritization, modelling→modeling,
  licence→license, plus a dozen smaller verb-form changes. Case preserved.

### Open follow-ups (in TODO.md)

- T43 — Populate SSB-pillar-aware OKR register
- T44 — Pilot validation against the existing 27-project portfolio
- T45 — Initial build of the `portfolio-budget-cut` skill output rendering
- T46 — Re-evaluate roadmap-promotion override (conditional on roadmap establishment)
- T47 — Re-evaluate urgency-based auto-fast-track (after 2 quarters of data)
- T48 — Exit human-in-the-loop on enhancement classifications
- T49 — Rewrite `scoring-legend.md` to match SSB adaptation
- T50 — Ardoq MCP integration build-out
- T51 — Optional rename of `delivery_risk` → `execution_feasibility`

---

## [2.1.0] — 2026-05-12

### Phase 0 — Quality control implementation

**T16 — Output contract enforcement**
Added 4 hard output contract rules to all 5 Phase 0 sub-agents (effort-cost-estimator, roi-analyst, strategic-alignment-scorer, delivery-risk-assessor, dependency-impact-analyzer):
- First line of output must be the section header — no preamble
- No prose before the structured block
- Structured block is the complete answer — no summary after
- Self-check format before emitting
- Citation honesty: only cite record IDs actually queried in this run; mark others `[UNVERIFIED]`

**T17 — Structured gate validation (gate-rules.md)**
- Replaced prose Gate 0→1 output with `VALIDATION_REPORT` block format
- Anti-self-attestation rule: every check must cite specific evidence, not assert "pass"
- Added rule IDs G01-01 through G01-23 (gate checks), STRUCT-01–04 (hygiene), BLV-01–04 (business logic)
- Created `shared/artifacts/quality/gate-rules.md` as the canonical rule definitions file

**T18 — Blocklists (blocklists.md)**
- Created `shared/artifacts/quality/blocklists.md` with three zero-tolerance lists: platitudes, weasel words, placeholders
- Added Step 15 blocklist scan to demand-intake MUST rules
- Gate 0→1 STRUCT-05 check (referenced from gate-rules.md)
- Exception: `[NOT DOCUMENTED]`, `[PARTIAL]`, `[CONFLICT]` gap markers are NOT blocklist violations

**T20 — Input contract validation**
- Added payload validation to demand-intake MUST rules: confirm `preliminary_estimate` present before ROI analyst, `timeline_estimate` before risk assessor, `business_problem`/`desired_outcome` non-empty before any scorer
- Agents MUST refuse to run on incomplete payload and flag to DPC

**T22/BLV-01 — Composite score arithmetic verification**
- Added composite recalculation check to demand-intake MUST rules at Step 8
- Tolerance ±0.01; mismatch is a business logic violation that blocks routing
- BLV-01 through BLV-04 added to gate-rules.md

**T23 — Citation integrity (partial)**
- `[UNVERIFIED]` citation tag added to output contract rules in all sub-agents
- Full OKR cross-reference check pending T01 (OKR register population)

**T24 — Confidence cap rules**
- Added `confidence_caps` block to `shared/artifacts/demands/scoring-config.yaml`
- Caps: no actuals → effort confidence low, ROI max 3; OKR register missing → strategic alignment max 4; Ardoq unavailable → dependency confidence medium; benefit unknown → ROI max 3; compliance register missing → compliance detection confidence low

**T32 — Per-section completeness rubrics**
- Added 100%/75%/50%/25%/0% completeness rubrics to `shared/artifacts/demands/scoring-legend.md` for all four scoring dimensions (ROI, Strategic Alignment, Delivery Risk, Dependency Impact)
- Semantic reviewer (T19) and gate agent use these rubrics to assess whether scores are adequately supported

### Phase 0 — Ardoq capability and people/business impact

**Dependency Impact Analyzer — capability model traversal**
- Added capability model traversal to `di.dependency-impact-analyzer`: queries Ardoq for capabilities linked to each `affected_system`
- Change types: new / enhanced / affected / retired
- Output: `capability_impact` block with Ardoq ID, domain, change type, business criticality
- Gap handling: `[PARTIAL]` flag when Ardoq capability records are sparse

**Dependency Impact Analyzer — people and business impact**
- Added `ardoq_find_stakeholders` call to `di.dependency-impact-analyzer`
- Output: `business_impact` block with named process owners, power users, estimated user population, change management complexity rating (low/medium/high/critical)
- Feeds directly into Phase 1 stakeholder matrix and discovery summary

### Phase 1 — Discovery summary checkpoint (T33)

**Phase 1 workflow Step 4b (mandatory blocking checkpoint)**
- Added discovery summary step after requirements elicitation, before SMART validation
- Must cover: business problem restatement, capability impact, stakeholder coverage, scope boundaries, assumptions, open questions, Phase 0 risks, confidence per section
- Benefit owner and Business Architect must confirm (or timeout documented at 3 business days)
- Added to `orchestration/workflows/phases/phase-workflows.md` as Step 4b
- Added to `agents/product-owner/AGENT.md` invocation sequence and MUST rules
- `agents/product-owner/sub-agents/stakeholder-interviewer/AGENT.md`: added negative probing rule, open questions technique, proportional time weighting (use cases 2.5×, constraints 2.0×)

**Gate 1→2 extended to 20 checks**
- Check 18: discovery summary confirmed (benefit owner + BA confirmation documented)
- Check 19: capability impact documented in spec (sourced from Phase 0 DA)
- Check 20: business impact documented with change management complexity rating

### Planning docs

- `PLANNING.md`: version updated to v2.1.0; current state table updated; QC implementation sequence updated to show ✓ completed items
- `TODO.md`: completed items marked ✓; new "Completed in v2.1.0" summary table at top
- `shared/artifacts/quality/gate-rules.md`: created (T17)
- `shared/artifacts/quality/blocklists.md`: created (T18)

---

## [2.0.23] — 2026-05-11

### Product readiness additions
- `requirements.txt` — Python dependencies documented
- `CONTRIBUTING.md` — how to extend, maintain, and release
- `SECURITY.md` — credential management, data classification, prompt injection guidance
- `Makefile` — `make test`, `make release`, `make bundle`, `make lint`
- `CLAUDE.md` — project context file for new Claude sessions
- `docs/operations/runbook.md` — Phase 0 failure modes and DPC recovery procedures
- `.env.example` — extended with model routing, SLA, async execution, artifact storage vars
- `.gitignore` — `artifacts/` added for runtime demand records

### Architecture Decision Records (ADR-002 through ADR-007)
- ADR-002: Model routing strategy (Sonnet for lead agents, Haiku viable for sub-agents post-calibration)
- ADR-003: Artifact storage backend (file system now, ServiceNow attachments as production target)
- ADR-004: Async execution model (sequential now, asyncio for production parallel scoring)
- ADR-005: Key account channel as distinct demand class (PENDING — flags vs value stream)
- ADR-007: Scoring formula verification (independent BLV validator, not self-attestation)

### Removed example-specific content from core spec
- All references to example retailer names removed from agent specs, skills, scoring config,
  PLANNING.md, TODO.md, README.md, ADRs, and example outputs
- `walmart_review_window` renamed to `wholesale_review_window` in scoring-config.yaml
  and all dependent files

### Test suite (v2.0.20)
- 120-test runner: Tier 1 (static) + Tier 2 (fixture logic)
- Test dashboard: dark-theme HTML dashboard reading results.json
- Tests found and fixed: demand-classifier and vendor-engagement-coordinator missing
  gap markers; demand schema missing brownfield_documentation_debt and value_stream_fit fields


---

## [2.0.0] — 2026-05-08

### Phase 0 — major additions

**Brownfield/greenfield classification**
- `di.demand-classifier` now queries Ardoq via MCP to classify every demand as `brownfield`, `greenfield`, `mixed`, or `unknown`
- Sets `current_state_documentation_required` flag consumed by Phase 1
- Demand router derives `recommended_phase_1_architect_involvement` (early / standard / none) from classification

**Vendor engagement at Phase 0**
- New sub-agent: `di.vendor-engagement-coordinator`
- When `vendor_evaluation_required: true`, produces Vendor Briefing Pack (VBP-XXXX) and dispatches parallel ServiceNow tasks to Sourcing, Legal, and Security at Phase 0 — not Phase 3
- Gate 3→4 is a hard blocker until all three vendor reviews are complete

**IT leader notification skill**
- New shared skill: `it-leader-notify`
- Fires at every gate pass and at key Phase 0 triggers (vendor eval, strategic-platform, regulatory ≥ high)
- Produces ITN-XXXX artifacts with ServiceNow tasks for action-required notifications

**Dead end resolution** (all 11 paths now have terminal outputs)
- Idea stall: auto-close day 10
- QQ stall: auto-close day 8
- Qualifying-stalled: auto-close day 8
- Leadership silent: auto-defer day 20
- Enhancement budget pending: park day 10
- Standard-change approval overdue: escalate day 10
- Human reviewer unavailable: reassign day 8
- Human review info-request loop: cap at 2 cycles
- Gate 0-1 retry: cap at 3 cycles with sponsor escalation
- Quarterly defer: per-cycle output and notification to submitter
- Band D auto-reject: final coaching response with re-submit criteria

**ServiceNow Idea→Demand model**
- Pipeline now starts at Demand records only — not Idea records
- Ideas are promoted to Demands by the submitter's manager or DPC in ServiceNow before the pipeline starts
- `servicenow_idea_id` field added to demand record for traceability

**Gate 0-1 expanded from 18 to 23 checks**
- Check 19: brownfield/greenfield classified
- Check 20: current state documentation flag set
- Check 21: Phase 1 architect involvement signal set
- Check 22: Vendor briefing pack dispatched (when applicable)
- Check 23: IT leader notifications sent

### Phase 1 — major additions

**Async requirements gathering**
- New sub-agent: `po.async-requirements-gatherer`
- Drafts requirements from Phase 0 context before contacting any stakeholder
- Sends parallel questionnaires to all stakeholder groups simultaneously
- 3-day response SLA, 8-day hard limit with documented assumptions
- Pipeline does not stop for stakeholder availability

**Architecture liaison**
- New sub-agent: `po.architecture-liaison`
- Invoked when `recommended_phase_1_architect_involvement: early`
- Produces CSA-XXXX (current state architecture) and SOB-XXXX (solution options brief)
- Runs parallel with stakeholder mapping — before requirements are finalised

**Stakeholder-interviewer repositioned**
- Now targeted conflict-resolution only (post-async)
- Not a full interview cycle — 30–45 min sessions for conflicts and high-ambiguity gaps

**Gate 1-2 expanded from 15 to 17 checks**
- Check 16: stakeholder assumptions documented and acknowledged
- Check 17: vendor review status recorded on requirements specification

### Schema changes

**Demand record**
- Added: `servicenow_idea_id`, `servicenow_idea_record` block
- Added: `vendor_evaluation_required`, `vendor_evaluation_context`
- Added: `brownfield_greenfield`, `current_state_documentation_required`
- `intake_type` simplified to `demand` only (Ideas handled in ServiceNow pre-pipeline)

**Demand assessment**
- Added: `classification.brownfield_greenfield`
- Added: `classification.current_state_documentation_required`
- Added: `routing.recommended_phase_1_architect_involvement`

**New artifact types**
- `vendor-briefing-pack` (VBP-XXXX)
- `it-leader-notification` (ITN-XXXX)

**Status enum**
- Added: `enhancement-parked`, `standard-change-approved`, `standard-change-rejected`, `gate-blocked`, `leadership-timeout-deferred`, `auto-rejected`, `triage-expired`, `qualification-expired`
- Removed: `idea`, `idea-expired` (now ServiceNow-only statuses)

**DTR event types**
- Added: `quarterly-re-assessed`, `auto-rejected-defer-limit`, `auto-rejected-band-d-limit`, `human-review-info-loop-escalated`, `reviewer-reassigned`, `gate-retry-limit-reached`, `standard-change-approval-overdue`, `leadership-timeout-deferred`
- Removed: `idea-assessed` (pre-pipeline)

### Demand router skill
- Added inputs: `brownfield_greenfield`, `current_state_documentation_required`, `vendor_evaluation_required`
- Added: Phase 1 architect involvement derivation section
- Added: conditions for current state documentation and vendor shortlisting requirements
- Added: `recommended_phase_1_architect_involvement` to output schema

### Hours validation
- `di.demand-classifier` now always validates estimated hours against ServiceNow historical actuals via MCP
- Submitter estimates never accepted at face value
- Cites ServiceNow record IDs in `actuals_sn_records`
- `hours_confidence` flag set when no comparable actuals exist

---

## [1.0.0] — 2026-04-15

Initial release. Phases 0–4 agent shells, v6 structural refactor, typed gate agents, traceability infrastructure.
