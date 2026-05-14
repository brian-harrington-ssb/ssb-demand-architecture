# Skill: Compliance Contract Generator

**Skill ID:** `compliance-contract-generator`
**Invoked via:** `run_skill` tool
**Produced by:** Enterprise Architect
**Output type:** compliance-contract artifact
**Depends on:** compliance-mapper output (required input)

---

## Purpose

Transform a compliance control mapping into a formal, binding compliance contract. The contract documents what a system or service formally commits to delivering in terms of compliance obligations, who owns each obligation, how compliance will be evidenced, and under what conditions exceptions are permitted.

A compliance contract is the mechanism by which architecture decisions become regulatory commitments. It must be reviewed at least annually and when the system changes significantly.

---

## Required inputs

```yaml
inputs:
  compliance_mapping_id: <string>     # ID of a ratified or under-review compliance-assessment artifact
  compliance_mapping_body: <string>   # Full mapping content (passed by lead agent)
  system_name: <string>               # Human-readable system name
  system_owner: <string>              # Team or role that owns the system
  data_classifications:
    - public | internal | confidential | restricted
  contract_period_months: <integer>   # How long this contract is valid (default: 12)
  exceptions_requested:               # Optional — pre-declared exceptions
    - control_id: <string>
      framework: <string>
      reason: <string>
      compensating_control: <string>
      risk_accepted_by: <string>
  approvers:
    ea_approver: <string>             # Enterprise Architect agent ID
    human_approver: <string>          # Human role required to sign
```

---

## Processing logic

### Step 1 — Obligation extraction

From the compliance mapping, extract all controls with status `fail`, `partial`, or `pass`. For each:

**Pass controls** → Convert to a committed obligation: "The system commits to maintaining [control requirement]."

**Fail / partial controls** → Convert to a remediation obligation with a target date: "The system commits to achieving [control requirement] by [target date], evidenced by [evidence type]."

**Not-applicable controls** → Document the applicability assessment with justification. These are not obligations but form part of the contract's scope declaration.

### Step 2 — Evidence commitment

For each obligation, define:
- The specific evidence artifact that will demonstrate compliance
- The frequency at which evidence must be produced
- Who is responsible for producing the evidence
- Where evidence will be stored

Evidence frequency by classification:
- `public`: annual review
- `internal`: quarterly review; continuous for security controls
- `confidential`: monthly review; continuous for access and security controls
- `restricted`: continuous monitoring; weekly evidence checkpoints for critical controls

### Step 3 — Exception processing

For each requested exception:
- Verify the exception reason is valid (operational necessity, not convenience)
- Confirm a compensating control is specified
- Set the exception expiry (maximum 12 months; must be re-evaluated at review)
- Flag for human approval — no exception can be self-approved by the system owner

### Step 4 — Contract assembly

Assemble the full contract document with all obligations, evidence commitments, exceptions, review schedule, and approval blocks.

---

## Output template

```markdown
## Compliance contract

**Contract ID:** CC-<NNNN>
**System:** <system name>
**System owner:** <team/role>
**Frameworks covered:** <list>
**Data classifications in scope:** <list>
**Contract period:** <from> to <to>
**Review date:** <annual review date>
**Version:** 1.0.0
**Status:** draft

---

### Scope declaration

**In scope:**
- <what this contract covers>

**Out of scope (with justification):**
- <what is explicitly excluded and why>

**Not-applicable controls:**
| Control ID | Framework | Justification for N/A |
|---|---|---|

---

### Compliance obligations

#### Section 1 — Committed obligations (currently compliant)

These obligations are already met. The system commits to maintaining compliance through the contract period.

| OBL-ID | Framework | Control ID | Obligation | Evidence | Frequency | Owner |
|---|---|---|---|---|---|---|
| OBL-001 | | | | | | |

#### Section 2 — Remediation obligations (currently non-compliant)

These obligations require remediation. The system commits to achieving compliance by the stated target date.

| OBL-ID | Framework | Control ID | Obligation | Current gap | Target date | Evidence | Owner |
|---|---|---|---|---|---|---|---|
| OBL-0XX | | | | | | | |

**Remediation milestone schedule:**
| Milestone | Obligations covered | Target date | Evidence checkpoint |
|---|---|---|---|

#### Section 3 — Ongoing monitoring obligations

Controls requiring continuous or frequent evidence production:

| OBL-ID | Control | Monitoring mechanism | Alert threshold | Owner | Escalation path |
|---|---|---|---|---|---|

---

### Exceptions register

| EXC-ID | Obligation | Reason | Compensating control | Risk accepted by | Expiry | Status |
|---|---|---|---|---|---|---|
| EXC-001 | OBL-XXX | | | | | pending-human-approval |

**Exception approval required from:** <human role>
**Exception risk summary:** <aggregate risk of all granted exceptions>

---

### Evidence schedule

| OBL-ID | Evidence artifact | Production frequency | Storage location | Reviewer | Next due |
|---|---|---|---|---|---|

---

### Breach and incident obligations

In the event of a compliance breach or security incident affecting regulated data:

| Framework | Notification requirement | Timeframe | Notified party | Owner |
|---|---|---|---|---|
| GDPR | ICO notification (if personal data breach) | 72 hours | ICO + affected data subjects | DPO |
| PCI-DSS | PCI SSC + card brands notification | Immediate | PCI SSC, Visa, Mastercard | CISO |
| DORA | Competent authority notification (major incident) | 4 hours (initial) | FCA/PRA | CRO |

---

### Review and renewal

**Annual review checklist:**
- [ ] Re-run compliance-mapper against current system state
- [ ] Review all remediation obligations — are they complete?
- [ ] Review all exceptions — are they still valid? Have compensating controls been implemented?
- [ ] Update evidence schedule for any system changes
- [ ] Re-obtain EA and human approval signatures

---

### Approval block

```yaml
draft_produced_by: enterprise-architect (agent)
draft_produced_at: <ISO8601>
ea_review_status: pending | approved | approved_with_conditions
ea_approved_by: null
ea_approved_at: null
human_approval_required: true
human_approved_by: null
human_approved_at: null
contract_status: draft
```

**This contract is not binding until both EA and human approvals are obtained.**

---

### Audit trail reference

All compliance events under this contract are logged to the governance audit trail. Reference: `shared/artifacts/audit-trails/<system-name>-audit-trail.md`
```

---

## Contract versioning

When a system changes significantly (new data types, new integrations, change in security classification):
1. Create a new contract version (increment minor version for small changes, major version for classification changes)
2. Re-run compliance-mapper against the updated design
3. Carry forward all unexpired exceptions with a note that they were reviewed
4. Obtain fresh EA and human approval

The previous contract version is retained as `superseded` — it forms part of the audit trail.
