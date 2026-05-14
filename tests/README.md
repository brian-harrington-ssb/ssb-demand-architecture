# SSB Architecture Agent Suite — Testing

**Policy:** Any new agent feature, override, skill, or sub-agent requires all three test layers before it is considered done. No exceptions.

---

## The three test layers

### Layer 1 — Unit tests (static + logic)

**What:** Does the code/config/spec have the right structure and produce correct outputs for known inputs?

**Two kinds:**

**Tier 1 (static)** — `tests/suite/run_tests.py::tier1_*`
Reads actual files and checks they contain required markers, keys, or structures. Runs in < 2 seconds. Catches typos in config keys, missing required fields, wrong agent references. These must pass before any commit.

**Tier 2 (logic)** — `tests/suite/run_tests.py::tier2_*`
Runs actual Python logic against config values and fixture data. Checks arithmetic (composite formula), threshold logic (band assignment), eligibility rules (enhancement conditions). These are the first thing to run when changing scoring-related code.

**Run:**
```bash
python3 tests/suite/run_tests.py              # all tiers
python3 tests/suite/run_tests.py --tier 1     # static only (fastest)
python3 tests/suite/run_tests.py --tier 2     # logic only
python3 tests/suite/run_tests.py --json       # writes results.json for dashboard
```

**Behavioral specs** — `tests/unit/pipeline/test-phase0-agents.md` and `test-pipeline-agents.md`
Prompt-level descriptions of what each agent should do for a given input. Not executable by the runner — these are the human-readable contract for what an agent must do. Use them when adding a new sub-agent: write the spec first, implement second.

**Naming for new unit tests:**
- Tier 1 static: `T1-XXX` (next available after T1-43 currently)
- Tier 2 logic: `T2-XXX` (next available after T2-104 currently)
- Phase 0 behavioral: `P0-XXX` (next available after P0-FIX-09 currently)
- Phase 1+ behavioral: `PO-XXX`, `GATE-XXX`, `TRACE-XXX`, etc.

---

### Layer 2 — Evals

**What:** Does the agent produce good outputs on real-world-shaped inputs? Evals are qualitative or quantitative assessments of actual LLM output quality — they require running Claude.

**Location:** `tests/evals/`

**Structure:** One subdirectory per agent or feature being evaluated.

```
tests/evals/
  scoring-accuracy/       ← Does the scorer produce correct sub-scores on seed demands?
  coaching-quality/       ← Does the coaching response meet the quality bar?
  triage-targeting/       ← Does the questionnaire target only genuinely missing fields?
  regulatory-verification/← Does the verifier correctly classify obligation citations?
  risk-avoidance-evidence/← Does the scorer correctly require evidence for sub-scores ≥ 3?
```

**Each eval directory contains:**
- `README.md` — what the eval measures, what "pass" means, sample size, and the threshold
- `seed-inputs/` — demand records or partial records to score
- `expected-outputs/` — what a correct output looks like (used as reference for grading)
- `eval.py` — the eval runner (calls Claude, grades output, emits a score)
- `results/` — timestamped eval run results (not committed; in .gitignore)

**Format for eval results:**
```yaml
eval_id: scoring-accuracy
run_at: 2026-08-01T09:00:00Z
model: claude-sonnet-4-20250514
n_inputs: 20
pass_rate: 0.85    # Must be ≥ the threshold in README.md
threshold: 0.80
status: PASS
failures:          # List of inputs where output did not meet the bar
  - input: seed-inputs/DEM-FIXTURE-003.yaml
    reason: "risk_avoidance.safety_risk_reduction scored 3 without evidence citation"
```

**Policy:** Evals run before any rubric change to a sub-agent AGENT.md is merged. A rubric change that causes an eval to drop below its threshold is a regression and must be fixed.

---

### Layer 3 — Backtests

**What:** Does the new model produce sensible rankings when run against historical SSB portfolio data?

**Location:** `tests/backtests/`

**The primary backtest:** Run the v2.2 scoring model against the 27-project SSB portfolio from `Project_Prioritization_Tool.xlsx` and compare the resulting rankings to:
1. The Excel rankings (to verify consistency or identify intentional improvements)
2. Human judgments from the pilot validation (T44)

**Structure:**
```
tests/backtests/
  ssb-portfolio-2026/
    README.md                ← What the backtest measures; acceptance criteria
    demands/                 ← The 27 SSB demands as DEM-XXXX demand records
    baseline-rankings.yaml   ← The current Excel rankings (for comparison)
    expected-deltas.yaml     ← Known intentional differences (e.g. P64 bug correction)
    backtest.py              ← Runner: scores all 27, compares to baseline, reports deltas
    results/                 ← Timestamped run results (not committed)
```

**What constitutes a backtest pass:**
- All 27 demands produce valid composite scores with no errors
- Rank correlation (Spearman's ρ) between agent rankings and human-validated rankings ≥ 0.70
- All known Excel bugs (P64/P65 normalization error) are corrected in agent output
- No demand that experts rate as top-5 falls below Band B
- No demand that experts rate as bottom-5 scores above Band C

**Policy:** Backtest runs when:
1. The composite formula changes (weights, normalization, band thresholds)
2. Any sub-agent rubric changes that could affect many demands at once
3. Before the first production use of Phase 0 scoring at SSB

---

## Policy for new features

When you add a new agent, skill, dimension, or override rule, you MUST:

1. **Write behavioral spec first** — add to the relevant `test-*.md` before writing any AGENT.md. The spec is the contract.
2. **Add Tier 1 static tests** — at minimum, check the new file/config key exists and has required sub-fields. Add to `run_tests.py`.
3. **Add Tier 2 logic tests** — for any new arithmetic (composite, thresholds, eligibility rules). Add to `run_tests.py`.
4. **Add an eval** — create a new subdirectory in `tests/evals/` with at least 5 seed inputs and a clear pass threshold.
5. **Trigger backtest** — if the change could affect scoring across the whole portfolio (rubric change, weight change), run the backtest before merging.

**The tests you skip today become the production incidents you explain tomorrow.**

---

## Running everything

```bash
# Fastest — static checks only (always run before commit)
python3 tests/suite/run_tests.py --tier 1

# Full unit test suite (149 tests, ~3 seconds)
python3 tests/suite/run_tests.py

# List all evals
python3 tests/evals/run_evals.py --list

# Run all evals (currently all SKIP — implement eval.py files in T52)
python3 tests/evals/run_evals.py

# Run Phase 0 evals only
python3 tests/evals/run_evals.py --phase 0

# Run a single eval
python3 tests/evals/run_evals.py --eval risk-avoidance-scorer

# Phase 0 scoring backtest (requires demand records — see T44)
python3 tests/backtests/ssb-portfolio-2026/backtest.py
```

---

## Current test coverage

| Phase | Sub-agents | Unit tests | Eval (README) | Eval (running) | Backtest |
|---|---|---|---|---|---|
| Phase 0 | 9 | ✓ 149 pass | ✓ 9 evals defined | ○ stubs (T52) | ○ stub (T44) |
| Phase 1 | 9 | ✓ behavioral specs | ✓ 9 evals defined | ○ stubs (T52) | ○ stub |
| Integration | both | ✓ gate tests | ✓ 2 evals defined | ○ stubs (T52) | — |

**Legend:** ✓ = done and running · ○ = defined but not yet implemented

---

## Open work

| Item | Priority | TODO | Notes |
|---|---|---|---|
| Implement eval.py files for all 18 evals | High | T52 | criteria and structure are defined; needs T44 seed inputs |
| Create test fixtures (`tests/fixtures/demands/`) | High | T04 | 6 synthetic demand records for all routing paths |
| Populate SSB portfolio backtest demand records | High | T44 | 27 demand records from Project_Prioritization_Tool.xlsx |
| Add Phase 1 human grading rubric | Medium | — | tests/backtests/ssb-phase1-2026/grading-rubric.yaml |
| Extend smart-requirements-validator eval | Medium | T52 | Has ground-truth pairs; easiest eval to automate first |
