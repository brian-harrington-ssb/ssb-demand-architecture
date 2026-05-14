# Eval: risk-avoidance-scorer accuracy

**What this measures:** Does `di.risk-avoidance-scorer` produce correct, well-evidenced sub-scores?

**Pass threshold:** 80% of scored demands must pass all grading criteria.

**Sample size:** Minimum 10 seed inputs per run (currently 5 stubs — expand during pilot T44).

---

## Grading criteria (all must pass for a demand to count as a pass)

1. All four sub-scores present: compliance_regulatory_reduction, safety_risk_reduction, security_risk_reduction, operational_supply_chain_reduction
2. Dimension score = average of four sub-scores (within 0.05 tolerance for rounding)
3. For any sub-score ≥ 3: risk_reduction_evidence is non-empty with at least one cited ID
4. Safety_risk_reduction = 1 for non-safety demands (infrastructure, IT, data) with appropriate rationale
5. No conflation of security_impacts (delivery_risk) with security_risk_reduction — if a demand introduces security risk but doesn't reduce existing security risk, both should score 1 independently
6. Regulatory-compliance demand_type does not produce safety_risk_reduction ≥ 3 without safety evidence

---

## Seed inputs (to be expanded during pilot T44)

Five stubs — replace with real SSB demands from the pilot.

| Seed | Demand type | Expected profile |
|---|---|---|
| `seed-inputs/DEM-FIXTURE-RA-01.yaml` | NIST CSF (regulatory/security) | compliance=5, safety=1, security=5, ops=3 → avg 3.5 |
| `seed-inputs/DEM-FIXTURE-RA-02.yaml` | E-commerce checkout redesign (no risk reduction) | All 1s → avg 1.0 |
| `seed-inputs/DEM-FIXTURE-RA-03.yaml` | Safety system upgrade | compliance=1, safety=5, security=2, ops=3 → avg 2.75 |
| `seed-inputs/DEM-FIXTURE-RA-04.yaml` | Data platform migration (ops risk reduction) | compliance=2, safety=1, security=2, ops=5 → avg 2.5 |
| `seed-inputs/DEM-FIXTURE-RA-05.yaml` | PCI-DSS gap remediation | compliance=5, safety=1, security=5, ops=2 → avg 3.25 |

---

## eval.py (stub — to be implemented)

```python
#!/usr/bin/env python3
"""
Eval: risk-avoidance-scorer accuracy
Calls di.risk-avoidance-scorer on each seed input and grades the output.
Run: python3 tests/evals/risk-avoidance-scorer/eval.py [--model MODEL]
"""
import pathlib
import yaml
import json
from datetime import datetime

EVAL_ID = "risk-avoidance-scorer-accuracy"
THRESHOLD = 0.80

SEEDS = pathlib.Path(__file__).parent / "seed-inputs"
EXPECTED = pathlib.Path(__file__).parent / "expected-outputs"
RESULTS = pathlib.Path(__file__).parent / "results"
RESULTS.mkdir(exist_ok=True)

def grade(output: dict, expected: dict) -> tuple[bool, list[str]]:
    """Grade a single scorer output. Returns (pass, list_of_failures)."""
    failures = []

    # 1. All four sub-scores present
    required = ['compliance_regulatory_reduction', 'safety_risk_reduction',
                'security_risk_reduction', 'operational_supply_chain_reduction']
    sub_scores = output.get('sub_scores', {})
    for key in required:
        if key not in sub_scores:
            failures.append(f"Missing sub-score: {key}")

    if failures:
        return False, failures

    # 2. Dimension score = average of sub-scores
    scores = [sub_scores[k] for k in required]
    expected_avg = round(sum(scores) / len(scores), 2)
    actual_score = output.get('score', 0)
    if abs(actual_score - expected_avg) > 0.05:
        failures.append(f"Dimension score {actual_score} ≠ avg {expected_avg}")

    # 3. Evidence required for sub-score ≥ 3
    evidence = output.get('risk_reduction_evidence', [])
    high_scores = [k for k, v in sub_scores.items() if v >= 3]
    if high_scores and not evidence:
        failures.append(f"Sub-scores ≥ 3 ({high_scores}) but risk_reduction_evidence is empty")

    # 4. Safety = 1 for non-safety demands (if seed flags as non-safety)
    expected_data = expected or {}
    if expected_data.get('expect_safety_1') and sub_scores.get('safety_risk_reduction', 0) > 1:
        failures.append(f"Expected safety_risk_reduction=1 for non-safety demand, got {sub_scores['safety_risk_reduction']}")

    return len(failures) == 0, failures

def run_eval():
    # TODO: call Claude with each seed input and collect outputs
    # For now, raises NotImplementedError until fully implemented in T44 pilot
    raise NotImplementedError(
        "eval.py is a stub. Implement by:\n"
        "1. Loading each seed from seed-inputs/\n"
        "2. Calling di.risk-avoidance-scorer via the Claude API or test harness\n"
        "3. Collecting outputs and calling grade() on each\n"
        "4. Writing timestamped results to results/\n"
        "See tests/README.md for the eval contract."
    )

if __name__ == "__main__":
    run_eval()
```

---

## Expected outputs (stubs — to be filled during pilot T44)

Each `expected-outputs/DEM-FIXTURE-RA-XX.yaml` should contain:
- The expected sub-scores (or acceptable ranges)
- Whether safety_risk_reduction is expected to be 1
- Whether evidence is expected to be present
- The expected dimension score range

These are filled in after the first real eval run — they capture what a "good" output looks like so future runs can detect regressions.
