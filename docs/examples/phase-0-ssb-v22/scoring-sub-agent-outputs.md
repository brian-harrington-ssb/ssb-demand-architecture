# Phase 0 Scoring Sub-agent Outputs — DEM-0076

**NIST CSF Discovery & Implementation** · SSB v2.2 model · Synthetic example

---

## di.effort-cost-estimator — DEM-0076

**Confidence:** medium
**Complexity:** high
**Comparable initiatives (ServiceNow):** INIT-0041 (SOC 2 Type II implementation, 1,240hrs actual),
INIT-0028 (ISO 27001 gap assessment, 820hrs actual)

**Preliminary estimate:**

| Scenario | Hours | IT delivery cost |
|---|---|---|
| Conservative | 1,400hrs | $280,000 |
| Base | 1,100hrs | $220,000 |
| Optimistic | 860hrs | $172,000 |

**Timeline estimate:**
- Earliest Phase 1 start: August 2026
- Estimated go-live: Q1 2027 (base)
- Capacity constraint: Security IT team at ~60% available; resourcing supplement likely needed
- Brownfield: true (Active Directory, Sentinel, ServiceNow, MuleSoft — all active)

**Investment type:** Mixed (CapEx for tooling/configuration; OpEx for ongoing monitoring)
**Actuals SN records:** SN-INIT-0041, SN-INIT-0028

---

## di.roi-analyst — DEM-0076

**Estimator output consumed:** yes
**Estimator confidence:** medium
**Benefit confidence:** estimated
**Benefit plausibility:** plausible
**Dimension score:** 3.0 (source weighting floor applied — mandatory source)
**Cap or floor applied:** floor-at-3 (mandatory — regulatory/risk requirement)

### Sub-scores (1=weak case, 5=compelling)

| Sub-score | Score | Driver |
|---|---|---|
| project_size_tshirt | 3 | Base estimate 1,100hrs → Medium (4–6 months) |
| budget_fit | 4 | Funded in current CY security budget allocation |
| npv_score | 1 | No positive NPV — compliance cost, not revenue generator |
| roi_pct_score | 1 | No meaningful ROI % — not applicable to mandatory regulatory work |
| irr_score | 1 | IRR not applicable |
| payback_period_score | 1 | No payback calculation — cost of non-compliance is downside avoidance, not return |
| enterprise_reuse | 4 | NIST framework tooling and controls reusable across future compliance programs (SOC 2, PCI DSS) |

**Raw average:** (3+4+1+1+1+1+4) / 7 = 2.14

**Source weighting override:** `source_type: risk-alert` — ROI floor of 3.0 applied per
scoring-config.yaml mandatory_sources rule. Raw average 2.14 would score Band D on ROI
alone; the floor recognizes that mandatory regulatory work does not require a positive
financial case to justify execution.

### Benefit assessment

| Benefit | Type | Conservative | Base | Optimistic | Confidence |
|---|---|---|---|---|---|
| Avoid regulatory finding / board-level event | Risk avoidance | $150K | $400K | $1.2M | estimated |
| Cyber insurance premium reduction | Cost avoidance | $30K/yr | $60K/yr | $120K/yr | rough-guess |
| Operational incident reduction (post-controls) | Cost reduction | $20K/yr | $80K/yr | $200K/yr | rough-guess |

### Score rationale

Raw sub-score average is 2.14 — correctly reflecting that the financial case for compliance
work is weak on traditional ROI metrics. Project size is Medium (manageable), budget is
covered, and enterprise reuse of the framework is genuine. However NPV, ROI, IRR, and
payback are all 1 because this is not an investment with a positive financial return — it
is a cost of operating in a regulated environment. Source weighting floor lifts the
dimension to 3 so mandatory work is not penalized by a scoring model built for discretionary
investment decisions.

---

## di.strategic-alignment-scorer — DEM-0076

**Confidence:** medium (OKR register not yet populated; operating from pillar inference)
**Dimension score:** 5.0 (it_strategy_alignment pillar = 5; only meaningful pillar)
**Value stream:** it-operations-technical-debt
**Value stream fit:** aligned
**Portfolio balance flag:** false

### Pillar scores

| Pillar | Score | Sub-themes advanced |
|---|---|---|
| omnichannel_focus | 1 | — |
| unique_brand_platforms | 1 | — |
| leading_quality_service | 1 | — |
| it_strategy_alignment | **5** | compliance_regulatory_security, modernize_the_environment, enable_data_driven_culture |

**Dimension score calculation:** Only pillars scoring ≥ 3 are averaged.
it_strategy_alignment = 5 is the sole qualifying pillar. Dimension score = 5.

### Sub-theme detail (it_strategy_alignment = 5)

- **compliance_regulatory_security** — Direct. This is the primary driver. NIST CSF is
  a recognized cybersecurity framework. Implementing it directly advances SSB's compliance
  and security posture.
- **modernize_the_environment** — Direct. Sentinel (SIEM) configuration improvements and
  AD hardening are modernization work that improves the environment's security baseline.
- **enable_data_driven_culture** — Indirect (score would be 3 on its own). Sentinel
  dashboards and NIST-aligned metrics will provide security data visibility that feeds
  leadership reporting. Contributes to score of 5 alongside the two direct sub-themes.

### Capability impact

**Type:** enhances
**Capability:** Security operations and compliance management capability
**Detail:** Not duplicating existing work. INIT-0041 (SOC 2) built audit controls;
this demand hardens the technical controls that support those audits. Complementary,
not overlapping.

### Score rationale

Clear and strong alignment to the `it_strategy_alignment` pillar — three of five
sub-themes are directly or substantially advanced. The other three pillars (Omnichannel,
Brand Platforms, Quality & Service) score 1 because this is an infrastructure security
demand with no relationship to those strategic directions. The dimension score of 5
reflects single-pillar depth, not multi-pillar breadth — which is appropriate for a
specialized security demand. Confidence capped at medium because the OKR register
is not populated; with OKRs, a direct OKR linkage to the security/compliance objective
would likely confirm the score.

---

## di.delivery-risk-assessor — DEM-0076

**Timeline consumed from:** di.effort-cost-estimator (base: 1,100hrs)
**Estimator timeline confidence:** medium
**Dimension score:** 2.4 (average of 9 sub-scores) — 1=high risk, 5=low risk
**Earliest Phase 1 start:** August 2026 (per estimator capacity constraint)

### Sub-scores (1=high risk, 5=low risk)

| Sub-score | Score | Drivers |
|---|---|---|
| change_scope | 3 | Multiple capabilities within IT; single business unit (Security IT) |
| apps_systems_impacted | 2 | 4 systems: Active Directory, Microsoft Sentinel, ServiceNow, MuleSoft |
| security_impacts | 1 | Regulated data (PII flows through AD); multiple critical enterprise platforms |
| new_existing_technology | 3 | New libraries/modules within existing platforms (Sentinel policies, AD hardening scripts) |
| infrastructure_impacts | 3 | Configuration changes to existing infra; no new infrastructure provisioning |
| vendor_engagement | 3 | Additional scope with Microsoft (AD/Sentinel) and ServiceNow — existing vendors |
| data_impacts | 2 | Significant changes to security log pipelines and data retention policies |
| resource_availability | 3 | Security IT ~60% available; supplemental resourcing needed (~40% outsourced) |
| blast_radius | 2 | Active Directory and MuleSoft are load-bearing shared systems; AD failure affects all SSB users; MuleSoft failure affects all integrations |

**Dimension score:** (3+2+1+3+3+3+2+3+2) / 9 = 22 / 9 = **2.44** (rounded to 2.4)

### Risk signal breakdown

| Signal | Rating | Affects sub-scores |
|---|---|---|
| Team capacity | constrained (60% available) | resource_availability = 3 |
| Technology readiness | proven (existing platforms) | new_existing_technology = 3 |
| Regulatory complexity | critical (NIST CSF = critical regulatory framework for SSB) | security_impacts = 1; also feeds override #2 |
| Organizational readiness | medium (Security IT has CSF awareness, not full expertise) | resource_availability = 3, change_scope = 3 |
| Delivery precedent | limited (INIT-0041 SOC 2 is closest comparable, different framework) | confidence adjusted to medium |

### Compliance frameworks auto-detected

PCI-DSS (Sentinel monitors cardholder data flows via MuleSoft), SOX (AD controls
cover financial system access), NIST CSF (the explicit obligation).

### Score rationale

The delivery risk score of 2.4 is below the midpoint — this is a meaningful execution
challenge, not a routine project. The dominant drivers are: `security_impacts = 1` (any
change to regulated security infrastructure scores 1 by definition); `apps_systems_impacted = 2`
(four enterprise systems including AD and MuleSoft); and `blast_radius = 2` (both AD and
MuleSoft are load-bearing shared systems with broad downstream consumers). The mitigating
factors — existing technology platforms, known vendors, contained organizational scope —
prevent this from being a 1 or 1.5, but they don't offset the fundamental complexity of
hardening core security infrastructure while it is in production use.

### Pre-mortem (from submitter)

"Most likely failure mode: Active Directory GPO rollout causes authentication failures
for a subset of users, requires emergency rollback. Mitigated by phased rollout with
a staging environment and off-hours deployment windows."

---

## di.risk-avoidance-scorer — DEM-0076

**Confidence:** high (audit findings cited; regulatory obligation documented)
**Dimension score:** 3.5 (average of 4 sub-scores)

### Sub-scores (1=no reduction, 5=substantial reduction)

| Sub-score | Score | Drivers |
|---|---|---|
| compliance_regulatory_reduction | **5** | Closes internal audit finding IA-2025-009 ("NIST CSF controls gap"); achieves required compliance state for Q4 board review |
| safety_risk_reduction | **1** | Not applicable — this demand does not affect physical safety |
| security_risk_reduction | **5** | Substantially reduces known vulnerability class (unmonitored lateral movement, insufficient endpoint detection); achieves NIST CSF Detect function target state |
| operational_supply_chain_reduction | **3** | Improves operational resilience — Sentinel alerting reduces mean time to detect (MTTD); supply chain not directly affected |

**Dimension score:** (5 + 1 + 5 + 3) / 4 = 14 / 4 = **3.5**

### Risk reduction evidence

| Sub-score | Risk reduced | Evidence |
|---|---|---|
| compliance_regulatory_reduction | NIST CSF v2.0 implementation gap | Internal Audit Finding IA-2025-009 (Q2 2025 audit); Board Cyber Report Dec 2025 action item |
| security_risk_reduction | Lateral movement detection gap | Penetration test finding PT-2025-014 ("insufficient detection controls on east-west traffic"); NIST CSF Detect function current state: partial |
| operational_supply_chain_reduction | MTTD improvement for security incidents | Current MTTD: 47hrs (industry benchmark for SSB risk profile: <12hrs) |

### Score rationale

`compliance_regulatory_reduction = 5` — there are two citable evidence items (an audit
finding and a board action item) that this demand directly closes. That is the definition
of a 5: a specific, documented obligation is being met.

`security_risk_reduction = 5` — a penetration test finding documents a specific,
known vulnerability class. Implementing NIST CSF Detect function controls is the
documented remediation path. Again a 5: not generic hardening, but documented
remediation of a known finding.

`safety_risk_reduction = 1` — this is an infrastructure security demand. No physical
safety risk is involved. 1 is correct; it is not a failure of the demand, just the
nature of the work.

`operational_supply_chain_reduction = 3` — MTTD improvement from Sentinel is real and
measurable, but it is a secondary benefit of better detection, not the primary purpose.
3 is appropriate: a genuine but moderate operational improvement.

---

## di.dependency-impact-analyzer — DEM-0076

> **Non-scoring helper in the SSB v2.2 model.** This agent produces the blast_radius_signal
> (which feeds di.delivery-risk-assessor's `blast_radius` sub-score), overlap detection,
> and dependency mapping. It does NOT contribute a weighted score to the composite.

**Confidence:** medium (Ardoq unavailable; dependency map inferred from affected_systems)
**Blast radius signal:** 2 (broad — AD and MuleSoft are load-bearing shared systems)
*Note: This signal was consumed by di.delivery-risk-assessor as the input for its
`blast_radius` sub-score of 2.*

### Dependency map

| System | Type | Direction | Downstream consumers | Risk |
|---|---|---|---|---|
| Active Directory | Identity / auth | Upstream (SSB auth depends on it) | All SSB applications | High — single point of auth failure |
| Microsoft Sentinel | SIEM | Inbound data flows from most systems | Security team, compliance reporting | Medium — monitoring only; failure doesn't block operations |
| ServiceNow | ITSM / incident | Bidirectional (Sentinel feeds alerts; SSB staff use SN) | IT ops, end users | Medium — incident workflow depends on it |
| MuleSoft | Integration bus | Upstream | All integrated downstream systems | High — integration hub; changes can cascade broadly |

### Shared platform impact

| Platform | Impact |
|---|---|
| Active Directory | Core change — GPO and hardening scripts applied directly |
| MuleSoft | Security policy changes to integration endpoints — touches SSB-wide integration patterns |

### Cross-initiative analysis

No currently active initiatives have overlapping scope. INIT-0041 (SOC 2) is closed.
No active initiative touches AD hardening or Sentinel policy configuration.

**Prerequisite chain:** None identified. This demand can start when capacity is available
(August 2026 per estimator).

### Overlap detection

None detected.

### Split recommendation

**split_recommended: false.** Although the demand touches four systems, they are unified
by the NIST CSF framework — splitting by system would fragment the compliance evidence
trail and potentially leave gaps between systems. Keep as a single scoped demand; Phase 1
should define system-specific work packages, not sub-demands.

### Flags for Demand Intake Agent

- AD and MuleSoft changes warrant an architecture review gate before Phase 2 begins —
  both are strategic-platform adjacent. Flag for EA involvement in Phase 1.
- Ardoq unavailable — blast_radius_signal confidence is medium. If Ardoq confirms AD
  and MuleSoft component records, confidence would increase to high with likely the same
  signal value.
