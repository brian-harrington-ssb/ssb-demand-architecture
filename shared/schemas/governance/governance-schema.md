# Governance and compliance schema

Extends `shared/schemas/artifact-schema.md` with types specific to the governance and compliance layer. All governance artifacts use the same YAML frontmatter base; these are the additional type-specific fields.

---

## New artifact types

Append to the `type` enum in `artifact-schema.md`:

```
type: <enum>  # adr | principle | pattern | roadmap | design | review |
              # compliance-assessment | compliance-contract | risk-register |
              # risk-mitigation-plan | governance-decision | regulatory-audit-report |
              # alignment-assessment
```

---

## Compliance assessment (`compliance-assessment`)

Produced by the **Compliance Validator** sub-agent and ratified by the Enterprise Architect.

```yaml
compliance_frameworks:
  - framework: NIST-CSF | GDPR | SOX | PCI-DSS | ISO27001 | DORA | FCA | custom
    version: <string>               # e.g. "2.0" for NIST CSF 2.0
    scope: full | partial           # full = all controls assessed; partial = relevant subset
    assessment_date: <ISO8601>
    overall_status: compliant | non-compliant | partially-compliant | not-assessed
    controls_assessed: <integer>
    controls_passing: <integer>
    controls_failing: <integer>
    controls_not-applicable: <integer>

subject_artefact_id: <string>       # The artifact being assessed for compliance
subject_artefact_type: <enum>       # design | adr | principle | pattern

findings:
  - id: <string>                    # CF-01, CF-02 etc.
    framework: <string>
    control_id: <string>            # e.g. NIST CSF PR.AC-1 or GDPR Art.5(1)(f)
    control_name: <string>
    status: pass | fail | partial | not-applicable
    gap: <string|null>              # What is missing if fail or partial
    remediation: <string|null>      # Recommended remediation

blocking_findings: <integer>        # Count of fail status findings
requires_human_review: <bool>
```

---

## Compliance contract (`compliance-contract`)

A formal binding commitment that a design or system will meet specified compliance obligations. Produced by the **Compliance Contract Generator** skill and signed off by the Enterprise Architect and a human approver.

```yaml
subject_artefact_id: <string>
subject_system: <string>            # Human-readable system name
data_classifications:
  - <enum>                          # public | internal | confidential | restricted
frameworks_covered:
  - <string>                        # Framework IDs this contract covers
obligations:
  - id: <string>                    # OBL-01 etc.
    framework: <string>
    control_id: <string>
    obligation: <string>            # What the system commits to
    evidence_required: <string>     # How compliance will be evidenced
    review_frequency: <enum>        # continuous | monthly | quarterly | annual
    owner: <string>                 # Team or role responsible
    status: committed | under-review | exception-granted | exception-pending

exceptions:
  - id: <string>                    # EXC-01 etc.
    obligation_id: <string>
    reason: <string>
    risk_accepted_by: <string>
    expires_at: <ISO8601|null>
    compensating_control: <string|null>

contract_valid_from: <ISO8601>
contract_review_date: <ISO8601>     # When this contract must be re-assessed
signed_by_ea: <bool>
signed_by_human: <string|null>
```

---

## Risk register (`risk-register`)

The full tracked risk register for a system or initiative. Produced and maintained by the **Risk Mitigation Tracker** skill.

```yaml
subject: <string>                   # System, design, or initiative name
subject_artefact_id: <string|null>
risk_owner: <string>                # Team or role overall responsible for risk management

risks:
  - id: <string>                    # RISK-001 etc.
    title: <string>
    category: <enum>                # architectural | security | operational | delivery |
                                    # compliance | vendor | data | integration | strategic
    description: <string>
    likelihood: <1-5>
    impact: <1-5>
    score: <integer>                # likelihood × impact
    rating: <enum>                  # low(1-4) | medium(5-9) | high(10-14) | critical(15-25)
    owner: <string>
    status: <enum>                  # open | mitigating | mitigated | accepted | closed | escalated
    identified_at: <ISO8601>
    last_reviewed: <ISO8601>

    mitigation:
      approach: <enum>              # avoid | reduce | transfer | accept
      actions:
        - id: <string>              # MIT-001-A etc.
          action: <string>
          owner: <string>
          due_date: <ISO8601>
          status: <enum>            # pending | in-progress | complete | overdue
          evidence: <string|null>   # How completion will be evidenced

    residual_risk:
      likelihood: <1-5>
      impact: <1-5>
      score: <integer>
      rating: <enum>
      accepted_by: <string|null>
      accepted_at: <ISO8601|null>

    related_compliance_controls:
      - framework: <string>
        control_id: <string>

next_review_date: <ISO8601>
```

---

## Alignment assessment (`alignment-assessment`)

Produced by the **Enterprise Alignment Checker** skill. Documents how well a proposed artifact aligns with EA principles and the strategic portfolio.

```yaml
subject_artefact_id: <string>
assessment_date: <ISO8601>

principles_assessed:
  - principle_id: <string>          # e.g. PRIN-0001
    principle_title: <string>
    alignment_status: <enum>        # aligned | misaligned | partially-aligned | not-applicable
    alignment_score: <1-5>          # 1=strongly misaligned, 5=strongly aligned
    rationale: <string>
    remediation: <string|null>      # Required if misaligned or partially-aligned

overall_alignment_score: <float>    # Weighted average of principle alignment scores
overall_status: <enum>              # aligned | misaligned | partially-aligned
strategic_fit_rating: <enum>        # strong | acceptable | weak | incompatible
roadmap_alignment: <enum>           # on-roadmap | adjacent | off-roadmap | contradicts-roadmap
```

---

## Regulatory audit report (`regulatory-audit-report`)

Produced by the **Regulatory Auditor** sub-agent. A point-in-time evidence report for regulatory purposes.

```yaml
audit_type: <enum>                  # internal | external | regulatory | pre-certification
frameworks:
  - <string>
audit_period_from: <ISO8601>
audit_period_to: <ISO8601>
systems_in_scope:
  - <string>
auditor: <string>                   # Agent ID or human name

evidence_collected:
  - id: <string>                    # EVD-001 etc.
    category: <enum>                # log | signature | retention-policy | access-control |
                                    # data-handling | incident-record | change-record |
                                    # training-record | audit-trail
    description: <string>
    location: <string>              # Where the evidence lives
    coverage_period: <string>
    status: <enum>                  # collected | missing | partial | not-applicable
    gap: <string|null>

findings:
  - id: <string>                    # AUD-F-001 etc.
    severity: <enum>                # critical | major | minor | observation
    finding: <string>
    affected_control: <string>
    recommendation: <string>
    management_response: <string|null>
    target_date: <ISO8601|null>

overall_opinion: <enum>             # clean | qualified | adverse | disclaimer
```
