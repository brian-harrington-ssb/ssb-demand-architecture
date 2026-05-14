# TODO — Active work items

This file tracks the current sprint. Move completed items to CHANGELOG.md.
Items are ordered by dependency — earlier items unblock later ones.

---

## ✓ Completed in v2.1.0 — Phase 0 and Phase 1

These items have been addressed. Full detail in CHANGELOG.md.

| Item | Description | Files changed |
|---|---|---|
| T16 | Output contract enforcement — 4 hard rules in every Phase 0 sub-agent MUST NOT | All 5 Phase 0 sub-agent AGENT.md files |
| T17 | Structural gate validation — VALIDATION_REPORT format, rule IDs G01-01–23, STRUCT-01–04, BLV-01–04 | `orchestration/gates/gate-agents.md`, new `shared/artifacts/quality/gate-rules.md` |
| T18 | Blocklist — platitudes, weasel words, placeholders with enforcement in Step 15 and gate | New `shared/artifacts/quality/blocklists.md`, `agents/demand-intake/AGENT.md` |
| T20 | Input contract validation — payload checks before sub-agent dispatch in MUST rules | `agents/demand-intake/AGENT.md` |
| T22/BLV-01 | Composite score arithmetic verification at Step 8 | `agents/demand-intake/AGENT.md`, gate-rules.md |
| T23 | Citation integrity — UNVERIFIED tag in output contracts, citation honesty rule | All 5 Phase 0 sub-agent AGENT.md files |
| T24 | Confidence cap rules — no-actuals, OKR missing, Ardoq unavailable, benefit unknown | `shared/artifacts/demands/scoring-config.yaml` |
| T32 | Per-section completeness rubrics (100/75/50/25/0%) for all 4 scoring dimensions | `shared/artifacts/demands/scoring-legend.md` |
| T33 | Discovery summary checkpoint in Phase 1 Step 4b — mandatory before spec is drafted | `orchestration/workflows/phases/phase-workflows.md`, `agents/product-owner/AGENT.md`, `agents/product-owner/sub-agents/stakeholder-interviewer/AGENT.md`, `orchestration/gates/gate-agents.md` (checks 18–20) |
| Ardoq capability + people | Capability model traversal and `find_stakeholders` call added to dependency-impact-analyzer | `agents/demand-intake/sub-agents/dependency-impact-analyzer/AGENT.md` |

---

---

## Immediate — unblocks Phase 0 accuracy

### T01 — Populate OKR register
**File to create:** `shared/artifacts/okrs.md`
**Why:** `di.strategic-alignment-scorer` reads this file for the 35%-weight scoring
dimension. Without real OKR IDs the scorer operates on inference and returns
`confidence: low` on every demand. This is the single highest-value data addition.
**What:** 6–10 current SSB OKRs with ID, objective, key results, value stream, owner.
**Owner:** DPC + Strategy team
**Blocks:** accurate strategic alignment scoring

### T02 — Populate compliance obligation register
**File to create:** `shared/artifacts/compliance-register.md`
**Why:** `di.delivery-risk-assessor` cross-checks `affected_systems` against this
register to auto-populate `compliance_frameworks_implicated`. Without it the agent
relies on submitter-declared flags, which are unreliable.
**What:** At minimum: Major retailer compliance standards, PCI-DSS (Shopify/payment), GDPR/CCPA (DTC),
EDI standards (supply chain). Map each framework to the SSB systems that trigger it.
**Owner:** Security + Legal
**Blocks:** accurate compliance pre-screening in Phase 0

### T03 — Populate technology roadmap
**File to create:** `shared/artifacts/roadmap.md`
**Why:** `di.strategic-alignment-scorer` checks `roadmap_status` (on-roadmap /
adjacent / off-roadmap). Without a real roadmap the scorer cannot set this reliably.
Band C on-roadmap demands get promoted to Band B — that rule is inert without content.
**What:** Current roadmap items by value stream, with IDs (RM-XXX) and status.
Doesn't need to be exhaustive — 10–15 active items is enough to make scoring meaningful.
**Owner:** EA + CTO office
**Blocks:** roadmap promotion override rule, Band C → Band B promotion

### T04 — Validate scoring weights against historical demands
**Why:** Scoring weights (Strategic 35%, ROI 30%, Risk 20%, Dependency 15%) and
Band thresholds (A ≥ 4.0, B ≥ 3.0) are generic starting points. They've never
been calibrated against real SSB decisions.
**What:** Take 5–10 historical IT decisions (approved, deferred, rejected), run them
through the scorer manually, check whether outputs match what experienced humans decided.
Adjust weights in `shared/artifacts/demands/scoring-config.yaml` if distribution
is wrong (e.g. everything scores Band B = not differentiating).
**Owner:** DPC + Architecture lead
**Blocks:** trustworthy Phase 0 routing

---

## Phase 3 — next phase to specify

### T05 — Phase 3 EA compliance chain — full specification
**Files to update:**
- `agents/enterprise-architect/AGENT.md` — full persona, MUST/MUST-NOT rules
- `agents/enterprise-architect/sub-agents/compliance-validator/system-prompt.md` → rename to `AGENT.md`, fully specify
- `agents/enterprise-architect/sub-agents/governance-router/system-prompt.md` → rename to `AGENT.md`, fully specify
- `agents/enterprise-architect/sub-agents/regulatory-auditor/system-prompt.md` → rename to `AGENT.md`, fully specify
- `orchestration/workflows/phases/phase-workflows.md` — Phase 3 steps (currently a stub)
**Why:** Phase 3 is a gate blocker — nothing reaches Phase 4 without a signed
compliance contract. The agent shells exist but have no behavioral rules or output schemas.
**Dependencies:** T02 (compliance register) should be populated first so the
compliance validator knows what frameworks to check against.
**Key design decisions needed:**
  - Which compliance frameworks does SSB actually need to check? (GDPR, PCI-DSS, SDAS, EDI)
  - Who is the named human approver for compliance contracts? (CISO? General Counsel?)
  - Is there a fast-track path for low-risk greenfield demands?

### T06 — Phase 3 risk register and governance workflow
**Files:** `shared/skills/risk-mitigation-tracker/SKILL.md` (currently a stub),
governance workflow files referenced but missing:
`orchestration/workflows/governance/governance-preflight.md`
`orchestration/workflows/governance/compliance-lifecycle.md`
**Why:** The Phase 3 workflow references these files but they don't exist.
**Dependencies:** T05

---

## Phase 4 — after Phase 3

### T07 — Phase 4 Handoff Generator — full specification
**Files to update:**
- `agents/handoff-generator/AGENT.md`
- All 6 sub-agent AGENT.md files under `agents/handoff-generator/sub-agents/`
- Phase 4 workflow in `orchestration/workflows/phases/phase-workflows.md`
**Key design decision:** The solution-approach-generator and business-case-generator
produce SSB-branded HTML. The templates are already defined (examples exist
in `docs/deliverables/`). The agents need to know how to populate them from the
upstream artifacts.
**Dependencies:** T05, T06

---

## Integrations

### T08 — ServiceNow webhook automation
**File:** `run_pipeline.py` + new `src/arch_agents/pipeline/sn_webhook.py`
**Why:** Currently the DPC manually monitors the ServiceNow Demand queue and
kicks off Phase 0. The SN automation note in the workflow says to implement a
webhook. This removes the only remaining manual step in Phase 0 entry.
**What:** SN webhook handler that fires when an Idea is promoted to a Demand.
Creates the demand record and triggers Phase 0 automatically.
**Owner:** IT / DevOps

### T09 — Microsoft 365 MCP connection
**Why:** 54 communications are fully drafted in `docs/suite/draft-communications.html`
with `{{token}}` syntax ready for substitution. The moment an M365 MCP connector
is available, these can be wired up.
**What:** Add `send_email` tool grant to relevant agents (demand-intake,
product-owner, it-leader-notify skill). Update `.env.example` M365 vars.
**Blocked by:** M365 MCP connector availability

### T10 — SharePoint publishing for HTML deliverables
**Why:** Solution Approach and Business Case HTML files are currently downloaded
manually. They should publish automatically to a SharePoint library when generated.
**What:** Implement `SHAREPOINT_*` config in `src/arch_agents/tools/sharepoint.py`
and add `publish_to_sharepoint` tool grant to `hg.solution-approach-generator`
and `hg.business-case-generator`.
**Owner:** IT / DevOps

---

## Reference data (ongoing)

### T11 — Ardoq application records alignment
**Why:** `di.demand-classifier` and `po.stakeholder-mapper` query Ardoq for
application records. The quality of brownfield classification and stakeholder
mapping depends on Ardoq being current and complete for SSB's actual system landscape.
**What:** Verify Ardoq has active records for: Shopify (B2C, B2B/Companies),
OHM, MuleSoft, ServiceNow, Ardoq itself, key supply chain systems. Lifecycle
status must be accurate (deprecated/decommissioned vs active).
**Owner:** EA + platform teams

### T12 — Enhancement threshold calibration
**Why:** The 160-hour threshold in `scoring-config.yaml` is generic. SSB teams
have different actual bandwidth — a 160-hour enhancement might fill the Shopify
B2B team's entire quarter.
**What:** Agree on a per-team threshold with DPC. May need to be a range (80hrs
for small teams, 160hrs for larger teams) or a capacity-percentage model.
Update `scoring-config.yaml:enhancement.max_hours` when agreed.
**Owner:** DPC + delivery team leads


---

## Enterprise initiative types — new demand types

*Sourced from `docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md` (2026-05-09).
These extend the pipeline to handle the full spectrum of enterprise architecture work,
not just new greenfield capabilities.*

### T13 — Discovery & Assessment demand type (pre-Phase-0 track)
**Why:** The single most foundational gap. Every brownfield demand type in the planning
doc requires understanding the current state first. Right now brownfield classification
relies on Ardoq being complete (T11). When Ardoq is incomplete the classifier degrades
silently — brownfield_greenfield defaults to `unknown`, early architect involvement isn't
triggered, and current-state documentation isn't required. A Discovery track produces
a populated Ardoq record and current-state architecture document *before* Phase 0 begins.
**What:**
- New `demand_type: discovery` value in demand schema and legend
- New pre-Phase-0 `discovery-track` pipeline path in scoring-config.yaml
- `di.discovery-coordinator` sub-agent (or standalone agent) that:
  - Reads available docs (markdown, PDF, Wiki exports, IaC) from any location
  - Queries Ardoq for existing records (partial or missing)
  - Produces a Current State Architecture document (CSA-XXXX stub)
  - Updates or creates Ardoq application records
  - Confirms `brownfield_greenfield` classification before Phase 0 scoring runs
- Output feeds directly into Phase 0 as the current-state context package
**Dependencies:** T11 (Ardoq alignment) is a parallel track — T13 helps complete T11,
and T11's completeness improves T13's output quality
**Blocks:** Accurate brownfield classification for any demand touching undocumented systems
**Reference:** `docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md` — Section 1
(Discovery & Assessment), Section 2 (Brownfield Integration)

### T14 — Consolidation & Rationalization demand type
**Why:** Portfolio rationalization, post-M&A application consolidation, and vendor
consolidation do not fit any existing SSB demand type. `replace-legacy` assumes you're
replacing with something; pure decommission-with-archival has no clean path. Consolidation
has a distinct scoring model: TCO per application, functional overlap score, and a
decommission-with-archival output that existing Phase 4 doesn't produce.
**What:**
- New `demand_type: consolidation` value in demand schema, legend, and scoring-config
- Enterprise label: [Consolidation & Rationalization]
- Scoring adjustments: ROI scorer uses TCO comparison model (not benefit/cost); strategic
  alignment scorer checks portfolio balance (eliminating duplication = positive signal)
- Phase 4 gains a `hg.decommission-runbook-generator` output path
- Phase 0 classifier: `consolidation` → always brownfield, always project track,
  early architect involvement
**Dependencies:** T03 (technology roadmap — needed to identify what's worth keeping),
T11 (Ardoq — needed to map all systems before rationalising)
**Reference:** `docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md` — Section 6
(Consolidation & Rationalization), Section 8 (Decommissioning & Sunset)

### T15 — Disaster Recovery & Business Continuity demand type
**Why:** DR/BC has a structurally different scoring model, Phase 3 path, and Phase 4
output compared to any existing demand type. Forcing it into `security-remediation`
loses: RTO/RPO gap scoring, downtime cost in the ROI model, the DR runbook as a
Phase 4 deliverable, and the compliance mandate path (some industries require DR
capabilities by regulation). The planning doc identifies DR/BC as meaningfully
distinct from security remediation.
**What:**
- New `demand_type: dr-bc` value in demand schema, legend, and scoring-config
- Enterprise label: [Disaster Recovery & Business Continuity]
- ROI scorer extension: downtime cost model (revenue loss per hour × RTO gap hours)
- Phase 1 gains: Business Impact Analysis (BIA) as a required Phase 1 deliverable
- Phase 4 gains: DR runbook and drill plan as output types
- Phase 0 classifier: `dr-bc` → always project track; regulatory_complexity elevated
  if industry mandate applies
**Dependencies:** T02 (compliance register — needed to detect industry-specific DR mandates),
T05 (Phase 3 spec — DR/BC has distinct compliance path)
**Reference:** `docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md` — Section 11
(Disaster Recovery & Business Continuity)

---

## Quality Control — implementation queue

*Sourced from `docs/planning/QUALITY_CONTROL_METHODOLOGY.md`.
Work through these in order — each layer builds on the one before it.
See PLANNING.md QC section for architectural context.*

### ✓ T16 — Layer 4: Output contract enforcement — DONE in v2.1.0
**Why first:** Format violations in sub-agent outputs cause silent cascading failures.
The orchestrator cannot reliably parse structured blocks if agents emit prose preambles.
This is the highest-risk gap in the current suite — it requires no new agents, just
rules added to existing agents.
**What:**
- Add 4 hard output contract rules to every Phase 0 sub-agent MUST NOT section:
  (1) no preamble before the structured block, (2) no prose contamination inside the block,
  (3) structured block is the complete answer — no summary after it,
  (4) self-check format before emitting
- Add designated output header to each sub-agent (first line of output must be the section name)
- Document anti-patterns in each agent: "Here is my analysis...", "In summary...", "Based on..."
- Add `shared/artifacts/quality/output-contracts.md` defining the contract per agent type
**Files:** All 9 Phase 0 sub-agent AGENT.md files + demand-intake AGENT.md
**Owner:** Pipeline spec author
**Blocks:** All other QC layers (no point validating malformed output)

### ✓ T17 — Layer 1: Structural validation rules — DONE in v2.1.0
**Why:** Gate 0→1 is 23 prose-described checks. The methodology requires grep-based rules
with explicit IDs, detection commands, pass criteria, and evidence output. Currently
an agent can claim all 23 checks passed without showing evidence — the
anti-self-attestation rule is not enforced.
**What:**
- Convert Gate 0→1 prose checks to rule format: G01-01 through G01-23
- Each rule gets: id, name, detection (grep/check command), pass_criterion, fail_message
- Gate agent produces a `VALIDATION_REPORT` block (not a prose list)
- Add `STRUCT-XX` rules for hygiene: no `[TBD]`, no empty rationale fields, no null scores
- Add `shared/artifacts/quality/gate-rules.md` as the canonical rule definitions file
**Files:** `orchestration/gates/gate-agents.md`, new `shared/artifacts/quality/gate-rules.md`
**Dependencies:** T16 (output contracts must work before adding more validation layers)

### ✓ T18 — Layer 5: Blocklist — DONE in v2.1.0
**Why:** LLMs naturally produce "where applicable", "as needed", "industry best practice",
and `[TBD]` in outputs. Nothing currently catches this before the demand assessment
reaches the benefit owner. The methodology defines these as zero-tolerance blocklists.
**What:**
- Create `shared/artifacts/quality/blocklists.md` with three lists:
  - Platitudes: "industry best practice", "robust solution", "future-proof", "enterprise-grade", etc.
  - Weasel words: "may", "might", "should consider", "where applicable", "if applicable", etc.
  - Placeholders: "[TBD]", "[TODO]", "[PLACEHOLDER]", "FIXME", "<TODO>", "XXX"
- Add blocklist check to Step 15 self-check in demand-intake agent
- Add to gate-0-1 as HYGIENE rules (STRUCT layer)
- Define grep patterns for each list
**Files:** New `shared/artifacts/quality/blocklists.md`, `agents/demand-intake/AGENT.md`
**Dependencies:** T17

### T19 — Layer 2: Semantic output reviewer sub-agent (`di.output-reviewer`)
**Why:** No agent currently reads completed scoring outputs and asks: are rationales
specific? Do scores match the rubric? Are there internal contradictions? A demand
assessment where every scorer gave a 4 with one-line rationales should be flagged —
but nothing catches this today.
**What:**
- New sub-agent: `agents/demand-intake/sub-agents/output-reviewer/AGENT.md`
- Role: read-only reviewer — never modifies content
- Runs after all 5 scoring agents (estimator + 4 scorers) complete, before demand
  assessment is assembled
- Checks: rationale specificity (cites evidence?), score-rubric alignment, internal
  contradictions between scorer outputs, confidence claims vs evidence available
- Produces `SEMANTIC_REVIEW_RESULT` block: PASS/FAIL with findings per check
- Failure → demand intake agent regenerates the failing scorer's output
- Cap: 3 rounds, then flag for human reviewer
**Files:** New `agents/demand-intake/sub-agents/output-reviewer/AGENT.md`
**Dependencies:** T17, T18

### ✓ T20 — Layer 0: Input contract validation — DONE in v2.1.0
**Why:** All five QC layers validate what agents produce. None validate what they receive.
Bad input produces correctly-structured garbage that passes every downstream check.
**What:**
- Add `input_contract` block to every Phase 0 sub-agent spec defining required fields,
  types, and source agents
- Define the anti-garbage-in rule explicitly: agents MUST refuse to run on invalid input
- Add input validation step to Phase 0 workflow (before each sub-agent invocation)
- Cover the highest-risk inputs: `preliminary_estimate` from estimator (consumed by
  roi-analyst and risk-assessor), `demand.expected_benefit` (consumed by roi-analyst),
  `impacted_teams` (consumed by it-leader-notify)
**Files:** All consuming sub-agent AGENT.md files, `orchestration/workflows/phases/phase-0-demand-intake.md`
**Dependencies:** T16

### T21 — Layer 6: Cross-agent consistency validation
**Why:** Four scoring agents run in parallel. Their outputs can individually be valid
but collectively contradictory. No current check catches: blast radius score 2 with
6 high-impact teams; technology "proven" with zero actuals; shared field set by
two agents simultaneously.
**What:**
- New sub-agent: `agents/demand-intake/sub-agents/cross-agent-validator/AGENT.md`
- Runs after all parallel scorers complete, before Step 7 (classification)
- Implements CA-01 (blast radius vs team count), CA-02 (tech readiness vs actuals),
  CA-03 (authority conflicts)
- Produces `CROSS_AGENT_VALIDATION_RESULT` block
- BLOCKING conflicts halt assembly; WARNINGS surface in demand assessment quality block
**Files:** New `agents/demand-intake/sub-agents/cross-agent-validator/AGENT.md`
**Dependencies:** T17, T19

### ✓ T22 — Business logic validator — PARTIALLY DONE in v2.1.0 (BLV-01–04 rules added; standalone pre-gate step pending)
**Why:** Scoring formula, enhancement track eligibility, override rule completeness,
and Band D rejection are deterministic checks too specific for grep and too simple
for LLM judgment. Nothing currently verifies the composite score is arithmetically
correct or that all six enhancement track conditions were checked.
**What:**
- Add `BLV` rules to gate-0-1 (or as a pre-gate validation step):
  - BLV-01: Composite score formula verification (tolerance 0.01)
  - BLV-02: Enhancement track eligibility (all 6 conditions)
  - BLV-03: Override rule completeness (all rules in scoring-config checked)
  - BLV-04: Band D rejection enforcement
- Add BLV check to demand-intake Step 8 (after composite scoring, before routing)
**Files:** `orchestration/gates/gate-agents.md`, `agents/demand-intake/AGENT.md`,
new `shared/artifacts/quality/business-logic-rules.md`
**Dependencies:** T17

### ✓ T23 — Citation integrity — PARTIALLY DONE in v2.1.0 (UNVERIFIED tag + output contract rules added; OKR cross-reference check pending T01)
**Why:** Agents cite ServiceNow record IDs, OKR IDs, and principle IDs that may not
have been queried or may not exist. The estimator can write "sourced from SN-0183"
without having called ServiceNow. The strategic alignment scorer can cite "OKR-2026-02"
when the OKR register is unpopulated.
**What:**
- Implement CIT-03 as a hard rule in the effort-cost-estimator: if `actuals_sn_records`
  is empty, conservative must be at least 1.5× optimistic — enforced in output-reviewer
- Add OKR register cross-reference check: any OKR-XXXX cited must exist in
  `shared/artifacts/okrs.md` (once T01 is populated)
- Add tool call verification note to all agents that query external systems:
  "only cite sources you actually queried in this run"
- Define `UNVERIFIED` citation tag for use when records cannot be confirmed
**Files:** `agents/demand-intake/sub-agents/effort-cost-estimator/AGENT.md`,
`agents/demand-intake/sub-agents/roi-analyst/AGENT.md`,
`agents/demand-intake/sub-agents/strategic-alignment-scorer/AGENT.md`
**Dependencies:** T01 (for OKR verification to work), T19 (output reviewer checks citations)

### ✓ T24 — Confidence calibration enforcement — DONE in v2.1.0
**Why:** Confidence levels (high/medium/low) are currently self-reported with no
enforcement of the formal definitions added to the methodology. Agents claim
"high confidence" meaning "I didn't find contradictions" rather than
"I have positive evidence."
**What:**
- Add confidence cap rules to scoring-config.yaml:
  - `actuals_sn_records: []` → effort estimate confidence capped at low
  - OKR register unpopulated → strategic alignment confidence capped at medium
  - Ardoq unavailable → brownfield classification confidence capped at low
  - `expected_benefit.confidence: unknown` → ROI score capped at 3
- Add confidence calibration check to output-reviewer (T19)
- Update scoring-legend.md with formal confidence definitions
**Files:** `shared/artifacts/demands/scoring-config.yaml`,
`shared/artifacts/demands/scoring-legend.md`
**Dependencies:** T19

### T25 — Artifact versioning and staleness detection
**Why:** When a demand record is amended (e.g. affected_systems updated after Phase 1
architect review), all derived artifacts become stale. Nothing currently marks them
as such. A Gate 2→3 check can pass on a solution design built from an outdated
requirements spec.
**What:**
- Add `version`, `source_artifacts` (with hashes), and `stale` fields to all
  artifact schemas
- Add change propagation rules to PLANNING.md defining which field changes
  invalidate which derived artifacts
- Add staleness check to gate agents: gate fails if any in-scope artifact is stale
- Add EVT: artifact-stale event type to demand track record
**Files:** `shared/schemas/demand/demand-schema.md`, `orchestration/gates/gate-agents.md`
**Dependencies:** T17

### T26 — Phase 0 test fixtures and regression suite
**Why:** PLANNING.md mentions test fixtures (DEM-FIXTURE-001 through DEM-FIXTURE-005)
but no TODO item tracks creating them. With QC layers being added, regression tests
become essential — every QC rule needs at least one test that confirms it catches
its target failure.
**What:**
- Create `tests/fixtures/` directory with 5 synthetic demand records:
  - DEM-FIXTURE-001: Clean project-track demand (happy path)
  - DEM-FIXTURE-002: Enhancement track (≤160hrs, CapEx, Band B)
  - DEM-FIXTURE-003: Escalate-to-leadership (regulatory complexity high)
  - DEM-FIXTURE-004: Band D rejection (low ROI, misaligned, high risk)
  - DEM-FIXTURE-005: Defer — Band C (valid demand, poor timing)
- Add QC-specific test cases to `tests/unit/pipeline/test-phase0-agents.md`:
  one test per QC rule (output contract, blocklist, BLV, citation integrity)
- Define expected outputs for each fixture so regression is automated
**Files:** New `tests/fixtures/`, updated `tests/unit/pipeline/test-phase0-agents.md`
**Dependencies:** T16, T17, T18

### T27 — Graceful degradation and partial output recovery
**Why:** Step 15 self-check catches missing artifacts but there is no defined
recovery procedure. A Phase 0 that fails at Step 9 has no path to resume from
that step — the only option is a full restart.
**What:**
- Define recovery decision tree in phase-0-demand-intake.md (which step failed →
  restart from where)
- Add EVT types to track record: `phase-0-partial-complete`, `phase-0-resumed`,
  `tool-call-failed`, `artifacts-preserved`
- Add idempotency note to demand-intake agent: re-running Phase 0 on a partially
  completed demand must produce the same result as a fresh run
- Define which artifacts are safe to preserve from a partial run vs must be regenerated
**Files:** `orchestration/workflows/phases/phase-0-demand-intake.md`,
`agents/demand-intake/AGENT.md`, `shared/schemas/demand/demand-schema.md`
**Dependencies:** T16

### T28 — QC metrics tracking plan
**Why:** The methodology defines 16 metrics (items 1–16 including the extended list).
No tracking plan exists. Without measurement, quality control is aspirational.
**What:**
- Create `shared/artifacts/quality/metrics-plan.md` defining:
  - Which metrics to track from day one (first-pass success rate, escalation rate)
  - How each metric is measured (ServiceNow task counts, gate result logs)
  - Target thresholds (e.g. first-pass success rate target: >70%)
  - Review cadence (monthly DPC review)
- Add metrics logging notes to gate agents and demand-intake agent
**Files:** New `shared/artifacts/quality/metrics-plan.md`
**Dependencies:** T17 (needs structured gate results to measure)


---

## Methodology application — from seven-framework review

*Sourced from methodology review in PLANNING.md (2026-05-10).
See PLANNING.md "Methodology Review" section for full analysis per methodology.*

### T29 — Sub-agent payload schema (01 Orchestrator)
**Why:** The demand intake orchestrator passes inputs to nine sub-agents with no defined payload schema. Sub-agents receive whatever the orchestrator decides to include. The methodology requires an explicit contract: which shared files are pre-loaded, what is sliced per sub-agent, and what the handoff structure looks like.
**What:**
- Define payload schema for each sub-agent invocation (what they receive)
- Add "read shared files once" pattern to demand-intake Step 6a: scoring-config.yaml, scoring-legend.md, and demand-schema.md loaded once and sliced per sub-agent
- Define batch failure threshold: if estimator fails → halt; if one scorer fails → continue with 3/4 scores, flag confidence low
- Add payload slicing guidance: sub-agents receive relevant config sections, not whole files
**Files:** `agents/demand-intake/AGENT.md`, `orchestration/workflows/phases/phase-0-demand-intake.md`
**Dependencies:** T16

### T30 — [NOT DOCUMENTED] gap markers and gap registry (02 Template Filling)
**Why:** When agents lack a value they currently invent or write "N/A". The methodology requires explicit `[NOT DOCUMENTED — add to X § Y]` markers with a gap registry collecting all missing items. This is the single highest-value template discipline addition.
**What:**
- Add `[NOT DOCUMENTED]`, `[PARTIAL: x, y not documented]`, and `[CONFLICT: A says X, B says Y]` markers to all Phase 0 output templates
- Add gap registry section to demand assessment (DA-XXXX) and phase report (PHSR-XXXX) templates
- Add source citation pattern to scoring sub-agent output templates
- Update scoring legend to use these markers for incomplete reference data (T01-T03 gaps)
- Add to blocklist (T18): `[NOT DOCUMENTED]` and similar markers should cause a HYGIENE check to ensure they appear in the gap registry
**Files:** All sub-agent AGENT.md files, `shared/schemas/demand/demand-schema.md`
**Dependencies:** T16

### T31 — Self-contained Phase 4 handoff bundle + gate check (03 Self-Contained Documents)
**Why:** The handoff bundle is the primary deliverable. If it references source documents an external developer can't access, it fails its purpose. Gate 4→Dev checks for completeness but not standalone usability.
**What:**
- Add "embed not reference" rule to handoff-generator and all 6 sub-agents
- Define what must be embedded: API contracts, env var tables, schema definitions, auth requirements, error codes, performance targets
- Add self-contained test to handoff-generator MUST NOT: "if removing all citations breaks the document, it is not self-contained"
- Add Gate 4→Dev check: "Can an external developer implement from this bundle without any other documents?" — explicit PASS/FAIL
- Update hg.solution-approach-generator and hg.devops-packager to embed values, not link
**Files:** `agents/handoff-generator/AGENT.md`, all 6 sub-agents, `orchestration/gates/gate-agents.md`
**Dependencies:** T07 (Phase 4 full spec)

### ✓ T32 — Per-section completeness rubric in scoring legend — DONE in v2.1.0
**Why:** The scoring legend defines scores 1–5 for each dimension but not what completeness levels look like. The semantic reviewer (T19) needs these rubrics to assess whether a score is justified. The methodology defines 100%/75%/50%/25%/0% criteria.
**What:**
- Add completeness rubric to scoring-legend.md for each of the four dimensions:
  ROI: what does a 75% ROI assessment look like vs 50%?
  Strategic alignment: what signals indicate 75% vs 50% alignment?
  Delivery risk: what constitutes a well-evidenced risk score vs a thin one?
  Dependency impact: what level of blast radius analysis justifies each score?
- Connect T04 (weight calibration) to the methodology's false-positive/false-negative calibration process
- Add score trend tracking to DTR-XXXX (record score at each re-assessment)
**Files:** `shared/artifacts/demands/scoring-legend.md`, `shared/artifacts/demands/scoring-config.yaml`
**Dependencies:** T04

### ✓ T33 — Discovery summary step in Phase 1 — DONE in v2.1.0
**Why:** The product-owner agent runs requirements elicitation but has no discovery summary checkpoint. The methodology requires: confirm summary with stakeholder before drafting the full requirements specification. Without this, the EA Business Requirements Lead can spend a full sprint on a specification that misunderstood the problem.
**What:**
- Add Discovery Summary as a named Phase 1 step (after interviews, before full spec draft)
- Discovery summary includes: 8-section summary with confidence levels per section, open questions, assumptions stated
- Add stakeholder confirmation step: benefit owner and Business Architect confirm summary before Phase 1 proceeds to full spec
- Add section weights to Phase 1 product-owner spec: use cases (2.5×), constraints (2.0×) — invest interview time proportionally
- Add minimum requirements checklist to each Phase 1 sub-step
- Add negative probing and open questions techniques to po.stakeholder-interviewer
**Files:** `agents/product-owner/AGENT.md`, `agents/product-owner/sub-agents/po.stakeholder-interviewer/AGENT.md`, `orchestration/workflows/phases/phase-workflows.md`
**Dependencies:** None

### T34 — Ten-Lens risk analysis in Phase 2 solution architect (06 Ten-Lens)
**Why:** The solution architect agent has no structured risk analysis framework. The Ten-Lens methodology provides exactly this. Group A (SPOF, Blast Radius, Bottleneck, Cost, STRIDE) should be mandatory at Phase 2 review. Group B lenses are selective by initiative type.
**What:**
- Add all 10 lenses to solution-architect AGENT.md with structured report format per lens
- Group A (mandatory for every Phase 2): SPOF, Blast Radius, Bottleneck, Cost Hotspots, STRIDE
- Group B (triggered by initiative type): Vendor Lock-in (vendor-change demands), Latency Budget (performance-sensitive demands), Tech Debt/EOL (modernization demands), Coupling (brownfield), Data Sensitivity (PII/payment demands)
- Add trigger rules to demand classifier: which demand types invoke which Group B lenses
- Technical Architect mandatory review: validates Group A findings before Gate 2→3
- Data sensitivity lens output feeds Phase 3 compliance directly
**Files:** `agents/solution-architect/AGENT.md`, `agents/demand-intake/sub-agents/demand-classifier/AGENT.md`
**Dependencies:** Phase 2 is specified but not fully detailed; this adds significant content to solution architect

### T35 — Rebuild traceability-validator skill (07 Traceability Matrix)
**Why:** The traceability-validator skill is 3,950 chars — a stub. The methodology is comprehensive and directly applicable. The current skill does not implement: three-state coverage, evidence quotes, semantic matching, What vs How distinction, bidirectional traceability, or orphan detection.
**What:**
- Rebuild `shared/skills/traceability-validator/SKILL.md` from the methodology
- Three-state coverage: Covered (✅) / Partial (⚠️) / Not Covered (❌)
- Evidence quote per item (not assertion — actual quoted text with location)
- Semantic not lexical matching rule
- What vs How distinction: evaluate capability, not implementation path
- Largest-remainder rounding for percentages (no 99% or 101%)
- Gap report with suggested sections for each gap
- Bidirectional: forward (requirements → architecture) + backward (orphan detection)
- Delta traceability between versions
- Self-check before reporting (counts reconcile)
- Coverage thresholds: critical requirements 100%, high priority 90%, normal 80%
**Files:** `shared/skills/traceability-validator/SKILL.md`
**Dependencies:** T33 (Phase 1 requirements spec must be structured before traceability runs)

### T36 — Value stream alignment sub-dimension in strategic scoring
**Why:** The strategic alignment scorer matches demands to OKRs but doesn't account for value stream fit. A demand aligned to a wholesale-B2B OKR but touching DTC systems should score differently than one aligned to both OKR and value stream. This is SSB-specific and not in any methodology.
**What:**
- Add `value_stream_fit` as a sub-dimension within strategic alignment scoring
- Score: aligned (same value stream as OKR), adjacent (related value stream), misaligned (different value stream)
- Weight: misaligned value stream reduces strategic alignment score by 0.5 points maximum
- Update scoring-legend.md and scoring-config.yaml
**Files:** `agents/demand-intake/sub-agents/strategic-alignment-scorer/AGENT.md`, `shared/artifacts/demands/scoring-config.yaml`, `shared/artifacts/demands/scoring-legend.md`
**Dependencies:** T01 (OKR register must be populated with value stream fields)

### T37 — Seasonal and calendar awareness in demand router
**Why:** SSB has operational windows (holiday season, major retailer change freeze windows) where certain demand types or timelines should automatically adjust. The demand router has no calendar awareness. A demand with a Q4 desired completion date submitted in October should trigger different routing or timeline logic than the same demand submitted in January.
**What:**
- Add `seasonal_context` block to scoring-config.yaml: define SSB's change freeze windows and high-risk periods
- Add calendar check to demand router: if `desired_completion_date` falls in a freeze window, adjust `earliest_start` accordingly and flag in routing conditions
- Add seasonal signal to delivery risk assessor: high-risk period adds to risk score
- Add to DSC "What happens next": if freeze window affects timeline, explain it plainly
**Files:** `shared/artifacts/demands/scoring-config.yaml`, `shared/skills/demand-router/SKILL.md`, `agents/demand-intake/sub-agents/delivery-risk-assessor/AGENT.md`
**Dependencies:** T04 (scoring calibration should include seasonal adjustment)


### T38 — Brownfield documentation debt — surface and track explicitly
**Why:** Every brownfield demand carries a hidden cost — engineers documenting existing systems
before they can design. This is currently folded silently into effort estimates as a percentage
adjustment. It should be a named, visible line item so the Delivery Pipeline Coordinator can
see cumulative portfolio documentation debt and make the case for Ardoq maintenance (T11)
and Discovery & Assessment work (T13).
**What:**
- Effort-cost-estimator: add named `brownfield_documentation_debt_hours` output field,
  show as a line item separate from base estimate
- Scoring legend: add "Brownfield documentation debt" concept section with portfolio
  tracking rationale
- Demand Summary Card: add plain-language note when brownfield adjustment applied
  ("estimate includes X hours for documenting how existing systems work")
- Demand planning register: add portfolio brownfield debt total column
- Scoring config: add documentation debt rates per brownfield type
  (brownfield +15%, mixed +8%, unknown +10%)
**Files:** `agents/demand-intake/sub-agents/effort-cost-estimator/AGENT.md`,
`shared/artifacts/demands/scoring-legend.md`,
`agents/demand-intake/AGENT.md` (DSC spec),
`shared/artifacts/demands/scoring-config.yaml`,
`shared/artifacts/demands/demand-planning.md`
**Dependencies:** T11 (Ardoq alignment — debt is lower when Ardoq is current), T13 (Discovery track amortises the debt)

---

## Business Relationship Management communications

### T39 — Phase communications to BRM (Business Relationship Manager)
**Why:** The pipeline currently notifies IT domain leads and the benefit owner at phase
transitions, but has no communication path to the Business Relationship Manager (BRM).
BRMs are the standing interface between IT and business units — they need to know when
demands from their portfolio move through phases, not just when something goes wrong.
Currently BRMs have no visibility unless they are explicitly named as the benefit owner
or a stakeholder.
**What:**
- Define BRM as a named role in the pipeline: the BRM for a business unit receives
  phase transition communications for all demands originating from that unit
- Identify where BRM fits in the RACI: Consulted at Phase 0 gate pass,
  Informed at Phase 1 kick-off, Informed at Gate 1→2 and Gate 2→3,
  Consulted at Phase 3 compliance sign-off (if contractual implications)
- Add BRM notification triggers to `shared/skills/it-leader-notify/SKILL.md`:
  - Gate 0→1 PASS: brief summary of routing decision and next steps
  - Phase 1 kick-off: who is leading, what the timeline is
  - Gate 1→2 PASS: requirements specification complete, entering architecture
  - Gate 2→3 PASS: solution designed, entering compliance
  - Gate 3→4 PASS: compliance cleared, entering handoff
  - Phase 4 complete: delivery team has the bundle
- Add `brm_contact` field to the demand record schema and impacted teams block
- Add BRM communications to the Phase 0 example outputs (phase-0-communications.md)
  and to the draft-communications.html reference
- Stub phase communication templates for each gate pass — plain business language,
  no technical detail, focused on what it means for the business unit
**Design questions to resolve:**
  - Is BRM the same as benefit owner in SSB? If sometimes yes, dedup — don't double-notify
  - Does every demand have an assigned BRM, or only demands above a certain value/complexity?
  - Should BRM receive the Demand Summary Card (DSC) or a separate BRM-facing summary?
**Files:** `shared/skills/it-leader-notify/SKILL.md`,
`shared/schemas/demand/demand-schema.md`,
`shared/artifacts/demands/scoring-legend.md`,
`docs/suite/draft-communications.html`,
`docs/examples/phase-0-b2b-portal/phase-0-communications.md`
**Dependencies:** T09 (M365 MCP — BRM comms are email-first), T11 (Ardoq — BRM may be
stored against business unit records)

---

## Reference data — value streams and seasonal windows

### T40 — Populate value stream registry and seasonal calendar
**Why:** The pipeline's strategic alignment scorer scores value stream fit
(aligned/adjacent/misaligned) and the demand router respects seasonal change
windows. Both depend on SSB-specific data. The nine value streams are now defined
(see `shared/artifacts/demands/scoring-legend.md`). The seasonal calendar still
needs SSB's real business blackout windows populated.
**What:**
- **Value streams:** Nine streams now defined and in place (T40 partially complete).
  Confirm with EA and business unit leads that the list is complete and codes are
  correct. Ensure each value stream is linked to OKRs once T01 is populated.
  Each value stream may also need: associated systems (Ardoq links), owner team.
  File: `shared/artifacts/demands/scoring-legend.md`
- **Seasonal windows:** Identify SSB's real business-calendar blackout periods beyond
  the two hardcoded windows (holiday_peak, q4_close). Examples: major system upgrade
  windows, contract renewal cycles, fiscal year transitions, trade show preparation.
  File: `shared/artifacts/demands/scoring-config.yaml` seasonal block (stub in place)
- **Value stream descriptions:** Currently one-liners. Expand with: key systems,
  typical demand types, OKR linkage once T01 is populated.
  File: `shared/artifacts/demands/scoring-legend.md`
  description, associated OKRs (once T01 is populated), and associated systems
  (links to Ardoq application records).
  File: `shared/artifacts/demands/scoring-legend.md` value stream table +
  `shared/schemas/demand/demand-schema.md` enum
- **Seasonal windows:** Identify SSB's real business-calendar blackout periods
  where change freezes apply. Examples to consider: Q4 financial close (already
  defined), peak trading season (already defined), any retailer line review
  periods, fiscal year close, major system upgrade windows, contract renewal
  periods. For each: name, date range, severity (hard/soft), affected systems
  or value streams.
  File: `shared/artifacts/demands/scoring-config.yaml` seasonal block
  (currently has holiday_peak, q4_close hardcoded; third window is a stub)
**Owner:** EA + business unit leads (one session to confirm domains and calendar)
**Blocks:** Accurate value stream fit scoring (T36), accurate seasonal routing (T37)
**Dependencies:** T01 (OKR register — value streams link to OKRs)


---

## Pre-pipeline tooling

### T41 — Idea Triage Classifier (separate agent, upstream of Phase 0)
**Why:** Every ServiceNow Idea currently requires manual triage by the submitter's
manager or the DPC to decide if it should become an enhancement, full demand, get
rejected, or sent back for more information. With years of historical Ideas
available as labelled data, this is automatable. The classifier sits before
Phase 0 and either auto-actions high-confidence Ideas or surfaces a recommendation
for DPC review.
**What:** Standalone agent (not part of the architecture suite). Reads raw Idea
record, outputs ITR-XXXX triage result with recommendation, suggested value stream,
suggested team, complexity estimate, similar past Ideas, and confidence-calibrated
output.
**Effort:** 5-7 days total (data prep 1-2d, agent spec 1d, prompt tuning 1-2d,
team routing 0.5d, integration 0.5d, validation 1d). Uses Claude prompt
classification rather than traditional ML.
**Why separate:** Different problem domain (noisy Ideas vs structured demands),
different lifecycle (can be turned off independently), different data dependency
(historical Ideas corpus).
**Dependencies:** None blocking — value streams (T40) are defined,
enhancement rules are in scoring-config.yaml, team mapping is the only new artifact.
**File:** `docs/planning/IDEA_TRIAGE_CLASSIFIER_PLANNING.md` — full design

---

## Runtime implementation

### T42 — Build the Python runtime to execute agent specs
**Why:** The suite is currently spec-only. All agent definitions, skills, schemas,
gates, and workflows exist as Markdown and YAML files that Claude reads at
runtime — but there is no Python code that actually loads those specs, invokes
the Claude API, parses outputs, and orchestrates the pipeline. `run_pipeline.py`
exists as a CLI skeleton with argparse but no orchestration logic. The
`src/arch_agents/` directory has empty `__init__.py` files in `agents/`, `skills/`,
and `pipeline/`. Only the MCP client wrappers (`tools/ardoq.py`, `tools/servicenow.py`)
are implemented.

This is the largest single piece of remaining work to make the suite operational.
Until the runtime exists, Phase 0 can only be executed manually by a human pasting
specs into Claude (which is how the test bundle works) — not driven by ServiceNow
webhooks against real demands.

**What:** Build the Python runtime in `src/arch_agents/`:

1. **Agent runner** (`src/arch_agents/agents/runner.py`)
   - Load `AGENT.md` system prompt
   - Build Claude API call (model from env per ADR-002, tools, payload)
   - Invoke API with retry logic (per `MAX_RETRIES` env var)
   - Parse structured output (YAML/JSON block extraction from response)
   - Return typed result object

2. **Pipeline orchestrator** (`src/arch_agents/pipeline/orchestrator.py`)
   - Load workflow spec from `orchestration/workflows/phases/phase-0-demand-intake.md`
   - Execute Step 1–15 in order
   - Run estimator first, then 4 parallel scorers (sequential or asyncio per ADR-004)
   - Apply batch failure threshold (halt if estimator fails or ≥2 scorers fail)
   - Collect gap markers ([NOT DOCUMENTED]) across all sub-agent outputs
   - Hand off to demand-classifier, then scorer skill, then router skill
   - Assemble DA-XXXX, dispatch communications, run Gate 0→1, create INIT-XXXX

3. **Skill executor** (`src/arch_agents/skills/runner.py`)
   - `demand-scorer` skill: read 4 sub-agent outputs, calculate composite via formula,
     apply override rules (Band C → B promotion, regulatory floor, etc.)
   - `demand-router` skill: read demand assessment, determine routing recommendation,
     apply seasonal freeze window adjustments, produce submitter message
   - `it-leader-notify` skill: dispatch RACI-I notifications via ServiceNow MCP

4. **Artifact writer** (`src/arch_agents/pipeline/artifacts.py`)
   - Render DEM-XXXX, DA-XXXX, DTR-XXXX as YAML
   - Render scoring outputs and gate result as Markdown
   - Render DSC-XXXX and PHSR-XXXX as HTML (Jinja2 templates per ADR-003)
   - Write to `ARCH_ARTIFACT_PATH` directory (file storage) or attach to ServiceNow
     record (when T08 production storage is enabled)

5. **Gate runner** (`src/arch_agents/pipeline/gate.py`)
   - Load gate checklist from `orchestration/gates/gate-agents.md`
   - Run all 23 checks against the artifact set
   - Return PASS/FAIL with per-check evidence
   - On FAIL: return specific gaps to orchestrator (≤3 retry cycles per ADR/runbook)
   - On PASS: dispatch PHSR via `dpc.phase-report-generator`

6. **CLI** (`run_pipeline.py` — flesh out the existing skeleton)
   - `python run_pipeline.py start --demand path/to/DEM.yaml` — run Phase 0
   - `python run_pipeline.py phase --initiative INIT-0001 --phase 1` — run later phases
   - `python run_pipeline.py gate --initiative INIT-0001 --gate 1` — run a specific gate
   - `python run_pipeline.py status --initiative INIT-0001` — show pipeline state

7. **MCP integration** — wire `tools/ardoq.py` and `tools/servicenow.py` into the
   relevant agents (already implemented, just unused). Handle graceful degradation
   per runbook F01 and F02.

**Effort estimate:** 2–3 weeks for a single engineer. Mostly mechanical — the
specs are detailed enough that translation to Python is straightforward. Largest
variable is HTML template rendering for DSC and PHSR (Jinja2 templates need to
match the existing example outputs exactly).

**Acceptance criteria:**
- `python run_pipeline.py start --demand docs/examples/phase-0-b2b-portal/DEM-0074-demand-record.yaml`
  produces all 8 Phase 0 artifacts matching the example outputs in shape and content
- Phase 0 test suite (120/120) still passes after build
- DSC-0074 and PHSR-0074 HTML renders byte-equivalent to example (or close — minor
  timestamp/version differences acceptable)
- Graceful degradation paths (F01 MCP down, F02 Ardoq down) tested

**Dependencies:**
- ADR-002 (model routing) — already accepted
- ADR-003 (artifact storage) — already accepted, file system is the v1 target
- ADR-004 (async execution) — already accepted, sequential is the v1 target
- T08 (ServiceNow webhook) — not blocking; manual CLI invocation works for v1

**Files to create:**
- `src/arch_agents/agents/runner.py`
- `src/arch_agents/skills/runner.py`
- `src/arch_agents/pipeline/orchestrator.py`
- `src/arch_agents/pipeline/gate.py`
- `src/arch_agents/pipeline/artifacts.py`
- `src/arch_agents/templates/dsc.html.j2`
- `src/arch_agents/templates/phsr.html.j2`
- Flesh out `run_pipeline.py` (currently CLI skeleton only)

**Why this isn't in T16–T28 QC implementation:** Those add safety rails over a
working pipeline. T42 is the working pipeline itself. T16–T28 cannot be
implemented or validated until T42 exists.

---

## T43 — Dynamic qualification questionnaire: scoring-driven question generation

**Why:** The current qualification questionnaire is driven by schema gap detection
(which fields are missing from the demand record). For sparse demands this works,
but the five mandatory questions (pre-mortem, benefit owner, budget, deadline,
benefit quantification) consume all five slots, leaving no room for demand-specific
deeper questions. The result is questions that feel generic rather than analytically
grounded in what the scoring sub-agents actually found.

Observed during Phase 0 run on DEM-0075 (delivery instructions field): the ROI
scorer identified three specific benefit streams (re-delivery cost avoidance, address
exception processing cost, consumer NPS) but the questionnaire could only ask one
generic "what's the annual cost?" question rather than probing each stream.

**What:** Extend the qualification questionnaire generation step with four
improvements:

1. **Scoring-driven candidate questions** — each scoring sub-agent returns a
   `candidate_questions` block (0–2 questions) alongside its score. Questions must
   be grounded in a specific gap in the sub-agent's own reasoning — not generic.
   The orchestrator selects the highest-value candidates to fill slots after the
   mandatory questions are placed.

2. **Tiered / follow-up round** — allow a second targeted questionnaire round after
   initial responses are received, for demands where scoring confidence is low.
   Triggered when `scoring_confidence: low` AND at least two scorers have
   `candidate_questions` that were cut from round 1 due to the 5-question cap.
   Second round is capped at 3 questions. SLA clock remains paused.

3. **Cap adjustment by demand complexity** — introduce `questionnaire_max_questions`
   config in `scoring-config.yaml`. Default remains 5. Allow up to 8 for demands
   where `affected_systems` count ≥ 4 OR `brownfield_greenfield: brownfield` AND
   `current_state_documentation_required: true`. Rationale: more complex demands
   genuinely need more input to score accurately.

4. **Submitter-aware depth calibration** — when `source.submitted_by` is known and
   maps to a role in Ardoq, adjust question framing: executive submitters get
   strategic framing ("What is the board-level risk of not acting?"), operational
   submitters get operational framing ("What happens to your team's workload if
   this isn't fixed?").

**Files affected:**
- `agents/demand-intake/AGENT.md` — extend Step 6 (questionnaire generation) spec
- `agents/demand-intake/sub-agents/*/AGENT.md` — add `candidate_questions` output
  contract to all four scoring sub-agents
- `shared/schemas/demand/demand-schema.md` — add `candidate_questions` block to
  SubAgentPayload response schema
- `shared/artifacts/demands/scoring-config.yaml` — add `questionnaire_max_questions`
  and `follow_up_round_enabled` config keys
- `tests/suite/run_tests.py` — add tests for candidate question generation,
  follow-up round trigger condition, cap adjustment logic

**Dependencies:** T16 (output contracts in sub-agents) — must be complete first,
as candidate_questions is an addition to the sub-agent output contract.

**Effort estimate:** Medium. Spec changes are the main work. Python implementation
depends on T42.

**Acceptance criteria:**
- Scoring sub-agents each produce a `candidate_questions` block with 0–2 questions
  grounded in their own reasoning gaps
- For DEM-0075 re-run: ROI scorer produces specific questions about re-delivery cost,
  address exception processing cost — these appear in the questionnaire instead of
  the generic benefit quantification question
- Follow-up round triggers correctly when `scoring_confidence: low` and cut
  candidates exist
- Cap adjustment applies for demands with ≥4 affected systems
- All new rules covered by tests in `run_tests.py`

---

## SSB adaptation — deferred items

These TODO entries were created as part of the SSB adaptation of the override
mechanics. They are structured as decisions to revisit later, not active work.
Each has explicit trigger or review criteria so they don't quietly become
permanent.

### T43 — Replace OKR-only register with SSB-pillar-aware register

**Trigger:** When `shared/artifacts/okrs.md` is populated (T01), extend the
strategic-alignment-scorer rubric to compute pillar_scores from OKR linkage
where possible, falling back to demand-content inference when OKRs are sparse.

**Why:** SSB's strategic_alignment dimension now scores against four pillars
(omnichannel_focus, unique_brand_platforms, leading_quality_service,
it_strategy_alignment). The pillars are coarser-grained than OKRs but more
maintained. Until OKRs exist, pillar inference is the only available signal.

**Owner:** DPC + Strategy team
**Default if not triggered:** strategic-alignment-scorer operates on pillar
inference only; confidence capped at medium per okr_register_missing rule.

### T44 — Pilot validation: run modified agent against existing 27-project SSB portfolio

**Trigger:** Layers 1–4 of the SSB adaptation are complete.

**Why:** Before treating the SSB adaptation as done, run the agent against
the existing portfolio (the 27 projects from `Project_Prioritization_Tool.xlsx`)
and compare its rankings to the Excel's. Where they agree: reassuring. Where
they disagree: investigation — usually the agent will be right (the Excel has
known bugs including the P64/P65 normalization error), but occasionally the
disagreement will surface a rubric calibration issue.

**Acceptance criteria:**
- All 27 projects re-scored by the modified agent
- Side-by-side comparison produced (Excel rank vs. agent rank, both composites)
- Disagreements categorized: (a) Excel bug, (b) rubric calibration issue,
  (c) genuine judgment difference
- Rubric calibration issues fixed; Excel bugs documented in a write-up to
  governance explaining why the tool was migrating
**Owner:** DPC

### T45 — Build `portfolio-budget-cut` skill

**Why:** The current SSB process produces an above-the-line / below-the-line
budget cut and a pillar × investment-category alignment matrix at the portfolio
level. These views don't exist in the agent today — the agent produces
per-demand assessments but not portfolio-level outputs. The skill consumes the
ranked list of demands and the CY budget, then produces:
- Cumulative-spend cut with budget variance per row
- Pillar × investment-category investment distribution matrix
- Portfolio balance flags vs. configured thresholds

**Owner:** TBD
**Default if not built:** SSB continues to produce these views manually in
Excel post-agent-output. The per-demand assessment is correct; the portfolio
view is human-assembled.

### T46 — Re-evaluate Band C → Band B roadmap promotion override

**Trigger:** SSB establishes a formal architecture/technology roadmap with
named items, stable IDs, and a designated owner who maintains it.

**Why:** The roadmap-promotion override (Band C demands on the roadmap get
promoted to Band B) was dropped at SSB because no formal roadmap exists.
Re-adding it requires a maintained, machine-readable roadmap artifact —
without one, the override can't fire or fires unreliably.

**Action when triggered:**
- Restore `roadmap_status` field to demand assessment schema
  (`scores.strategic_alignment.roadmap_status: on-roadmap | adjacent |
   off-roadmap | contradicts-roadmap`)
- Restore the override rule in scoring-config.yaml: `roadmap_promotion_enabled: true`
- Update demand-scorer skill to fire the C→B promotion
- Update strategic-alignment-scorer rubric to assess roadmap alignment
- Decide whether promotion extends to D→C as well (probably no)

**Owner:** TBD (whoever owns the roadmap when it exists)
**Default if not triggered:** keep override absent. This TODO is condition-triggered,
not on a review cadence — no quarterly review needed.

### T47 — Evaluate enabling auto-fast-track for `urgency_validated: critical` on Band A/B

**Trigger:** Two quarters of demand-intake data with urgency captured but
no automatic fast-tracking.

**Why:** Override #5 (critical urgency on Band A/B demands → fast-track) was
deferred at SSB. Urgency is captured (`urgency_claimed`, `urgency_validated`)
and surfaced in the demand summary card and demand planning queue, but no
automatic re-sequencing happens. After two quarters, we can evaluate whether
the DPC consistently re-sequenced urgent demands ahead of non-urgent peers,
which would justify automation.

**Decision criteria (evaluate after 2 quarters of urgency data):**
- Frequency: how often was `urgency_validated: critical` recorded?
- Pattern: did DPC consistently re-sequence urgent demands ahead of non-urgent peers?
- Cost: when urgency was not followed in sequencing, did the missed sequencing
  cause downstream problems?

**Action if criteria met:** enable the override in scoring-config.yaml
(`fast_track_urgency_threshold: critical` actively fires), update demand-scorer
skill logic.

**Action if criteria not met:** leave override disabled. Urgency stays as
informational data.

**Review cadence:** at the 2-quarter mark, by DPC + portfolio governance lead
**Default if not reviewed:** keep override disabled (the safe path).

### T48 — Exit human-in-the-loop on enhancement classifications

**Why:** Override #3 (≤160hr enhancement track) runs with DPC human-in-the-loop
review during the SSB adaptation period. The goal is to move to autonomous
operation once the agent's classification calls are trustworthy.

**Exit criteria (ALL must be true):**
- Agent has classified ≥50 enhancements with DPC override rate < 5%
- Remaining override patterns either fixed or documented as known limitations
- Pullback-to-project-lane path successfully exercised ≥1× in practice
- DPC sign-off that recent calls no longer require their judgment

**Even after autonomous operation:** low-confidence and politically-sensitive
cases continue to route to DPC.

**Review cadence:** quarterly, by DPC, against this checklist
**Owner:** DPC
**Default if not reviewed:** keep human-in-the-loop in place (the safe path).

### T49 — Rewrite scoring-legend.md to match SSB adaptation

**Why:** `shared/artifacts/demands/scoring-legend.md` is the plain-English
reference for the scoring model — it's included in every Phase 0 executive
report and read by all sub-agents at scoring time. The Layer 1-3 SSB
adaptation made the legend partially out of date. A warning header has been
added in Layer 4 but the body still describes the old model in several places.

**Scope of rewrite:**
- Replace "two dimensions inverted" framing with the new 1=bad / 5=good
  convention across all four dimensions
- Replace dependency_impact dimension explanation with risk_avoidance dimension
  explanation (compliance/safety/security/ops sub-scores; evidence
  requirements; baseline-low expectation)
- Add sub-score documentation for each dimension (ROI: 7, strategic: 4
  pillar_scores, delivery_risk: 9, risk_avoidance: 4)
- Update band thresholds to 0-1 scale throughout (search for "≥ 4.0", "≥ 3.0",
  "≥ 2.0", "< 2.0" and replace)
- Replace OKR-anchored strategic-alignment rubric with SSB-pillar-anchored rubric
- Drop all roadmap-status references
- Drop "incident-response fast-track" override description
- Replace "regulatory escalation" with "mandatory-tier auto-prioritization"
  + leadership notification + displacement transparency
- Add a dedicated section on the new artifact types: LMTN-XXXX, DISP-XXXX-{sponsor}
- Add a dedicated section on the portfolio-budget-cut skill's output
- Update the "what the composite measures" framing to reflect that mandatory
  work bypasses the score-based cut

**Owner:** TBD (probably the same person who owns the demand-intake AGENT.md
narrative — DPC or whoever is sponsoring the SSB adaptation)
**Effort estimate:** Medium. The doc is 31KB and most sections need touching.
Probably 2-4 hours of focused writing once the SSB adaptation is otherwise
complete.

**Acceptance criteria:**
- Warning header removed (the doc is current)
- All four dimensions documented with current rubrics and sub-scores
- All overrides documented in their current SSB shape
- Band thresholds consistent (0-1 scale) throughout
- Example demand walked end-to-end (use one of the existing 27 SSB demands
  from the pilot validation in T44)

### T50 — Ardoq integration build-out for the SSB adaptation

**Why:** The SSB adaptation references Ardoq throughout — dependency-impact-analyzer
reads the dependency graph, delivery-risk-assessor's blast_radius sub-score
depends on Ardoq application records, the strategic-alignment-scorer can
reference Ardoq capability model entries for the capability_impact field.
SSB also has an "Ardoq Import" sheet in the current Excel tool that pushes
prioritized demands to Ardoq. The agent suite has the architectural hooks
for Ardoq integration but no built MCP server connection.

**Scope:**
- Build (or connect) an Ardoq MCP server that gives the agents:
  - Read access to application records (for affected_systems matching)
  - Read access to capability model entries (for capability_impact)
  - Read access to dependency graph (for blast_radius and prerequisite chains)
  - Write access to push DA-XXXX records into Ardoq's initiative section,
    replacing the current Excel-based push
- Map SSB Ardoq schema to the demand-schema fields (affected_systems →
  application IDs, value_stream → value-stream taxonomy entries, etc.)
- Update sub-agent rubrics to reference Ardoq IDs in their citations where
  they currently say "[NOT DOCUMENTED — Ardoq unavailable]" or similar
- Update the `ardoq_unavailable` confidence cap rule once Ardoq is wired in
  (currently it caps blast_radius confidence at medium when Ardoq is
  unavailable; once Ardoq is reliably available, this cap should mostly not
  fire)

**Owner:** TBD (likely shared between an Anthropic/Ardoq integration
specialist and SSB's Enterprise Architecture team)
**Effort estimate:** Large. This is a multi-week build, not a configuration
change. Worth doing because Ardoq is already SSB's source of truth for
architectural records and the current Excel-based push is brittle.

**Default if not built:** The agents operate with Ardoq-unavailable confidence
caps applied. Pilot validation (T44) and quarterly portfolio reviews still
work, just with lower confidence on the blast_radius and capability-impact
fields. This is acceptable for the SSB adaptation period — Ardoq build-out
can be a follow-on project.

### T51 — Optional: rename `delivery_risk` → `execution_feasibility`

**Why:** The SSB adaptation flipped the direction of `delivery_risk` so that
1=high risk (bad) and 5=low risk (good), matching the other three dimensions.
This means a HIGH score on `delivery_risk` now means LOW risk / HIGH feasibility,
which is opposite to the variable's name. A reader of the schema who hasn't
seen the SSB adaptation context will find this confusing.

**Scope:** Rename `delivery_risk` → `execution_feasibility` across:
- `shared/schemas/demand/demand-schema.md` (scores block, weights table,
  composite formula, override rules table, output schema)
- `shared/artifacts/demands/scoring-config.yaml` (weights, confidence_caps)
- `shared/skills/demand-scorer/SKILL.md` (input contract, computation, output)
- `shared/skills/demand-router/SKILL.md` (any references)
- `agents/demand-intake/AGENT.md` (description, sub-agents table, source weighting,
  deliverables, summary card, mandatory-tier, etc.)
- `agents/demand-intake/sub-agents/delivery-risk-assessor/AGENT.md` (or rename
  to `execution-feasibility-assessor` — this is the big call)
- `orchestration/workflows/phases/phase-0-demand-intake.md`
- `shared/artifacts/demands/scoring-legend.md` (after T49 rewrite)
- Any test fixtures

**Effort estimate:** Medium. Find-replace across ~15 files, but careful
because `delivery_risk` appears in some natural-language sentences too
(e.g., "delivery risk signals", "delivery risk rationale") which may or may
not want to be renamed.

**Owner:** Whoever does T49 (the legend rewrite) — probably best to do them
together so the legend is consistent with the renamed variable.

**Default if not done:** The agents work correctly; the schema is internally
consistent; new readers may need a one-paragraph orientation note. The cost
of leaving the rename undone is mostly cosmetic — the variable name doesn't
quite match the direction convention. Worth doing eventually for clarity but
not blocking.

### T52 — Regenerate Phase 0 examples to SSB v2.2 model

**Why:** The existing Phase 0 examples (DEM-0074 B2B portal in
`docs/examples/phase-0-b2b-portal/` and DEM-0075 in `artifacts/DEM-0075/`)
reflect the pre-v2.2 model: dependency_impact as a weighted dimension,
1.0–5.0 composite scale, old weights, no sub-scores, old override stack.
They are preserved as historical reference with warning banners but no
current-model example exists.

**Scope:**
- Create a new `docs/examples/phase-0-ssb-v2.2/` directory with a complete
  synthetic Phase 0 run using the SSB v2.2 model. Recommended seed: one of
  the 27 current SSB portfolio demands (e.g., Wireless Network Modernization,
  NIST CSF Implementation, or DTC Dotcom Migration) rescored under the new
  model with pillar_scores, risk_avoidance sub-scores, the regulatory
  verification block if applicable, and the new composite formula.
- The example should include: demand-record.yaml, demand-assessment.yaml
  (with all sub-scores, dependency_analysis block, and the new override
  outcome if applicable), scoring-sub-agent-outputs.md (one block per
  sub-agent including the new risk-avoidance-scorer), gate-0-1-result.md,
  communications-log.md, demand-summary-card.html (or stub), track-record.yaml.
- For any mandatory-tier demand: also include a sample LMTN-XXXX and
  DISP-XXXX-{sponsor}.
- Update `README.md` and `CLAUDE.md` phase-0-example pointer to reference
  the new example directory.

**Owner:** DPC or whoever runs the pilot validation in T44 — the T44 pilot
run is the natural source of the T52 example content.

**Effort estimate:** Medium. If T44 runs first, T52 is mostly transcription
work. If T44 hasn't run, it's synthetic construction from scratch (~4 hours).

**Acceptance criteria:**
- New example directory with all artifacts
- All scoring uses v2.2 model (sub-scores, pillar_scores, 0-1 composite, etc.)
- Composite formula verifiable from the sub-scores (no unexplained numbers)
- At least one example that exercises the mandatory-tier path (LMTN + DISP)
- Warning banners on the old examples updated to link to the new example

### T52 — Implement eval.py files for all 18 evals

**Why:** All 18 eval directories have README.md with grading criteria, seed input stubs,
and expected output stubs. The eval.py files are all stubs that raise NotImplementedError.
Once eval.py files are implemented, `python3 tests/evals/run_evals.py` produces actual
pass/fail results rather than 18 SKIP.

**Scope:** 18 eval.py files:
- Phase 0 (9): effort-cost-estimator, roi-analyst, strategic-alignment-scorer,
  delivery-risk-assessor, risk-avoidance-scorer, dependency-impact-analyzer,
  demand-classifier, vendor-engagement-coordinator, phase-0-integration
- Phase 1 (9): stakeholder-mapper, stakeholder-interviewer, business-analyst,
  smart-requirements-validator, mvp-scoper, acceptance-criteria-writer, kpi-designer,
  phase-1-integration

**Each eval.py must:**
1. Load seed inputs from its seed-inputs/ directory
2. Call the relevant Claude sub-agent via the API (model: claude-sonnet-4-20250514)
3. Grade each output against the criteria in README.md
4. Return a result dict with pass_rate, threshold, failures list
5. Write timestamped results to its results/ directory

**Priority order:**
1. smart-requirements-validator (deterministic, easy to grade automatically)
2. risk-avoidance-scorer (new in v2.2 — highest risk)
3. strategic-alignment-scorer (pillar rubric is new — validate it works)
4. phase-0-integration (end-to-end smoke test)
5. All others

**Dependency:** Requires tests/fixtures/demands/ to be populated (see T04 and T44).

**Owner:** Whoever runs the T44 pilot — eval runs are the natural output.

**Default if not done:** Tests/evals/run_evals.py reports 18 SKIP. Unit tests still pass.
The suite is functional; evals provide quality confidence not functional correctness.
