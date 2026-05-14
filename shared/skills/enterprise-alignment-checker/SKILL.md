# Skill: Enterprise Alignment Checker

**Skill ID:** `enterprise-alignment-checker`
**Invoked via:** `run_skill` tool
**Produced by:** Enterprise Architect (via Enterprise Alignment sub-agent)
**Output type:** alignment-assessment artifact

---

## Purpose

Produce a structured, scored assessment of how well an artifact aligns with the full set of ratified enterprise architecture principles. Unlike the Enterprise Alignment sub-agent (which produces a narrative assessment), this skill produces a deterministic, repeatable scoring output suitable for dashboards, governance reports, and trend analysis across the portfolio.

Every artifact entering the review pipeline should have an alignment assessment produced before EA review. The EA uses this as their starting point, not their conclusion.

---

## Required inputs

```yaml
inputs:
  artefact_id: <string>
  artefact_body: <string>             # Full artifact content
  principles:                         # Ratified principles (passed by EA)
    - id: <string>                    # e.g. PRIN-0001
      title: <string>
      statement: <string>
      implications: [<string>]
      weight: <float>                 # Relative importance weight (default 1.0 each)
  roadmap_snapshot: <string|null>     # Current roadmap summary (optional but recommended)
  portfolio_context: <string|null>    # Brief description of current portfolio investments
```

---

## Scoring methodology

### Per-principle alignment score

For each principle, derive a score from 1–5 by checking the artifact against these markers:

| Score | Markers |
|---|---|
| 5 — Strongly aligned | Artifact explicitly cites the principle; implements its implications; no exceptions needed |
| 4 — Aligned | Artifact is consistent with the principle; may not explicitly cite it but approach is clearly compliant |
| 3 — Partially aligned | Artifact mostly complies but has identifiable gaps in one or more implications |
| 2 — Misaligned | Artifact's approach conflicts with the principle in a material way; remediation possible |
| 1 — Strongly misaligned | Artifact directly contradicts the principle; fundamental redesign required |
| N/A | Principle is genuinely not applicable to this artifact type — document why |

### Weighted overall score

```
overall_score = sum(principle_score[i] × weight[i]) / sum(weight[i])
                for all applicable principles
```

### Status thresholds

| Overall score | Status |
|---|---|
| 4.0–5.0 | Aligned |
| 3.0–3.9 | Partially aligned |
| < 3.0 | Misaligned |

### Strategic fit rating

Separate from principle scores; derived from roadmap and portfolio context:

| Rating | Condition |
|---|---|
| Strong | On-roadmap; accelerates other initiatives; no portfolio conflicts |
| Acceptable | Adjacent to roadmap; no material conflicts; neutral portfolio impact |
| Weak | Off-roadmap but not contradicting; minor portfolio conflicts |
| Incompatible | Directly contradicts a roadmap item or strategic portfolio direction |

---

## Output template

```markdown
## Enterprise alignment assessment

**Artifact:** <ID and title>
**Assessment date:** <date>
**Principles assessed:** <count>
**Weighted overall score:** <X.X> / 5.0
**Overall status:** aligned | partially-aligned | misaligned
**Strategic fit:** strong | acceptable | weak | incompatible

---

### Principle alignment scorecard

| Principle ID | Principle | Weight | Score | Status | Summary |
|---|---|---|---|---|---|
| PRIN-0001 | Business outcome first | 1.0 | 4 | Aligned | Business outcome present; OKR linked |
| PRIN-0002 | Prefer standards over custom | 1.0 | 3 | Partial | Uses approved patterns but one custom component unexplained |
| PRIN-0003 | Design for operability | 1.0 | 2 | Misaligned | Observability section absent |
| ... | | | | | |
| **Weighted total** | | | **3.4** | **Partially aligned** | |

---

### Misaligned and partially-aligned principles

#### PRIN-XXXX — <Principle title> — Score: <N>

**Status:** misaligned | partially-aligned
**Gap:** <specifically what is misaligned — quote the principle implication being violated>
**Evidence from artifact:** <quote or reference to the specific part of the artifact>
**Remediation required:** <specific action>
**Estimated remediation effort:** low | medium | high
**Severity:** critical (score 1) | major (score 2) | minor (score 3)

---

### Strategic portfolio alignment

**Roadmap status:** on-roadmap | adjacent | off-roadmap | contradicts-roadmap
**Roadmap item reference:** <RM-XX if applicable>

**Portfolio impact analysis:**
| Impact type | Affected initiative | Impact | Severity |
|---|---|---|---|
| Accelerates | | | positive |
| Competes with | | | minor/major |
| Contradicts | | | major/critical |
| Duplicates | | | major |

**Strategic fit rating:** strong | acceptable | weak | incompatible
**Rationale:** <one paragraph>

---

### Alignment trend (if prior assessments available)

| Version | Date | Overall score | Status | Key change |
|---|---|---|---|---|

---

### Recommended EA actions

Based on the assessment:

| Priority | Action | Principle | Effort |
|---|---|---|---|
| 1 | <specific remediation> | PRIN-XXXX | low/med/high |

**Minimum to reach 'Aligned' status:** <list the principle scores that must improve and what is needed>

---

### Assessment metadata

```yaml
assessment_id: AA-<NNNN>
artefact_id: <string>
assessment_date: <ISO8601>
principles_assessed: <integer>
principles_na: <integer>
overall_score: <float>
overall_status: aligned | partially-aligned | misaligned
strategic_fit: strong | acceptable | weak | incompatible
critical_gaps: <integer>    # scores of 1
major_gaps: <integer>       # scores of 2
minor_gaps: <integer>       # scores of 3
```
```
