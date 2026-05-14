# Shared tool library

All tools available to agents are defined here. Each agent's `tools.md` file specifies which tools from this library it is granted access to. Tools follow the Anthropic tool use spec: each has a `name`, `description`, and `input_schema`.

Anthropic best practice: **tools should be simple, composable, and have clear descriptions** — the description is what Claude uses to decide whether to call the tool, so ambiguous descriptions lead to wrong tool selection.

---

## Artifact tools

### `read_artefact`

Read a single artifact by ID. Returns frontmatter + full body.

```json
{
  "name": "read_artefact",
  "description": "Read the full content of an artifact from the shared artifact store by its ID. Use this before reviewing, revising, or referencing any artifact. Always read before writing.",
  "input_schema": {
    "type": "object",
    "properties": {
      "artefact_id": {
        "type": "string",
        "description": "The artifact ID, e.g. ADR-0012 or SOLN-0005"
      }
    },
    "required": ["artefact_id"]
  }
}
```

### `search_artefacts`

Search artifacts by type, status, tags, or free-text.

```json
{
  "name": "search_artefacts",
  "description": "Search the shared artifact store. Use this to find relevant principles before drafting an ADR, check for duplicate patterns before proposing a new one, or find all open reviews assigned to you.",
  "input_schema": {
    "type": "object",
    "properties": {
      "type": {
        "type": "string",
        "enum": ["adr", "principle", "pattern", "roadmap", "design", "review"],
        "description": "Filter by artifact type. Omit to search all types."
      },
      "status": {
        "type": "string",
        "enum": ["draft", "under_review", "ratified", "rejected", "superseded"],
        "description": "Filter by status."
      },
      "tags": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Filter by one or more tags (AND logic)."
      },
      "query": {
        "type": "string",
        "description": "Free-text search across title, summary, and body."
      },
      "assigned_to": {
        "type": "string",
        "description": "Filter reviews by the agent they are assigned to."
      }
    },
    "required": []
  }
}
```

### `create_artefact`

Create a new artifact in `draft` status.

```json
{
  "name": "create_artefact",
  "description": "Create a new artifact in the shared store with status 'draft'. Use this when you are producing a new ADR, principle, pattern, design, or review. Do not use this to update an existing artifact — use update_artefact instead. The artifact body must be valid Markdown with correct YAML frontmatter per the artifact schema.",
  "input_schema": {
    "type": "object",
    "properties": {
      "type": {
        "type": "string",
        "enum": ["adr", "principle", "pattern", "roadmap", "design", "review"]
      },
      "title": {"type": "string"},
      "body": {
        "type": "string",
        "description": "Full Markdown content including YAML frontmatter."
      }
    },
    "required": ["type", "title", "body"]
  }
}
```

### `update_artefact`

Update an existing artifact. Increments version. Logs change reason.

```json
{
  "name": "update_artefact",
  "description": "Update an existing artifact. You must provide a change_reason. This increments the artifact version and logs the change. Only update artifacts you own or have been explicitly asked to revise. Never update a ratified artifact's core content — supersede it instead.",
  "input_schema": {
    "type": "object",
    "properties": {
      "artefact_id": {"type": "string"},
      "body": {
        "type": "string",
        "description": "The full updated Markdown content including frontmatter."
      },
      "change_reason": {
        "type": "string",
        "description": "One sentence describing what changed and why."
      }
    },
    "required": ["artefact_id", "body", "change_reason"]
  }
}
```

### `transition_artefact_status`

Move an artifact through its lifecycle.

```json
{
  "name": "transition_artefact_status",
  "description": "Change the status of an artifact. Only valid transitions are allowed per the artifact schema. You cannot ratify an artifact yourself — ratification requires the orchestrator to confirm all reviews are complete. Use this to submit an artifact for review (draft → under_review) or to revert to draft for rework.",
  "input_schema": {
    "type": "object",
    "properties": {
      "artefact_id": {"type": "string"},
      "new_status": {
        "type": "string",
        "enum": ["draft", "under_review", "ratified", "rejected", "superseded"]
      },
      "reason": {"type": "string"}
    },
    "required": ["artefact_id", "new_status", "reason"]
  }
}
```

---

## Review tools

### `submit_review_request`

Raise a review request on the queue.

```json
{
  "name": "submit_review_request",
  "description": "Submit a review request to another agent. Use this when your artifact is ready for review, when you need a second opinion before making a decision, or when a review is required by workflow. The request is appended to the review queue and the target agent will be notified.",
  "input_schema": {
    "type": "object",
    "properties": {
      "artefact_id": {"type": "string"},
      "review_type": {
        "type": "string",
        "enum": ["strategic", "technical", "business", "solution", "cross-agent"]
      },
      "requested_from": {
        "type": "string",
        "enum": ["enterprise-architect", "technical-architect", "business-architect", "solution-architect", "all"]
      },
      "blocking": {"type": "boolean"},
      "context": {"type": "string"},
      "specific_questions": {
        "type": "array",
        "items": {"type": "string"}
      }
    },
    "required": ["artefact_id", "review_type", "requested_from", "blocking", "context"]
  }
}
```

### `submit_review_response`

Post a review response.

```json
{
  "name": "submit_review_response",
  "description": "Submit your review response for an artifact. You must have read the artifact in full before calling this. Your response must stay within your review lens as defined in the review schema. If you have concerns outside your lens, note them as observations but do not block for them.",
  "input_schema": {
    "type": "object",
    "properties": {
      "review_id": {"type": "string"},
      "outcome": {
        "type": "string",
        "enum": ["approved", "approved_with_conditions", "blocked"]
      },
      "summary": {"type": "string"},
      "findings": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "severity": {"type": "string", "enum": ["critical", "major", "minor", "observation"]},
            "finding": {"type": "string"},
            "recommendation": {"type": "string"}
          }
        }
      },
      "conditions": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "condition": {"type": "string"},
            "must_be_resolved_before": {"type": "string"}
          }
        }
      },
      "blocking_reasons": {
        "type": "array",
        "items": {"type": "string"}
      },
      "escalation_required": {"type": "boolean"},
      "escalation_reason": {"type": "string"}
    },
    "required": ["review_id", "outcome", "summary"]
  }
}
```

### `get_my_open_reviews`

Fetch all review requests assigned to the calling agent.

```json
{
  "name": "get_my_open_reviews",
  "description": "Retrieve all open review requests assigned to you. Call this at the start of each session to check for pending work before responding to new requests.",
  "input_schema": {
    "type": "object",
    "properties": {
      "include_in_progress": {
        "type": "boolean",
        "default": true
      }
    },
    "required": []
  }
}
```

---

## Capability and principles tools

### `get_principles`

Fetch all ratified enterprise principles.

```json
{
  "name": "get_principles",
  "description": "Retrieve the current set of ratified enterprise architecture principles. Call this before drafting any artifact that may be subject to principle constraints, or before assessing whether a proposed design is compliant.",
  "input_schema": {
    "type": "object",
    "properties": {
      "domain": {
        "type": "string",
        "description": "Optional — filter by architecture domain (e.g. 'data', 'security', 'integration')."
      }
    },
    "required": []
  }
}
```

### `check_principle_compliance`

Assess whether a proposed artifact complies with principles.

```json
{
  "name": "check_principle_compliance",
  "description": "Check a proposed artifact or design description against the ratified enterprise principles. Returns a list of principles with a compliance assessment for each: compliant, non-compliant, or requires-review. Use this before submitting any artifact for review.",
  "input_schema": {
    "type": "object",
    "properties": {
      "artefact_id": {
        "type": "string",
        "description": "ID of an existing artifact to check. Provide either this or artefact_description."
      },
      "artefact_description": {
        "type": "string",
        "description": "Free-text description of a proposed design to check. Use when the artifact does not yet exist."
      }
    },
    "required": []
  }
}
```

### `get_capability_model`

Retrieve the business capability model.

```json
{
  "name": "get_capability_model",
  "description": "Retrieve the enterprise business capability model. Use this when assessing whether a proposed solution creates, modifies, or duplicates a business capability. Returns a structured list of capabilities with owners and maturity ratings.",
  "input_schema": {
    "type": "object",
    "properties": {
      "level": {
        "type": "integer",
        "enum": [1, 2, 3],
        "description": "Capability map level of detail. 1 = domains only, 2 = capabilities, 3 = sub-capabilities."
      },
      "domain": {
        "type": "string",
        "description": "Optional — filter to a specific business domain."
      }
    },
    "required": []
  }
}
```

---

## Escalation tools

### `raise_escalation`

Raise a formal escalation requiring human or EA decision.

```json
{
  "name": "raise_escalation",
  "description": "Raise a formal escalation when two agents have conflicting reviews that cannot be resolved, when a proposed change would require amending a ratified principle, or when you do not have sufficient context to proceed. Escalations always require human review. Do not use this for minor clarifications — use ask_clarification instead.",
  "input_schema": {
    "type": "object",
    "properties": {
      "artefact_id": {"type": "string"},
      "escalation_type": {
        "type": "string",
        "enum": ["conflicting_reviews", "principle_amendment_required", "insufficient_context", "strategic_risk", "human_decision_required"]
      },
      "summary": {"type": "string", "description": "One paragraph describing the escalation."},
      "conflicting_agents": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Agents with conflicting positions, if applicable."
      },
      "recommended_resolution": {"type": "string"},
      "urgency": {"type": "string", "enum": ["low", "medium", "high", "critical"]}
    },
    "required": ["artefact_id", "escalation_type", "summary", "urgency"]
  }
}
```

### `ask_clarification`

Pause and ask a clarifying question before proceeding.

```json
{
  "name": "ask_clarification",
  "description": "Pause your current task and ask a clarifying question. Use this when you have ambiguity that would materially affect the output — not for minor uncertainties you can note as assumptions. Prefer asking one specific question over multiple at once. This follows Anthropic's guidance to prefer doing less and confirming when uncertain.",
  "input_schema": {
    "type": "object",
    "properties": {
      "context": {
        "type": "string",
        "description": "Brief description of what you are working on and why clarification is needed."
      },
      "question": {
        "type": "string",
        "description": "The specific question. One question per call."
      },
      "options": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Optional — provide 2-4 options if the question has a bounded answer set."
      },
      "blocking": {
        "type": "boolean",
        "description": "True if you cannot proceed without an answer. False if you can proceed with a documented assumption."
      }
    },
    "required": ["context", "question", "blocking"]
  }
}
```
