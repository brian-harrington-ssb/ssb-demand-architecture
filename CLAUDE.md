# CLAUDE.md — SSB Architecture Agent Suite

This file is read by Claude at the start of every session. It provides the context
needed to work on this project without re-reading the full repo each time.

---

## What this project is

A multi-agent AI pipeline that automates SSB's IT architecture delivery process —
from demand intake (Phase 0) through to developer-ready handoff (Phase 4). Built
on Claude Sonnet 4.6, integrated with Ardoq and ServiceNow via MCP.

**Current state:** Phase 0 fully specified and tested. Phases 1–2 specified.
Phases 3–4 are agent shells pending specification (T05–T07).

---

## Critical files to read before making changes

| File | When to read it |
|---|---|
| `ARCHITECTURE.md` | Before touching any agent, gate, or schema — canonical truth |
| `TODO.md` | Before starting any work — check T01–T39 for active items |
| `PLANNING.md` | Before designing anything new — roadmap, QC plan, methodology review |
| `shared/artifacts/abbreviation-guide.md` | Before writing any prose — what to expand vs keep |

---

## Repository conventions

### Agent IDs vs display names
Internal agent IDs are **not** the display names. Never rename the IDs — they are
wired across 148 files. Use the display names in all prose and documentation.

| agent_id | Display name |
|---|---|
| `product-owner` | EA Business Requirements Lead |
| `phase-2-coordinator` | EA Architecture Lead |
| `enterprise-architect` | Enterprise Architect |
| `solution-architect` | Solution Architect |
| `demand-intake` | Demand Intake Agent |

### Terminology rules
- "EA Business Requirements Lead" not "Product Owner" in prose
- "EA Architecture Lead" not "Phase 2 Coordinator" in prose
- "requirements specification" not "PO spec"
- "Delivery Pipeline Coordinator" not "DPC" in prose (DPC is allowed as abbreviation)
- See `shared/artifacts/abbreviation-guide.md` for the full allowed/expanded list

### SSB value streams (9 domains)
```
order-delivery-experience        Order & Delivery Experience
digital-commerce-operations      Digital Commerce Operations
enterprise-content-experience    Enterprise Content & Experience
financial-visibility-cost-control Financial Visibility & Cost Control
analytics-kpi-trust              Analytics & KPI Trust
enterprise-integration-data-sync Enterprise Integration & Data Sync
returns-exception-handling       Returns & Exception Handling
it-operations-technical-debt     IT Operations & Technical Debt
idea-to-execution-lifecycle      Idea-to-Execution Lifecycle
```
Use `unknown` when the value stream hasn't been determined. Phase 1 EA Business Requirements Lead assigns. See `shared/artifacts/demands/scoring-legend.md` for descriptions.

### Role ownership
- Enterprise Architect **owns** Phases 1, 2, and 3 (accountable, signs every gate)
- EA Business Requirements Lead **runs** Phase 1 day-to-day (practitioner)
- EA Architecture Lead **runs** Phase 2 day-to-day (practitioner)
- Solution Architect **produces** the design in Phase 2 (under EA Architecture Lead direction)

---

## How to make changes

### Committing
Always use `release.py` — it bumps the version, updates all version-stamped files,
and packages the zip:

```bash
python3 release.py "type: description of what changed and why"
```

Commit message format: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`

### Running tests
Always run before committing:

```bash
python3 tests/suite/run_tests.py        # terminal output
python3 tests/suite/run_tests.py --json # also writes results.json for dashboard
```

120 tests — Tier 1 (static spec checks) + Tier 2 (deterministic logic). Exit 0 = clean.
Open `tests/suite/dashboard.html` in browser to see results visually.

When adding a new spec rule, add a corresponding test in `run_tests.py`.

### Adding a TODO item
Append to `TODO.md` with the next T-number (currently T39 is the last).
Include: why, what, files affected, dependencies.

---

## Phase 0 — the most complex phase

Phase 0 has 9 agents, 23-point gate, and the most spec detail. Key things to know:

**Execution order:**
1. `di.effort-cost-estimator` runs **first** — its outputs feed roi-analyst and risk-assessor
2. Four scoring sub-agents run in parallel: roi-analyst, strategic-alignment-scorer, delivery-risk-assessor, risk-avoidance-scorer
3. `di.dependency-impact-analyzer` runs in the same parallel batch as a non-scoring helper — feeds delivery-risk-assessor's blast_radius sub-score and the orchestrator's prerequisite-chain detection
4. `di.demand-classifier` runs after all scorers
5. `demand-scorer` skill → `demand-router` skill → assessment assembly
6. Gate 0→1 (23 checks) → INIT-XXXX created → PHSR dispatched

**Scoring formula (SSB-adapted):**
```
roi_norm                 = (roi.score                 - 1) / 4
strategic_alignment_norm = (strategic_alignment.score - 1) / 4
delivery_risk_norm       = (delivery_risk.score       - 1) / 4   # 1=high risk → 0.0, 5=low risk → 1.0
risk_avoidance_norm      = (risk_avoidance.score      - 1) / 4

composite = roi_norm × 0.30 + strategic_alignment_norm × 0.30
          + delivery_risk_norm × 0.20 + risk_avoidance_norm × 0.20
```
All four dimensions use 1=bad / 5=good. No inversion in the composite.
Bands: A ≥ 0.80, B ≥ 0.60, C ≥ 0.40, D < 0.40. Composite is 0-1.
Each dimension's score is the average of its sub-scores (ROI: 7; strategic: 4 pillar_scores; delivery_risk: 9; risk_avoidance: 4). Sub-scores follow hybrid pattern — agent drafts, human can override.

**Key rules:**
- Submitters provide expected benefit. Agents derive IT cost from ServiceNow actuals.
- Band D → always reject. No override.
- Enhancement track requires all 6 conditions (see scoring-config.yaml). DPC reviews classification in 24hr pullback window.
- Regulatory work auto-prioritizes to mandatory tier (override #2) — leadership notified, not asked to approve. Affected sponsors notified (displacement transparency).
- Incident response and roadmap-based promotion overrides are dropped at SSB. Urgency captured but does not auto-fast-track (see TODO T47).
- Freeze windows: holiday peak Nov 15–Jan 5, Q4 close Dec 15–Jan 10 (hard)
- Brownfield: +15% documentation debt, named line item (not hidden)
- Value stream fit: aligned/adjacent (−0.3)/misaligned (−0.5)
- Every missing value gets `[NOT DOCUMENTED]` — never invented

**Phase 0 example outputs** (v2.2 model — use as reference):
`docs/examples/phase-0-ssb-v22/` — NIST CSF demand, DEM-0076. Shows all five sub-agent
outputs (including risk-avoidance-scorer), full DA-XXXX with sub-scores and dependency_analysis
block, mandatory-tier artifacts (LMTN-XXXX + DISP-XXXX), and the composite formula verified
from sub-scores.

**Pre-v2.2 historical examples (old model):**

---

## Artifact types

| Artifact | Format | Who reads it |
|---|---|---|
| DEM-XXXX | YAML | Pipeline / DPC |
| DA-XXXX | YAML | DPC / Gate |
| DTR-XXXX | YAML | Audit (append-only) |
| DSC-XXXX | HTML | Benefit owner (plain language) |
| PHSR-XXXX | HTML | IT Leadership / DPC |
| STEER-XXXX | HTML | Leadership (escalation only) |
| VBP-XXXX | HTML | Sourcing / Legal / Security |
| ENH-XXXX | HTML | Delivery team |

**Rules:**
- Reports are `.html`, data is `.yaml`, logs are `.md` — never `.docx` or `.pdf`
- DSC: plain business English only, no abbreviations, no RACI letter codes anywhere
- PHSR: legend collapsed by default, actor-type icons on timeline (⚡/⏳/👤/🏁), no formula arithmetic
- All artifact items in PHSR must have `Open ↗` links to their files

---

## Quality control

The QC methodology is at `docs/planning/QUALITY_CONTROL_METHODOLOGY.md` (1,360 lines —
original 5-layer model + 10 extensions). Implementation is tracked T16–T28.

**What's implemented (v2.1.0):** Output contract rules in all 5 Phase 0 sub-agents (T16). Structured VALIDATION_REPORT gate format with rule IDs G01-01–23, STRUCT-01–04, BLV-01–04 (T17). Blocklists with enforcement (T18). Input contract validation in orchestrator (T20). Composite arithmetic verification at Step 8 (T22/BLV-01). Citation integrity rules — UNVERIFIED tag (T23 partial). Confidence caps in scoring-config.yaml (T24). Completeness rubrics in scoring-legend.md (T32). Discovery summary checkpoint in Phase 1 Step 4b (T33). Quality artifacts in `shared/artifacts/quality/`.

**What's still pending:** Semantic output reviewer sub-agent (T19), cross-agent consistency validator (T21), artifact versioning (T25), test fixtures (T26), graceful degradation recovery tree (T27), QC metrics plan (T28), Ten-Lens risk in Phase 2 (T34).

---

## Active TODO items (T01–T39)

Quick reference — see `TODO.md` for full detail:

| Group | Items | Status |
|---|---|---|
| Reference data | T01 OKR register, T02 compliance register, T03 roadmap | ✗ Not populated |
| Scoring calibration | T04 weight calibration against historical demands | ✗ Pending |
| Phase 3–4 spec | T05 Phase 3 compliance chain, T06 governance workflow, T07 Phase 4 handoff | ✗ Pending |
| Integrations | T08 SN webhook, T09 M365 MCP, T10 SharePoint, T11 Ardoq alignment | ✗ Pending |
| Enhancement config | T12 threshold calibration, T13 discovery track, T14 consolidation, T15 DR/BC | ✗ Pending |
| QC implementation | T16–T28 | ✓ T16–T18, T20, T22–T24, T32, T33 done; T19, T21, T25–T28 pending |
| Methodology application | T29–T38 (payload schema, gap markers, traceability, ten-lens, …) | Partial |
| BRM communications | T39 phase communications to Business Relationship Manager | ✗ Pending |

---

## Things NOT to do

- **Don't rename agent IDs** (`product-owner`, `phase-2-coordinator`, etc.) — too many references
- **Don't commit without running tests** — `python3 tests/suite/run_tests.py`
- **Don't use `release.py` with an empty message** — it needs a meaningful commit message
- **Don't write "Product Owner" in prose** — use "EA Business Requirements Lead"
- **Don't write "PO spec"** — use "requirements specification"
- **Don't add abbreviations without checking the guide** — `shared/artifacts/abbreviation-guide.md`
- **Don't invent values in example outputs** — use `[NOT DOCUMENTED]` for missing data
- **Don't add RACI letter codes to the DSC** — plain language only, no badges, no prefixes
- **Don't render the composite formula as arithmetic in PHSR** — score tiles are sufficient
- **Don't modify example YAML files manually** — run the tests after to confirm they still parse

---

## File size guide (what's normal)

| File | Normal size | Flag if |
|---|---|---|
| Phase 0 AGENT.md | 35–42KB | > 50KB (getting too long) |
| Sub-agent AGENT.md | 5–15KB | < 3KB (too thin) |
| scoring-legend.md | ~27KB | < 20KB (missing content) |
| gate-agents.md | ~12KB | < 10KB (checks missing) |
| phase-0-executive-report.html | ~85KB | < 70KB (sections missing) |
| DSC html | ~20KB | < 15KB (register missing) |

---

## Session startup checklist

When starting a new session on this project:

1. Read `ARCHITECTURE.md` for current agent topology
2. Check `TODO.md` for what's in flight
3. Run `python3 tests/suite/run_tests.py` to confirm clean baseline
4. Make changes
5. Run tests again
6. `python3 release.py "type: description"`