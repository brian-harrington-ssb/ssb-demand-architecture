# Backtest: SSB portfolio 2026 (27 projects)

**What this measures:** Does the v2.2 scoring model produce sensible rankings when run against SSB's actual current portfolio?

**Primary purpose:** Pilot validation for T44 — compare agent rankings to Excel rankings, identify intentional corrections (bugs fixed) vs unintended divergences (calibration issues).

**Status:** STUB — demands/ directory is empty pending T44 pilot run. The 27 SSB demand records need to be created from `Project_Prioritization_Tool.xlsx`.

---

## Acceptance criteria

All must pass for the backtest to be considered valid:

1. All 27 demands score without errors
2. Rank correlation (Spearman's ρ) between agent rankings and human-validated rankings ≥ 0.70
3. Known Excel bugs corrected in agent output:
   - P64 (Amazon API Integration): Excel shows composite 1.625 (out-of-range, data entry error). Agent should score ≤ 1.0 composite. This demand should NOT rank #1.
   - P65 (Simmons Website): Excel shows composite 1.325 (out-of-range). Agent should score ≤ 1.0 composite.
4. No demand that subject-matter experts rate as top-5 falls below Band B
5. No demand that subject-matter experts rate as bottom-5 scores above Band C
6. All mandatory-tier demands (Compliance/Regulatory, Board Mandated) rank above all discretionary demands

---

## File structure

```
tests/backtests/ssb-portfolio-2026/
  README.md                        ← This file
  demands/                         ← 27 demand records (EMPTY — create during T44)
    DEM-FIXTURE-B-001.yaml         ← First SSB demand
    DEM-FIXTURE-B-002.yaml
    ...
    DEM-FIXTURE-B-027.yaml
  baseline-rankings.yaml           ← Current Excel rankings (EMPTY — fill from Excel)
  expected-deltas.yaml             ← Known intentional differences (see below)
  backtest.py                      ← Runner (stub — see below)
  results/                         ← Timestamped run results (not committed)
```

---

## expected-deltas.yaml (pre-populated with known Excel bugs)

```yaml
# Known intentional differences between agent output and Excel output.
# These are EXPECTED to differ — they represent fixes, not regressions.
expected_deltas:
  - demand: P64-amazon-api-integration
    excel_rank: 1
    excel_composite: 1.625
    reason: "Excel data entry error — raw scores entered in weighted-score columns. Agent should score correctly."
    expected_agent_behavior: "Composite ≤ 1.0, rank far below #1"

  - demand: P65-simmons-website
    excel_rank: 2
    excel_composite: 1.325
    reason: "Excel data entry error — same issue as P64."
    expected_agent_behavior: "Composite ≤ 1.0, rank far below #2"
```

---

## Creating demand records (T44 instructions)

For each of the 27 projects in `Project_Prioritization_Tool.xlsx`:
1. Read the project's name, scores, and investment category from the Excel
2. Create a `DEM-FIXTURE-B-XXX.yaml` demand record with the project's details
3. At minimum, populate: title, demand_type, investment_category, affected_systems (best guess), regulatory_flag (based on investment category), urgency_claimed

You don't need perfect demand records — the backtest is about whether the RANKING is sensible, not whether every detail is correct.

---

## backtest.py (stub)

```python
#!/usr/bin/env python3
"""
Backtest: SSB portfolio 2026 (27 projects)
Scores all 27 demands and compares rankings to the Excel baseline.

Run: python3 tests/backtests/ssb-portfolio-2026/backtest.py [--model MODEL]
"""
import pathlib
import yaml
import json
from datetime import datetime
from scipy.stats import spearmanr  # pip install scipy

BACKTEST_ID = "ssb-portfolio-2026"
RHO_THRESHOLD = 0.70

BASE = pathlib.Path(__file__).parent
DEMANDS = BASE / "demands"
BASELINE = BASE / "baseline-rankings.yaml"
EXPECTED_DELTAS = BASE / "expected-deltas.yaml"
RESULTS = BASE / "results"
RESULTS.mkdir(exist_ok=True)


def load_demands():
    return [yaml.safe_load(f.read_text()) for f in sorted(DEMANDS.glob("*.yaml"))]


def score_demand(demand: dict) -> dict:
    """Call di.demand-intake scoring for a single demand. Returns scored assessment."""
    # TODO: call the demand-scorer skill via the Claude API or test harness
    raise NotImplementedError(
        "Implement by calling the demand-scorer skill on the demand record.\n"
        "See tests/README.md and CLAUDE.md for the API pattern."
    )


def rank_demands(scored: list[dict]) -> list[tuple[str, float]]:
    """Return list of (demand_id, composite_score) sorted by score descending."""
    return sorted(
        [(d['demand_id'], d['composite_score']) for d in scored],
        key=lambda x: x[1],
        reverse=True
    )


def check_known_bugs(ranked: list[tuple[str, float]]) -> list[str]:
    """Check that known Excel bugs are corrected."""
    failures = []
    deltas = yaml.safe_load(EXPECTED_DELTAS.read_text()).get('expected_deltas', [])

    for delta in deltas:
        demand_id = delta['demand']
        agent_composite = next((score for did, score in ranked if demand_id in did), None)
        if agent_composite is None:
            failures.append(f"Demand {demand_id} not found in agent output")
            continue
        if agent_composite > 1.0:
            failures.append(f"{demand_id}: agent composite {agent_composite} > 1.0 (Excel bug not corrected)")

    return failures


def run_backtest():
    if not DEMANDS.exists() or not list(DEMANDS.glob("*.yaml")):
        raise RuntimeError(
            "No demand records found in tests/backtests/ssb-portfolio-2026/demands/\n"
            "Create demand records from Project_Prioritization_Tool.xlsx per README instructions (T44)."
        )

    demands = load_demands()
    scored = [score_demand(d) for d in demands]
    ranked = rank_demands(scored)

    # Load baseline
    baseline = yaml.safe_load(BASELINE.read_text())
    baseline_order = [entry['demand_id'] for entry in baseline.get('rankings', [])]

    # Spearman correlation
    agent_order = [did for did, _ in ranked]
    if len(agent_order) == len(baseline_order):
        agent_ranks = {did: i for i, did in enumerate(agent_order)}
        baseline_ranks = {did: i for i, did in enumerate(baseline_order)}
        common = [did for did in agent_order if did in baseline_ranks]
        a_ranks = [agent_ranks[did] for did in common]
        b_ranks = [baseline_ranks[did] for did in common]
        rho, p_value = spearmanr(a_ranks, b_ranks)
    else:
        rho = 0.0
        p_value = 1.0

    # Check known bugs
    bug_failures = check_known_bugs(ranked)

    # Results
    result = {
        'backtest_id': BACKTEST_ID,
        'run_at': datetime.utcnow().isoformat() + 'Z',
        'n_demands': len(demands),
        'spearman_rho': round(rho, 4),
        'rho_threshold': RHO_THRESHOLD,
        'rho_pass': rho >= RHO_THRESHOLD,
        'known_bug_corrections': len(bug_failures) == 0,
        'known_bug_failures': bug_failures,
        'ranked': [{'demand_id': did, 'composite': score} for did, score in ranked],
        'status': 'PASS' if (rho >= RHO_THRESHOLD and not bug_failures) else 'FAIL'
    }

    out = RESULTS / f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_results.yaml"
    out.write_text(yaml.dump(result, default_flow_style=False))
    print(f"Status: {result['status']}")
    print(f"Spearman ρ: {rho:.4f} (threshold: {RHO_THRESHOLD})")
    print(f"Known bug corrections: {'PASS' if not bug_failures else 'FAIL'}")
    if bug_failures:
        for f in bug_failures:
            print(f"  ✗ {f}")
    print(f"\nResults written to: {out}")


if __name__ == "__main__":
    run_backtest()
```
