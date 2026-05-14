# Pipeline schema

Defines the initiative registry, traceability matrix, and phase-specific artifact types that underpin the four-phase delivery pipeline.

---

## Initiative registry

Every piece of work entering the pipeline is an **initiative**. All artifacts produced across all four phases are tied to an initiative ID. This is the mechanism that answers: "which requirements specification belongs to which compliance contract?"

### Initiative record schema

```yaml
---
initiative_id: INIT-<NNNN>          # e.g. INIT-0042
name: <string>                       # Human-readable initiative name
description: <string>                # One paragraph — the business problem being solved
status: <enum>
  # initiated | phase-1 | gate-1-2 | phase-2 | gate-2-3 | phase-3 |
  # gate-3-4 | phase-4 | gate-4-dev | handoff-complete | dev-in-flight |
  # paused | canceled
current_phase: 1 | 2 | 3 | 4 | null
initiated_by: <string>               # Human name or agent ID
initiated_at: <ISO8601>
target_delivery: <ISO8601|null>

assigned_agents:
  phase_1_lead: product-owner
  phase_2_lead: phase-2-coordinator
  phase_3_lead: enterprise-architect
  phase_4_lead: handoff-generator
  delivery_pipeline_coordinator: delivery-pipeline-coordinator

artefact_links:
  po_spec: <artefact_id|null>
  stakeholder_matrix: <artefact_id|null>
  value_stream_map: <artefact_id|null>
  solution_design: <artefact_id|null>
  c4_diagrams: <artefact_id|null>
  integration_design: <artefact_id|null>
  traceability_matrix: <artefact_id|null>
  compliance_assessment: <artefact_id|null>
  compliance_contract: <artefact_id|null>
  risk_register: <artefact_id|null>
  safety_validation: <artefact_id|null>
  handoff_bundle: <artefact_id|null>

gate_results:
  gate_1_2: pending | pass | fail | waived
  gate_2_3: pending | pass | fail | waived
  gate_3_4: pending | pass | fail | waived
  gate_4_dev: pending | pass | fail | waived

human_checkpoints:
  po_spec_sign_off: pending | approved | rejected
  po_spec_signed_by: <string|null>
  architecture_sign_off: pending | approved | rejected
  architecture_signed_by: <string|null>
  compliance_contract_signed: pending | approved | rejected
  compliance_signed_by: <string|null>
  handoff_sign_off: pending | approved | rejected
  handoff_signed_by: <string|null>

loop_backs:
  - query_id: <string>
    raised_at: <ISO8601>
    raised_by: <string>
    question: <string>
    routed_to_phase: 2 | 3
    resolution: <string|null>
    resolved_at: <ISO8601|null>
---
```

### Initiative lifecycle rules

- An initiative cannot advance to the next phase without its gate passing
- An initiative cannot have a gate pass without the preceding human checkpoint being approved
- A canceled initiative retains all artifacts — they are not deleted
- An initiative can be paused at any phase; it resumes at the same phase with full context

---

## Traceability matrix

The traceability matrix is the spine of the pipeline. It proves that every business requirement from Phase 1 has a corresponding architecture component in Phase 2, a compliance control in Phase 3, and a developer-ready spec in Phase 4.

### Traceability entry schema

```yaml
---
id: TRACE-<NNNN>
initiative_id: INIT-<NNNN>
type: traceability-matrix
status: draft | under_review | ratified
version: <semver>
created_at: <ISO8601>
updated_at: <ISO8601>

entries:
  - trace_id: TR-001
    requirement_id: <string>          # e.g. FR-01 from requirements specification
    requirement_text: <string>        # The requirement itself
    requirement_type: functional | non-functional | constraint
    priority: must | should | could | wont

    architecture_components:          # Phase 2 traces
      - component: <string>           # Named component from solution design
        c4_reference: <string>        # e.g. "Container: Order Service"
        rationale: <string>

    compliance_controls:              # Phase 3 traces
      - control_id: <string>          # e.g. GDPR Art.5(1)(b)
        framework: <string>
        relevance: <string>

    handoff_artefacts:                # Phase 4 traces
      - artifact: <string>            # e.g. "component-spec: order-service.md"
        section: <string>             # Specific section within the artifact
        completeness: complete | partial | missing

    trace_status: <enum>
      # complete     — all four phase links present
      # partial      — one or more phase links missing
      # broken       — a downstream artifact was deleted or changed
      # not-required — requirement explicitly scoped out

coverage_summary:
  total_requirements: <integer>
  fully_traced: <integer>
  partially_traced: <integer>
  untraced: <integer>
  coverage_pct: <float>
  gate_ready: <bool>                  # true when coverage_pct >= 100% for must/should
---
```

### Traceability rules

Every `must` and `should` priority requirement MUST be fully traced (all four phase links) before any gate passes. A gate agent will block if `coverage_pct < 100%` for must/should requirements.

`could` requirements must be at minimum partially traced (phases 1 and 2 linked).

`wont` requirements are explicitly out of scope and marked `not-required` — they still appear in the matrix to show they were considered.

---

## Phase artifact types

Append to the `type` enum in `shared/schemas/artifact-schema.md`:

```yaml
type: <enum>
  # --- Phase 1 outputs ---
  po-spec              # Product owner specification — user stories, ACs, constraints
  stakeholder-matrix   # RACI + stakeholder register
  value-stream-map     # Current and future state value stream
  kpi-definition       # KPIs and success metrics
  mvp-scope            # MVP definition with explicit inclusions and exclusions

  # --- Phase 2 outputs ---
  c4-diagram           # C4 model (context, container, component, code)
  integration-design   # Integration patterns and interface contracts
  digital-twin-model   # OT/IT convergence model and state sync logic
  computing-pattern    # Selected computing patterns with rationale
  solution-design      # Combined solution design document (wraps above)

  # --- Phase 3 outputs ---
  # (uses existing: compliance-assessment, compliance-contract, risk-register,
  #  alignment-assessment, regulatory-audit-report — from governance-schema.md)
  safety-validation    # Functional safety validation report

  # --- Phase 4 outputs ---
  handoff-bundle       # Complete developer handoff package
  component-spec       # Single component specification
  api-contract         # API contract definition
  deployment-strategy  # Deployment topology and pipeline definition
  scaffolding-spec     # Suggested code scaffolding structure

  # --- Cross-cutting ---
  traceability-matrix  # Requirement-to-handoff traceability
  gate-result          # Gate agent pass/fail record
  dev-query            # Developer loop-back question and resolution
```

---

## requirements specification schema (Phase 1 primary output)

```yaml
po_spec:
  initiative_id: <string>
  business_problem: <string>           # One paragraph — what problem are we solving?
  vision_statement: <string>           # One sentence — what does success look like?
  strategic_alignment:
    okr_ids: [<string>]
    capability_ids: [<string>]

  user_stories:
    - id: <string>                     # US-001
      title: <string>
      as_a: <string>                   # Persona
      i_want: <string>
      so_that: <string>
      priority: must | should | could | wont
      smart_validated: <bool>          # Has been through SMART validator
      acceptance_criteria:
        - id: <string>                 # AC-001-01
          criterion: <string>          # Given/When/Then format
          testable: <bool>
          test_type: unit | integration | e2e | manual | performance
      kpi_links: [<string>]            # KPI IDs this story contributes to

  non_functional_requirements:
    - id: <string>                     # NFR-001
      category: performance | availability | security | scalability | compliance
      requirement: <string>
      measurable_threshold: <string>   # Concrete number — not "fast"
      priority: must | should | could
      smart_validated: <bool>

  constraints:
    - id: <string>                     # CON-001
      constraint: <string>
      type: regulatory | technical | commercial | organizational | time

  mvp_scope:
    included: [<story_id>]
    excluded: [<story_id>]
    exclusion_rationale: <string>
    mvp_success_definition: <string>

  supply_chain_constraints:
    - vendor: <string>
      constraint: <string>
      impact: <string>

  quality_targets:
    - dimension: <string>
      target: <string>
      measurement_approach: <string>

  sign_off:
    required_from: [<string>]          # Human stakeholder names/roles
    status: pending | approved | rejected
    signed_by: <string|null>
    signed_at: <ISO8601|null>
    conditions: <string|null>
```
