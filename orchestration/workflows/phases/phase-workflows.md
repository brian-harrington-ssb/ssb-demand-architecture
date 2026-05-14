# Phase 1 workflow: Business requirements

**Trigger:** Gate 0-1 passes and Delivery Pipeline Coordinator creates initiative record (INIT-XXXX) linked to DA-XXXX.
**Owner:** Enterprise Architect (accountable — signs off before Gate 1→2)
**Lead agent:** EA Business Requirements Lead (`product-owner`)
**Collaborators:**
  - Business Architect — co-leads value stream mapping and capability alignment
  - Business stakeholders (benefit owner + domain leads) — primary input source
  - IT domain leads — consulted on system constraints and integration feasibility
  - Solution Architect — consulted early if brownfield or strategic platform
**Human checkpoints:** 1 (Enterprise Architect sign-off on requirements specification before Gate 1→2)
**Gate:** gate-1-2

---

## Pre-conditions

Before Phase 1 starts, the following must be available:
- Initiative record (INIT-XXXX) in registry
- Demand assessment (DA-XXXX) with status `approved`
- Named human stakeholder identified for requirements specification sign-off
- ServiceNow qualification questionnaire responses received

---

## Steps

### Step 1 — Read Phase 0 demand assessment (EA Business Requirements Lead)

Read DA-XXXX in full. Extract and note:
- `scores.strategic_alignment.aligned_okrs` — seed for KPI design
- `scores.delivery_risk.compliance_frameworks_implicated` — will become NFRs
- `dependency_analysis.overlap_detected` — scope briefing for stakeholders
- `demand.prerequisite_initiatives` — dependency cut for MVP scoper
- `demand.qualification.responses` — pre-read before interviews
- `demand.qualification.responses.pre_mortem` — include as risk assumption in requirements specification
- `preliminary_estimate.effort_hours.base` — MVP scope effort anchor
- `classification.demand_type` — determines value stream mapping trigger
- `classification.architecture_impact` — note for Phase 2 briefing
- `classification.brownfield_greenfield` — determines if current state arch documentation is needed
- `classification.current_state_documentation_required` — if true, architect must be in Phase 1
- `classification.vendor_evaluation_required` — if true, vendor shortlisting step required before requirements specification
- `routing.recommended_phase_1_architect_involvement` — confirm architect assignment with DPC before starting

If DA-XXXX is missing or status is not `approved` → block and notify DPC.
If `recommended_phase_1_architect_involvement: early` and no architect assigned → notify DPC before
proceeding to Step 2. Phase 1 cannot start for brownfield or vendor-eval demands without an assigned architect.

### Step 2 — Stakeholder mapping and value stream mapping (parallel)

Invoke `po.stakeholder-mapper` → produce stakeholder matrix (Ardoq-sourced).

Invoke `po.value-stream-mapper` only if `classification.demand_type` warrants
it per the trigger table in the PO AGENT.md. Skip and log reason if not required.

If `classification.current_state_documentation_required: true`: invoke
`po.architecture-liaison` (parallel with stakeholder mapping) to document
the current state architecture before requirements elicitation begins.
The architecture liaison output feeds the BA and MVP scoper directly.

Update initiative registry with `stakeholder_matrix` artifact link.

### Step 3 — Async requirements gathering (replaces blank-sheet interviews)

Invoke `po.async-requirements-gatherer`:
1. Drafts first-pass requirements from Phase 0 DA-XXXX, qualification responses,
   Ardoq capability data, and pattern library — before contacting any stakeholder
2. Sends parallel async questionnaires to all stakeholder groups simultaneously
   via ServiceNow tasks with 3-day response SLAs
3. Stakeholders react to draft requirements (confirm / reject / modify) rather
   than generating from scratch — significantly faster

**SLA enforcement:**
- 3 days: automated reminder to non-responders
- 5 days: escalate to stakeholder's manager, notify DPC
- 8 days: PO documents assumption (`assumed: true`), pipeline continues
  The pipeline does not stop for stakeholder availability.

### Step 3b — Conflict resolution (targeted synchronous sessions)

After async responses consolidate, invoke `po.stakeholder-interviewer` only for:
- Requirements in conflict between stakeholders
- Items marked `needs-discussion`
- High-ambiguity gaps that async could not resolve

Sessions are 30–45 minutes, agenda-driven from the conflict list. Not a re-run
of the full discovery process.

### Step 4 — Requirements elicitation (parallel)

Invoke simultaneously:
- `po.business-analyst` — processes interview notes + Phase 0 qualification
  responses. Drafts compliance NFRs from Phase 0 `compliance_frameworks_implicated`.
- `po.kpi-designer` — seeds from Phase 0 OKR IDs, fills gaps from interview goals.

### Step 4b — Discovery summary and capability alignment (T33)

After async responses are consolidated and BA/KPI outputs are complete, the EA Business
Requirements Lead produces a **Discovery Summary** before drafting the full requirements
specification. This is a mandatory checkpoint — do not proceed to SMART validation without it.

**Discovery summary must cover:**
1. **Business problem restatement** — confirm understanding matches submitter intent (one paragraph)
2. **Capability impact** — list capabilities from Phase 0 dependency impact `capability_impact` block; confirm with Business Architect that the capability model is accurate
3. **Stakeholder coverage** — confirm all stakeholder groups have been consulted or documented as assumed
4. **Scope boundaries** — what is explicitly in scope, what is explicitly out, what remains undecided
5. **Assumptions** — all `assumed: true` requirements listed with their assumption basis
6. **Open questions** — anything that cannot be resolved until Phase 2 (design questions, not requirements questions)
7. **Risks inherited from Phase 0** — pre-mortem response and Phase 0 risk signals that became requirements or constraints
8. **Confidence level per section** — each section rated high / medium / low with reason

**Stakeholder confirmation step (blocking):**
Present the discovery summary to:
- **Benefit owner** — confirm the business problem restatement is accurate
- **Business Architect** — confirm capability impact list is correct and complete

Do not proceed to Step 5 (SMART validation) until both have confirmed or their review has timed out (3 business days, then document as `assumed: true` with name and date).

Log confirmation or timeout as a governance event in the initiative record.

### Step 5 — Compliance NFR verification (EA Business Requirements Lead)

Verify that every framework in Phase 0 `compliance_frameworks_implicated` has
at least one NFR in the BA output. If any is missing → return to BA with the
specific framework to draft an NFR.

### Step 6 — SMART validation (sequential)

Run `smart-requirements` skill on every requirement from Steps 4–5.

For every failure: return to PO with suggested rewrite. PO adopts or escalates.
Repeat until all requirements pass or are removed from scope with a documented reason.

### Step 7 — Overlap briefing (EA Business Requirements Lead)

If Phase 0 `overlap_detected` is non-empty: brief relevant stakeholders on
each overlap. Record their decision (absorb / exclude / coordinate) in the
requirements specification `supply_chain_constraints`.

### Step 8 — Acceptance criteria and MVP scoping (parallel)

Invoke simultaneously:
- `po.acceptance-criteria-writer` — Given/When/Then ACs for all Must Have stories.
  Returns stories needing splitting before completing.
- `po.mvp-scoper` — applies five cuts (value, risk, constraint, dependency,
  market-timing). Anchors to Phase 0 preliminary effort estimate.

Stories flagged for splitting: PO decides, updates requirement list, re-runs AC writer.

### Step 9 — RACI finalization

Run `stakeholder-raci` skill. Resolve any blocking RACI gaps before proceeding.

### Step 10 — requirements specification assembly (EA Business Requirements Lead)

Synthesize all sub-agent outputs into the requirements specification. The spec must reference:
- `demand_assessment_id: DA-XXXX`
- `initiative_id: INIT-XXXX`
- Each Phase 0 OKR ID in at least one KPI link
- Each Phase 0 compliance framework in at least one NFR

Transition requirements specification to `under_review`.

### Step 11 — Human sign-off ← CHECKPOINT

Present requirements specification to:
- **Enterprise Architect** — accountable sign-off (required before Gate 1→2)
- **Named business stakeholders** (benefit owner + key domain representatives) — confirm requirements reflect their needs
- **IT domain leads** from the impacted teams list — confirm technical feasibility of requirements as stated

**Enterprise Architect must approve before Gate 1→2 runs.**
Business stakeholder and IT domain lead sign-off is required but the Enterprise Architect
is the single approval authority for the gate.

Rejection → return to Step 4 with feedback. Log rejection reason and changed requirements.

### Step 12 — Gate 1-2 (automated)

DPC invokes gate-1-2.

**PASS** →
1. Delivery Pipeline Coordinator invokes `dpc.phase-report-generator` with all Phase 1 artifacts, gate result, and recipient list.
   Phase report (PHSR-XXXX) produced and dispatched before Phase 2 starts.
   Recipients: Enterprise Architect (owner), benefit owner, Business Architect, IT domain leads, Delivery Pipeline Coordinator.
2. Notify all IT domain leads from the `impacted_teams` list whose systems appear in `affected_systems`.
3. Delivery Pipeline Coordinator confirms Enterprise Architect sign-off is recorded before triggering Phase 2.
4. Delivery Pipeline Coordinator triggers Phase 2.

**FAIL** → return specific gaps to PO. Fix and re-run from Step 10.


---

# Phase 2 workflow: Solution architecture

**Trigger:** Gate 1→2 passes and Enterprise Architect sign-off on requirements specification is confirmed.
**Owner:** Enterprise Architect (accountable — signs off before Gate 2→3)
**Lead agent:** EA Architecture Lead (`phase-2-coordinator`)
**Collaborators:**
  - Solution Architect — practitioner; produces C4 models, integration contracts, solution design
  - Technical Architect — mandatory standards reviewer
  - Business Architect — reviews that solution design serves Phase 1 business outcomes
  - IT domain leads — consulted on integration feasibility and change window constraints
**Human checkpoints:** 1 (Enterprise Architect sign-off on solution design before Gate 2→3)
**Gate:** gate-2-3

---

## Pre-conditions

Before Phase 2 starts, the DPC confirms:
- POS-XXXX (requirements specification) status is `approved`
- Traceability matrix shell exists (all must/should requirements listed, no components yet)
- If brownfield: CSA-XXXX (current state architecture) exists from Phase 1
- If early architect involvement: SOB-XXXX (solution options brief) exists from Phase 1
- If vendor evaluation required: VBP-XXXX exists with sourcing and legal review status
  at minimum `in-progress` (Gate 2-3 will check this)

---

## Steps

### Step 1 — Phase 0 and Phase 1 context read

EA Architecture Lead reads the full context package before briefing the SA:

| Artifact | What to extract |
|---|---|
| DA-XXXX | brownfield_greenfield · compliance_frameworks_implicated · vendor_evaluation_required · Phase 0 risk pre-mortem |
| POS-XXXX | All must/should requirements · NFRs · MVP scope · supply_chain_constraints · assumed requirements |
| CSA-XXXX (if brownfield) | Current system architecture · integration contracts that will be modified · breaking change risks |
| SOB-XXXX (if early involvement) | Solution options already assessed · recommended approach from Phase 1 architect |
| VBP-XXXX (if vendor eval) | Vendor shortlist · data classification · integration scope · review status per team |

If CSA-XXXX or SOB-XXXX exist, the SA reads them before starting design work.
The Phase 1 architecture liaison may have already evaluated approaches — the SA
builds on that work, not over it.

Brief SA with: full context package + relevant principles + pattern catalog pointer.

### Step 2 — Pre-design research (parallel)

SA invokes simultaneously:
- `sa.solution-researcher` — check approved pattern catalog first; research alternatives only if gaps
- `sa.dependency-mapper` — map upstream/downstream system dependencies; consume Phase 0 dependency analysis

If brownfield, dependency mapper reads CSA-XXXX as its primary input for existing contracts.
If SOB-XXXX exists, solution researcher reads it before doing any independent research.

### Step 3 — C4 modeling and integration design (parallel)

SA invokes simultaneously:
- `sa.c4-modeler` — produce C4 Level 1 (system context), Level 2 (containers),
  Level 3 (components for critical containers), Level 4 (code-level for highest-risk components only)
- `sa.integration-architect` — produce interface contracts and data flows for every
  container-to-container communication; every contract must have at least one error response defined

SA begins populating the traceability matrix as each component is defined.
Do not wait until Step 6 — trace as you go.

### Step 4 — Specialist patterns (conditional, parallel)

- `sa.digital-twin-designer` — if OT/IT convergence, physical state modeling, or IoT in scope
- `sa.computing-pattern-designer` — always; selects computing pattern per component
- `sa.vendor-selector` — if vendor_evaluation_required or if design requires a vendor component
  not evaluated in Phase 1. Reads VBP-XXXX and SOB-XXXX if they exist.
  Produces a vendor evaluation report with ranked recommendation.
- `sa.tool-analyst` — for specific tooling choices that need assessment

### Step 5 — Risk, cost, timeline (parallel then sequential)

Run in parallel:
- `sa.risk-analyst` — produces risk register; all critical risks must have mitigation before proceeding
- `sa.tco-estimator` — produces 3-year TCO; flags if estimate deviates >25% from Phase 0 preliminary

Then sequentially (uses risk output):
- `sa.timeline-estimator` — produces phased delivery timeline; applies risk buffers per sa.risk-analyst output

If TCO deviates significantly from Phase 0: EA Architecture Lead flags to DPC before proceeding.
The PO and business stakeholders may need to re-scope before the design is submitted for review.

### Step 6 — Traceability check

EA Architecture Lead invokes `traceability-validator` skill.

**Pass condition:** 100% of must and should requirements have ≥ 1 named architecture component.
**On fail:** return specific missing traces to SA. SA updates design. Re-run. Max 3 cycles.

### Step 7 — Technical Architect review ← MANDATORY

SA submits complete solution design package via `submit_review_request`:
- C4 diagrams (all levels)
- Integration design with all contracts
- Risk register (no unmitigated critical risks)
- TCO estimate
- Timeline estimate
- Traceability matrix (100% coverage confirmed)

TA invokes `ta.pattern-scout` and reviews for:
- Standards compliance (every component against approved technology list)
- NFR completeness (all requirements specification NFRs assigned to components with measurable thresholds)
- Security posture (data classification on all components; auth on all integration contracts)
- Operational viability (monitoring, runbooks, health checks planned)

Returns `approved` | `approved_with_conditions` | `blocked` with specific ADR IDs or
standard IDs for every finding. Cannot approve if `security_classification` is unspecified
on any component handling internal-or-above data.

If blocked → SA revises. Max 3 revision cycles before DPC escalates to EA.
If approved_with_conditions → SA records conditions as design assumptions; conditions
surface at Gate 2-3 for the human approver.

### Step 8 — Enterprise Architect review (conditional)

Trigger: design is cross-domain (affects >2 business domains) OR
platform-level (modifies a strategic platform: Shopify, OHM, MuleSoft, ServiceNow, Ardoq).

EA reviews for strategic alignment and roadmap fit. Returns endorsement or concerns.
Concerns at this stage are advisory — the SA may proceed but must note them.

### Step 9 — Human sign-off ← CHECKPOINT

Present the solution design package to:
- **Enterprise Architect** — accountable sign-off (required before Gate 2→3)
- **Technical Architect** — standards review result already provided in Step 7; this is final acknowledgement
- **Business Architect** — business outcome traceability confirmed
- **Named IT domain leads** from the impacted teams list — solution design impact confirmed

Package presented:
- Solution design summary (one page — business language for EA sign-off)
- Technical Architect review result and any conditions
- Traceability coverage report (100%)
- Risk register summary
- TCO vs Phase 0 estimate (with variance explanation if applicable)
- Vendor evaluation recommendation (if applicable)

**Enterprise Architect must approve before Gate 2→3 runs.**

IT domain leads (platform, infrastructure, security) notified — solution design finalised.

### Step 10 — Gate 2-3 (automated)

DPC invokes gate-2-3 (10 checks).

**PASS** →
1. DPC invokes `dpc.phase-report-generator` with all Phase 2 artifacts, gate result, and recipient list.
   Default recipients: benefit owner, DPC, EA, TA reviewer, Phase 2 sign-off approver, platform IT lead,
   infrastructure IT lead, security IT lead.
2. IT leader notifications sent (platform, infra, security) — solution design finalised.
3. Human checkpoint: human approves solution design before Phase 3 starts.
4. DPC advances to Phase 3.

**FAIL** → specific gaps returned to EA Architecture Lead.

Gate retry cap: 3 cycles. On 3rd failure, DPC escalates to program sponsor.

---

# Phase 3 workflow: Compliance and validation

**Trigger:** Gate 2→3 passes.
**Owner and lead:** Enterprise Architect (leads directly in Phase 3)
**Collaborators:**
  - Legal — data processing agreements, contractual compliance, IP review
  - Security IT lead — security assessment, third-party risk management, penetration test requirements
  - Finance — capital expenditure approval confirmation, cost control sign-off
  - IT domain leads — any domain-specific compliance obligations
  - Solution Architect — available to clarify design intent during compliance review
**Human checkpoints:** 1 (compliance contract sign-off — Enterprise Architect + Legal + Security)
**Gate:** gate-3-4

Delegates to `orchestration/workflows/governance/governance-preflight.md` and `orchestration/workflows/governance/compliance-lifecycle.md`.

The Delivery Pipeline Coordinator briefs the Enterprise Architect with the approved solution design, requirements specification, and traceability matrix. Phase 3 steps:

1. **Governance pre-flight** — run governance-router + enterprise-alignment check in parallel
2. **Compliance validation** — run compliance-validator + compliance-mapper skill against all
   frameworks implicated in Phase 0 and Phase 1
3. **External team consultations** (parallel — do not block each other):
   - Legal: data processing agreement requirements, contractual compliance, IP review
   - Security IT lead: security assessment, third-party risk management confirmation, penetration test scope
   - Finance: capital expenditure approval confirmation (if not already secured)
   - IT domain leads: any domain-specific compliance obligations not covered by standard frameworks
4. **Risk mitigation** — run risk-mitigation-tracker; consolidate findings from compliance validation
   and all consultation responses into a single risk register
5. **Compliance contract** — generate compliance contract (compliance-contract-generator skill)
6. **Human compliance sign-off** — Enterprise Architect + Legal + Security sign the compliance contract
   (per compliance-lifecycle workflow). Finance confirms capital expenditure approval.
7. **Traceability update** — add compliance control links to the traceability matrix
8. **Safety validation** — if functional safety in scope
9. **Gate 3→4**

---

# Phase 4 workflow: Development handoff

**Trigger:** Gate 3-4 passes.
**Lead agent:** Handoff Generator
**Human checkpoints:** 1 (handoff sign-off, before Gate 4-dev runs)
**Gate:** gate-4-dev

---

## Steps

### Step 1 — Gap analysis
Handoff Generator reads all Phase 1-3 artifacts. Identifies any ambiguities or gaps that would prevent producing a complete spec. Raises `ask_clarification` for each gap (blocking). Does not produce specs until all gaps are resolved.

### Step 2 — Component specs (parallel)
Invoke `hg.component-spec-writer` for every container in the C4 Level 2 diagram, simultaneously.

### Step 3 — API contracts (parallel)
Invoke `hg.api-contract-bundler` for every integration point in the integration design, simultaneously.

### Step 4 — Deployment strategy
Invoke `hg.devops-packager` once.

### Step 5 — Scaffolding (optional)
Invoke `hg.scaffolding-generator` if in scope.

### Step 6 — Bundle and traceability
Run `handoff-bundler` skill. This assembles the bundle, runs the phase 4 traceability check, and generates the README.

If completeness gaps exist → return to the relevant sub-agent for the specific fix.

### Step 7 — Human sign-off ← CHECKPOINT
Present the handoff bundle (README + completeness report + traceability coverage) to human for approval.

### Step 8 — Gate 4-dev (automated)
Delivery Pipeline Coordinator invokes gate-4-dev.

**If PASS** →
1. DPC invokes `dpc.phase-report-generator` with the full handoff bundle, gate result,
   and the widest recipient list in the pipeline: benefit owner, DPC, EA, TA, all domain IT leads,
   and delivery team leads. This is the report the delivery team receives alongside the handoff bundle.
2. Human checkpoint: human approves handoff bundle before dev teams receive it.
3. DPC marks initiative `handoff-complete` and delivers bundle to dev teams.

**If FAIL** → Handoff Generator fixes only the specific failing artifacts. Re-run gate on those items only.

---

# Dev loopback workflow

**Trigger:** Developer raises a question after receiving the handoff bundle.
**Lead agent:** Dev Query Triage
**No gate** — resolutions are patched directly into the handoff bundle.

1. Developer creates a query (via Delivery Pipeline Coordinator intake)
2. `dev-query-triage` classifies the query
3. If `handoff-error` → Handoff Generator patches the specific artifact
4. If `requirements-gap` / `architecture-gap` / `compliance-gap` → Delivery Pipeline Coordinator routes to the appropriate phase lead
5. Phase lead produces a resolution and returns it to the Delivery Pipeline Coordinator
6. Handoff Generator updates the affected artifact with the resolution
7. Resolution is logged to the initiative registry
8. Developer is notified that the handoff has been updated
