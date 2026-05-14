# Skill: Compliance Mapper

**Skill ID:** `compliance-mapper`
**Invoked via:** `run_skill` tool
**Produced by:** Enterprise Architect or Compliance Validator sub-agent
**Output type:** compliance-assessment artifact

---

## Purpose

Map a system design or architectural artifact to the specific controls required by one or more compliance frameworks. Produce a structured mapping table showing which framework controls apply, what evidence is required, and the current compliance status.

This skill is the bridge between "what compliance frameworks apply to this system" and "what specific controls must be met and by whom."

---

## Required inputs

```yaml
inputs:
  artefact_id: <string>             # The artifact to map
  artefact_body: <string>           # Full artifact content (passed by lead agent)
  frameworks:                       # One or more frameworks to map against
    - name: <string>                # NIST-CSF | GDPR | SOX | PCI-DSS | ISO27001 | DORA | FCA
      version: <string>
  system_context:
    security_classification: public | internal | confidential | restricted
    processes_personal_data: <bool>
    processes_financial_data: <bool>
    processes_cardholder_data: <bool>
    is_regulated_financial_service: <bool>
    data_subjects_jurisdiction:     # Where data subjects are located
      - UK | EU | US | other
    system_type: <string>           # e.g. "web application", "data pipeline", "API gateway"
```

---

## Processing logic

### Step 1 — Applicability filter

For each framework, determine which control families are applicable given `system_context`:

```
GDPR applicability:
  - Required if: processes_personal_data = true
  - Required controls: Art. 5 (principles), Art. 6 (lawful basis), Art. 13/14 (transparency),
    Art. 17 (erasure), Art. 25 (privacy by design), Art. 30 (records), Art. 32 (security),
    Art. 33/34 (breach notification), Art. 35 (DPIA if high-risk processing)

NIST CSF applicability:
  - Required if: security_classification = internal or above
  - Control families vary by classification:
    - internal: GV.OC, ID.AM, ID.RA, PR.AA, PR.DS, DE.CM
    - confidential: + PR.PS, PR.IR, RS.MA, RS.AN, RC.RP
    - restricted: full framework

SOX applicability:
  - Required if: processes_financial_data = true AND is_regulated_financial_service = true
  - Required controls: ITGCs (ITGC-AC, ITGC-CM, ITGC-OPS, ITGC-AT)

PCI-DSS applicability:
  - Required if: processes_cardholder_data = true
  - All 12 requirements apply; scope determined by CDE boundary

DORA applicability:
  - Required if: is_regulated_financial_service = true AND jurisdiction includes EU
  - Required: ICT risk management (Art. 5-16), incident management (Art. 17-23), resilience testing (Art. 24-27)
```

### Step 2 — Control mapping

For each applicable control, produce:
- Control ID and name
- Control requirement (one sentence)
- Evidence required (what the system must produce or demonstrate)
- Owner (which team or role is responsible)
- Current status (from artifact content: pass | fail | partial | not-assessed)
- Gap (if fail or partial)

### Step 3 — Coverage summary

Produce a coverage matrix: framework × control family × status counts.

---

## Output template

```markdown
## Compliance control mapping

**Artifact:** <ID and title>
**Frameworks mapped:** <list>
**System context:** <classification, data types>
**Mapping date:** <date>

---

### Applicability assessment

| Framework | Applicable | Reason | Controls in scope |
|---|---|---|---|

---

### Control mapping

#### <Framework name> (<version>)

| Control ID | Control name | Requirement | Evidence required | Owner | Status | Gap |
|---|---|---|---|---|---|---|
| | | | | | pass/fail/partial/N-A | |

---

### Coverage matrix

| Framework | Total controls | Pass | Fail | Partial | Not assessed | Coverage % |
|---|---|---|---|---|---|---|

---

### Priority remediation list

Controls requiring immediate attention (fail or partial, high importance):

| Priority | Control ID | Framework | Gap | Recommended action | Owner | Effort |
|---|---|---|---|---|---|---|
| 1 | | | | | | low/med/high |

---

### Control ownership summary

| Owner | Controls owned | Pass | Fail | Partial |
|---|---|---|---|---|
```

---

## Integration with other skills

- **compliance-contract-generator** consumes this mapping to produce contractual obligations
- **regulatory-audit** sub-agent uses this mapping to structure evidence collection
- **risk-mitigation-tracker** links compliance control failures to risk register entries

---

## Version history

Maintain a version record in the produced artifact frontmatter. When frameworks are updated (e.g. GDPR guidance changes, NIST CSF minor revision), re-run the mapping and version the artifact.
