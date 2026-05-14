#!/usr/bin/env python3
"""
SSB Agent Suite — Eval Runner
Runs all available evals and produces a summary report.

Usage:
  python3 tests/evals/run_evals.py                    # all evals
  python3 tests/evals/run_evals.py --phase 0          # Phase 0 evals only
  python3 tests/evals/run_evals.py --phase 1          # Phase 1 evals only
  python3 tests/evals/run_evals.py --eval roi-analyst # single eval
  python3 tests/evals/run_evals.py --list             # list all available evals

Status: each eval's eval.py is a stub until implemented during the T44 pilot.
This runner discovers and invokes them; stubs will raise NotImplementedError
and be counted as SKIP.

Each eval.py must:
  - Be importable
  - Expose a `run() -> dict` function that returns:
    {
      'eval_id': str,
      'run_at': ISO8601,
      'model': str,
      'n_inputs': int,
      'n_passed': int,
      'pass_rate': float,    # n_passed / n_inputs
      'threshold': float,    # from README.md
      'status': 'PASS' | 'FAIL' | 'SKIP',
      'failures': [{'input': str, 'reason': str}],
    }
"""

import pathlib
import importlib.util
import sys
import json
import argparse
from datetime import datetime

BASE = pathlib.Path(__file__).parent.parent.parent
EVALS_DIR = pathlib.Path(__file__).parent

# Eval registry: (eval_dir_name, phase)
EVAL_REGISTRY = [
    # Phase 0 sub-agents
    ("effort-cost-estimator",         0),
    ("roi-analyst",                    0),
    ("strategic-alignment-scorer",     0),
    ("delivery-risk-assessor",         0),
    ("risk-avoidance-scorer",          0),
    ("dependency-impact-analyzer",     0),
    ("demand-classifier",              0),
    ("vendor-engagement-coordinator",  0),
    ("phase-0-integration",            0),
    # Phase 1 sub-agents
    ("stakeholder-mapper",             1),
    ("stakeholder-interviewer",        1),
    ("business-analyst",               1),
    ("smart-requirements-validator",   1),
    ("mvp-scoper",                     1),
    ("acceptance-criteria-writer",     1),
    ("kpi-designer",                   1),
    ("phase-1-integration",            1),
]


def load_eval(eval_name: str):
    """Load an eval's run() function, or return None if eval.py doesn't exist."""
    eval_path = EVALS_DIR / eval_name / "eval.py"
    if not eval_path.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"eval_{eval_name}", eval_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, 'run', None)


def run_eval(eval_name: str) -> dict:
    """Run a single eval, return its result dict."""
    run_fn = load_eval(eval_name)
    if run_fn is None:
        return {
            'eval_id': eval_name,
            'run_at': datetime.utcnow().isoformat() + 'Z',
            'status': 'SKIP',
            'reason': 'eval.py not yet implemented (stub)',
            'pass_rate': None,
            'threshold': None,
        }
    try:
        result = run_fn()
        return result
    except NotImplementedError as e:
        return {
            'eval_id': eval_name,
            'run_at': datetime.utcnow().isoformat() + 'Z',
            'status': 'SKIP',
            'reason': f'eval.py is a stub: {str(e)[:100]}',
            'pass_rate': None,
            'threshold': None,
        }
    except Exception as e:
        return {
            'eval_id': eval_name,
            'run_at': datetime.utcnow().isoformat() + 'Z',
            'status': 'ERROR',
            'reason': str(e)[:200],
            'pass_rate': None,
            'threshold': None,
        }


def print_summary(results: list[dict]):
    passed  = sum(1 for r in results if r['status'] == 'PASS')
    failed  = sum(1 for r in results if r['status'] == 'FAIL')
    skipped = sum(1 for r in results if r['status'] == 'SKIP')
    errored = sum(1 for r in results if r['status'] == 'ERROR')
    total   = len(results)

    print(f"\n{'━'*60}")
    print(f"  SSB Eval Suite")
    print(f"{'━'*60}")
    print(f"  {passed} PASS  ·  {failed} FAIL  ·  {skipped} SKIP  ·  {errored} ERROR")
    print(f"  {total} evals total")
    print(f"{'━'*60}")

    if failed or errored:
        print("\nFAILURES/ERRORS:")
        for r in results:
            if r['status'] in ('FAIL', 'ERROR'):
                rate = f"{r['pass_rate']:.0%}" if r['pass_rate'] is not None else "n/a"
                thresh = f"{r['threshold']:.0%}" if r['threshold'] is not None else "n/a"
                print(f"  ✗ [{r['eval_id']}] pass_rate={rate} threshold={thresh}")
                if r.get('failures'):
                    for f in r['failures'][:3]:
                        print(f"      {f.get('input', '?')}: {f.get('reason', '?')[:80]}")
        print()

    if skipped:
        print(f"  {skipped} evals skipped (eval.py stubs — implement during T44 pilot)")
        print()


def main():
    parser = argparse.ArgumentParser(description='SSB Eval Runner')
    parser.add_argument('--phase', type=int, choices=[0, 1],
                        help='Run only Phase 0 or Phase 1 evals')
    parser.add_argument('--eval', type=str, help='Run a single eval by name')
    parser.add_argument('--list', action='store_true', help='List all evals')
    parser.add_argument('--json', action='store_true', help='Output results as JSON')
    args = parser.parse_args()

    if args.list:
        print(f"{'Eval':<40} {'Phase':<8} {'eval.py'}")
        print('-' * 60)
        for name, phase in EVAL_REGISTRY:
            has_impl = (EVALS_DIR / name / "eval.py").exists()
            print(f"  {name:<38} Phase {phase}  {'✓ implemented' if has_impl else '○ stub'}")
        return

    # Select evals to run
    to_run = EVAL_REGISTRY
    if args.phase is not None:
        to_run = [(n, p) for n, p in EVAL_REGISTRY if p == args.phase]
    if args.eval:
        to_run = [(n, p) for n, p in EVAL_REGISTRY if n == args.eval]
        if not to_run:
            print(f"Unknown eval: {args.eval}")
            sys.exit(1)

    results = []
    for name, phase in to_run:
        sys.stdout.write(f"  Running {name}... ")
        sys.stdout.flush()
        result = run_eval(name)
        results.append(result)
        status = result['status']
        print(status)

    if args.json:
        out = {
            'run_at': datetime.utcnow().isoformat() + 'Z',
            'results': results,
        }
        print(json.dumps(out, indent=2))
    else:
        print_summary(results)

    has_fail = any(r['status'] in ('FAIL', 'ERROR') for r in results)
    sys.exit(1 if has_fail else 0)


if __name__ == '__main__':
    main()
