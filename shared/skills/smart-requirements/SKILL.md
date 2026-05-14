# Skill: SMART Requirements Generator

**Skill ID:** `smart-requirements`
**Invoked via:** `run_skill` tool
**Invoked by:** EA Business Requirements Lead (via `smart-requirements-validator` sub-agent)
**Output type:** Validated requirement set with pass/rewrite per requirement

---

## Purpose

Validate every requirement against the SMART framework before it enters the requirements specification. This skill is a deterministic checker — it applies the same criteria to every requirement and returns a structured pass/rewrite per item. It does not use judgment to soften failures; a requirement either meets the standard or it doesn't.

---

## SMART criteria (applied per requirement)

### Specific
- Does the requirement identify exactly one behavior or quality?
- Is there only one reasonable interpretation?
- Does it avoid: "user-friendly", "intuitive", "modern", "robust", "scalable" (without thresholds)?

**Fail triggers:** multiple interpretations possible, vague adjectives without definition, passive voice with no actor named.

### Measurable
- Is there a quantifiable threshold or criterion?
- For functional requirements: can a pass/fail test be written?
- For NFRs: is there a number (latency in ms, availability in %, error rate in %)?

**Fail triggers:** "fast", "scalable", "high availability", "minimal downtime" without numbers.

### Achievable
- Is the requirement realistic given the stated constraints (time, budget, technology)?
- Does it conflict with another requirement in the set?

**Fail triggers:** contradicts another requirement, requires technology explicitly excluded by ADR, exceeds known system capacity without a design change.

### Relevant
- Can this requirement be traced to the business problem statement?
- Would removing it reduce the value delivered to the user or business?

**Fail triggers:** cannot be linked to the business problem, gold-plating, vanity features.

### Time-bound
- Is this requirement scoped to a specific delivery horizon?
- Is it in the MVP scope or a later phase?

**Fail triggers:** "eventually", "in the future", "when possible" — these belong in the backlog with an explicit horizon, not in the current spec.

---

## Required inputs

```yaml
inputs:
  initiative_id: <string>
  requirements:
    - id: <string>
      type: functional | non-functional | constraint
      text: <string>
      priority: must | should | could | wont
      business_problem_reference: <string>   # The business problem this traces to
```

---

## Output template

```markdown
## SMART validation report

**Initiative:** <INIT-ID>
**Requirements assessed:** <integer>
**Pass:** <integer>
**Rewrite required:** <integer>
**Blocker for gate:** <integer of must/should fails>

---

### Passing requirements
| ID | Requirement | SMART verdict | Notes |
|---|---|---|---|

---

### Requirements requiring rewrite

#### <Req ID> — FAILS: <which criteria>

**Original:** "<original text>"
**SMART failures:**
- Not Specific: <reason>
- Not Measurable: <reason if applicable>

**Suggested rewrite:** "<improved version>"
**Validation question:** "<question to ask the stakeholder to confirm the threshold>"
**Priority impact:** If this rewrite changes scope, note it here.

---

### Conflicting requirements
| Req A | Req B | Conflict | Recommended resolution |
|---|---|---|---|
```
