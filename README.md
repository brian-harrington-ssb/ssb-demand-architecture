# SSB Architecture Agent Suite

A multi-agent AI system that automates the full architecture delivery pipeline — from demand intake through to developer-ready handoff. Built on Claude Sonnet 4.6, integrated with Ardoq and ServiceNow via MCP.

> **SSB adaptation (v2.1):** the Phase 0 prioritization model has been adapted to match SSB's existing process — same four weighted dimensions (Strategic Impact / Financial Impact / Execution Feasibility / Risk Avoidance, 30/30/20/20), same investment categories, same strategic pillars (Omnichannel Focus / Unique Brand Platforms / Leading Quality & Service / IT Strategy Alignment with twelve sub-themes), same 0–1 composite scale, and the same enhancement threshold (≤160hrs). Six original override rules were reshaped: regulatory work now auto-prioritizes to a mandatory tier with leadership and displacement notifications instead of seeking leadership approval; incident response and roadmap-based promotion were dropped; urgency is captured but does not auto-fast-track. See `CHANGELOG.md` for the full list.

---

## What it does

Every business demand that enters SSB IT goes through five phases before a developer writes a line of code. This suite orchestrates that process with 46 agents, enforcing quality gates, generating artifacts, keeping stakeholders informed, and eliminating the manual coordination overhead that slows delivery.

```
Phase 0  Demand Intake          Score, classify, and route every demand          ✓ fully specified
Phase 1  Requirements           EA-led requirements with business stakeholders    ✓ fully specified
Phase 2  Architecture           C4 design, integration contracts, TA review       ✓ fully specified
Phase 3  Compliance             EA-led compliance chain, signed contract           ~ agent shells
Phase 4  Handoff                Developer-ready self-contained bundle              ~ agent shells
```

---

## Docs and deliverables

The canonical architecture document is [`ARCHITECTURE.md`](ARCHITECTURE.md) — agent topology, gates, schemas, scoring model, SLA targets, and pointers to everything else. Read this first.

### Suite documents
| Document | Description |
|---|---|
| [`docs/suite/reference-guide.html`](docs/suite/reference-guide.html) | Full agent catalog — all 46 agents, sub-agents, skills, gates, artifact types, and collapsible end-to-end flow diagram with sub-agent orchestration, human checkpoints, and communication icons |
| [`docs/suite/demand-flow-diagram.html`](docs/suite/demand-flow-diagram.html) | Standalone Mermaid-based demand flow — pan/zoom, phase jump navigation, 10 annotation bubbles, minimap |
| [`docs/suite/draft-communications.html`](docs/suite/draft-communications.html) | All 54 automated communications across 9 recipient groups — full email drafts with `{{token}}` syntax for Microsoft 365 MCP dispatch |
| [`docs/suite/executive-overview.html`](docs/suite/executive-overview.html) | One-page executive overview — pipeline summary, Phase 0 deep dive, scoring model, routing outcomes, integrations. Print-ready. |

### Phase 0 example — NIST CSF Discovery & Implementation (SSB v2.2 model)

`docs/examples/phase-0-ssb-v22/` — synthetic but realistic example using an actual SSB portfolio
demand. Five files: demand record input, all five sub-agent scoring outputs (including the new
`risk-avoidance-scorer`), the full demand assessment YAML with sub-scores and `dependency_analysis`
block, and mandatory-tier artifacts (LMTN leadership notification + DISP sponsor displacement
notifications). The composite formula is verified from sub-scores in the README.

A complete synthetic Phase 0 run using a real SSB portfolio demand (NIST CSF Implementation).
All model-level artifacts fully populated under the v2.2 scoring model.

| File | Purpose |
|---|---|
| [`DEM-0076-demand-record.yaml`](docs/examples/phase-0-ssb-v22/DEM-0076-demand-record.yaml) | Demand record input — business problem, regulatory verification block, qualification Q&A |
| [`scoring-sub-agent-outputs.md`](docs/examples/phase-0-ssb-v22/scoring-sub-agent-outputs.md) | All five sub-agent outputs — estimator, roi-analyst, strategic-alignment-scorer, delivery-risk-assessor, risk-avoidance-scorer (new), dependency-impact-analyzer (non-scoring) |
| [`demand-assessment.yaml`](docs/examples/phase-0-ssb-v22/demand-assessment.yaml) | Demand assessment — composite 0.65 Band B, all sub-scores, dependency_analysis block, mandatory-tier override |
| [`mandatory-tier-artifacts.md`](docs/examples/phase-0-ssb-v22/mandatory-tier-artifacts.md) | LMTN-0076 leadership notification + DISP-0076-{sponsor} displacement notifications × 3 |

### Initiative deliverables (example)
| Document | Description |
|---|---|
| [`SSB Walmart In-Cart Scheduling - Solution Approach`](docs/deliverables/SSB%20Walmart%20In-Cart%20Scheduling%20-%20Solution%20Approach%20-%202026-05-08%20v1.html) | Solution Approach — stakeholder-facing architecture and delivery summary |
| [`SSB Walmart In-Cart Scheduling - Business Case`](docs/deliverables/SSB%20Walmart%20In-Cart%20Scheduling%20-%20Business%20Case%20-%202026-05-08%20v1.html) | Business Case — leadership-facing investment justification |
| [`walmart-async-requirements-questionnaire.html`](docs/deliverables/walmart-async-requirements-questionnaire.html) | Async requirements questionnaire — example output from `po.async-requirements-gatherer` |
| [`walmart-steering-brief-STEER-0001.html`](docs/deliverables/walmart-steering-brief-STEER-0001.html) | Steering Brief STEER-0001 — leadership escalation document |

---

## Agent hierarchy

```
Delivery Pipeline Coordinator  ← pipeline lifecycle
│
├── Phase 0: Demand Intake Agent (v2.1 — SSB adaptation)
│   ├── di.effort-cost-estimator         ← runs first; feeds roi-analyst + risk-assessor
│   ├── di.roi-analyst                   ← scoring (7 sub-scores)
│   ├── di.strategic-alignment-scorer    ← scoring (4 SSB pillars, 12 sub-themes)
│   ├── di.delivery-risk-assessor        ← scoring (9 sub-scores including blast_radius)
│   ├── di.risk-avoidance-scorer         ← scoring (4 sub-scores, NEW)
│   ├── di.dependency-impact-analyzer    ← non-scoring helper (feeds delivery-risk + orchestrator)
│   ├── di.demand-classifier
│   ├── di.steering-brief-generator      ← rarely invoked at SSB (regulatory work uses mandatory-tier path)
│   └── di.vendor-engagement-coordinator
│   Skills: demand-scorer · demand-router · it-leader-notify · portfolio-budget-cut (NEW)
│   Gate: gate-0-1 (23 checks)
│
├── Phase 1: Enterprise Architect (owner) → EA Business Requirements Lead (practitioner)
│   Collaborators: Business Architect · business stakeholders · IT domain leads
│   ├── po.stakeholder-mapper            (Ardoq MCP)
│   ├── po.value-stream-mapper
│   ├── po.async-requirements-gatherer
│   ├── po.stakeholder-interviewer
│   ├── po.business-analyst
│   ├── po.smart-requirements-validator
│   ├── po.kpi-designer
│   ├── po.mvp-scoper
│   └── po.acceptance-criteria-writer
│   Skills: smart-requirements · stakeholder-raci · it-leader-notify
│   Gate: gate-1-2 (17 checks)
│
├── Phase 2: Enterprise Architect (owner) → EA Architecture Lead + Solution Architect
│   Collaborators: Technical Architect (mandatory reviewer) · Business Architect · IT domain leads
│   ├── sa.solution-researcher
│   ├── sa.c4-modeler
│   ├── sa.integration-architect
│   ├── sa.digital-twin-designer
│   ├── sa.computing-pattern-designer
│   ├── sa.dependency-mapper
│   ├── sa.risk-analyst
│   ├── sa.vendor-selector
│   ├── sa.tco-estimator
│   ├── sa.timeline-estimator
│   └── sa.tool-analyst
│   Gate: gate-2-3 (10 checks)
│
├── Phase 3: Enterprise Architect (leads) — consults Legal · Security · Finance · IT domain leads
│   [agent shells in place — full spec T05–T06]
│   ├── ea.compliance-validator
│   ├── ea.governance-router
│   ├── ea.regulatory-auditor
│   └── skill: risk-mitigation-tracker
│   Gate: gate-3-4 (11 checks)
│
└── Phase 4: Handoff Generator  [agent shells in place — full spec T07]
    ├── hg.component-spec-writer
    ├── hg.api-contract-bundler
    ├── hg.devops-packager
    ├── hg.scaffolding-generator
    ├── hg.solution-approach-generator   → SSB-branded HTML
    └── hg.business-case-generator       → SSB-branded HTML
    Gate: gate-4-dev (10 checks)

Dev loopback: dev-query-triage
DPC sub-agent: dpc.phase-report-generator  ← HTML phase report after every gate pass
```

---

## Test suite

Phase 0 has a two-tier automated test suite. Run it from the repo root:

```bash
# Run all tests — exits 0 if clean, 1 if any fail
python3 tests/suite/run_tests.py

# Write results.json for the dashboard
python3 tests/suite/run_tests.py --json

# Static checks only (fast — good for pre-commit)
python3 tests/suite/run_tests.py --tier 1

# Logic checks only
python3 tests/suite/run_tests.py --tier 2
```

Then open `tests/suite/dashboard.html` in a browser (fetches `results.json` from the same directory).

**120 tests across two tiers:**

| Tier | Tests | What it checks |
|---|---|---|
| Tier 1 — Static | 81 | Spec file integrity: scoring config fields, agent MUST NOT sections, gap markers, gate check count, demand schema fields, skills, abbreviations, all 8 example outputs |
| Tier 2 — Logic | 39 | Deterministic rules: composite formula (8 cases), Band D rejection, enhancement eligibility (all 6 conditions), brownfield debt percentages, value stream fit deductions, confidence caps, seasonal freeze window detection |

Add a test after any spec change: call `t('T1-XX', 1, 'Category', 'description', condition)` in `run_tests.py` and it appears in the dashboard automatically.

---

## Repository layout

```
agents/                          One directory per agent
  demand-intake/
    AGENT.md                     Lead agent system prompt
    sub-agents/
      effort-cost-estimator/AGENT.md
      roi-analyst/AGENT.md
      strategic-alignment-scorer/AGENT.md
      delivery-risk-assessor/AGENT.md
      dependency-impact-analyzer/AGENT.md
      demand-classifier/AGENT.md
      steering-brief-generator/AGENT.md
      vendor-engagement-coordinator/AGENT.md
  product-owner/                 EA Business Requirements Lead (agent_id: product-owner)
  phase-2-coordinator/           EA Architecture Lead (agent_id: phase-2-coordinator)
  solution-architect/
  technical-architect/
  enterprise-architect/
  handoff-generator/
  delivery-pipeline-coordinator/
  business-architect/
  dev-query-triage/

orchestration/
  gates/
    gate-agents.md               All five gate agents with full checklists
  workflows/
    phases/
      phase-0-demand-intake.md   Full Phase 0 specification (15 steps)
      phase-workflows.md         Phases 1–4 workflow specifications

shared/
  artifacts/
    demands/
      scoring-config.yaml        Weights, bands, enhancement rules, seasonal freeze windows
      scoring-legend.md          Plain-language field reference (read by all scoring agents)
      abbreviation-guide.md      23 allowed abbreviations + 10 expanded terms
      demand-planning.md         High-value demand planning register
    principles/
      enterprise-principles.md   P01–P06 ratified architecture principles
    adrs/                        Architecture decision records
    quality/                     QC blocklists, gate rules, metrics plan (T16–T28)
  schemas/
    demand/demand-schema.md      Full schemas: demand record, DA, DTR, enhancement brief
  skills/
    demand-router/SKILL.md       Routing logic + enhancement-parked variant + freeze windows
    demand-scorer/SKILL.md       Composite formula + override rules
    it-leader-notify/SKILL.md
    traceability-validator/SKILL.md
    ...

docs/
  examples/phase-0-ssb-v22/          Phase 0 run — DEM-0076 NIST CSF (v2.2 model)
  suite/                         HTML reference docs
  deliverables/                  SSB-branded HTML deliverables (example initiatives)
  planning/                      Methodology docs (QC, orchestrator, traceability, etc.)

tests/
  suite/
    run_tests.py                 120-test runner (Tier 1 + Tier 2)
    dashboard.html               Dark-theme test dashboard (reads results.json)
    results.json                 Latest test run output
  unit/
    pipeline/
      test-phase0-agents.md      38 prompt-level Phase 0 test specs
      test-pipeline-agents.md    Phase 1+ test specs

run_pipeline.py                  CLI entry point
.env.example                     Environment template — safe to commit
```

---

## Key design decisions

**EA owns Phases 1–3.** The Enterprise Architect is accountable for requirements (Phase 1), solution architecture (Phase 2), and compliance (Phase 3). The EA Business Requirements Lead and EA Architecture Lead are practitioner roles within the EA team. The Enterprise Architect signs off at every gate.

**Submitter model.** Submitters provide: expected benefit (type, magnitude, confidence, basis), desired completion date, and cost of inaction. They never provide effort hours or IT delivery cost — those come from the effort-cost estimator using ServiceNow actuals.

**Scoring.** The effort-cost estimator runs first and feeds the ROI analyst (cost side) and delivery risk assessor (timeline). Four sub-agents then score in parallel: ROI (30%), Strategic alignment (35%), Delivery risk (20%), Dependency impact (15%). Value stream fit is a sub-dimension of strategic alignment (aligned/adjacent/misaligned, −0.3/−0.5 adjustments).

**Brownfield documentation debt.** Every brownfield demand adds a named, visible line item for current-state documentation time (+15% brownfield, +8% mixed, +10% unknown). Surfaced in estimates, the DSC, and the PHSR — not hidden in base estimates.

**Seasonal awareness.** The scoring config defines hard freeze windows (holiday peak Nov 15–Jan 5, Q4 close Dec 15–Jan 10) and soft windows (wholesale review window Aug 1–Sep 15). The demand router advances `earliest_start` past hard windows; the risk assessor adds a calendar signal when go-live falls inside one.

**Gap markers.** When source data is missing, agents use `[NOT DOCUMENTED]`, `[PARTIAL: x, y missing]`, or `[CONFLICT: A says X, B says Y]` markers collected in a gap registry — never invented values or silent "N/A".

**No dead ends.** Every path has a defined timeout and terminal output. QQ stalls auto-close at day 8, leadership silence auto-defers at day 20, enhancement budget parks at day 10, gate retries cap at 3 cycles with sponsor escalation.

**Self-contained deliverables.** Phase 4 handoff bundles must work standalone — an external developer should be able to implement from the bundle without access to any other document. Gate 4→Dev includes an explicit self-contained check.

---

## Setup

See [`SETUP.md`](SETUP.md) for full instructions — first-time install, pushing to GitHub, working with Claude Code, and day-to-day workflow.

Quick start:

```bash
git clone https://github.com/your-org/ssb-arch-agents
cd ssb-arch-agents
pip install -r requirements.txt --break-system-packages
cp .env.example .env.local   # fill in ANTHROPIC_API_KEY at minimum
make test                     # 120/120 should pass
```

---

## MCP integrations

| System | Purpose | Config key |
|---|---|---|
| Ardoq | Stakeholder mapping, brownfield classification, application lifecycle records | `ARDOQ_API_TOKEN` |
| ServiceNow | Demand records, historical actuals for estimates, task creation, vendor review tracking | `SERVICENOW_API_TOKEN` |
| SharePoint | Publishing HTML deliverables internally | `SHAREPOINT_*` |
| Microsoft 365 | Automated email communications — 54 messages defined, connector pending | `M365_*` |

---

## Version

**v2.2.0** — SSB adaptation. Phase 0 prioritization model adapted to match SSB's existing process (30/30/20/20 weights across Strategic Impact / Financial Impact / Execution Feasibility / Risk Avoidance; 0–1 composite; SSB's four pillars and twelve sub-themes; 1=bad/5=good direction across all dimensions). Six override rules reshaped (regulatory becomes auto-prioritize-with-notification; incident-response and roadmap-promotion dropped; urgency captured as data only). New `risk-avoidance-scorer` sub-agent, new `portfolio-budget-cut` skill, new LMTN-XXXX and DISP-XXXX-{sponsor} artifacts. American English content sweep across 66 text files and 3 directory/file renames.

**v2.1.0** — Phase 0 and Phase 1 quality controls implemented (T16–T18, T20, T22–T24, T32, T33). Output contracts, structured gate validation, blocklists, confidence caps, completeness rubrics, Ardoq capability/people impact, Phase 1 discovery summary checkpoint. Phases 3–4 agent shells in place.

See [`CHANGELOG.md`](CHANGELOG.md) for full history.
