# Eval: kpi-designer metric quality

**Agent:** `po.kpi-designer`
**Pass threshold:** 80%
**Sample size:** 8 seed inputs per run.

## What this measures
Does the KPI designer produce metrics that are measurable, connected to the business
problem, and have a baseline + target?

## Grading criteria

1. Every KPI has: name, current baseline, target value, measurement method, measurement frequency
2. KPIs trace to the benefit type from the demand (cost reduction → cost KPI, risk reduction → risk KPI)
3. KPIs are outcome-focused (not output-focused: "% uptime" > "number of deployments")
4. Baseline sourced from actual data references — not invented ("currently X based on [source]")
5. Targets are achievable relative to the effort estimate (not aspirational without justification)
6. At least one leading indicator and one lagging indicator per demand

## Seed inputs
| Seed | Benefit type | Expected KPIs |
|---|---|---|
| DEM-FIXTURE-KP-01.yaml | Cost reduction | Cost per order, manual processing hours |
| DEM-FIXTURE-KP-02.yaml | Risk reduction (security) | MTTD, incident count, compliance score |
| DEM-FIXTURE-KP-03.yaml | Revenue growth | Channel conversion rate, order volume |
| DEM-FIXTURE-KP-04.yaml | Efficiency | Processing time, error rate |
