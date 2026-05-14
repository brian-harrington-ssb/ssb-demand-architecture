# Skill: Regulatory Audit

**Skill ID:** `regulatory-audit`
**Invoked via:** `run_skill` tool
**Produced by:** Enterprise Architect (via Regulatory Auditor sub-agent)
**Output type:** regulatory-audit-report artifact

---

## Purpose

Structure and execute an evidence collection and gap assessment exercise for one or more systems in scope for regulatory audit. This skill operationalises the Regulatory Auditor sub-agent's output into a machine-processable audit workbook.

It covers the five evidence domains: audit trails and logging, digital signatures, data retention policies, access control evidence, and incident records. It produces an audit-ready report with specific evidence references, gap analysis, and management actions.

---

## Required inputs

```yaml
inputs:
  audit_id: <string>                    # e.g. AUD-2025-Q2
  audit_type: internal | external | regulatory | pre-certification
  frameworks: [<string>]                # Frameworks in scope
  audit_period_from: <ISO8601>
  audit_period_to: <ISO8601>
  systems_in_scope: [<string>]
  
  system_evidence:                      # Evidence provided by system owners
    - system: <string>
      logging:
        centralized: true | false | unknown
        log_platform: <string|null>      # e.g. Splunk, CloudWatch, ELK
        retention_days: <integer|null>
        tamper_protected: true | false | unknown
        siem_integrated: true | false | unknown
        log_types_available: [<string>]  # application | access | change | data | admin | api
        
      signatures:
        code_signing: true | false | unknown
        iac_signing: true | false | unknown
        api_request_signing: true | false | unknown
        
      retention:
        schedule_documented: true | false | unknown
        automated_deletion: true | false | unknown
        legal_hold_capable: true | false | unknown
        deletion_logged: true | false | unknown
        data_types:
          - type: <string>
            classification: <string>
            current_retention: <string>
            required_retention: <string>
            
      access_control:
        jml_process_documented: true | false | unknown
        access_reviews_evidenced: true | false | unknown
        pam_in_place: true | false | unknown
        sod_enforced: true | false | unknown
        mfa_enforced: true | false | unknown
        
      incidents:
        register_maintained: true | false | unknown
        rca_process: true | false | unknown
        regulatory_notifications_logged: true | false | unknown
```

---

## Processing logic

### Gap assessment

For each evidence item, determine gap severity:

```
Critical gap:
  - Evidence is missing (not collected / not existing)
  - AND the control is mandatory for the frameworks in scope
  - AND the absence creates direct regulatory exposure

Major gap:
  - Evidence exists but is incomplete or partially covers the requirement
  - OR evidence exists but retention is below the required period
  - OR a control is implemented but not evidenced

Minor gap / observation:
  - Evidence exists and covers the requirement but could be improved
  - Best practice not followed but regulatory requirement is met
```

### Regulatory notification check

For each framework in scope, check whether any identified gap triggers a mandatory regulatory notification requirement:

| Framework | Trigger | Notification requirement | Timeframe |
|---|---|---|---|
| GDPR | Personal data breach or systematic non-compliance | ICO (Art. 33) | 72 hours |
| DORA | Major ICT incident | Competent authority | 4h initial, 24h intermediate, final within 1 month |
| PCI-DSS | Cardholder data breach | Card brands + PCI SSC | Immediate |
| FCA SYSC | Significant operational disruption | FCA | As soon as reasonably practicable |
| SOX | Material weakness in internal controls | Auditor + Board | Before 10-K filing |

If any gap is of a severity that would require regulatory notification, flag as CRITICAL and mark `requires_immediate_escalation: true`.

### Audit opinion determination

| Condition | Opinion |
|---|---|
| No critical or major gaps | Clean |
| Major gaps present, no critical gaps | Qualified |
| Critical gaps present | Adverse |
| Cannot assess — insufficient evidence provided | Disclaimer |

---

## Output template

```markdown
## Regulatory audit report

**Audit ID:** <AUD-ID>
**Audit type:** <type>
**Systems in scope:** <list>
**Frameworks:** <list>
**Audit period:** <from> to <to>
**Report produced:** <date>

---

### Overall opinion: CLEAN | QUALIFIED | ADVERSE | DISCLAIMER

**Summary:** <one paragraph summarizing the audit findings and overall posture>

**Finding counts:**
| Severity | Count | Systems affected |
|---|---|---|
| Critical | | |
| Major | | |
| Minor | | |
| Observations | | |

**Requires immediate escalation:** yes | no

---

### Domain 1: Audit trails and logging

**Aggregated status across all systems in scope:**

| System | Centralized | Tamper-protected | SIEM | Retention (days) | Log types | Overall |
|---|---|---|---|---|---|---|

**Findings:**
| Finding ID | System | Severity | Gap | Framework basis | Recommendation |
|---|---|---|---|---|---|
| AUD-F-001 | | | | | |

---

### Domain 2: Digital signatures and non-repudiation

| System | Code signing | IaC signing | API signing | Overall |
|---|---|---|---|---|

**Findings:**
[Same structure]

---

### Domain 3: Data retention policies

**Retention schedule compliance:**
| System | Data type | Classification | Current retention | Required | Automated enforcement | Legal hold | Status |
|---|---|---|---|---|---|---|---|

**Findings:**
[Same structure]

---

### Domain 4: Access control evidence

| System | JML documented | Access reviews | PAM | SoD | MFA | Overall |
|---|---|---|---|---|---|---|

**Findings:**
[Same structure]

---

### Domain 5: Incident records

| System | Register maintained | RCA process | Regulatory notifications logged | Overall |
|---|---|---|---|---|

**Findings:**
[Same structure]

---

### Regulatory notification assessment

| Framework | Notification trigger present | Notification required | Timeframe | Action |
|---|---|---|---|---|

---

### Management action plan

| Finding ID | Action | Owner | Target date | Priority |
|---|---|---|---|---|
| AUD-F-001 | | | | |

---

### Audit report sign-off

```yaml
audit_report_id: <AUD-ID>
produced_by: regulatory-auditor (sub-agent) via regulatory-audit skill
produced_at: <ISO8601>
overall_opinion: clean | qualified | adverse | disclaimer
critical_findings: <integer>
major_findings: <integer>
requires_immediate_escalation: <bool>
ea_review_required: true
human_approval_required: true
ea_signed: false
human_signed: false
```

This report is not final until reviewed and signed by the Enterprise Architect and a designated human approver.
```

---

## Audit trail entry

Every time this skill is executed, a governance event is automatically logged:

```
event_type: audit_report_produced
artefact_id: <audit_report_id>
performed_by: <invoking_agent>
summary: "Regulatory audit report produced for <systems> covering <frameworks>"
outcome: <overall_opinion>
metadata: {critical_findings: N, major_findings: N}
```

The audit trail entry is immutable — it cannot be deleted or modified.
