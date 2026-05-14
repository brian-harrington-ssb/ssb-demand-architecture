# Skill: Risk Mitigation Tracker

**Skill ID:** `risk-mitigation-tracker`
**Invoked via:** `run_skill` tool
**Produced by:** Enterprise Architect, Technical Architect, Solution Architect
**Output type:** risk-register artifact; updates existing risk registers

---

## Purpose

Create and maintain a structured risk register for a system, design, or initiative. Track identified architectural risks from discovery through mitigation to closure. Define mitigation actions, assign owners, and track residual risk after mitigation. Flag overdue actions and risks that have deteriorated.

This skill covers the full risk lifecycle — not just identification. It is meant to be run repeatedly across the life of an initiative, updating the register as mitigations are completed and risks evolve.

---

## Required inputs

```yaml
inputs:
  mode: create | update | review      # create = new register; update = add/change risks;
                                       # review = check status of existing register
  subject_artefact_id: <string>
  subject_name: <string>
  risk_owner: <string>                 # Overall risk owner (team or role)

  # For mode=create or mode=update: risk inputs from sub-agent analyzes
  risk_inputs:
    - source: <string>                 # e.g. "risk-analyst sub-agent output", "human review"
      risks:
        - title: <string>
          category: architectural | security | operational | delivery | compliance |
                    vendor | data | integration | strategic
          description: <string>
          likelihood: <1-5>
          impact: <1-5>
          owner: <string>
          proposed_mitigation:
            approach: avoid | reduce | transfer | accept
            actions:
              - action: <string>
                owner: <string>
                due_date: <ISO8601>
          related_compliance_controls:
            - framework: <string>
              control_id: <string>

  # For mode=update: status updates
  status_updates:
    - risk_id: <string>
      new_status: open | mitigating | mitigated | accepted | closed | escalated
      mitigation_updates:
        - action_id: <string>
          new_status: pending | in-progress | complete | overdue
          evidence: <string|null>
      residual_risk_update:
        likelihood: <1-5>
        impact: <1-5>
        accepted_by: <string|null>
```

---

## Processing logic

### Risk identification and scoring

Assign each risk a score (likelihood × impact) and rating:

| Score | Rating | Action required |
|---|---|---|
| 1–4 | Low | Monitor; review quarterly |
| 5–9 | Medium | Mitigate; review monthly |
| 10–14 | High | Mitigate urgently; review fortnightly |
| 15–25 | Critical | Immediate action; escalate to EA + human |

Critical risks (score ≥ 15) with no viable mitigation must be escalated immediately — they cannot be accepted without human sign-off.

### Mitigation approach selection

Guide the mitigation approach based on risk category and context:

| Category | Preferred approach | Notes |
|---|---|---|
| Compliance | Reduce (implement controls) | Transfer (insurance) as supplement only |
| Security | Reduce (technical controls) + Transfer (cyber insurance) | Never just accept for classified data |
| Strategic | Reduce (roadmap alignment) or Avoid (descope) | Accept only with EA + human |
| Vendor | Reduce (contract terms) + Transfer (SLA) + Avoid (multi-vendor) | |
| Architectural | Reduce (redesign) or Avoid (different approach) | Accept creates technical debt |
| Delivery | Reduce (scope, timeline, resource) | |

### Residual risk calculation

After mitigation actions are defined:
- Estimate the likelihood and impact after mitigation
- Compute residual score and rating
- If residual score ≥ 10 (high), flag that additional mitigation or explicit acceptance is required
- Residual risks ≥ 15 (critical) after mitigation cannot be accepted without human approval

### Action tracking

For each mitigation action:
- Due date must be set
- Owner must be a specific team or role (not "the project")
- Completion requires evidence (not just status change)
- Overdue actions automatically elevate the risk status flag

---

## Output template

### New register (mode=create)

```markdown
## Risk register

**Register ID:** RR-<NNNN>
**Subject:** <system or initiative name>
**Artifact ID:** <ID>
**Risk owner:** <team/role>
**Created:** <date>
**Last reviewed:** <date>
**Next review due:** <date>
**Status:** active

---

### Risk summary dashboard

| Rating | Open | Mitigating | Accepted | Closed |
|---|---|---|---|---|
| Critical (15-25) | | | | |
| High (10-14) | | | | |
| Medium (5-9) | | | | |
| Low (1-4) | | | | |
| **Total** | | | | |

**Overdue mitigation actions:** <count>
**Risks requiring human acceptance:** <count>

---

### Risk register

| Risk ID | Title | Category | L | I | Score | Rating | Owner | Status | Residual score | Residual rating |
|---|---|---|---|---|---|---|---|---|---|---|
| RISK-001 | | | | | | | | | | |

---

### Risk detail

#### RISK-001 — <Title>

**Category:** <category>
**Description:** <full description of the risk, its trigger conditions, and consequences>
**Identified:** <date> — **Source:** <where this risk came from>
**Owner:** <team/role>

**Current assessment:**
- Likelihood: <1-5> — <justification>
- Impact: <1-5> — <justification>
- Score: <L×I> (<rating>)

**Related compliance controls:**
| Framework | Control ID | Implication |
|---|---|---|

**Mitigation:**
- Approach: avoid | reduce | transfer | accept
- Rationale: <why this approach>

**Mitigation actions:**
| Action ID | Action | Owner | Due date | Status | Evidence |
|---|---|---|---|---|---|
| MIT-001-A | | | | pending | |

**Residual risk (post-mitigation):**
- Likelihood: <1-5>
- Impact: <1-5>
- Score: <L×I> (<rating>)
- Acceptance: <required if residual ≥ high> — accepted by: <null until accepted>

---

### Overdue and escalated risks

[Risks with overdue mitigation actions or status=escalated — these require immediate attention]

| Risk ID | Risk | Overdue action | Days overdue | Owner | Recommended action |
|---|---|---|---|---|---|

---

### Risks requiring acceptance

[Residual risks ≥ high or critical that require formal acceptance — cannot be closed without]

| Risk ID | Residual score | Why mitigation is limited | Acceptance required from |
|---|---|---|---|

---

### Change log

| Date | Changed by | Change |
|---|---|---|
```

### Update report (mode=update)

A brief change summary appended to the register showing what changed, what was completed, and what the new dashboard looks like.

### Review report (mode=review)

A health check report covering: risks approaching due date, overdue actions, risks that have deteriorated since last review, risks eligible for closure, and the overall risk posture trend.

---

## Integration with other skills and agents

- **Compliance Mapper** produces compliance control failures → these become compliance risk entries
- **Risk Analyst sub-agents** produce raw risk inputs → these feed the `risk_inputs` for mode=create
- **Governance Router** checks risk register status as part of governance pre-flight
- **Regulatory Auditor** references the risk register as evidence of risk management
- The Enterprise Architect reviews all critical and high risks before ratifying any artifact
