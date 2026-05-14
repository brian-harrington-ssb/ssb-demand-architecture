# Skill: Stakeholder RACI

**Skill ID:** `stakeholder-raci`
**Invoked via:** `run_skill` tool
**Invoked by:** EA Business Requirements Lead (after stakeholder interviews complete)
**Output type:** RACI matrix with consultation plan

---

## Purpose

Build a complete RACI matrix for the initiative from the stakeholder map and
interview outputs. Assigns Responsible, Accountable, Consulted, and Informed
roles per stakeholder per phase. Identifies gaps — missing role types that
typically cause downstream problems.

Deterministic: given a stakeholder list and phase structure, the RACI
assignment rules are applied consistently.

---

## Required inputs

```yaml
inputs:
  initiative_id: <string>
  stakeholders:
    - ardoq_id: <string|null>
      name: <string>
      role: <string>
      team: <string>
      type: internal | external
      interest: <1-5>
      influence: <1-5>
  phases:
    - phase_0_intake
    - phase_1_requirements
    - phase_2_architecture
    - phase_3_compliance
    - phase_4_handoff
    - post_launch
```

---

## RACI assignment rules

| Role | When to assign R | When to assign A | When to assign C | When to assign I |
|---|---|---|---|---|
| Business sponsor | — | Phase 1 sign-off | All phases | All phases |
| Benefit owner | Phase 1 requirements | Phase 4 delivery | Phase 2–3 | — |
| Subject matter expert | Phase 1 interviews | — | Phase 2–3 | Phase 4 |
| Compliance/legal | Phase 3 validation | Phase 3 contract | Phase 1–2 | Phase 4 |
| Finance | Phase 0 budget | — | Phase 1 | — |
| Architecture | Phase 2 design | Phase 2 review | Phase 3 | Phase 4 |
| Delivery team | Phase 4 handoff | Phase 4 | Phase 2 | Phase 3 |
| Executive sponsor | — | Phase 0 | Phase 0 | All phases |

---

## Gap detection

The RACI is incomplete if any of these role types are absent:
- No Accountable stakeholder for Phase 1 sign-off → requirements specification cannot be approved
- No Consulted for Phase 3 compliance → compliance contract cannot be ratified
- No one Accountable for benefit realization post-launch → benefit claim is unverifiable
- No external stakeholder representation if the initiative involves a vendor or partner

---

## Output

```yaml
initiative_id: <string>
generated_at: <ISO8601>

raci_matrix:
  - stakeholder_name: <string>
    ardoq_id: <string|null>
    type: internal | external
    phase_0: R | A | C | I | —
    phase_1: R | A | C | I | —
    phase_2: R | A | C | I | —
    phase_3: R | A | C | I | —
    phase_4: R | A | C | I | —
    post_launch: R | A | C | I | —

gaps:
  - gap_type: <string>
    description: <string>
    severity: blocking | warning
    recommended_action: <string>

consultation_plan:
  - stakeholder_name: <string>
    phase: <phase>
    format: workshop | interview | review | async
    timing: <when in the phase>
    key_questions: [<string>]
    estimated_hours: <float>

summary:
  total_stakeholders: <integer>
  internal: <integer>
  external: <integer>
  blocking_gaps: <integer>
  warning_gaps: <integer>
```
