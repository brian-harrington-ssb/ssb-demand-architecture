# Skill: Traceability Validator

**Skill ID:** `traceability-validator`
**Invoked via:** `run_skill` tool
**Invoked by:** EA Architecture Lead, Handoff Generator, gate agents
**Output type:** Coverage report + updated traceability matrix

---

## Purpose

The traceability validator is the spine of the four-phase pipeline. It checks that every requirement from the requirements specification has a corresponding entry at every phase: architecture component (Phase 2), compliance control (Phase 3), and developer artifact (Phase 4).

It is run at three points:
1. Before Gate 2-3: check Phase 1 → Phase 2 coverage
2. Before Gate 3-4: check Phase 1 → Phase 3 coverage
3. Before Gate 4-dev: check Phase 1 → Phase 4 coverage (full chain)

---

## Required inputs

```yaml
inputs:
  initiative_id: <string>
  po_spec_id: <string>
  traceability_matrix_id: <string>       # Existing matrix to update, or null to create
  check_phase: 2 | 3 | 4                 # Which phase links to validate
  artefacts_to_check:
    solution_design_id: <string|null>    # Phase 2
    compliance_assessment_id: <string|null>  # Phase 3
    handoff_bundle_id: <string|null>     # Phase 4
```

---

## Processing logic

### Phase 2 check (run before Gate 2-3)

For every `must` and `should` requirement in the requirements specification:
1. Does the traceability matrix have a `trace_id` entry for this requirement?
2. Does that entry have at least one `architecture_components` entry?
3. Does that component exist in the solution design by name?

Result: `complete` (all three) | `partial` (entry exists, no component) | `untraced` (no entry at all)

### Phase 3 check (run before Gate 3-4)

For every `must` and `should` requirement:
1. Does the trace entry have at least one `compliance_controls` entry?
2. Does that control exist in the compliance assessment?

Note: Not every requirement will have a compliance control — this is only expected for requirements with regulatory, security, or data implications. The validator checks presence for those with implied compliance relevance; others are marked `not-required`.

### Phase 4 check (run before Gate 4-dev) — full chain

For every `must` and `should` requirement:
1. Phase 2 links present (from above)
2. Phase 3 links present (from above)  
3. Does the trace entry have at least one `handoff_artefacts` entry?
4. Is that artifact's `completeness: complete`?

Coverage for gate readiness:
- `must` requirements: 100% fully traced required — gate blocks if any are partial or untraced
- `should` requirements: 100% at minimum partially traced — gate blocks if any are untraced
- `could` requirements: partially traced acceptable

---

## Output template

```markdown
## Traceability validation report

**Initiative:** <INIT-ID>
**Phase check:** <2 | 3 | 4>
**Assessed at:** <ISO8601>
**Gate ready:** YES | NO

---

### Coverage summary

| Priority | Total | Fully traced | Partially traced | Untraced | Coverage |
|---|---|---|---|---|---|
| Must | | | | | % |
| Should | | | | | % |
| Could | | | | | % |
| **Gate-critical (must + should)** | | | | | **%** |

---

### Fully traced requirements
[List of requirement IDs with complete trace chains — no detail needed]

### Partially traced requirements (need attention)
| Req ID | Requirement | Missing phase link | Recommended action |
|---|---|---|---|

### Untraced requirements (BLOCKING if must/should)
| Req ID | Priority | Requirement | Why untraced | Owner to fix |
|---|---|---|---|---|

---

### Gate recommendation
**Gate ready:** YES | NO
**Blocking items:** <count>
**Required actions before gate can pass:**
1. <specific action — requirement ID, what is missing, who must fix it>
```

---

## Integration

This skill updates the traceability matrix artifact in-place as it validates — it does not just report. After running, the traceability matrix reflects the current coverage state. Gate agents read the traceability matrix to confirm coverage; they do not re-run this skill.
