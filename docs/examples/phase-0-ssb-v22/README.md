# Phase 0 Example — NIST CSF Discovery & Implementation (SSB v2.2 Model)

**DEM-0076 / INIT-0076** · Synthetic example, realistic SSB demand · v2.2 model

This example shows a complete Phase 0 run under the SSB-adapted v2.2 scoring
model. It uses a demand from SSB's current portfolio — the NIST Cybersecurity
Framework implementation — because it exercises the most distinctive aspects
of the v2.2 changes: the mandatory-tier regulatory path, the risk avoidance
dimension, and the IT Strategy Alignment pillar.

---

## The demand in plain language

SSB's security posture needs to be assessed and hardened against the NIST
Cybersecurity Framework v2.0. The CRO flagged this after an internal audit
identified gaps in SSB's cyber controls. It touches Active Directory,
Microsoft Sentinel (SIEM), ServiceNow (incident workflow), and MuleSoft
(integration security). The work has a Q4 2026 deadline before the annual
board review.

---

## Why this example is useful

It shows:

- **Mandatory-tier routing** — regulatory work that auto-prioritizes above the
  discretionary queue rather than requesting leadership approval
- **ROI source weighting** — mandatory source floors ROI at 3 even when the
  financial case doesn't independently support it
- **Risk avoidance dimension** — where compliance and security risk reduction
  score high (5) vs. where they don't apply (safety = 1)
- **IT Strategy Alignment pillar** — multiple sub-themes (compliance, security,
  modernize) score 5; other pillars score 1
- **Delivery risk sub-scores** — blast_radius low because AD and MuleSoft are
  load-bearing, despite the overall feasibility being manageable
- **New artifacts** — LMTN-0076 (leadership notification) and DISP-0076-{sponsor}
  (displacement notification to affected discretionary project sponsors)

---

## Scoring summary

| Dimension | Score | Notes |
|---|---|---|
| ROI | **3.0** (floored) | Raw avg: 2.1. Source weighting floors mandatory-source ROI at 3. |
| Strategic alignment | **5.0** | IT Strategy pillar = 5 (three sub-themes). Other pillars = 1, averaged out. |
| Delivery risk | **2.4** | AD + MuleSoft blast radius, 4+ affected systems, regulated data. Low feasibility. |
| Risk avoidance | **3.5** | Compliance and security both = 5. Safety = 1 (not applicable). Ops = 3. |
| **Composite** | **0.65** | Band B. Routing: mandatory-tier (overrides band). |

**Composite math:**
```
roi_norm                 = (3.0 − 1) / 4 = 0.500
strategic_alignment_norm = (5.0 − 1) / 4 = 1.000
delivery_risk_norm       = (2.4 − 1) / 4 = 0.361
risk_avoidance_norm      = (3.5 − 1) / 4 = 0.625

composite = 0.500×0.30 + 1.000×0.30 + 0.361×0.20 + 0.625×0.20
          = 0.150 + 0.300 + 0.072 + 0.125
          = 0.647   →   Band B
```

**Override: auto-prioritize-mandatory.** regulatory_flag = true AND
verification_status = verified → demand bypasses band-based routing and
enters the mandatory tier. Score is computed for visibility only.

---

## Files in this example

| File | What it shows |
|---|---|
| `scoring-sub-agent-outputs.md` | Outputs from all five Phase 0 sub-agents: roi-analyst, strategic-alignment-scorer, delivery-risk-assessor, risk-avoidance-scorer (new), and dependency-impact-analyzer (non-scoring) |
| `demand-assessment.yaml` | The scored demand assessment — composite, bands, sub-scores, dependency_analysis block, and the mandatory-tier override output |
| `mandatory-tier-artifacts.md` | Sample LMTN-0076 (leadership notification) and DISP-0076-{sponsor} (displacement notification) |

---

## Contrast with the pre-v2.2 examples

The DEM-0074 and DEM-0075 examples in the sibling directories use the old model
(dependency_impact as a weighted dimension, 1.0–5.0 scale, old weights and
override stack). Compare the `scoring-sub-agent-outputs.md` files side by side
to see the structural difference:

- Old model: four separate scoring blocks; dependency_impact has a 1–5 score
  that contributes 15% to the composite; no sub-scores.
- New model: four scoring blocks with explicit sub-scores; a fifth non-scoring
  dependency_analysis block; risk_avoidance replaces dependency_impact; each
  dimension's score is the average of its sub-scores.
