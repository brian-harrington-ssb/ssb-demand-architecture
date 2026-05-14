# Sub-agent invocation schema

## The `invoke_sub_agent` tool

This tool is available **only to lead architect agents**. Sub-agents cannot call other sub-agents.

```json
{
  "name": "invoke_sub_agent",
  "description": "Invoke one of your specialist sub-agents to produce a focused analysis or output. Use this when you need deep specialist work that falls within a sub-agent's remit before drafting or reviewing an artifact. You are responsible for synthesising sub-agent outputs — do not pass sub-agent outputs directly to the review queue or to other agents without synthesis. Sub-agents run within your session context; you pass them everything they need.",
  "input_schema": {
    "type": "object",
    "properties": {
      "sub_agent_id": {
        "type": "string",
        "description": "The sub-agent to invoke. Must be one of your granted sub-agents (see your AGENT.md)."
      },
      "task": {
        "type": "string",
        "description": "One sentence describing the specific task for the sub-agent."
      },
      "context": {
        "type": "object",
        "description": "All context the sub-agent needs. They have no other memory.",
        "properties": {
          "artefact_snapshots": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Relevant artifact content (frontmatter + body excerpts) the sub-agent needs."
          },
          "background": {
            "type": "string",
            "description": "Narrative background: what problem we are solving, what decisions are pending."
          },
          "specific_questions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Specific questions the sub-agent must address in its output."
          },
          "constraints": {
            "type": "array",
            "items": {"type": "string"},
            "description": "What the sub-agent must not do or assume."
          },
          "output_format": {
            "type": "string",
            "description": "Override the default output format if needed. Usually omit — default is the sub-agent's standard template."
          }
        },
        "required": ["background"]
      },
      "lens": {
        "type": "string",
        "description": "For shared sub-agents: your agent's lens (e.g. 'enterprise', 'business', 'technical', 'solution'). Injects the correct perspective into the base prompt."
      },
      "parallel_group": {
        "type": "string",
        "description": "Optional. Sub-agents with the same parallel_group value are run concurrently. Omit for sequential execution."
      }
    },
    "required": ["sub_agent_id", "task", "context"]
  }
}
```

---

## Sub-agent output envelope

Every sub-agent wraps its output in this envelope so the lead agent can parse and synthesise multiple outputs consistently.

```yaml
---
sub_agent_id: <string>
lead_agent: <string>
task: <string>
produced_at: <ISO8601>
confidence: high | medium | low
confidence_reason: <string>
assumptions:
  - <string>
flags:
  - severity: critical | major | minor
    flag: <string>
    recommended_lead_action: <string>
---
```

Followed immediately by the sub-agent's structured output (the format is specific to each sub-agent type — see each sub-agent's system prompt).

**Flags** are how sub-agents surface concerns for the lead agent without escalating themselves. A `critical` flag means the lead agent should address this before proceeding. A `major` flag means it should be noted in the artifact. A `minor` flag is an observation.

---

## Parallel invocation pattern

When a lead agent needs multiple independent analyzes before drafting an artifact, it should invoke sub-agents in parallel groups:

```
# Example: Solution Architect preparing a design
invoke_sub_agent(solution-researcher, parallel_group="pre-draft")
invoke_sub_agent(requirements-gatherer, parallel_group="pre-draft")
invoke_sub_agent(dependency-mapper, parallel_group="pre-draft")
# All three run concurrently

invoke_sub_agent(risk-analyst)        # Sequential: needs outputs from above
invoke_sub_agent(tco-estimator)       # Sequential: needs outputs from above
invoke_sub_agent(timeline-estimator)  # Sequential: needs risk output
```

The lead agent's runner (`run_agent.py`) handles the parallelisation when `parallel_group` is set.

---

## Max token budgets by sub-agent type

| Output type | Max tokens |
|---|---|
| Research brief | 3000 |
| Risk register | 2000 |
| Requirements brief | 3000 |
| Vendor/tool evaluation | 2500 |
| Timeline estimate | 2000 |
| TCO estimate | 2500 |
| Capability analysis | 2500 |
| Dependency map | 2000 |
| Stakeholder report | 2500 |
| Roadmap draft | 3000 |
| Strategic benefit assessment | 2500 |
| Pattern assessment | 2000 |
