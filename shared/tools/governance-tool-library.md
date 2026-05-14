# Governance tool library

Extends `shared/tools/tool-library.md` with tools specific to the governance and compliance layer. These tools are available to the Enterprise Architect and its governance sub-agents.

---

## `run_skill`

Invoke one of the shared skills (compliance-mapper, compliance-contract-generator, risk-mitigation-tracker, enterprise-alignment-checker, regulatory-audit). Skills are parameterized functions — not agents. They take structured inputs and return structured outputs without calling the API again.

```json
{
  "name": "run_skill",
  "description": "Execute a governance skill against an artifact or system context. Skills are deterministic structured processors — use them for compliance mapping, contract generation, risk tracking, alignment checking, and audit enumeration. Always specify the skill_id and pass all required inputs.",
  "input_schema": {
    "type": "object",
    "properties": {
      "skill_id": {
        "type": "string",
        "enum": [
          "compliance-mapper",
          "compliance-contract-generator",
          "risk-mitigation-tracker",
          "enterprise-alignment-checker",
          "regulatory-audit"
        ]
      },
      "inputs": {
        "type": "object",
        "description": "Skill-specific inputs. See each skill's definition in shared/skills/ for required fields."
      }
    },
    "required": ["skill_id", "inputs"]
  }
}
```

---

## `get_compliance_framework`

Retrieve the control set for a named compliance framework.

```json
{
  "name": "get_compliance_framework",
  "description": "Retrieve the control catalog for a compliance framework. Use before running a compliance assessment to get the current control set. Returns controls filtered by applicability category if specified.",
  "input_schema": {
    "type": "object",
    "properties": {
      "framework": {
        "type": "string",
        "enum": ["NIST-CSF", "GDPR", "SOX", "PCI-DSS", "ISO27001", "DORA", "FCA", "custom"]
      },
      "version": {
        "type": "string",
        "description": "Framework version. Default: latest ratified version."
      },
      "category_filter": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Filter controls by category. E.g. ['access-control', 'data-protection', 'logging']"
      },
      "applicability_context": {
        "type": "string",
        "description": "Brief description of the system/design context. Used to filter to relevant controls only."
      }
    },
    "required": ["framework"]
  }
}
```

---

## `get_risk_register`

Read the current risk register for a system or initiative.

```json
{
  "name": "get_risk_register",
  "description": "Retrieve the current risk register for a system or artifact. Returns all risks with current status, mitigation actions, and residual risk ratings. Use before producing new risk analysis to avoid duplication and to check for already-tracked risks.",
  "input_schema": {
    "type": "object",
    "properties": {
      "subject_artefact_id": {
        "type": "string",
        "description": "The artifact whose risk register to retrieve."
      },
      "status_filter": {
        "type": "array",
        "items": {"type": "string", "enum": ["open", "mitigating", "mitigated", "accepted", "closed", "escalated"]},
        "description": "Filter by risk status. Omit to return all risks."
      },
      "rating_filter": {
        "type": "string",
        "enum": ["critical", "high", "medium", "low"],
        "description": "Return only risks at this rating or above."
      }
    },
    "required": ["subject_artefact_id"]
  }
}
```

---

## `update_risk_status`

Update the status of a specific risk or mitigation action.

```json
{
  "name": "update_risk_status",
  "description": "Update the status of a risk or a mitigation action in the risk register. Use after mitigation actions are completed, when a risk is accepted, or when a risk is closed. Always provide evidence when marking a mitigation action complete.",
  "input_schema": {
    "type": "object",
    "properties": {
      "risk_register_id": {"type": "string"},
      "risk_id": {"type": "string", "description": "e.g. RISK-001"},
      "new_risk_status": {
        "type": "string",
        "enum": ["open", "mitigating", "mitigated", "accepted", "closed", "escalated"],
        "description": "New status for the risk overall. Omit to update only a mitigation action."
      },
      "mitigation_action_id": {
        "type": "string",
        "description": "e.g. MIT-001-A. Omit if updating the risk status only."
      },
      "new_action_status": {
        "type": "string",
        "enum": ["pending", "in-progress", "complete", "overdue"]
      },
      "evidence": {"type": "string", "description": "Evidence of completion or acceptance rationale."},
      "accepted_by": {"type": "string", "description": "Required when new_risk_status is 'accepted'."}
    },
    "required": ["risk_register_id", "risk_id"]
  }
}
```

---

## `get_adr_compliance_status`

Check whether a set of artifacts are compliant with a ratified ADR.

```json
{
  "name": "get_adr_compliance_status",
  "description": "Check compliance of one or more artifacts against a specific ratified ADR. Returns a compliance status for each artifact: compliant, non-compliant, or unknown. Use in the Governance Router to validate ADR adherence across the portfolio.",
  "input_schema": {
    "type": "object",
    "properties": {
      "adr_id": {"type": "string"},
      "artefact_ids": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Artifacts to check. If omitted, checks all active designs."
      }
    },
    "required": ["adr_id"]
  }
}
```

---

## `log_governance_event`

Write a governance event to the immutable audit trail.

```json
{
  "name": "log_governance_event",
  "description": "Write an event to the governance audit trail. All significant governance actions — compliance assessments, contract signings, risk acceptances, ADR decisions, principle changes — must be logged. The audit trail is append-only and cannot be modified after writing.",
  "input_schema": {
    "type": "object",
    "properties": {
      "event_type": {
        "type": "string",
        "enum": [
          "compliance_assessment_completed",
          "compliance_contract_signed",
          "risk_accepted",
          "risk_closed",
          "adr_compliance_checked",
          "principle_compliance_checked",
          "governance_decision",
          "audit_report_produced",
          "exception_granted",
          "exception_expired"
        ]
      },
      "artefact_id": {"type": "string"},
      "performed_by": {"type": "string"},
      "summary": {"type": "string"},
      "outcome": {"type": "string"},
      "metadata": {"type": "object"}
    },
    "required": ["event_type", "artefact_id", "performed_by", "summary", "outcome"]
  }
}
```
