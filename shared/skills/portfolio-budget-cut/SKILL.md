# Skill: Portfolio Budget Cut

**Skill ID:** `portfolio-budget-cut`
**Invoked via:** `run_skill` tool
**Invoked by:** Delivery Pipeline Coordinator (manually during planning cycles) or by the
                demand-intake agent at quarterly portfolio review
**Output type:** Funded / unfunded list, pillar × investment-category matrix,
                 portfolio balance flags, recommendations

---

## Purpose

Take the ranked demand portfolio (post-scoring, post-override) and the current
fiscal year budget, and produce:

1. The **above-the-line / below-the-line cut** — which demands fit within the
   CY budget and which fall below. Mandatory-tier demands are pinned above the
   line regardless of cumulative spend; discretionary demands are cut at the
   point where cumulative spend exceeds the budget.
2. The **pillar × investment-category matrix** — investment distribution
   across SSB's four strategic pillars and nine investment categories, with
   the budget breakdown for funded vs. unfunded.
3. **Portfolio balance flags** — alerts when any single category exceeds
   configured thresholds (e.g., >40% cost-optimization) or when innovation
   investment falls below a floor.
4. **Plain-language recommendations** — what leadership might want to know
   when reviewing the cut. Specifically: which mandatory items are
   displacing discretionary work, and which Band A/B discretionary items are
   below the line and may justify additional budget.

This replaces the legacy Excel views (Project Ranking sheet, Alignment
Analysis sheet) that were error-prone and brittle. The agent-driven version
recomputes from the source records on demand.

---

## Required inputs

```yaml
inputs:
  fiscal_year: <integer>                        # e.g., 2026
  ranked_demands:                               # From demand-intake outputs
    - demand_id: <string>
      title: <string>
      composite_score: <float>                  # 0-1
      composite_band: A | B | C | D
      rank: <integer>                           # Position in ranked list
      mandatory_tier: <bool>                    # True for verified regulatory work
      cy_total_forecast: <float>                # Current FY forecast spend (capex + opex)
      cy_capex: <float>
      cy_opex_one_time: <float>
      cy_opex_ongoing: <float>
      total_investment: <float>                 # Full lifecycle investment
      pillar_scores:                            # From strategic-alignment-scorer
        omnichannel_focus: <1-5>
        unique_brand_platforms: <1-5>
        leading_quality_service: <1-5>
        it_strategy_alignment: <1-5>
      sub_theme_alignments: [<string>]          # Specific sub-themes the demand advances
      investment_category:                       # From demand-classifier
        board_mandated |
        compliance_regulatory |
        risk_avoidance |
        growth |
        new_capabilities_transformation |
        efficiency_scalability |
        cost_reduction |
        cost_avoidance |
        maintenance_of_business
  budget:
    cy_capex_budget: <float>                    # Current FY CapEx budget
    cy_opex_budget: <float>                     # Current FY OpEx budget
    cy_total_budget: <float>                    # Sum for the headline cut
  balance_thresholds:                            # From scoring-config.yaml → portfolio.balance_thresholds
    cost_optimization_max_pct: <float>          # Alert if >X% of portfolio
    technical_debt_max_pct: <float>
    innovation_min_pct: <float>
```

---

## Computation

```python
# Step 1: Separate mandatory and discretionary
mandatory = [d for d in ranked_demands if d.mandatory_tier]
discretionary = [d for d in ranked_demands if not d.mandatory_tier]

# Step 2: Mandatory tier always above the line, in order
funded = list(mandatory)
mandatory_spend = sum(d.cy_total_forecast for d in mandatory)

# Step 3: Discretionary cut by cumulative spend
remaining_budget = budget.cy_total_budget - mandatory_spend
cumulative_discretionary = 0
unfunded = []
for d in discretionary:                         # Already ranked by composite
    if cumulative_discretionary + d.cy_total_forecast <= remaining_budget:
        funded.append(d)
        cumulative_discretionary += d.cy_total_forecast
    else:
        unfunded.append(d)

# Step 4: Track separate capex/opex utilization for the report
capex_used = sum(d.cy_capex for d in funded)
opex_used = sum(d.cy_opex_one_time + d.cy_opex_ongoing for d in funded)
capex_remaining = budget.cy_capex_budget - capex_used
opex_remaining = budget.cy_opex_budget - opex_used

# Step 5: Pillar × investment-category matrix
matrix = {}
for d in funded:                                # Build matrix only for funded set
    primary_pillar = max(d.pillar_scores, key=d.pillar_scores.get)
    if d.pillar_scores[primary_pillar] < 3:
        primary_pillar = "no_strategic_anchor"  # Flag — none of the pillars hit the
                                                # "meaningful alignment" threshold
    cell = (primary_pillar, d.investment_category)
    matrix.setdefault(cell, {"count": 0, "investment": 0.0, "demands": []})
    matrix[cell]["count"] += 1
    matrix[cell]["investment"] += d.cy_total_forecast
    matrix[cell]["demands"].append(d.demand_id)

# Step 6: Portfolio balance flags
total_funded_investment = sum(d.cy_total_forecast for d in funded)
flags = []
category_totals = {}
for d in funded:
    category_totals[d.investment_category] = (
        category_totals.get(d.investment_category, 0) + d.cy_total_forecast
    )
for category, total in category_totals.items():
    pct = total / total_funded_investment if total_funded_investment > 0 else 0
    if category == "cost_reduction" and pct > balance_thresholds.cost_optimization_max_pct:
        flags.append(f"cost_reduction at {pct:.1%} — exceeds {balance_thresholds.cost_optimization_max_pct:.0%} threshold")
    # ... similar for other configured thresholds

# Step 7: Highlight notable items
mandatory_displacement_note = (
    f"{len(mandatory)} mandatory item(s) consume "
    f"${mandatory_spend:,.0f} of the ${budget.cy_total_budget:,.0f} budget "
    f"({mandatory_spend / budget.cy_total_budget:.0%})"
)
high_value_unfunded = [d for d in unfunded if d.composite_band in ("A", "B")]
high_value_unfunded_note = (
    f"{len(high_value_unfunded)} Band A/B discretionary demand(s) are below "
    f"the line. Worth reviewing whether additional budget is justified."
    if high_value_unfunded else None
)
```

---

## Rules

**You MUST:**
- Pin mandatory-tier demands above the line regardless of cumulative spend.
  Mandatory work is not subject to the budget cut at SSB; it displaces
  discretionary work.
- Use `cy_total_forecast` (current FY spend) for the cut, not `total_investment`
  (full lifecycle). The budget reconciliation is per-FY.
- Track CapEx and OpEx separately in the output even though the cut uses the
  combined total. Different approval mechanisms apply to each.
- Compute the matrix on the **funded set only** — the matrix is showing what
  SSB is actually investing in, not what was submitted.
- Use the highest pillar score (≥ 3) as the demand's primary pillar in the
  matrix. If no pillar scores ≥ 3, place the demand in `no_strategic_anchor`
  and flag for review.
- Surface mandatory-tier displacement notes and high-value-unfunded notes
  in the recommendations section. These are the two things leadership
  most needs to see at portfolio level.

**You MUST NOT:**
- Recompute composite scores. The skill consumes scored demands; it does not
  re-score them. If a score seems wrong, flag for review — do not silently
  adjust.
- Apply the budget cut to mandatory-tier demands. If mandatory spend exceeds
  the budget by itself (an extreme but possible scenario), flag it as a
  budget alert — do not start cutting mandatory work.
- Reorder demands within either the funded or unfunded set. Ranking is set
  by the demand-scorer; this skill respects it.
- Hide unfunded high-value (Band A/B) demands. They should appear prominently
  in the report — the whole point of the cut is to make the decision visible.
- Average pillar scores into the matrix — use the primary pillar only
  (highest-scoring pillar where score ≥ 3). Averaging would dilute the
  signal of what the demand actually advances.

---

## Output

```yaml
fiscal_year: <integer>
budget:
  cy_total: <float>
  cy_capex: <float>
  cy_opex: <float>
funded:
  count: <integer>
  total_investment: <float>
  capex_used: <float>
  opex_used: <float>
  capex_remaining: <float>
  opex_remaining: <float>
  demands:                                       # In rank order
    - demand_id: <string>
      title: <string>
      rank: <integer>
      band: <string>
      composite_score: <float>
      cy_total_forecast: <float>
      cumulative_spend: <float>                  # Running total at this rank
      budget_variance: <float>                   # Remaining budget after this demand
      mandatory_tier: <bool>
      primary_pillar: <string>
      investment_category: <string>
unfunded:
  count: <integer>
  total_investment: <float>
  demands:
    - demand_id: <string>
      title: <string>
      rank: <integer>
      band: <string>
      composite_score: <float>
      cy_total_forecast: <float>
      shortfall: <float>                         # How much over budget this demand pushed
      mandatory_tier: <bool>                     # Always false in unfunded; would be a budget alert
      primary_pillar: <string>
      investment_category: <string>
pillar_investment_matrix:
  # 2D structure: pillar → investment_category → {count, investment, demand_ids}
  omnichannel_focus:
    growth:
      count: <integer>
      investment: <float>
      demand_ids: [<string>]
    new_capabilities_transformation:
      count: <integer>
      investment: <float>
      demand_ids: [<string>]
    # ...
  unique_brand_platforms:
    # ...
  leading_quality_service:
    # ...
  it_strategy_alignment:
    # ...
  no_strategic_anchor:                           # Demands with no pillar scoring ≥ 3
    # ...
portfolio_balance_flags:
  - category: <string>
    actual_pct: <float>
    threshold_pct: <float>
    direction: above | below
    message: <string>
recommendations:
  mandatory_displacement_note: <string>          # "N mandatory items consume $X of $Y budget (Z%)"
  high_value_unfunded_note: <string|null>        # "M Band A/B discretionary demands below the line"
  no_strategic_anchor_count: <integer>           # If > 0, flag for strategic-alignment-scorer review
  capex_under_utilization: <bool>                # CapEx remaining > 20% of CapEx budget
  opex_under_utilization: <bool>                 # Same for OpEx
generated_at: <ISO8601>
```

---

## Companion HTML report

The skill produces a YAML output (above) and an HTML companion report for
human consumption. The HTML report has four sections:

1. **Headline cut** — funded count, unfunded count, budget utilization, top
   mandatory displacements
2. **Funded list** — ranked table with cumulative spend, budget variance,
   mandatory-tier flag
3. **Unfunded list** — ranked table with shortfall column; Band A/B rows
   visually highlighted
4. **Pillar × investment-category matrix** — visual grid; cells colored by
   investment intensity; mandatory-tier cells annotated. Bottom row shows
   pillar totals; right column shows category totals.

The HTML report uses the same SSB navy/gold brand as other agent-suite
HTML deliverables. The YAML output is the machine-readable record.

---

## When to invoke this skill

- **Quarterly portfolio review** — DPC invokes against the current ranked
  demand list and the CY budget. Output drives the budget cut conversation
  with leadership.
- **After a mandatory-tier insertion** — when override #2 fires (regulatory
  auto-prioritization), the demand-intake agent invokes this skill to
  recompute the cut and identify which discretionary projects moved below
  the line. The output drives the displacement notifications (DISP-XXXX-*).
- **On demand by leadership** — ad-hoc, when leadership wants to see the
  current portfolio shape.

---

## Open follow-ups

- TODO T45 tracks the initial build of this skill (referenced in TODO.md).
- The skill assumes `investment_category` is set on every demand. Until the
  demand-classifier reliably produces this, the matrix will have a fallback
  `unclassified` cell. The classifier rubric should be tightened over time.
- The skill currently uses primary pillar only for matrix placement. If
  leadership wants to see multi-pillar demands appear in multiple cells
  (with proportional spend), that's a feature request — flag for review.
