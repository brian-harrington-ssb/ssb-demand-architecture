# Planning — Architecture Agent Suite

This document covers the longer-term roadmap, architectural decisions still open,
and context for anyone picking this up. For active sprint items see `TODO.md`.

---

## Current state (v2.1.0)

| Phase | Status | Notes |
|---|---|---|
| Phase 0 — Demand Intake | ✓ Fully specified | 9 agents (incl. estimator), 23-point gate, payload schema, batch failure threshold, gap markers, seasonal awareness, brownfield debt. **v2.1 additions:** output contracts (T16), input contract validation (T20), blocklist enforcement (T18), composite verification (T22/BLV-01), structured VALIDATION_REPORT gate output (T17), confidence cap rules in scoring-config (T24), completeness rubrics in scoring-legend (T32), capability model traversal + people/business impact in dependency-impact-analyzer |
| Phase 1 — Requirements | ✓ Fully specified | EA Business Requirements Lead + 9 sub-agents. **v2.1 additions:** discovery summary checkpoint (T33) as mandatory Step 4b — benefit owner + BA must confirm before spec is drafted; capability impact and business impact blocks propagate from Phase 0 DA into Phase 1; negative probing and open questions in stakeholder-interviewer; Gate 1→2 extended to checks 18–20 (discovery summary, capability impact, business impact) |
| Phase 2 — Solution Architecture | ✓ Specified | EA Architecture Lead + Solution Architect + 11 sub-agents; Technical Architect mandatory review; Ten-Lens risk (T34 pending) |
| Phase 3 — Compliance | ~ Agent shells | EA leads, consults Legal/Security/Finance/IT domain leads; 4 sub-agent shells; workflow stub only (T05–T06) |
| Phase 4 — Handoff | ~ Agent shells | Handoff Generator + 6 sub-agent shells; self-contained bundle rule spec pending (T31, T07) |
| Dev loopback | ~ Agent shell | dev-query-triage |
| Reference data | ✗ Not populated | OKRs (T01), roadmap (T03), compliance register (T02) all empty — scoring model operates at reduced confidence until populated |
| Quality artifacts | ✓ Created | `shared/artifacts/quality/gate-rules.md` (T17), `shared/artifacts/quality/blocklists.md` (T18), confidence caps in `scoring-config.yaml` (T24), completeness rubrics in `scoring-legend.md` (T32) |
---

## Phase 3 design decisions needed

Phase 3 is the most human-intensive phase — it ends with a signed compliance contract
that a named human must approve. Before specifying it, these need to be answered:

**1. Compliance frameworks in scope for SSB**
Which frameworks does the EA actually validate against? Candidate list:
- PCI-DSS (Shopify / payment processing — almost every customer-facing initiative)
- GDPR / CCPA (DTC and B2B portals — customer personal data)
- Major retailer compliance standards (supplier data agreement standards for key accounts)
- EDI standards (supply chain — X12 EDI for order/invoice/ASN)
- SOC 2 Type II (if SSB handles data for third parties)
- Internal security policy (SSB's own data classification and control standards)
The compliance validator needs this list populated in the compliance register (see T02).

**2. Who signs the compliance contract?**
Options: CISO, General Counsel, CTO, or a committee. The current schema has
`human_approver` as a field but doesn't specify the role. This needs to be locked
in before Phase 3 is specified — it affects the notification chain (IT leader
notifications at Gate 3→4 go to this person).

**3. Fast-track compliance path**
Low-risk greenfield demands (no PII, no payment data, no third-party compliance)
may not need the full compliance chain. Is there a lightweight Phase 3 for these,
or does everything go through the full EA review? Current gate-3-4 has 11 checks
regardless of demand type — that may be too heavy for a simple internal tool.

**4. Vendor review final gate**
Gate 3→4 check 11 requires all three vendor reviews (Sourcing, Legal, Security)
complete before sign-off. The compliance contract cannot be signed while vendor
reviews are open. Confirm this is the right enforcement point with the business —
it means a delayed vendor review blocks delivery at Phase 3, not Phase 4.

---

## Phase 4 design decisions needed

**1. HTML deliverable generation — template vs agent**
The Solution Approach and Business Case HTML are already templated (see
`docs/deliverables/` for examples). The agents need to populate them from
upstream artifacts. Two approaches:
- Template-fill: agent receives a fixed HTML template and substitutes field values
- Full generation: agent generates HTML from scratch following brand guidelines
The template-fill approach is faster and more consistent. Recommended.

**2. Developer handoff bundle format**
The bundle is defined as: README + component specs + API contracts + deployment
strategy + traceability coverage. What format do SSB developers actually consume?
If they use GitHub, a structured directory with markdown files is ideal. If they
use Confluence, the format changes. This affects the `hg.devops-packager` and
`hg.scaffolding-generator` specifications.

**3. Handoff bundle delivery**
Does the bundle get committed to a new repository automatically, or is it
downloaded as a zip and handed off manually? The automatic approach requires
GitHub API access (or similar). The manual approach works with the current setup.

---

## SSB-specific gaps to address (not blocking Phase 3/4)

These are improvements to Phase 0 accuracy that don't block the pipeline
but significantly improve scoring quality. See TODO.md T01–T04 for specifics.

**Reference data priority order:**
1. OKR register (T01) — 35% of scoring weight is blind without this
2. Compliance register (T02) — auto-populates compliance frameworks in pre-screening
3. Technology roadmap (T03) — enables Band C → B roadmap promotion rule
4. Scoring calibration (T04) — validates weights against real SSB history

**SSB-specific routing improvements:**
- Seasonal change freeze window awareness in the demand router (major retailer blackout periods)
- Delivery team assignment logic for enhancement briefs (from Ardoq team ownership)
- Shopify it-operations-technical-debt vs channel-use-case distinction in the classifier
- Per-team enhancement hour thresholds (T12)

---

## Integrations roadmap

| Integration | Status | What's needed |
|---|---|---|
| Ardoq MCP | Config ready, not tested end-to-end | Live test with real Ardoq data (T11) |
| ServiceNow MCP | Config ready, not tested end-to-end | Live test + webhook automation (T08) |
| Microsoft 365 | Planned — 54 messages drafted | MCP connector not yet available (T09) |
| SharePoint | Config placeholders in `.env.example` | Implementation in `tools/sharepoint.py` (T10) |
| iGrafx | Config placeholder only | Process diagram publishing — low priority |

---

## Testing strategy

### Current state
`tests/unit/pipeline/test-pipeline-agents.md` has prompt-level tests for Phase 1
gates and some SA behavior. No Phase 0 tests exist yet.

### What's needed

**Phase 0 prompt tests** (most urgent — Phase 0 is the most complex phase):
- Enhancement track validation against ServiceNow actuals
- Brownfield classification via Ardoq (mock Ardoq responses)
- Vendor engagement coordinator dispatch
- Coaching response quality on Band D rejection
- Dead end paths (QQ stall, reviewer unavailable, gate retry)

**Integration tests:**
- Full Phase 0 → Gate 0-1 happy path with a synthetic demand
- Enhancement track bypass (≤160hrs, CapEx, Band B)
- Escalate-to-leadership path

**Regression tests:**
- Future regression test cases should be documented in `tests/unit/` as markdown

### Test data
`tests/unit/pipeline/test-pipeline-agents.md` should grow to cover Phase 0.
A `tests/fixtures/` directory for synthetic demand records should be created —
DEM-FIXTURE-001 through DEM-FIXTURE-006 covering the main routing paths
(project, enhancement-capex, enhancement-opex, mandatory-tier, reject, triage).

---

## Architecture decisions still open (future ADRs)

**ADR-002 — Agent model routing strategy**
Currently all agents use `claude-sonnet-4-6`. High-volume sub-agents
(stakeholder-mapper, roi-analyst, dependency-analyzer) could use
`claude-haiku-4-5-20251001` to reduce cost. Decision: define which agents
warrant Sonnet vs Haiku based on reasoning complexity.

**ADR-003 — Artifact storage backend**
Currently artifacts are markdown files in `shared/artifacts/`. For production,
these should be in a proper store (ServiceNow, SharePoint, or a database).
Decision: when to migrate from file-based to API-based artifact storage.

**ADR-004 — Async execution model**
Phase 0 parallel scoring (4 sub-agents simultaneously) is specified but not
implemented. `run_pipeline.py` runs agents sequentially. Decision: implement
true async execution with Python `asyncio` or use a task queue.

**ADR-005 — Key account channel as a distinct demand class**
The current value stream taxonomy doesn't cleanly distinguish key-account-channel
demands (major retailers with specific compliance requirements) from other
wholesale-B2B work. Such demands may have unique properties: retailer-specific
compliance standards, change freeze windows, EDI requirements. Decision: add
a `key-account-channel` value stream and a dedicated pre-screening path.

---

## Pushing to GitHub

When ready to push:

```bash
# Create repo on GitHub first, then:
git remote add origin https://github.com/sertasimmons/<repo-name>.git
git branch -M main
git push -u origin main
```

Recommended repo settings:
- Branch protection on `main` — require PR review before merge
- Required status checks: none initially (no CI yet)
- Keep repo private until ready for broader visibility

---

## Suggested next session focus

The highest-value next sessions in order:

1. **Populate reference data** (T01–T03) — 1–2 hours with the right SSB stakeholders.
   Unlocks accurate scoring across all future demands.

2. **Phase 3 specification** (T05–T06) — the most design-decision-heavy phase.
   Compliance chain, governance workflow, and the compliance contract format.

3. **Phase 0 test suite** — build out `tests/unit/pipeline/` with Phase 0 prompt
   tests covering all routing paths. Makes future changes safe.

4. **Live Ardoq + ServiceNow integration test** (T08, T11) — first real end-to-end
   demand through the actual systems.


---

## Enterprise initiative types

*Added 2026-05-09. Source: `docs/planning/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md`.*

The planning document defines 12 enterprise architecture initiative types covering
the full spectrum of real-world architectural work. The SSB pipeline was built
primarily for greenfield new-capability demands. The gap analysis below shows
current coverage and what's missing.

### Gap analysis matrix

| Planning doc initiative | SSB demand_type | Coverage | Notes |
|---|---|---|---|
| Brownfield Integration | `enhance-existing` [Brownfield Integration] | ✓ Full | Brownfield classification, early architect, current-state docs |
| Modernization | `replace-legacy` [Modernization] | ✓ Full | EOL path — OHM→Oracle OMS is the example |
| Modernization (vendor) | `vendor-change` [Modernization] | ✓ Full | Forced migration, contract renegotiation |
| Compliance & Regulatory | `regulatory-compliance` [Compliance & Regulatory] | ✓ Full | Fast-track, Phase 3 expedited, leadership escalation |
| Compliance (security) | `security-remediation` [Compliance & Regulatory] | ✓ Full | Fast-track, Phase 3 mandatory |
| Cost Optimization | `cost-optimization` [Cost Optimization] | ✓ Full | Lightweight or enhancement track |
| Decommissioning & Sunset | `technical-debt` [Decommissioning & Sunset] | ~ Partial | Covers debt reduction; pure decommission-with-archival has no distinct path |
| Scaling & Expansion | `new-capability` [Brownfield Integration] | ~ Partial | Covered generically; no distinct scaling-specific scoring or Phase 2 guidance |
| Discovery & Assessment | None | ✗ Missing | **T13** — pre-Phase-0 track needed |
| Consolidation & Rationalization | None | ✗ Missing | **T14** — distinct TCO scoring model, decommission path |
| DR/BC | None | ✗ Missing | **T15** — distinct RTO/RPO scoring, DR runbook output |
| Transformation | Brownfield + replace-legacy | ~ Partial | No program-level object; handled as sequences of individual demands |
| Migrations | `vendor-change` + `replace-legacy` | ~ Partial | 6 R strategies (rehost/replatform/refactor/repurchase/retire/retain) are Phase 2 decisions, not demand types |
| Org & Process Transformation | None | Out of scope | People/org problem — not an IT demand pipeline concern |

### The program vs demand question (ADR-006)

Several of the planning doc's initiative types — Transformation, Consolidation,
large Migrations — are not single demands. They are multi-year, multi-demand
programs (20–40 demands across 2–3 years). The current SSB pipeline handles
individual demands linked to initiatives via `linked_initiative`. It has no
program-level object above the initiative.

**The decision needed:** Does SSB add a program layer above the demand/initiative,
or does each demand continue to be classified individually with program context
coming from the initiative registry and the demand planning register?

**Options:**

*Option A — Program object (new schema level):*
Add a `PROG-XXXX` program record that groups multiple initiatives, carries
a program-level budget, timeline, and benefit owner, and provides leadership
with an aggregate view across all constituent initiatives.
- Pro: Clean representation of multi-year work; leadership sees the program, not 40 individual demands
- Con: Schema complexity; DPC coordination burden increases; most SSB demands don't need this

*Option B — Initiative registry (current approach extended):*
Continue with individual demands and initiatives. For Transformation-scale work,
the DPC groups related initiatives in the demand planning register and provides
manual program reporting. The phase-report-generator's reports link related
initiatives via `linked_initiative`.
- Pro: No schema change; works today; avoids over-engineering for rare cases
- Con: No first-class program view; cross-initiative dependency management is manual

**Recommendation:** Option B for now. SSB's current demand volume and pipeline
maturity doesn't justify a program layer yet. Revisit when the first genuine
Transformation-scale program arrives (>5 related initiatives, >$1M combined).
Record this decision as ADR-006.

### Cross-cutting capabilities from the planning doc

The planning doc identifies capabilities needed across multiple initiative types.
Mapping to SSB pipeline gaps:

| Capability | Needed by | SSB status |
|---|---|---|
| Dependency Mapping | Brownfield, Decommissioning, Migration, Consolidation | ~ Partial — `di.dependency-impact-analyzer` does this at Phase 0 only; not a living artifact updated across phases |
| Current State Discovery | Discovery, Brownfield, Modernization, Transformation | ✗ Gap — relies on Ardoq being complete (T11, T13) |
| Cost Modeling (TCO) | Cost Optimization, Migration, Consolidation, Scaling | ~ Partial — `di.roi-analyst` does preliminary estimate; no full TCO model across phases |
| Risk Assessment | All initiative types | ✓ Present at Phase 0; risk register in Phase 2; gap is that Phase 0 risk doesn't feed a living cross-phase risk register |
| Data Migration Planning | Migration, Modernization, Consolidation | ✗ Gap — no dedicated data migration planning in Phase 2 |
| Decommission Planning | Decommissioning, Consolidation | ✗ Gap — Phase 4 produces dev handoffs; no decommission runbook path |

### Workflow archetypes needed

The planning doc correctly identifies that not all initiative types fit the linear
5-phase pipeline. Three additional workflow archetypes are needed for full coverage:

| Archetype | Initiative types | Difference from standard |
|---|---|---|
| Pre-Phase-0 Discovery | Discovery & Assessment (T13) | Runs before Phase 0; produces Ardoq records and current-state docs that Phase 0 then reads |
| Reverse workflow | Decommissioning, Consolidation (T14) | Phase 1 is dependency analysis and impact assessment; Phase 4 is shutdown runbook, not dev handoff |
| Iterative | Cost Optimization | Measure → Optimize → Measure loop; Phase 4 produces recommendations, not a one-time handoff |

These are not needed immediately — standard pipeline handles the majority of SSB
demand volume. They become relevant as T13, T14, and T15 are implemented.

---

## Quality Control Roadmap

*Added 2026-05-10. Source: `docs/planning/QUALITY_CONTROL_METHODOLOGY.md`.
The methodology defines a 6-layer QC model (Layers 0–5 original, Layer 6 added)
plus confidence calibration, citation integrity, business logic validation, persona
drift, context management, artifact versioning, and graceful degradation.
See TODO.md T16–T28 for implementation items.*

### Current QC coverage (before implementation)

| QC Layer | Methodology requirement | Current coverage | Gap |
|---|---|---|---|
| Layer 0 — Input contracts | Validate inputs before agents run | None | T20 |
| Layer 1 — Structural rules | grep-based rules with IDs and evidence | Gate 0→1 prose checks (no IDs, no evidence enforcement) | T17 |
| Layer 2 — Semantic reviewer | Read-only reviewer agent for output quality | None | T19 |
| Layer 3 — Domain validators | Per-domain validators (financial, compliance) | Phase 3 compliance validators (shells) | T19 |
| Layer 4 — Output contracts | No prose, designated headers, self-check | Step 15 self-check only; no per-agent contract | T16 |
| Layer 5 — Post-generation | Blocklists, auto-fix, retry | None | T18 |
| Layer 6 — Cross-agent consistency | Validate parallel agent outputs together | None | T21 |
| Confidence calibration | Formal definitions, cap rules | Scoring legend definitions added; cap rules not enforced | T24 |
| Citation integrity | Tool call verification, no tight ranges without actuals | CIT-03 in MUST NOT rules; no enforcement | T23 |
| Business logic validation | Formula verification, eligibility checks | Gate 0→1 prose (not structured) | T22 |
| Persona drift | Field authority map, output scope check | MUST NOT rules; no validator | T21 |
| Context window management | Compression, anchoring, handoff contracts | Phase reports serve as compression; handoff contracts missing | Future |
| Artifact versioning | Staleness detection, change propagation | None | T25 |
| Graceful degradation | Partial output recovery, idempotency | Step 15 self-check; no recovery procedure | T27 |
| Human checkpoint quality | No self-approval, named reviewer, Band D audit | No enforcement | T16 (partial) |
| QC metrics | 16 defined metrics | Not tracked | T28 |

### Implementation sequence

The 13 QC items (T16–T28) have a natural dependency order. Items marked ✓ are complete as of v2.1.0.

```
✓ T16 Output contracts      ← DONE (v2.1) — output contract rules in all 5 Phase 0 sub-agents
  │
  ├─ ✓ T17 Structural rules ← DONE (v2.1) — gate-rules.md + VALIDATION_REPORT format in gate-0-1
  │     │
  │     ├─ ✓ T18 Blocklists ← DONE (v2.1) — blocklists.md + enforcement in Step 15 + gate
  │     ├─ ✓ T22 BLV        ← DONE (v2.1) — BLV-01–04 in gate-rules.md + Step 8 verification
  │     └─ T25 Versioning   ← PENDING — artifact staleness detection
  │
  ├─ ✓ T20 Input contracts  ← DONE (v2.1) — payload validation added to demand-intake MUST rules
  │
  └─ T19 Semantic reviewer  ← PENDING — after T17, T18 (new sub-agent needed)

✓ T23 Citation integrity    ← DONE (v2.1) — UNVERIFIED tag + citation honesty in sub-agent output contracts
✓ T24 Confidence caps       ← DONE (v2.1) — confidence_caps block in scoring-config.yaml
✓ T32 Completeness rubrics  ← DONE (v2.1) — rubrics added to scoring-legend.md for all 4 dimensions

REMAINING (post v2.1 — requires new sub-agents or Phase 3/4 work):
T19 Semantic reviewer       ← new sub-agent: di.output-reviewer (depends T17, T18)
T21 Cross-agent validator   ← new sub-agent: di.cross-agent-validator (depends T17, T19)
T25 Artifact versioning     ← schema + gate changes (depends T17)
T26 Test fixtures           ← tests/fixtures/ directory (depends T16, T17, T18)
T27 Graceful degradation    ← recovery decision tree (depends T16)
T28 QC metrics plan         ← metrics-plan.md (depends T17)
T29 Sub-agent payload schema ← already substantially done in v2.0; complete with input_contract blocks
T30 Gap markers + registry  ← already in all agents; gap registry section in DA schema needs formal field
T31 Self-contained handoff  ← Phase 4 work (depends T07)
T33 Discovery summary       ← DONE (v2.1) — Step 4b in Phase 1 workflow + Gate 1→2 checks 18–20
T34 Ten-Lens risk           ← Phase 2 work (SA agent update)
```
---

## Methodology Review — Seven Frameworks

*Added 2026-05-10. All seven source files stored in `docs/planning/`.*
*Each methodology audited against the current suite. Findings below.*

---

### 01 — Orchestrator + Sub-Agent Architecture

**File:** `docs/planning/01-ORCHESTRATOR_SUBAGENT_ARCHITECTURE.md`
**Applicability:** HIGH — directly describes what the suite already does. The demand intake agent is an orchestrator; the nine sub-agents are exactly the sub-agent pattern.

**What we have:** parallel execution defined, context budget concept.

**What's missing — gaps to apply:**

| Gap | Where to apply | Priority |
|---|---|---|
| Payload schema (structured handoff contract) | demand-intake → each sub-agent | HIGH |
| Read-once shared files (scoring-config, scoring-legend, demand schema) | demand-intake Step 6a | HIGH |
| Payload slicing — send relevant config sections, not whole files | all sub-agent invocations | MEDIUM |
| Batch failure threshold (continue if 75%+ of scorers succeed) | demand-intake AGENT.md | MEDIUM |
| Isolated sub-agent contexts — explicitly stated per sub-agent | all sub-agent AGENT.md files | MEDIUM |
| Result aggregation pattern — how demand intake assembles scorer outputs | demand-intake AGENT.md | LOW |
| Performance metrics (sub-agent success rate, wall-clock per agent) | QC metrics plan (T28) | LOW |

**The missing piece the methodology identifies that we haven't thought about:**
The **batch failure threshold** — what does the Delivery Pipeline Coordinator do if one of the four parallel scorers fails but the other three succeed? Right now we have no defined behavior. The methodology says continue if 75%+ succeed. We should define this explicitly — probably: if estimator fails, halt (critical); if one scorer fails, continue with 3/4 scores and flag low confidence.

---

### 02 — Template Filling Discipline

**File:** `docs/planning/02-TEMPLATE_FILLING_DISCIPLINE.md`
**Applicability:** HIGH — every Phase 0 output (DA-XXXX, DSC-XXXX, PHSR-XXXX) is a template fill. The agents currently invent values rather than extract from demand record + scoring outputs.

**What we have:** NEVER invent, ALWAYS return result, verbatim preferred, conflict handling.

**What's missing — gaps to apply:**

| Gap | Where to apply | Priority |
|---|---|---|
| `[NOT DOCUMENTED]` gap marker — explicit placeholder for missing data | All output-producing agents | HIGH |
| Gap registry section — collect all gaps in one place per artifact | DA-XXXX schema, PHSR template | HIGH |
| Source citation for every filled value | All scoring sub-agents, demand-intake | HIGH |
| Template structure preservation — never add/remove/reorder sections | All HTML-producing agents | MEDIUM |
| `[PARTIAL: x, version not documented]` marker | demand-intake QQ handling | MEDIUM |

**The missing piece:**
The `[NOT DOCUMENTED]` pattern is the single most important thing to add. Right now when an agent doesn't have a value, it either invents one or writes "N/A". Both are wrong. `[NOT DOCUMENTED — add to ops-runbook.md § X]` is honest and actionable. This directly supports T16 (output contract enforcement) and T23 (citation integrity).

---

### 03 — Self-Contained Documents

**File:** `docs/planning/03-SELF_CONTAINED_DOCUMENTS.md`
**Applicability:** CRITICAL — the Phase 4 handoff bundle is the primary deliverable. If it references source documents that an external developer or offshore team can't access, it fails its purpose entirely.

**What we have:** Phase report generator mentions self-contained; DSC works standalone.

**What's missing — gaps to apply:**

| Gap | Where to apply | Priority |
|---|---|---|
| Embed not reference — all config values embedded in handoff bundle | handoff-generator + all 6 sub-agents | CRITICAL |
| Self-contained test (remove citations, document still works) | handoff-generator MUST NOT | HIGH |
| Citations are provenance, not content — never "see X for details" | All deliverable-producing agents | HIGH |
| API contracts fully embedded in Solution Approach HTML | hg.solution-approach-generator | HIGH |
| Env var tables embedded, not linked | hg.devops-packager | HIGH |
| Audience-specific checklist (external dev, QA, ops, audit) | handoff-generator spec | MEDIUM |
| Self-contained test as gate check | Gate 4→Dev checks | MEDIUM |

**The missing piece:**
Gate 4→Dev currently checks for "bundle README complete" and "every component spec present" but doesn't check whether the document *works standalone*. The self-contained test (remove all citations — does it still work?) should be a named gate check. This is especially important for the Solution Approach HTML, which will be read by people who don't have access to the initiative's Phase 1 and Phase 2 documents.

---

### 04 — Weighted Scoring Methodology

**File:** `docs/planning/04-WEIGHTED_SCORING_METHODOLOGY.md`
**Applicability:** HIGH — the composite scoring model is exactly this. Weights are defined (35/30/20/15), bands are thresholds. But several advanced features are missing.

**What we have:** weights, thresholds, blocking criteria, gap analysis, completeness criteria.

**What's missing — gaps to apply:**

| Gap | Where to apply | Priority |
|---|---|---|
| Per-section completeness rubric (100%/75%/50%/25%/0% criteria) | scoring-legend.md per dimension | HIGH |
| Threshold calibration process (T04 — score historical demands, adjust) | scoring-config.yaml + PLANNING.md | HIGH |
| Score trend tracking across demand versions | DTR-XXXX track record + DA schema | MEDIUM |
| Weight calibration documentation (why 35/30/20/15?) | scoring-config.yaml comments | MEDIUM |
| Feedback loop formalisation (re-score after gap remediation) | demand-intake workflow | MEDIUM |
| Blocking criteria per section (not just overall) | scoring-config.yaml | LOW |

**The missing piece:**
The **per-section completeness rubric** is absent. Currently the ROI analyst assigns a score 1–5 with a rubric, but there's no explicit rubric for "what does 75% complete strategic alignment look like vs 50%?". The methodology's completeness rubric pattern (100% = exemplary, 75% = good, 50% = adequate, 25% = minimal, 0% = missing) should be added to the scoring legend for each of the four dimensions. This feeds directly into the semantic reviewer (T19) — the reviewer needs these criteria to assess whether a score is justified.

Also: T04 (weight calibration against historical demands) is already in the TODO but isn't connected to the formal calibration process from the methodology. T04 should follow the methodology's false-positive / false-negative calibration approach.

---

### 05 — Four-Phase Requirements Elicitation

**File:** `docs/planning/05-FOUR_PHASE_ELICITATION.md`
**Applicability:** DIRECT — this is exactly what Phase 1 does. The product-owner agent (now EA Business Requirements Lead) runs requirements elicitation. But it's missing most of the methodology's structure.

**What we have:** SMART objectives, gap loop, use case count heuristic, quantification, Phase 1 stakeholders, Phase 4 KPIs.

**What's missing — gaps to apply:**

| Gap | Where to apply | Priority |
|---|---|---|
| Phase 2 explicit structure (constraints before objectives) | product-owner AGENT.md Phase 1 workflow | HIGH |
| Phase 3 explicit structure (use cases with all 8 elements) | product-owner AGENT.md, po.acceptance-criteria-writer | HIGH |
| Section weights (use cases 2.5x, constraints 2.0x) | product-owner AGENT.md | HIGH |
| Discovery summary step (confirm before drafting) | product-owner Phase 1 Step 11 | HIGH |
| Minimum requirements checklist before each phase advance | product-owner AGENT.md | HIGH |
| Negative probing technique | po.stakeholder-interviewer AGENT.md | MEDIUM |
| Open questions technique ("what haven't I asked?") | po.stakeholder-interviewer AGENT.md | MEDIUM |
| Industry defaults pattern (offer defaults when stakeholder doesn't know) | po.async-requirements-gatherer | MEDIUM |
| Elicitation score (weighted completeness, threshold 7.5/10) | Phase 1 gate as a pre-check | LOW |

**The missing piece:**
The **Discovery Summary** step is critical and completely absent. The methodology says: before drafting the full requirements specification, produce a discovery summary and *confirm it with the stakeholder*. This prevents wasted effort on a full specification when the interviewer misunderstood the problem. In the SSB pipeline, the EA Business Requirements Lead should produce a discovery summary after the Phase 1 interviews and get benefit owner sign-off before writing the full requirements spec. This is a human checkpoint we haven't designed.

The **section weights** are also important — use cases (2.5×) and business constraints (2.0×) are the highest-value sections. Right now the requirements spec is all sections equal. Knowing that use cases are highest-weight tells the Phase 1 lead where to spend interview time.

---

### 06 — Ten-Lens Risk Analysis

**File:** `docs/planning/06-TEN_LENS_RISK_ANALYSIS.md`
**Applicability:** HIGH for Phase 2 (solution architecture), PARTIAL for Phase 0 (delivery risk assessor uses some of these). Currently **none of the ten lenses are explicitly in the solution architect agent**.

**What we have:** delivery risk assessor does technology readiness, capacity, regulatory complexity — partial overlap with Group A. Nothing from Group B.

**Missing — gaps to apply:**

| Lens | Phase | Current coverage | Gap |
|---|---|---|---|
| L1 SPOF | Phase 2 | None | Add to solution-architect |
| L2 Blast radius | Phase 2 | Phase 0 dependency analyzer does demand-level blast radius | Phase 2 needs architecture-level blast radius |
| L3 Bottleneck | Phase 2 | None | Add to solution-architect |
| L4 Cost hotspots | Phase 2 | TCO estimator exists but no Pareto | Add Pareto to sa.tco-estimator |
| L5 STRIDE | Phase 2 | None | Add to solution-architect |
| L6 Vendor lock-in | Phase 2 | Vendor selector exists | Add lock-in quantification |
| L7 Latency budget | Phase 2 | None | Add to sa.integration-architect |
| L8 Tech debt / EOL | Phase 0 | delivery-risk-assessor does EOL | Phase 2 needs architecture-level assessment |
| L9 Coupling | Phase 2 | None | Add to sa.c4-modeler or solution-architect |
| L10 Data sensitivity | Phase 2 | None | Add to solution-architect; feeds Phase 3 compliance |

**The missing piece:**
The **Group A vs Group B trigger model** is highly practical for SSB. The methodology says: run Group A (SPOF, Blast Radius, Bottleneck, Cost, STRIDE) for every initiative at Phase 2 review. Run Group B (Vendor Lock-in, Latency, Tech Debt, Coupling, Data Sensitivity) annually for the portfolio. In the SSB pipeline, Group A should be mandatory Phase 2 checks that the Technical Architect validates. Group B should be selective — triggered by initiative type (e.g. vendor-change always triggers lock-in analysis; data-heavy demands always trigger data sensitivity).

This is a significant Phase 2 specification addition when T05 equivalent for Phase 2 is done (Phase 2 is specified but the solution architect doesn't have these lenses). Each lens produces a structured report — this feeds directly into the Layer 3 domain validators from the QC methodology.

---

### 07 — Traceability Matrix

**File:** `docs/planning/07-TRACEABILITY_MATRIX.md`
**Applicability:** CRITICAL — the traceability-validator skill exists but is a stub (3,950 chars). The methodology is comprehensive and directly applicable across Phase 1 → Phase 2 → Phase 3 → Phase 4.

**What we have:** multi-level chain, coverage thresholds.

**What's missing — gaps to apply:**

| Gap | Where to apply | Priority |
|---|---|---|
| Three-state coverage (Covered/Partial/Not Covered) | traceability-validator skill | HIGH |
| Evidence quote per item (not just PASS/FAIL) | traceability-validator skill | HIGH |
| Semantic not lexical matching rule | traceability-validator skill | HIGH |
| What vs How distinction | traceability-validator skill | HIGH |
| Largest-remainder rounding for percentages | traceability-validator skill | HIGH |
| Gap report with suggested sections | traceability-validator skill | HIGH |
| Bidirectional traceability (forward + backward/orphan) | traceability-validator skill | MEDIUM |
| Delta traceability (v1.0 vs v1.1 coverage) | traceability-validator skill + DA schema | MEDIUM |
| Self-check (counts reconcile) before reporting | traceability-validator skill | MEDIUM |
| Coverage thresholds per requirement type | Gate 1→2, Gate 2→3, Gate 3→4 | MEDIUM |

**The missing piece:**
The **What vs How distinction** is the most important rule for the SSB context. The traceability validator will run between Phase 1 (requirements) and Phase 2 (architecture). The requirement says "integrate with wholesale retailer portal." The architecture says "Shopify Companies REST API with MuleSoft event flows." A lexical matcher would flag this as not covered. A semantic matcher using the What vs How rule would correctly identify it as covered — the capability exists, implementation differs from what was specified. Without this rule, every Phase 1 → Phase 2 traceability check will produce false gaps and slow down delivery.

**Also missing:** **orphan detection** (backward traceability). The traceability-validator only does forward checking (are all requirements covered?). The methodology says you also need backward checking (is every architecture element justified by a requirement?). Orphan architecture elements — things the solution architect designed that no requirement asked for — should be flagged. In Phase 2, these are scope creep risks.

---

### Gaps unique to the SSB context (not in any methodology)

After reviewing all seven, there are three gaps specific to SSB's architecture that none of the methodologies cover:

**1. Value stream alignment scoring**
The weighted scoring methodology (04) covers generic importance weights. SSB's strategic alignment dimension weights OKRs at 35%, but doesn't distinguish *which value stream* the OKR belongs to. A demand that perfectly aligns with a wholesale-B2B OKR but touches the DTC value stream should score differently than one aligned to the right value stream. Value stream fit should be a sub-dimension of strategic alignment, not just an OKR match.

**2. Seasonal demand awareness**
None of the methodologies address time-sensitivity based on business calendar. SSB has seasonal windows (holiday season, major retailer change freeze windows) where certain demand types should automatically adjust their timeline estimates or route differently. The demand router has no awareness of the current calendar position relative to SSB's operational windows.

**3. Brownfield documentation debt**
The discovery & assessment demand type (T13) addresses the case where a brownfield system is undocumented. But none of the methodologies address the ongoing cost of this documentation debt on all other demand types. Every brownfield demand currently adds 10–20% to the effort baseline for current-state documentation time. This is a direct cost that should be surfaced in the demand summary card and tracked at the portfolio level — not just added silently to estimates.

---

### Updated TODO items from this review

The following new items should be added to TODO.md:

| Item | Description | Methodology source | Priority |
|---|---|---|---|
| T29 | Payload schema for sub-agent handoffs (01) | 01 | HIGH |
| T30 | [NOT DOCUMENTED] gap marker + gap registry in all output templates (02) | 02 | HIGH |
| T31 | Self-contained test for Phase 4 handoff bundle + gate check (03) | 03 | HIGH |
| T32 | Per-section completeness rubric in scoring legend (04) | 04 | MEDIUM |
| T33 | Discovery summary step + stakeholder confirmation in Phase 1 (05) | 05 | MEDIUM |
| T34 | Ten-Lens risk analysis in solution architect Phase 2 spec (06) | 06 | MEDIUM |
| T35 | Rebuild traceability-validator skill with full methodology (07) | 07 | HIGH |
| T36 | Value stream alignment sub-dimension in strategic scoring | SSB-specific | MEDIUM |
| T37 | Seasonal/calendar awareness in demand router | SSB-specific | LOW |

