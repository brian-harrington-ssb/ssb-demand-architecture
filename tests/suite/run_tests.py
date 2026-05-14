#!/usr/bin/env python3
"""
SSB Phase 0 Test Suite — Tier 1 (static) + Tier 2 (fixture logic)
Run: python tests/suite/run_tests.py [--json] [--tier 1|2|all]

Exits 0 if all tests pass, 1 if any fail.
With --json: writes results to tests/suite/results.json (consumed by dashboard).
"""

import pathlib, yaml, re, json, sys, argparse, datetime, math
from dataclasses import dataclass, field, asdict
from typing import Optional

BASE = pathlib.Path(__file__).parent.parent.parent
RESULTS_FILE = BASE / "tests/suite/results.json"

# ── Result primitives ────────────────────────────────────────────────────────

@dataclass
class TestResult:
    id: str
    tier: int
    category: str
    name: str
    status: str          # PASS | FAIL | WARN | SKIP
    detail: str = ""
    expected: str = ""
    found: str = ""

results: list[TestResult] = []

def t(id, tier, category, name, ok, detail="", expected="", found=""):
    status = "PASS" if ok else "FAIL"
    results.append(TestResult(id, tier, category, name, status, detail, expected, found))
    return ok

def warn(id, tier, category, name, detail=""):
    results.append(TestResult(id, tier, category, name, "WARN", detail))

def skip(id, tier, category, name, detail=""):
    results.append(TestResult(id, tier, category, name, "SKIP", detail))


# ── Helpers ──────────────────────────────────────────────────────────────────

def read(rel):
    return (BASE / rel).read_text()

def read_yaml(rel):
    return yaml.safe_load((BASE / rel).read_text())

def prose_lines(text):
    """Lines that aren't agent_id/display_name/code/URL lines."""
    out = []
    in_fence = False
    for line in text.split('\n'):
        if line.strip().startswith('```'):
            in_fence = not in_fence
        if in_fence:
            continue
        if any(x in line for x in ['agent_id:', 'display_name:', '`product-owner`',
                                    'product-owner', 'po.', 'href=']):
            continue
        out.append(line)
    return out


# ════════════════════════════════════════════════════════════════════════════
#  TIER 1 — STATIC SPEC VALIDATION
# ════════════════════════════════════════════════════════════════════════════

def tier1_scoring_config():
    cat = "Scoring config"
    cfg = read_yaml('shared/artifacts/demands/scoring-config.yaml')

    # T1-01: weights sum to 1.0
    w = cfg.get('weights', {})
    total = sum(w.values())
    t('T1-01', 1, cat, "Weights sum to 1.0",
      abs(total - 1.0) < 0.001,
      expected="1.0", found=str(round(total, 4)))

    # T1-02: all four weight keys present (v2.2 model)
    t('T1-02', 1, cat, "All four weight keys present (roi/strategic_alignment/delivery_risk/risk_avoidance)",
      all(k in w for k in ['roi', 'strategic_alignment', 'delivery_risk', 'risk_avoidance']),
      found=str(list(w.keys())))

    # T1-03: bands defined
    bands = cfg.get('bands', {})
    t('T1-03', 1, cat, "Bands A/B/C/D defined",
      all(k in bands for k in ['A', 'B', 'C', 'D']),
      found=str(list(bands.keys())))

    # T1-04: enhancement_classification block present (v2.2: moved to overrides.enhancement_classification)
    enh = cfg.get('overrides', {}).get('enhancement_classification', {})
    t('T1-04', 1, cat, "overrides.enhancement_classification block present",
      bool(enh),
      found="missing" if not enh else "present")

    # T1-05: seasonal block with freeze windows
    seasonal = cfg.get('seasonal', {})
    windows = seasonal.get('change_freeze_windows', [])
    t('T1-05', 1, cat, "seasonal.change_freeze_windows present (≥2 windows)",
      len(windows) >= 2,
      expected="≥2", found=str(len(windows)))

    # T1-06: holiday_peak window exists
    names = [w.get('name') for w in windows if isinstance(w, dict)]
    t('T1-06', 1, cat, "holiday_peak and q4_close freeze windows defined",
      'holiday_peak' in names and 'q4_close' in names,
      expected="holiday_peak and q4_close", found=str(names))


def tier1_agents():
    cat = "Phase 0 agents"
    agent_paths = list((BASE / 'agents/demand-intake').rglob('AGENT.md'))

    required_sections = ['## ', 'MUST NOT', 'output', 'NOT DOCUMENTED']

    for p in sorted(agent_paths):
        name = p.parent.name
        c = p.read_text()

        # T1-10x: each agent has MUST NOT section
        t(f'T1-10-{name[:8]}', 1, cat, f"{name}: has MUST NOT section",
          'MUST NOT' in c or 'You MUST NOT' in c,
          found="no MUST NOT section" if 'MUST NOT' not in c else "present")

        # T1-11x: no stale 'Product Owner' in prose
        stale = [l for l in prose_lines(c) if 'Product Owner' in l
                 and 'EA Business Requirements Lead' not in l]
        t(f'T1-11-{name[:8]}', 1, cat, f"{name}: no stale 'Product Owner' in prose",
          len(stale) == 0,
          found=stale[0].strip()[:80] if stale else "clean")

        # T1-12x: no stale 'PO spec' in prose
        stale_po = [l for l in prose_lines(c) if 'PO spec' in l]
        t(f'T1-12-{name[:8]}', 1, cat, f"{name}: no stale 'PO spec'",
          len(stale_po) == 0,
          found=stale_po[0].strip()[:80] if stale_po else "clean")

        # T1-13x: sub-agents have [NOT DOCUMENTED] gap handling
        if 'sub-agents' in str(p):
            t(f'T1-13-{name[:8]}', 1, cat, f"{name}: has [NOT DOCUMENTED] gap handling",
              'NOT DOCUMENTED' in c or 'Gap handling' in c,
              found="missing" if 'NOT DOCUMENTED' not in c else "present")


def tier1_gate():
    cat = "Gate 0→1"
    c = read('orchestration/gates/gate-agents.md')
    # Find Gate 0-1 section
    idx = c.find('# Gate 0')
    end = c.find('\n# Gate 1', idx) if '\n# Gate 1' in c[idx:] else len(c)
    gate_section = c[idx:end]

    # T1-20: exactly 23 checks (count table rows with check numbers)
    checks = re.findall(r'^\| \d+', gate_section, re.MULTILINE)
    t('T1-20', 1, cat, "Gate 0→1 has exactly 23 checks",
      len(checks) == 23,
      expected="23", found=str(len(checks)))

    # T1-21: check 23 references impacted_teams
    check23 = [l for l in gate_section.split('\n') if l.startswith('| 23')]
    has_impacted = bool(check23) and 'impacted' in check23[0].lower()
    t('T1-21', 1, cat, "Check 23 references impacted teams",
      has_impacted,
      found=check23[0][:100] if check23 else "check 23 not found")

    # T1-22: gate has retry rules section
    t('T1-22', 1, cat, "Gate has retry rules section",
      'retry' in gate_section.lower(),
      found="no retry section" if 'retry' not in gate_section.lower() else "present")


def tier1_demand_schema():
    cat = "Demand schema"
    c = read('shared/schemas/demand/demand-schema.md')

    checks = {
        'T1-30': ('expected_benefit block present', 'expected_benefit'),
        'T1-31': ('impacted_teams schema present', 'impacted_teams'),
        'T1-32': ('brownfield_documentation_debt_hours field', 'brownfield_documentation_debt'),
        'T1-33': ('desired_completion_date field', 'desired_completion_date'),
        'T1-34': ('value_stream_fit field', 'value_stream_fit'),
    }
    for tid, (name, term) in checks.items():
        t(tid, 1, cat, name, term in c,
          expected=f"'{term}' present", found="missing" if term not in c else "present")


def tier1_skills():
    cat = "Skills"
    router = read('shared/skills/demand-router/SKILL.md')
    scorer = read('shared/skills/demand-scorer/SKILL.md')
    cfg = read('shared/artifacts/demands/scoring-config.yaml')

    t('T1-40', 1, cat, "demand-router has enhancement-parked variant",
      'enhancement-parked' in router,
      found="missing" if 'enhancement-parked' not in router else "present")

    t('T1-41', 1, cat, "demand-router has freeze window adjustment",
      'freeze window' in router or 'change_freeze' in router,
      found="missing" if 'freeze' not in router else "present")

    t('T1-42', 1, cat, "demand-scorer has v2.2 composite formula (risk_avoidance, no inversion)",
      'risk_avoidance' in scorer and '0.20' in scorer and 'no inversion' in scorer.lower(),
      found="missing v2.2 markers" if 'risk_avoidance' not in scorer else "present")

    t('T1-43', 1, cat, "scoring-config has seasonal block",
      'seasonal:' in cfg,
      found="missing" if 'seasonal:' not in cfg else "present")


def tier1_abbreviations():
    cat = "Abbreviation guide"
    c = read('shared/artifacts/abbreviation-guide.md')

    # Count allowed abbreviations
    allowed_section = c[c.find('## Allowed'):c.find('## Expanded')] if '## Expanded' in c else c
    allowed = [a for a in re.findall(r'\| ([A-Z][A-Z\-a-z]+) \|', allowed_section)
               if a != 'Abbreviation']  # exclude table header
    t('T1-50', 1, cat, "≥22 allowed abbreviations",
      len(allowed) >= 22,
      expected="≥22", found=str(len(allowed)))

    # EA Business Requirements Lead in expanded list
    t('T1-51', 1, cat, "EA Business Requirements Lead in expanded list",
      'EA Business Requirements Lead' in c,
      found="missing" if 'EA Business Requirements Lead' not in c else "present")

    # No plain 'PO' in allowed list (it was moved to expanded)
    allowed_lines = [l for l in c.split('\n') if l.startswith('| PO ') or l == '| PO |']
    t('T1-52', 1, cat, "'PO' not in allowed abbreviations (moved to expanded)",
      len(allowed_lines) == 0,
      found=allowed_lines[0] if allowed_lines else "clean")


def tier1_examples():
    cat = "Example outputs"
    ex = BASE / 'docs/examples/phase-0-ssb-v22'

    required_files = [
        'DEM-0076-demand-record.yaml',
        'demand-assessment.yaml',
        'scoring-sub-agent-outputs.md',
        'mandatory-tier-artifacts.md',
        'README.md',
    ]

    # T1-60: all v2.2 example files present
    missing = [f for f in required_files if not (ex/f).exists()]
    t('T1-60', 1, cat, "All v2.2 example files present (phase-0-ssb-v22)",
      len(missing) == 0,
      expected="all files", found=f"missing: {missing}" if missing else "all present")

    # T1-61: YAML files parse cleanly
    for fname in ['DEM-0076-demand-record.yaml', 'demand-assessment.yaml']:
        try:
            yaml.safe_load((ex/fname).read_text())
            ok, detail = True, "valid"
        except yaml.YAMLError as e:
            ok, detail = False, str(e)[:80]
        t(f'T1-61-{fname[:3]}', 1, cat, f"{fname} parses as valid YAML", ok, found=detail)

    # T1-62: demand-assessment has v2.2 required fields
    da = yaml.safe_load((ex/'demand-assessment.yaml').read_text())
    da_str = str(da)
    for tid, (name, term) in {
        'T1-62a': ('composite_score (0-1 scale)',   'composite_score'),
        'T1-62b': ('risk_avoidance dimension',       'risk_avoidance'),
        'T1-62c': ('dependency_analysis block',      'dependency_analysis'),
        'T1-62d': ('sub_scores present',             'sub_scores'),
        'T1-62e': ('regulatory_verification block',  'regulatory_verification'),
        'T1-62f': ('override auto-prioritize',       'auto-prioritize-mandatory'),
        'T1-62g': ('leadership_notification_required', 'leadership_notification_required'),
        'T1-62h': ('displacement_notification_required', 'displacement_notification_required'),
    }.items():
        t(tid, 1, cat, f"demand-assessment.yaml has {name}", term in da_str,
          found="missing" if term not in da_str else "present")

    # T1-63: README has composite formula verification
    readme = (ex/'README.md').read_text()
    t('T1-63', 1, cat, "v2.2 example README has composite formula verification",
      'composite' in readme.lower() and '0.' in readme,
      found="missing formula" if 'composite' not in readme.lower() else "present")

    # T1-64: scoring-sub-agent-outputs.md has risk-avoidance-scorer section
    sc = (ex/'scoring-sub-agent-outputs.md').read_text()
    t('T1-64', 1, cat, "scoring outputs has risk-avoidance-scorer section",
      'risk-avoidance-scorer' in sc,
      found="missing" if 'risk-avoidance-scorer' not in sc else "present")

    # T1-65: mandatory-tier-artifacts has both LMTN and DISP
    mta = (ex/'mandatory-tier-artifacts.md').read_text()
    t('T1-65', 1, cat, "mandatory-tier-artifacts has both LMTN and DISP artifacts",
      'LMTN' in mta and 'DISP' in mta,
      found="missing" if 'LMTN' not in mta else "present")

    # T1-66: scoring outputs has estimator section
    t('T1-66', 1, cat, "Scoring outputs has effort-cost-estimator section",
      'di.effort-cost-estimator' in sc,
      found="missing" if 'di.effort-cost-estimator' not in sc else "present")


# ════════════════════════════════════════════════════════════════════════════
#  TIER 2 — FIXTURE-BASED LOGIC VALIDATION
# ════════════════════════════════════════════════════════════════════════════

def load_scoring_config():
    return read_yaml('shared/artifacts/demands/scoring-config.yaml')

def composite(roi, strategic, delivery_risk, risk_avoidance, weights=None):
    """
    SSB v2.2 composite formula.
    All four dimensions use 1=bad / 5=good convention. No inversion.
    Each dimension score is normalized (score-1)/4 → 0-1 before weighting.
    Composite is on a 0-1 scale.
    Weights default to SSB 30/30/20/20.
    """
    if weights is None:
        weights = {
            'roi': 0.30,
            'strategic_alignment': 0.30,
            'delivery_risk': 0.20,
            'risk_avoidance': 0.20,
        }
    roi_norm  = (roi            - 1) / 4
    sa_norm   = (strategic      - 1) / 4
    dr_norm   = (delivery_risk  - 1) / 4   # 1=high risk (bad) → 0.0; 5=low risk (good) → 1.0
    ra_norm   = (risk_avoidance - 1) / 4
    return (roi_norm  * weights['roi']
          + sa_norm   * weights['strategic_alignment']
          + dr_norm   * weights['delivery_risk']
          + ra_norm   * weights['risk_avoidance'])

def band_from_score(score, cfg):
    bands = cfg['bands']
    if score >= bands['A']: return 'A'
    if score >= bands['B']: return 'B'
    if score >= bands['C']: return 'C'
    return 'D'

def apply_brownfield_debt(hours, bfield_type, cfg):
    rates = {'brownfield': 0.15, 'mixed': 0.08, 'greenfield': 0.0, 'unknown': 0.10}
    return round(hours * rates.get(bfield_type, 0.10))


def tier2_scoring_formula():
    cat = "Scoring formula"
    cfg = load_scoring_config()

    # All test cases use (roi, strategic, delivery_risk, risk_avoidance, expected_composite, expected_band).
    # Composites verified analytically below each case.
    cases = [
        # T2-01: All 5s → perfect score → 1.00, Band A
        ('T2-01', 5, 5, 5, 5, 1.00, 'A'),
        # T2-02: Band A threshold exactly
        # roi=5,strat=5,dr=3,ra=3 → 1.0×.30+1.0×.30+0.5×.20+0.5×.20 = .30+.30+.10+.10 = 0.80
        ('T2-02', 5, 5, 3, 3, 0.80, 'A'),
        # T2-03: Strong Band B
        # roi=4,strat=4,dr=4,ra=4 → 0.75×.30+0.75×.30+0.75×.20+0.75×.20 = .225+.225+.15+.15 = 0.75
        ('T2-03', 4, 4, 4, 4, 0.75, 'B'),
        # T2-04: Mid Band C
        # roi=3,strat=3,dr=3,ra=3 → 0.5×.30+0.5×.30+0.5×.20+0.5×.20 = .15+.15+.10+.10 = 0.50
        ('T2-04', 3, 3, 3, 3, 0.50, 'C'),
        # T2-05: Band C threshold exactly
        # roi=3,strat=3,dr=2,ra=2 → 0.5×.30+0.5×.30+0.25×.20+0.25×.20 = .15+.15+.05+.05 = 0.40
        ('T2-05', 3, 3, 2, 2, 0.40, 'C'),
        # T2-06: All 1s → zero composite, Band D
        # 0×.30+0×.30+0×.20+0×.20 = 0.00
        ('T2-06', 1, 1, 1, 1, 0.00, 'D'),
        # T2-07: Strong strategic + risk avoidance (regulatory demand pattern)
        # roi=3,strat=5,dr=3,ra=4 → 0.5×.30+1.0×.30+0.5×.20+0.75×.20 = .15+.30+.10+.15 = 0.70
        ('T2-07', 3, 5, 3, 4, 0.70, 'B'),
        # T2-08: NIST CSF approximation (from docs/examples/phase-0-ssb-v22)
        # roi=3(floored),strat=5,dr=2,ra=4 → 0.5×.30+1.0×.30+0.25×.20+0.75×.20 = .15+.30+.05+.15 = 0.65
        ('T2-08', 3, 5, 2, 4, 0.65, 'B'),
    ]
    for tid, roi, strategic, dr, ra, expected, exp_band in cases:
        got = round(composite(roi, strategic, dr, ra), 4)
        got_band = band_from_score(got, cfg)
        ok = abs(got - expected) < 0.01 and got_band == exp_band
        t(tid, 2, cat, f"roi={roi} strat={strategic} dr={dr} ra={ra} → {expected} Band {exp_band}",
          ok, expected=f"{expected} Band {exp_band}", found=f"{got} Band {got_band}")


def tier2_band_d_always_rejected():
    cat = "Band D rejection"
    cfg = load_scoring_config()

    # Band D must always → reject, regardless of demand type or urgency.
    # Note: in the v2.2 model, high delivery_risk score = LOW risk (good),
    # so the old cases (high risk=5, dep=5) are no longer Band D.
    # New cases use genuinely low scores on the highest-weight dimensions.
    for tid, roi, strategic, dr, ra in [
        ('T2-10', 1, 1, 1, 1),   # all 1s → 0.00, Band D
        ('T2-11', 2, 1, 1, 1),   # slightly better ROI → 0.075, Band D
        ('T2-12', 1, 2, 2, 2),   # slightly better strategic/dr/ra → 0.175, Band D
    ]:
        score = composite(roi, strategic, dr, ra)
        b = band_from_score(score, cfg)
        t(tid, 2, cat, f"Band D → reject (score {score:.3f})",
          b == 'D',
          expected="D", found=b)


def tier2_enhancement_eligibility():
    cat = "Enhancement eligibility"

    def eligible(hours, inv_type, band, completeness, funding, benefit_owner, actuals=True):
        return (hours <= 160
                and inv_type in ('capex', 'mixed')
                and band in ('A', 'B', 'C')
                and completeness == 'complete'
                and funding
                and benefit_owner
                and actuals)

    cases = [
        # id,  hrs, inv,    band, compl,      fund, bo,    actuals, expect
        ('T2-20', 120, 'capex', 'B', 'complete', True, True,  True,  True),
        ('T2-21', 161, 'capex', 'B', 'complete', True, True,  True,  False),  # over hours
        ('T2-22', 120, 'opex',  'B', 'complete', True, True,  True,  False),  # opex
        ('T2-23', 120, 'capex', 'D', 'complete', True, True,  True,  False),  # Band D
        ('T2-24', 120, 'capex', 'B', 'partial',  True, True,  True,  False),  # incomplete
        ('T2-25', 120, 'capex', 'B', 'complete', False,True,  True,  False),  # no funding
        ('T2-26', 120, 'capex', 'B', 'complete', True, False, True,  False),  # no benefit owner
        ('T2-27', 120, 'capex', 'B', 'complete', True, True,  False, False),  # no actuals
    ]
    for row in cases:
        tid, hrs, inv, band, comp, fund, bo, actuals, expect = row
        got = eligible(hrs, inv, band, comp, fund, bo, actuals)
        t(tid, 2, cat,
          f"{'eligible' if expect else 'not eligible'}: hrs={hrs} {inv} Band {band} fund={fund} bo={bo} actuals={actuals}",
          got == expect, expected=str(expect), found=str(got))


def tier2_brownfield_debt():
    cat = "Brownfield documentation debt"

    cases = [
        ('T2-30', 1000, 'brownfield', 150),   # 15%
        ('T2-31', 1000, 'mixed',      80),    # 8%
        ('T2-32', 1000, 'greenfield', 0),     # 0%
        ('T2-33', 1000, 'unknown',    100),   # 10%
        ('T2-34', 1400, 'brownfield', 210),   # B2B portal case
    ]
    for tid, base_hrs, bfield_type, expected_debt in cases:
        got = apply_brownfield_debt(base_hrs, bfield_type, {})
        t(tid, 2, cat, f"{bfield_type} {base_hrs}hrs → debt {expected_debt}hrs",
          got == expected_debt, expected=str(expected_debt), found=str(got))


def tier2_value_stream_fit():
    cat = "Value stream fit score adjustments"

    def apply_vsf(base_score, fit):
        adjustments = {'aligned': 0, 'adjacent': -0.3, 'misaligned': -0.5}
        return round(base_score + adjustments.get(fit, 0), 4)

    cases = [
        ('T2-40', 4.0, 'aligned',   4.0),
        ('T2-41', 4.0, 'adjacent',  3.7),
        ('T2-42', 4.0, 'misaligned',3.5),
        ('T2-43', 3.0, 'adjacent',  2.7),
        ('T2-44', 3.0, 'misaligned',2.5),
    ]
    for tid, base, fit, expected in cases:
        got = apply_vsf(base, fit)
        t(tid, 2, cat, f"base {base} + {fit} → {expected}",
          abs(got - expected) < 0.001,
          expected=str(expected), found=str(got))


def tier2_confidence_caps():
    cat = "Confidence calibration caps"

    # Define the cap rules from the methodology
    def max_confidence(actuals_found, okr_register_populated, ardoq_available, benefit_confidence):
        if not actuals_found:
            return 'low'
        if not okr_register_populated:
            return 'medium'    # strategic alignment cap
        return 'high'

    def max_roi_score(benefit_confidence):
        if benefit_confidence == 'unknown':
            return 3
        return 5   # no cap otherwise

    cases_conf = [
        ('T2-50', False, True,  True,  'unknown', 'low'),
        ('T2-51', True,  False, True,  'stated',  'medium'),
        ('T2-52', True,  True,  True,  'stated',  'high'),
    ]
    for tid, actuals, okr, ardoq, benefit_conf, expected in cases_conf:
        got = max_confidence(actuals, okr, ardoq, benefit_conf)
        t(tid, 2, cat, f"actuals={actuals} okr={okr} → confidence cap {expected}",
          got == expected, expected=expected, found=got)

    cases_roi = [
        ('T2-55', 'unknown', 3),
        ('T2-56', 'stated',  5),
        ('T2-57', 'rough-guess', 5),  # cap is only on 'unknown'
    ]
    for tid, benefit_conf, expected_max in cases_roi:
        got = max_roi_score(benefit_conf)
        t(tid, 2, cat, f"benefit_confidence={benefit_conf} → ROI max score {expected_max}",
          got == expected_max, expected=str(expected_max), found=str(got))


def tier2_seasonal_logic():
    cat = "Seasonal / calendar logic"
    import datetime as dt

    def in_freeze_window(date_str, windows):
        """Check if a date falls in any freeze window. Handles year-wrap (Nov→Jan)."""
        d = dt.datetime.strptime(date_str, '%Y-%m-%d')
        conflicts = []
        for w in windows:
            start_m, start_d = map(int, w['start'].split('-'))
            end_m, end_d = map(int, w['end'].split('-'))
            wraps = end_m < start_m  # window crosses year boundary (e.g. Nov→Jan)
            if wraps:
                # Two candidate spans: current year start → next year end
                #                      previous year start → current year end
                for start_year in [d.year - 1, d.year]:
                    start_dt = dt.datetime(start_year, start_m, start_d)
                    end_dt   = dt.datetime(start_year + 1, end_m, end_d)
                    if start_dt <= d <= end_dt:
                        conflicts.append(w.get('name', 'unknown'))
                        break
            else:
                start_dt = dt.datetime(d.year, start_m, start_d)
                end_dt   = dt.datetime(d.year, end_m, end_d)
                if start_dt <= d <= end_dt:
                    conflicts.append(w.get('name', 'unknown'))
        return conflicts

    cfg = load_scoring_config()
    windows = cfg.get('seasonal', {}).get('change_freeze_windows', [])

    if not windows:
        skip('T2-60', 2, cat, "Seasonal windows check (no windows in config)")
        return

    cases = [
        ('T2-60', '2026-12-01', ['holiday_peak', 'q4_close'], True),   # mid-December — both
        ('T2-61', '2026-11-20', ['holiday_peak'], True),                 # Nov 20 — holiday only
        ('T2-62', '2026-06-01', [], False),                              # June — no window
        ('T2-63', '2026-08-15', [], False),                              # Aug 15 — no hard freeze window (soft windows not checked)
        ('T2-64', '2027-01-03', ['holiday_peak', 'q4_close'], True),    # Jan 3 — still in windows
        ('T2-65', '2027-01-11', [], False),                              # Jan 11 — past both windows (q4_close ends Jan 10)
    ]
    for tid, date, expected_windows, expect_conflict in cases:
        got = in_freeze_window(date, [w for w in windows if w.get('severity') == 'hard'])
        # Check: at least the expected hard windows fire (or none)
        expected_hard = [w for w in expected_windows
                         if any(fw.get('name') == w and fw.get('severity') == 'hard'
                                for fw in windows)]
        conflict = len(got) > 0
        t(tid, 2, cat, f"{date} hard freeze conflict={expect_conflict} (expected: {expected_hard or 'none'})",
          conflict == expect_conflict,
          expected=str(expect_conflict), found=f"conflict={conflict} windows={got}")


def tier2_scoring_config_integrity():
    cat = "Scoring config integrity"
    cfg = load_scoring_config()

    # T2-70: Band thresholds are ordered correctly A > B > C > D
    bands = cfg.get('bands', {})
    t('T2-70', 2, cat, "Band thresholds ordered A > B > C ≥ D",
      bands.get('A', 0) > bands.get('B', 0) > bands.get('C', 0) >= bands.get('D', 0),
      found=str(bands))

    # T2-71: Enhancement threshold_hours is 160
    enh = cfg.get('overrides', {}).get('enhancement_classification', {})
    t('T2-71', 2, cat, "overrides.enhancement_classification.threshold_hours is 160",
      enh.get('threshold_hours') == 160,
      expected="160", found=str(enh.get('threshold_hours')))

    # T2-72: DPC human-in-the-loop enabled during SSB adaptation period
    hitl = enh.get('human_in_the_loop', {})
    t('T2-72', 2, cat, "enhancement_classification.human_in_the_loop.enabled is true",
      hitl.get('enabled') is True,
      expected="true", found=str(hitl.get('enabled')))

    # T2-73: No weight is zero
    weights = cfg.get('weights', {})
    t('T2-73', 2, cat, "No dimension weight is zero",
      all(v > 0 for v in weights.values()),
      found=str({k: v for k, v in weights.items() if v == 0}))

    # T2-74: Band A threshold is 0.80 (v2.2 scale)
    t('T2-74', 2, cat, "Band A threshold is 0.80 (v2.2 0-1 scale)",
      abs(bands.get('A', 0) - 0.80) < 0.001,
      expected="0.80", found=str(bands.get('A')))

    # T2-75: risk_avoidance replaces dependency_impact in weights
    t('T2-75', 2, cat, "risk_avoidance key present, dependency_impact key absent",
      'risk_avoidance' in weights and 'dependency_impact' not in weights,
      found=str(list(weights.keys())))

    # T2-76: delivery_risk and risk_avoidance both 0.20
    t('T2-76', 2, cat, "delivery_risk == risk_avoidance == 0.20",
      weights.get('delivery_risk') == 0.20 and weights.get('risk_avoidance') == 0.20,
      expected="0.20 each", found=f"dr={weights.get('delivery_risk')} ra={weights.get('risk_avoidance')}")

    # T2-77: regulatory_handling.mode is auto_prioritize_with_notification (not escalate)
    reg = cfg.get('overrides', {}).get('regulatory_handling', {})
    t('T2-77', 2, cat, "regulatory_handling.mode is auto_prioritize_with_notification",
      reg.get('mode') == 'auto_prioritize_with_notification',
      expected="auto_prioritize_with_notification", found=str(reg.get('mode')))

    # T2-78: urgency_handling.auto_fast_track is false (urgency deferred, data-only)
    urg = cfg.get('overrides', {}).get('urgency_handling', {})
    t('T2-78', 2, cat, "urgency_handling.auto_fast_track is false (urgency data-only at SSB)",
      urg.get('auto_fast_track') is False,
      expected="false", found=str(urg.get('auto_fast_track')))


def tier2_ssb_composite_properties():
    """Properties that must hold for the v2.2 composite formula regardless of inputs."""
    cat = "v2.2 composite properties"
    cfg = load_scoring_config()

    # T2-80: All 5s = 1.00 (perfect score)
    got = round(composite(5, 5, 5, 5), 4)
    t('T2-80', 2, cat, "All scores=5 → composite=1.00",
      abs(got - 1.00) < 0.001,
      expected="1.00", found=str(got))

    # T2-81: All 1s = 0.00 (floor)
    got = round(composite(1, 1, 1, 1), 4)
    t('T2-81', 2, cat, "All scores=1 → composite=0.00",
      abs(got - 0.00) < 0.001,
      expected="0.00", found=str(got))

    # T2-82: Composite is monotone in each dimension
    # Increasing any dimension from 3 to 4 (others held at 3) must raise composite
    base = composite(3, 3, 3, 3)
    for dim_name, args in [
        ('roi',            (4, 3, 3, 3)),
        ('strategic',      (3, 4, 3, 3)),
        ('delivery_risk',  (3, 3, 4, 3)),
        ('risk_avoidance', (3, 3, 3, 4)),
    ]:
        higher = composite(*args)
        t(f'T2-82-{dim_name}', 2, cat,
          f"Increasing {dim_name} from 3→4 raises composite",
          higher > base,
          expected=f"> {base:.4f}", found=str(round(higher, 4)))

    # T2-83: No inversion — high delivery_risk score means low risk (contributes positively)
    # delivery_risk=5 should give higher composite than delivery_risk=1 (other things equal)
    high_dr = composite(3, 3, 5, 3)
    low_dr  = composite(3, 3, 1, 3)
    t('T2-83', 2, cat, "delivery_risk=5 > delivery_risk=1 (no inversion in v2.2)",
      high_dr > low_dr,
      expected=f"dr=5 composite > dr=1 composite",
      found=f"dr=5: {round(high_dr,4)}  dr=1: {round(low_dr,4)}")

    # T2-84: Source weighting floor — ROI floored at 3 for mandatory sources.
    # With roi=1 (floored to 3), strat=4, dr=3, ra=4:
    # Expected: same as composite(3,4,3,4) = 0.5×.30+0.75×.30+0.5×.20+0.75×.20 = .15+.225+.10+.15 = 0.625
    floored_composite = round(composite(3, 4, 3, 4), 4)
    t('T2-84', 2, cat, "Mandatory source floor roi=3 gives correct composite",
      abs(floored_composite - 0.625) < 0.001,
      expected="0.625", found=str(floored_composite))

    # T2-85: SSB pillars config present in scoring-config
    pillars = cfg.get('ssb_strategic_pillars', {})
    t('T2-85', 2, cat, "ssb_strategic_pillars has all 4 SSB pillars",
      all(k in pillars for k in ['omnichannel_focus', 'unique_brand_platforms',
                                  'leading_quality_service', 'it_strategy_alignment']),
      found=str(list(pillars.keys())))

    # T2-86: Each pillar has sub_themes list
    for pillar_name, pillar_data in pillars.items():
        themes = pillar_data.get('sub_themes', [])
        t(f'T2-86-{pillar_name}', 2, cat,
          f"Pillar {pillar_name} has sub_themes list (≥ 1 item)",
          isinstance(themes, list) and len(themes) >= 1,
          expected="≥1 sub_theme", found=str(len(themes)))


def tier2_mandatory_tier_logic():
    """Logic tests for the mandatory-tier override mechanics."""
    cat = "Mandatory-tier override"
    cfg = load_scoring_config()
    reg = cfg.get('overrides', {}).get('regulatory_handling', {})

    # T2-90: verification_required_fields has all three SSB fields
    req_fields = reg.get('verification_required_fields', [])
    t('T2-90', 2, cat, "regulatory_handling.verification_required_fields has obligation_cited, business_owner, deadline",
      all(f in req_fields for f in ['obligation_cited', 'business_owner', 'deadline']),
      expected="all three fields", found=str(req_fields))

    # T2-91: on_verification_complete is auto_prioritize_mandatory_tier
    t('T2-91', 2, cat, "on_verification_complete is auto_prioritize_mandatory_tier",
      reg.get('on_verification_complete') == 'auto_prioritize_mandatory_tier',
      expected="auto_prioritize_mandatory_tier", found=str(reg.get('on_verification_complete')))

    # T2-92: leadership_notification mode is notify_not_approve
    lm = reg.get('leadership_notification', {})
    t('T2-92', 2, cat, "leadership_notification.mode is notify_not_approve",
      lm.get('mode') == 'notify_not_approve',
      expected="notify_not_approve", found=str(lm.get('mode')))

    # T2-93: displacement_notification is enabled
    dm = reg.get('displacement_notification', {})
    t('T2-93', 2, cat, "displacement_notification.enabled is true",
      dm.get('enabled') is True,
      expected="true", found=str(dm.get('enabled')))

    # T2-94: capacity_reservation is false (no reserved capacity at SSB)
    seq = reg.get('mandatory_tier_sequencing', {})
    t('T2-94', 2, cat, "mandatory_tier_sequencing.capacity_reservation is false",
      seq.get('capacity_reservation') is False,
      expected="false", found=str(seq.get('capacity_reservation')))

    # T2-95: Triage SLA checkpoints — DPC gets notified at three points
    triage = cfg.get('overrides', {}).get('triage', {})
    dpc_notif = triage.get('dpc_notification', {})
    checkpoints = dpc_notif.get('checkpoints', [])
    checkpoint_names = [cp.get('name') for cp in checkpoints]
    t('T2-95', 2, cat, "Triage DPC notification has three checkpoints: triage_occurred, coaching_needed, demand_closed",
      all(n in checkpoint_names for n in ['triage_occurred', 'coaching_needed', 'demand_closed']),
      expected="all three", found=str(checkpoint_names))


def tier2_portfolio_budget_cut():
    """Logic tests for the portfolio-budget-cut skill spec."""
    cat = "Portfolio budget cut"

    # The skill is a spec (SKILL.md), not executable code.
    # These tests validate the spec contains required logic markers.
    skill = read('shared/skills/portfolio-budget-cut/SKILL.md')

    # T2-100: Skill exists and has mandatory-tier logic
    t('T2-100', 2, cat, "portfolio-budget-cut skill exists",
      bool(skill),
      found="missing" if not skill else "present")

    # T2-101: Mandatory tier always above the line
    t('T2-101', 2, cat, "mandatory tier always above budget line (not subject to cut)",
      'mandatory' in skill.lower() and 'above the line' in skill.lower(),
      found="missing mandatory-tier-above-line logic")

    # T2-102: Matrix built on funded set only
    t('T2-102', 2, cat, "matrix computed on funded set only (not all demands)",
      'funded' in skill and ('matrix' in skill.lower() or 'pillar' in skill.lower()),
      found="missing funded-set matrix logic")

    # T2-103: High-value unfunded note in recommendations
    t('T2-103', 2, cat, "high_value_unfunded_note present in output spec",
      'high_value_unfunded' in skill,
      found="missing high_value_unfunded_note")

    # T2-104: Displacement trigger — skill invoked after mandatory-tier insertion
    t('T2-104', 2, cat, "skill is invoked after mandatory-tier insertion (displacement trigger)",
      'mandatory-tier' in skill.lower() or 'displacement' in skill.lower(),
      found="missing mandatory-tier invocation trigger")


# ════════════════════════════════════════════════════════════════════════════
#  RUNNER + REPORTING
# ════════════════════════════════════════════════════════════════════════════

def run_all(tier_filter=None):
    # Tier 1
    if tier_filter in (None, 1, 'all'):
        tier1_scoring_config()
        tier1_agents()
        tier1_gate()
        tier1_demand_schema()
        tier1_skills()
        tier1_abbreviations()
        tier1_examples()

    # Tier 2
    if tier_filter in (None, 2, 'all'):
        tier2_scoring_formula()
        tier2_band_d_always_rejected()
        tier2_enhancement_eligibility()
        tier2_brownfield_debt()
        tier2_value_stream_fit()
        tier2_confidence_caps()
        tier2_seasonal_logic()
        tier2_scoring_config_integrity()
        # v2.2 SSB adaptation tests
        tier2_ssb_composite_properties()
        tier2_mandatory_tier_logic()
        tier2_portfolio_budget_cut()


def summary(results):
    total  = len(results)
    passed = sum(1 for r in results if r.status == 'PASS')
    failed = sum(1 for r in results if r.status == 'FAIL')
    warned = sum(1 for r in results if r.status == 'WARN')
    skipped= sum(1 for r in results if r.status == 'SKIP')
    return total, passed, failed, warned, skipped


def print_report(results):
    total, passed, failed, warned, skipped = summary(results)
    bar = '█' * passed + '░' * failed + '·' * skipped
    bar = bar[:50]

    print(f"\n{'━'*60}")
    print(f"  SSB Phase 0 Test Suite")
    print(f"{'━'*60}")
    print(f"  {bar}")
    print(f"  {passed}/{total} passed  •  {failed} failed  •  {warned} warnings  •  {skipped} skipped")
    print(f"{'━'*60}\n")

    if failed > 0:
        print("FAILURES:")
        for r in results:
            if r.status == 'FAIL':
                print(f"  ✗ [{r.id}] {r.name}")
                if r.expected:
                    print(f"      expected: {r.expected}")
                if r.found:
                    print(f"      found:    {r.found}")
        print()

    if warned > 0:
        print("WARNINGS:")
        for r in results:
            if r.status == 'WARN':
                print(f"  ⚠ [{r.id}] {r.name}: {r.detail}")
        print()

    status_str = "✓ ALL PASS" if failed == 0 else f"✗ {failed} FAILED"
    print(f"  {status_str}\n")


def write_json(results, path):
    total, passed, failed, warned, skipped = summary(results)
    payload = {
        "generated_at": datetime.datetime.utcnow().isoformat() + "Z",
        "suite_version": "1.0.0",
        "summary": {
            "total": total, "passed": passed, "failed": failed,
            "warned": warned, "skipped": skipped,
            "pass_rate": round(passed / total * 100, 1) if total else 0,
        },
        "results": [asdict(r) for r in results],
    }
    path.write_text(json.dumps(payload, indent=2))
    print(f"  Results written → {path.relative_to(BASE)}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='SSB Phase 0 Test Suite')
    parser.add_argument('--json', action='store_true', help='Write results.json')
    parser.add_argument('--tier', type=str, default='all',
                        help='Which tier to run: 1, 2, or all')
    parser.add_argument('--fail-fast', action='store_true',
                        help='Stop after first failure')
    args = parser.parse_args()

    tier_filter = None if args.tier == 'all' else int(args.tier)
    run_all(tier_filter)

    print_report(results)

    if args.json:
        write_json(results, RESULTS_FILE)

    _, _, failed, _, _ = summary(results)
    sys.exit(1 if failed > 0 else 0)
