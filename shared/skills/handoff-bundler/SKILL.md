# Skill: Handoff Bundler

**Skill ID:** `handoff-bundler`
**Invoked via:** `run_skill` tool
**Invoked by:** Handoff Generator
**Output type:** Assembled handoff bundle with completeness report

---

## Purpose

Assemble all Phase 4 sub-agent outputs (component specs, API contracts, deployment strategy, scaffolding) into a complete, structured handoff bundle. Run the completeness check against the traceability matrix. Produce the README that ties everything together.

This skill does not create the individual artifacts — it assembles and validates them.

---

## Required inputs

```yaml
inputs:
  initiative_id: <string>
  component_spec_ids: [<artefact_id>]      # One per C4 component
  api_contract_ids: [<artefact_id>]        # One per integration point
  deployment_strategy_id: <artefact_id>
  scaffolding_spec_ids: [<artefact_id>]    # Optional
  traceability_matrix_id: <artefact_id>
  po_spec_id: <artefact_id>                # For README generation
  solution_design_id: <artefact_id>        # For README generation
```

---

## Processing logic

### Step 1 — Completeness check

For each component in the C4 architecture model model (extracted from solution design):
- Is there a component spec? If no → flag as missing
- Does the component spec cover all env vars? → check
- Does it have a health check defined? → check
- Does it have exit criteria linked to ACs? → check

For each integration point in the integration design:
- Is there an API contract? If no → flag as missing
- Does the contract have error codes? → check

### Step 2 — Traceability coverage check

Run `traceability-validator` skill (phase 4 check) inline. If coverage < 100% for must/should: return INCOMPLETE with the specific gaps before assembling.

### Step 3 — README generation

Produce `README.md` containing:

**What we are building** — one paragraph from the requirements specification vision statement.

**System overview** — the C4 architecture model Level 1 context diagram in textual form.

**Components** — table of all components with: name, technology, responsible team, spec file link, and what requirements it satisfies.

**Where to start** — ordered guide: (1) read your component spec, (2) read the contracts you consume, (3) read the contracts you produce, (4) run locally using the commands in your spec, (5) check your exit criteria.

**Contacts** — who to talk to per domain (EA Business Requirements Lead, Solution Architect, DevOps, Compliance).

### Step 4 — Bundle assembly

Assemble the complete directory structure:

```
handoff/<initiative_id>/
├── README.md
├── initiative.md
├── components/<component>.md      # one per component
├── contracts/<integration>.md     # one per integration point
├── deployment/
│   ├── strategy.md
│   └── environments.md
├── compliance/
│   ├── controls-summary.md
│   └── secrets-guidance.md
├── scaffolding/<component>/       # if scaffolding was generated
└── traceability.md
```

---

## Output

```markdown
## Handoff bundle assembly report

**Initiative:** <INIT-ID>
**Bundle location:** shared/artifacts/handoff/<INIT-ID>/
**Completeness:** COMPLETE | INCOMPLETE

### Contents
| File | Status | Notes |
|---|---|---|
| README.md | complete | |
| components/order-service.md | complete | |
| contracts/create-order-api.md | complete | |
| contracts/order-created-event.md | missing | — api-contract-bundler did not produce this |

### Completeness gaps (if INCOMPLETE)
[Specific artifacts that are missing or incomplete — must be resolved before Gate 4-dev]

### Traceability coverage
[From traceability-validator: pass/fail summary]

### Gate 4-dev readiness
READY | NOT READY — <reason if not ready>
```
