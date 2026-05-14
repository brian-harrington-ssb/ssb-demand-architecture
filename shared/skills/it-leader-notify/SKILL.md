# Skill: IT Leader Notification

**Skill ID:** `it-leader-notify`
**Invoked via:** `run_skill` tool
**Invoked by:** Demand Intake Agent (Phase 0), EA Business Requirements Lead (Phase 1), EA Architecture Lead, Enterprise Architect (Phase 3)
**Output type:** `it-leader-notification` artifact (ITN-XXXX) + ServiceNow task per notified leader

---

## Purpose

Keeps domain IT leaders informed at key pipeline points so no team is surprised
by a decision that affects their domain. Notifications are not approval gates —
IT leaders are kept Informed (RACI I), not made Accountable. They can raise concerns
which are logged, but the pipeline does not pause for their response unless the
Delivery Pipeline Coordinator decides to escalate.

---

## Notification trigger table

| Phase | Trigger condition | Who is notified |
|---|---|---|
| **Phase 0** | `vendor_evaluation_required: true` | Security IT leader, Infrastructure IT leader (if integration scope), Sourcing lead |
| **Phase 0** | `architecture_impact: strategic-platform` | Enterprise Architect (already in pipeline), CTO/VP Engineering if band A |
| **Phase 0** | `override_applied: auto-prioritize-mandatory` (verified regulatory work) | Security IT leader, Legal lead — informed of mandatory regulatory work entering the queue. No approval requested. |
| **Phase 0** | `brownfield_greenfield: brownfield` AND `architecture_impact: strategic-platform` | Platform IT leader (owns the system being changed) |
| **Phase 1 gate** | Gate 1→2 pass | All domain IT leaders whose systems appear in `affected_systems` |
| **Phase 2 gate** | Gate 2→3 pass — solution design finalized | Platform IT leader, Infrastructure IT leader, Security IT leader |
| **Phase 3 gate** | Gate 3→4 pass — compliance contract signed | Security IT leader, Legal lead, Finance lead (CapEx approval) |
| **Phase 4 gate** | Gate 4→dev — handoff complete | All domain IT leaders (they receive the solution approach HTML) |
| **Vendor review** | VBP sourcing/legal/security review complete | Delivery Pipeline Coordinator + relevant initiative stakeholders |

---

## Notification content per trigger

Each notification is a concise 3-section artifact:

### Section 1 — What is happening (2–3 sentences)
The initiative name, business problem, current pipeline stage, and estimated timeline.
No technical architecture detail. Business language.

### Section 2 — What affects your domain (2–4 bullets)
Specific to the recipient's domain. Security leader gets security/data classification
implications. Platform owner gets which of their systems is being modified. Finance
gets the CapEx commitment being made. Never generic — if it does not specifically
affect their domain, do not notify them.

### Section 3 — What we need from you (if anything)
Either: "No action required — this is for your awareness" OR a specific, time-boxed
request (e.g. "Please confirm your team's capacity to support integration testing
in Q3 2026 by [date]. Respond to ServiceNow task ITN-XXXX.").

---

## What you MUST NOT do

**You MUST NOT:**
- Send a notification to a team before Gate 0→1 has passed. Notifications fire
  after the gate — never speculatively during scoring or routing.
- Notify a team whose only connection to the demand is RACI: Informed AND
  `impact_level: low`. Low-impact informed teams receive a notification at the
  gate pass phase report dispatch — not as a standalone notification during Phase 0.
  Reserve Phase 0 notifications for high and medium impact teams.
- Send a generic notification that could apply to any demand. Every notification
  must name the specific system the team owns, the specific impact to their domain,
  and whether action is required from them.
- Mark `action_required: true` without stating a specific, time-boxed ask.
  "Please review" is not an action. "Please confirm your team's capacity to support
  integration testing in Q3 2026 by [date]. Respond to ServiceNow task ITN-XXXX" is.
- Notify the Enterprise Architect for every demand. The Enterprise Architect
  notification trigger is `architecture_impact: strategic-platform` or
  `composite_band: A`. Do not add them to every Phase 0 notification.
- Re-send a notification if the demand record is updated. Notifications are sent
  once at the defined trigger point. If the situation changes materially, the
  Delivery Pipeline Coordinator decides whether to re-notify — not this skill.

## SLA on notification responses

When a notification includes a request:
- **Response expected:** 3 business days
- **No response at 3 days:** Automated reminder
- **No response at 5 days:** Delivery Pipeline Coordinator escalates to program sponsor
- **No response at 8 days:** Delivery Pipeline Coordinator documents assumption, pipeline proceeds

When a notification is awareness-only (no action required): no SLA.

---

## Required inputs

```yaml
inputs:
  initiative_id: <string>
  demand_id: <string>
  trigger: <string>           # From trigger table above
  pipeline_stage: <string>    # e.g. "Phase 0 complete", "Gate 1→2 pass"

  # Primary source — from di.dependency-impact-analyzer output
  impacted_teams:
    - team_name: <string>
      team_lead: <string|null>
      systems_owned: [<string>]
      raci: R | A | C | I
      impact_level: high | medium | low
      notified: <bool>
      notes: <string|null>

  # Fallback when impacted_teams is not yet populated
  recipients:
    - role: <string>          # e.g. "Security IT leader"
      name: <string|null>     # From impacted_teams.team_lead or Ardoq
      ardoq_id: <string|null>
      action_required: <bool>
      action_description: <string|null>
      due_date: <ISO8601|null>

  initiative_summary:
    title: <string>
    business_problem: <string>
    affected_systems: [<string>]
    estimated_go_live: <string>
    vendor_evaluation_required: <bool>
    brownfield_greenfield: <string>
    data_classifications: [<string>]
```

**Notification priority from impacted_teams:**
- `impact_level: high` AND `raci: R or A` → always notify, include action request if relevant
- `impact_level: medium` AND `raci: C` → notify with awareness message
- `impact_level: low` AND `raci: I` → notify with brief awareness only (1 paragraph)
- `team_lead: null` → notify by role name, flag "team lead unknown — DPC to identify"

---

## Output

```yaml
id: ITN-<NNNN>
type: it-leader-notification
initiative_id: <string>
trigger: <string>
created_at: <ISO8601>

notifications:
  - recipient_role: <string>
    recipient_name: <string|null>
    ardoq_id: <string|null>
    sn_task_id: <string|null>
    action_required: <bool>
    action_description: <string|null>
    due_date: <ISO8601|null>
    response_status: pending | received | escalated | no-action-required
    notification_text:
      what_is_happening: <string>
      affects_your_domain: [<string>]
      what_we_need: <string>
```
