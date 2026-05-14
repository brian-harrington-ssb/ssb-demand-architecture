# SSB Architecture Agent Suite — Architecture

**Version:** 2.2.0
**Status:** Phase 0 production-ready · Phases 1–2 specified · Phases 3–4 agent shells
**Last updated:** 2026-05-09

---

## 1. Purpose

The SSB Architecture Agent Suite is a multi-agent system that takes a business
demand from intake to a developer-ready handoff bundle, with governance gates,
human checkpoints, and SLA tracking at every step. It is designed to:

- Score and route demands consistently against OKRs, principles, and capacity
- Eliminate manual hand-offs between the demand desk, architects, and delivery teams
- Produce evidence-anchored deliverables (HTML reports, briefs, runbooks)
- Keep a permanent, append-only audit trail for every decision

The pipeline runs over five phases (Phase 0–Phase 4) plus a developer query loopback,
with five typed gate agents enforcing pass/fail criteria between phases.

---

## 2. High-level shape

```
ServiceNow Idea
      │  (manager / DPC promotes Idea → Demand)
      ▼
Phase 0 — Demand Intake          ┐
      │                          │
      │ Gate 0→1 (23 checks)     │
      ▼                          │
Phase 1 — Requirements           │
      │                          │  Each gate pass:
      │ Gate 1→2 (17 checks)     │   1. Phase report generator runs
      ▼                          │      → PHSR-XXXX HTML report
Phase 2 — Architecture           │   2. Report dispatched to all
      │                          │      involved parties via
      │ Gate 2→3 (10 checks)     │      it-leader-notify skill
      ▼                          │   3. Human checkpoint
Phase 3 — Compliance             │   4. Next phase begins
      │                          │
      │ Gate 3→4 (11 checks)     │
      ▼                          │
Phase 4 — Handoff                │
      │                          │
      │ Gate 4→Dev (10 checks)   │
      ▼                          ┘
Developer-ready handoff bundle
      │
      └─ dev-query-triage routes follow-up queries back to the right phase
```

For the full visual flow see [`docs/suite/demand-flow-diagram.html`](docs/suite/demand-flow-diagram.html).

---

## 3. Agent topology

The suite has **45 agents total** — 10 top-level phase leads and 35 sub-agents
that perform specialised work within each phase.

### 3.1 Top-level agents (10)

| Agent | Display name | Phase ownership | Role |
|---|---|---|---|
| `delivery-pipeline-coordinator` | Delivery Pipeline Coordinator | All | Owns the pipeline. Invokes gates, manages phase transitions, phase reports, SLA escalations. |
| `demand-intake` | Demand Intake Agent | 0 | Front door. Classifies every demand as Project / CapEx Enhancement / OpEx Standard Change / Escalation. |
| `enterprise-architect` | Enterprise Architect | 1–3 (accountable) | Owns Phases 1, 2, and 3. Signs off requirements (Gate 1→2), solution design (Gate 2→3), and compliance contract (Gate 3→4). Ongoing governance authority. |
| `product-owner` | EA Business Requirements Lead | 1 (practitioner) | Runs Phase 1 day-to-day. Produces requirements specification with business stakeholders, IT domain leads, and Business Architect. Accountable to Enterprise Architect. |
| `business-architect` | Business Architect | 1–2 (co-contributor) | Phase 1: co-leads value stream mapping and capability alignment. Phase 2: reviews that solution design serves business outcomes. First-class collaborator, not an advisor. |
| `phase-2-coordinator` | EA Architecture Lead | 2 (practitioner) | Runs Phase 2 day-to-day. Sequences Solution Architect, owns traceability, coordinates Technical Architect and Business Architect reviews. Accountable to Enterprise Architect. |
| `solution-architect` | Solution Architect | 2 (practitioner) | Produces solution design — C4 models, integration contracts, vendor selection, TCO. Works under EA Architecture Lead direction. |
| `technical-architect` | Technical Architect | 2 (mandatory reviewer) | Standards compliance, NFR completeness, security posture, operational viability. Mandatory review before Gate 2→3. |
| `handoff-generator` | Handoff Generator | 4 | Phase 4 lead. Produces developer handoff bundle, Solution Approach HTML, Business Case HTML. |
| `dev-query-triage` | Developer Query Triage | Post-Dev | Routes developer queries back to the correct phase agent for resolution. |

### 3.2 Sub-agents (34) — ownership by phase

**Phase 0 — Demand Intake (9 sub-agents under `demand-intake`):**
- `di.effort-cost-estimator` — single source of truth for all Phase 0 sizing: effort baseline, IT delivery cost, TCO, timeline, complexity classification. Runs first; outputs consumed by roi-analyst and delivery-risk-assessor.
- `di.demand-classifier` — single authority for demand_type, pipeline_track, brownfield/greenfield, architecture_impact
- `di.roi-analyst` — ROI score (30% weight); 7 sub-scores; consumes `preliminary_estimate` from estimator
- `di.strategic-alignment-scorer` — strategic alignment score (30% weight); scored against SSB's 4 pillars and 12 sub-themes
- `di.delivery-risk-assessor` — delivery risk score (20% weight); 9 sub-scores including blast_radius; consumes `timeline_estimate` from estimator and blast_radius_signal from dependency-impact-analyzer
- `di.risk-avoidance-scorer` — **risk avoidance score (20% weight); 4 sub-scores (compliance/safety/security/ops risk reduction). NEW in SSB adaptation, replacing dependency_impact as a weighted dimension.**
- `di.dependency-impact-analyzer` — **non-scoring helper** in the SSB model. Still runs in the parallel batch but does not contribute to the composite. Produces blast_radius_signal (fed into delivery-risk-assessor), overlap_detected, prerequisite chains, and split recommendations.
- `di.steering-brief-generator` — produces STEER-XXXX for escalate-to-leadership demands. **Rarely invoked at SSB** — regulatory work uses the new mandatory-tier path with leadership notification instead.
- `di.vendor-engagement-coordinator` — produces VBP-XXXX, dispatches sourcing/legal/security tasks

**Phase 1 — Requirements (10 sub-agents under `product-owner`):**
`po.architecture-liaison` (brownfield current-state), `po.async-requirements-gatherer`,
`po.acceptance-criteria-writer`, `po.business-analyst`, `po.kpi-designer`,
`po.mvp-scoper`, `po.smart-requirements-validator`, `po.stakeholder-interviewer`,
`po.stakeholder-mapper`, `po.value-stream-mapper`.

**Phase 2 — Architecture (12 sub-agents):**
Under `solution-architect`: `sa.c4-modeler`, `sa.integration-architect`,
`sa.solution-researcher`, `sa.vendor-selector`, `sa.risk-analyst`, `sa.tco-estimator`,
plus 5 more analysis sub-agents.
Under `technical-architect`: `ta.pattern-scout`.

**Phase 3 — Compliance (4 sub-agents under `enterprise-architect`):**
`ea.compliance-validator`, `ea.governance-router`, `ea.regulatory-auditor`, plus
`risk-mitigation-tracker` skill. *Currently agent shells — full specification pending (TODO T05–T06).*

**Phase 4 — Handoff (6 sub-agents under `handoff-generator`):**
`hg.component-spec-writer`, `hg.api-contract-bundler`, `hg.devops-packager`,
`hg.solution-approach-generator`, `hg.business-case-generator`, `hg.scaffolding-generator`.
*Currently agent shells — full specification pending (TODO T07).*

**Delivery Pipeline Coordinator sub-agent (1):**
- `dpc.phase-report-generator` — invoked after every gate pass; produces PHSR-XXXX
  HTML phase completion report and dispatches to all involved parties before next phase starts.

---

## 4. Skills (13)

Skills are deterministic tools invoked via `run_skill`. They produce structured
output without LLM judgment beyond what the inputs specify.

| Skill | Purpose | Invoked by |
|---|---|---|
| `demand-scorer` | Composite scoring + override rules + high-value flag | demand-intake |
| `demand-router` | Routing decision + earliest start + submitter message | demand-intake |
| `it-leader-notify` | Notification dispatch to domain IT leaders (RACI: Informed) | All phases at gates |
| `stakeholder-raci` | Builds RACI matrix from Ardoq + initiative context | product-owner |
| `smart-requirements` | Validates requirements against SMART criteria | product-owner |
| `traceability-validator` | Verifies requirements → architecture → compliance → handoff coverage | All phases |
| `compliance-mapper` | Maps requirements to applicable compliance frameworks | enterprise-architect |
| `compliance-contract-generator` | Produces signed compliance contracts | enterprise-architect |
| `enterprise-alignment-checker` | Phase 3 alignment assessment | enterprise-architect |
| `regulatory-audit` | Regulatory framework audit | enterprise-architect |
| `risk-mitigation-tracker` | Living risk register across phases | All phases |
| `handoff-bundler` | Assembles developer handoff bundle | handoff-generator |
| `humanizer` | Refines auto-generated text into natural prose | handoff-generator, demand-intake |

---

## 5. Gates (5)

Typed gate agents invoked by the Delivery Pipeline Coordinator at phase transitions. Each gate has a fixed
checklist and produces binary PASS/FAIL output.

| Gate | Checks | What it validates |
|---|---|---|
| Gate 0→1 | 23 | Demand assessment complete, scoring documented, classification set, routing recommendation actionable, brownfield/greenfield assigned, vendor briefing pack dispatched (if applicable), IT leader notifications sent, coaching response quality (if deferred/rejected) |
| Gate 1→2 | 17 | requirements specification complete, requirements SMART-validated, NFRs measurable, MVP scope explicit, stakeholder matrix complete, vendor review status tracked |
| Gate 2→3 | 10 | C4 architecture model levels complete, integration contracts defined, traceability ≥ 100%, Technical Architect review complete, deployment topology defined |
| Gate 3→4 | 11 | Compliance contract signed, risk register ratified, no unmitigated critical risks, EA alignment complete, vendor reviews complete |
| Gate 4→Dev | 10 | Bundle README complete, every component spec present, all env vars documented, deployment strategy present, zero-ambiguity test passed |

**On gate pass:** DPC invokes `dpc.phase-report-generator` → phase report (PHSR-XXXX)
produced → dispatched to all involved parties → human checkpoint → next phase begins.

**On gate fail:** Specific failing checks returned to phase lead. Maximum 3 retry
cycles per gate. After 3 failures the Delivery Pipeline Coordinator escalates to the program sponsor.

---

## 6. Schemas

Three primary schemas anchor the artifacts produced across phases.

### 6.1 Demand schema — `shared/schemas/demand/demand-schema.md`

Defines artifact types, scoring model, and routing rules for Phase 0.

**Artifact types and primary audiences:**
- `demand-record` — raw intake (DEM-XXXX) · *DPC / pipeline agents*
- `demand-assessment` — scored, classified, routed (DA-XXXX) · *DPC / gate agent*
- `demand-track-record` — permanent audit trail (DTR-XXXX) · *DPC / audit / compliance*
- `demand-summary-card` — one-page plain-language summary (DSC-XXXX) · **benefit owner / submitter** — no scores, no YAML, always produced
- `enhancement-brief` — for ≤160hr CapEx demands (ENH-XXXX) · *delivery team*
- `leadership-mandatory-tier-notification` — for verified regulatory work (LMTN-XXXX) · *C-suite / program sponsor* — **informational, no decision asked. NEW in SSB adaptation.**
- `displacement-notification` — per-sponsor notifications when their projects move on the ranked list (DISP-XXXX-{sponsor}) · *affected discretionary project sponsors* — **NEW in SSB adaptation.**
- `steering-brief` — for escalate-to-leadership demands (STEER-XXXX) · *C-suite / program sponsor* — **rare at SSB** (regulatory work uses LMTN-XXXX instead)
- `vendor-briefing-pack` — when vendor evaluation required (VBP-XXXX) · *Sourcing / Legal / Security*
- `it-leader-notification` — RACI: Informed notifications (ITN-XXXX) · *domain IT leads*
- `phase-report` — phase completion report (PHSR-XXXX) · *IT leadership / DPC / EA*
- `demand-planning-entry` — high-value flag entry · *DPC / EA / quarterly planning*
- `demand-split-recommendation` — when separable scope detected · *submitter / DPC*

**Field reference:** Plain-language explanations of every classification value,
status, and data element are in [`shared/artifacts/demands/scoring-legend.md`](shared/artifacts/demands/scoring-legend.md).
This document is read by every Phase 0 sub-agent and is included in every Phase 0
executive report.

### 6.2 Pipeline schema — `shared/schemas/pipeline/pipeline-schema.md`

Initiative records (INIT-XXXX) and phase tracking.

### 6.3 Governance schema — `shared/schemas/governance/governance-schema.md`

ADRs, principles, compliance contracts, governance events.

---

## 7. Phase 0 in detail

Phase 0 is the most mature and the most heavily exercised phase. It's where
business demands enter the pipeline and get classified, scored, and routed.

### 7.1 Workflow (13 steps)

```
Step 0 — Demand record + track record creation
Step 1 — Demand record validation (Idea records returned to DPC)
Step 2 — Completeness check (insufficient → triage; partial → proceed with assumptions)
Step 3 — Duplicate and overlap check
Step 4 — Regulatory pre-screening
Step 4b — Investment type, architecture impact, brownfield/greenfield classification
Step 4c — Prerequisite chain check
Step 4d — Source weighting check
Step 5 — Qualification questionnaire (benefit type + magnitude + desired date; max 5 questions)
Step 6 — Parallel scoring (4 sub-agents run simultaneously)
Step 7 — Classification (di.demand-classifier — single authority)
Step 8 — Composite scoring (demand-scorer skill)
Step 9 — Routing (demand-router skill)
Step 10 — Assessment assembly
Step 11 — High-value flag + demand planning register entry
Step 12 — Human review (Band A/B only)
Step 13 — Gate 0-1 → INIT-XXXX created → PHSR-XXXX dispatched
```

### 7.2 Composite scoring formula (SSB-adapted)

```
roi_norm                 = (roi.score                 - 1) / 4
strategic_alignment_norm = (strategic_alignment.score - 1) / 4
delivery_risk_norm       = (delivery_risk.score       - 1) / 4   # 1=high risk, 5=low risk
risk_avoidance_norm      = (risk_avoidance.score      - 1) / 4

composite = roi_norm                 × 0.30
          + strategic_alignment_norm × 0.30
          + delivery_risk_norm       × 0.20
          + risk_avoidance_norm      × 0.20
```

All four dimensions use **1=bad / 5=good**. No inversion in the composite formula.
Each dimension's score is computed as the average of its sub-scores (ROI: 7,
strategic_alignment: 4 pillar_scores, delivery_risk: 9, risk_avoidance: 4).

**Bands (0-1 scale):** A ≥ 0.80 (proceed priority) · B 0.60–0.79 (proceed standard) ·
C 0.40–0.59 (defer) · D < 0.40 (reject).

**ROI dimension — dual sourcing:** The benefit side comes from the submitter
(`expected_benefit` — type, magnitude, confidence, basis). The IT cost side is
derived by `di.roi-analyst` from ServiceNow actuals. Submitters are categorised
as `stated` (audited) / `estimated` / `rough-guess` / `unknown` — this confidence
level directly shapes the ROI scenario range. Submitters never provide effort
hours or delivery cost.

**Strategic alignment dimension — SSB pillars:** Scored per pillar
(omnichannel_focus, unique_brand_platforms, leading_quality_service,
it_strategy_alignment) with twelve sub-themes. Dimension score is the average
of pillar_scores ≥ 3 (meaningful alignment).

**Risk avoidance dimension — new in SSB adaptation:** Replaces dependency_impact
as a scored dimension. Measures business risk reduction (compliance/regulatory,
safety, security, operational/supply chain). Most demands score 1-2; the
dimension exists to reward genuine risk-reduction work, not penalize routine work.

**Dependency impact — demoted to non-scoring helper:** `di.dependency-impact-analyzer`
still runs and produces dependency analysis, but it no longer contributes a
weighted score. Its blast_radius signal feeds delivery_risk's blast_radius
sub-score, and its overlap/prerequisite outputs feed the orchestrator.

### 7.3 Demand classification

Every demand that clears scoring is one of:

| Classification | Condition | What happens |
|---|---|---|
| **Project** | Effort baseline >160hrs (from ServiceNow actuals) | Full 5-phase pipeline |
| **CapEx Enhancement** | Effort baseline ≤160hrs + CapEx/Mixed + band ≥ C | Brief direct to delivery team. No pipeline. CapEx budget required. Delivery team confirms final estimate. |
| **OpEx Standard Change** | Effort baseline ≤160hrs + OpEx + band ≥ C | Operational approval only. No pipeline, no brief. |
| **Escalate-to-leadership** | Regulatory complexity ≥ high or executive mandate | Steering brief produced. Demand held pending leadership decision. |

### 7.4 Enterprise initiative type labels

Every demand_type carries an enterprise initiative type label from the
12-type taxonomy in [`docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md`](docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md).

| SSB code | Enterprise initiative type |
|---|---|
| `new-capability`, `enhance-existing` | [Brownfield Integration] |
| `replace-legacy`, `vendor-change` | [Modernization] |
| `regulatory-compliance`, `security-remediation` | [Compliance & Regulatory] |
| `technical-debt` | [Decommissioning & Sunset] |
| `cost-optimization` | [Cost Optimization] |
| `innovation` | [Discovery & Assessment] |
| `incident-response` | [Incident Response] |

### 7.5 SLA targets

| Milestone | Target | Clock |
|---|---|---|
| Qualification questionnaire sent | 24 calendar hours | From demand received |
| Qualification responses received | 3 business days (8-day hard close) | From questionnaire sent — submitter SLA |
| Scoring complete | 48 calendar hours | From responses received |
| Routing decision | 72 calendar hours | From scoring complete |
| Total Phase 0 | 5 business days | Demand received → initiative created |

SLA pauses during waiting periods (qualification responses, human review, leadership review).
Conversion: `business_hours_per_day: 8` (defined in `scoring-config.yaml`).

---

## 8. Cross-cutting concerns

### 8.1 Phase reports (every gate pass)

`dpc.phase-report-generator` is invoked immediately after every gate passes.
It produces an SSB-branded HTML phase completion report (PHSR-XXXX) covering:

- Pipeline position visual
- Executive summary in business language
- Artifact register (everything produced in this phase)
- Phase-specific detail (scoring / requirements / architecture / compliance / handoff)
- Risks flagged for next phase
- Gate result summary
- SLA / timeline summary
- Field legend (sourced from scoring-legend.md, scoped to fields shown)

The report is dispatched via `it-leader-notify` to all involved parties **before**
the next phase starts. The next phase cannot begin until the report is dispatched.

### 8.2 IT leader notifications

`it-leader-notify` skill creates ITN-XXXX artifacts and ServiceNow tasks for domain
IT leaders at trigger points: vendor evaluation required, strategic-platform impact,
regulatory complexity ≥ high, every gate pass. RACI: Informed — notifications are
not approval gates; the pipeline does not pause for responses unless Delivery Pipeline Coordinator escalates.

### 8.3 ServiceNow integration

Every demand has a ServiceNow Demand record (`servicenow_record_id`) and optionally
a ServiceNow Idea record (`servicenow_idea_id`) for traceability. The pipeline:

- Reads ServiceNow Demand records as input
- Creates ServiceNow Tasks for qualification questionnaires, vendor reviews, IT leader notifications
- Updates ServiceNow Demand records with submitter messages and status changes
- Queries ServiceNow actuals for effort baseline derivation, capacity planning, ROI cost sizing

ServiceNow webhook automation is planned (TODO T08) — currently Delivery Pipeline Coordinator monitors
the ServiceNow Demand queue manually.

### 8.4 Ardoq integration

Used by `di.demand-classifier` to look up affected systems for brownfield/greenfield
classification, and by `po.stakeholder-mapper` to identify system owners.

When Ardoq MCP is unavailable, the classifier sets `brownfield_greenfield: unknown`
and logs an assumption — scoring proceeds without blocking.

### 8.5 Permanent audit trail

Every demand has a `demand-track-record` (DTR-XXXX) that is append-only. Every
event — submission, qualification, scoring, routing, human review, gate result,
phase reports — is logged with timestamp and actor. DTRs are never deleted.

---

## 9. Data integrations

| System | Status | Notes |
|---|---|---|
| ServiceNow MCP | Config ready | TODO T08 — webhook automation pending |
| Ardoq MCP | Config ready | TODO T11 — record alignment pending |
| Microsoft 365 | Planned | TODO T09 — 54 messages drafted, MCP connector not yet available |
| SharePoint | Config placeholder | TODO T10 — implementation pending |

---

## 10. Reference data

The pipeline reads four reference data files. Their completeness directly determines
scoring accuracy:

| File | Purpose | Status | TODO |
|---|---|---|---|
| `shared/artifacts/okrs.md` | OKR register — drives 35% scoring weight | Empty | T01 |
| `shared/artifacts/compliance-register.md` | Compliance frameworks per system | Empty | T02 |
| `shared/artifacts/roadmap.md` | Technology roadmap | Empty | T03 |
| `shared/artifacts/principles.md` | Enterprise principles | Partial | — |

Until T01–T03 are populated, scoring confidence is medium at best. The pipeline
runs and produces structured outputs but with explicit `confidence: medium` flags
on every strategic alignment score.

---

## 11. Extensibility

### 11.1 Adding a new demand type

1. Add code to `demand_type` enum in `shared/schemas/demand/demand-schema.md`
2. Add row to demand_type table in `shared/artifacts/demands/scoring-legend.md`
3. Add row to demand_type table in `agents/demand-intake/sub-agents/demand-classifier/AGENT.md`
4. Add classification rule to classifier (when does this demand type apply?)
5. Update `scoring-config.yaml` with investment_type and architecture_impact defaults

Three new demand types are tracked for future addition (TODO T13–T15):
`discovery` [Discovery & Assessment], `consolidation` [Consolidation & Rationalization],
`dr-bc` [Disaster Recovery & Business Continuity].

### 11.2 Adding a new pipeline track

1. Add code to `pipeline_track` enum in demand schema
2. Add routing rule to `shared/skills/demand-router/SKILL.md`
3. Define gate behavior (does this track skip gates? have abridged gates?)
4. Update `dpc.phase-report-generator` recipient list for the new track

### 11.3 Adding a new sub-agent

1. Create directory under appropriate parent agent
2. Add `AGENT.md` following the standard template
3. Update parent agent's sub-agent table
4. Add invocation in the relevant phase workflow step
5. Define tool grants and behavioral rules
6. Add tests in `tests/unit/pipeline/`

---

## 12. Open architecture decisions

Recorded as ADRs in `shared/artifacts/adrs/`.

| ADR | Status | Decision |
|---|---|---|
| ADR-0001 | Ratified | ADR format and lifecycle |
| ADR-0002 | Open | Agent model routing (Sonnet vs Haiku for high-volume sub-agents) |
| ADR-0003 | Open | Artifact storage backend (file-based vs API-based) |
| ADR-0004 | Open | Async execution model for parallel sub-agent invocation |
| ADR-0005 | Open | Dedicated value stream for marketplace channels |
| ADR-0006 | Accepted | No program layer above demand/initiative — use initiative registry + demand planning register for transformation-scale work |

---

## 13. Pipeline maturity

| Phase | Status | Notes |
|---|---|---|
| Phase 0 — Demand Intake | ✓ Production-ready | 8 agents, 23-point gate, 13 review fixes applied, 9 fix tests added |
| Phase 1 — Requirements | ✓ Specified | 10 agents, async requirements, architecture liaison |
| Phase 2 — Architecture | ✓ Specified | 12 agents including Solution Architect, Technical Architect, business architect |
| Phase 3 — Compliance | ~ Agent shells | Full specification pending (TODO T05–T06) |
| Phase 4 — Handoff | ~ Agent shells | Full specification pending (TODO T07) |
| Dev loopback | ~ Agent shell | dev-query-triage |
| Reference data | ✗ Not populated | OKRs, roadmap, compliance register all empty (TODO T01–T03) |

---

## 14. Pointers

- **Visual flow:** [`docs/suite/demand-flow-diagram.html`](docs/suite/demand-flow-diagram.html)
- **Agent catalog:** [`docs/suite/reference-guide.html`](docs/suite/reference-guide.html)
- **Phase 0 example:** [`docs/examples/phase-0-ssb-v22/`](docs/examples/phase-0-ssb-v22/) — NIST CSF DEM-0076, v2.2 model
- **Field reference:** [`shared/artifacts/demands/scoring-legend.md`](shared/artifacts/demands/scoring-legend.md)
- **Active work:** [`TODO.md`](TODO.md)
- **Roadmap:** [`PLANNING.md`](PLANNING.md)
- **Planning input:** [`docs/planning/`](docs/planning/)
