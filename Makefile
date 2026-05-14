# SSB Architecture Agent Suite — Makefile
# Usage: make <target>

.PHONY: help test test-tier1 test-tier2 release bundle install lint clean

help:
	@echo ""
	@echo "  SSB Architecture Agent Suite"
	@echo ""
	@echo "  make install       Install Python dependencies"
	@echo "  make test          Run full test suite (Tier 1 + 2)"
	@echo "  make test-tier1    Run Tier 1 static checks only (fast)"
	@echo "  make test-tier2    Run Tier 2 logic checks only"
	@echo "  make dashboard     Open test dashboard in browser"
	@echo "  make release MSG=  Commit + version bump + zip"
	@echo "  make bundle        Build Phase 0 test bundle (temp)"
	@echo "  make lint          Run ruff linter on Python files"
	@echo "  make clean         Remove generated artifacts"
	@echo ""

install:
	pip install -r requirements.txt --break-system-packages

test:
	@echo "Running Phase 0 test suite..."
	python3 tests/suite/run_tests.py --json
	@echo ""

test-tier1:
	@echo "Running Tier 1 (static checks)..."
	python3 tests/suite/run_tests.py --tier 1 --json

test-tier2:
	@echo "Running Tier 2 (logic checks)..."
	python3 tests/suite/run_tests.py --tier 2 --json

dashboard:
	@echo "Opening test dashboard..."
	@open tests/suite/dashboard.html 2>/dev/null || xdg-open tests/suite/dashboard.html 2>/dev/null || echo "Open tests/suite/dashboard.html in your browser"

release:
ifndef MSG
	$(error MSG is required. Usage: make release MSG="feat: description")
endif
	@echo "Running tests before release..."
	python3 tests/suite/run_tests.py --json
	@echo "Committing..."
	python3 release.py "$(MSG)"

bundle:
	@echo "Building Phase 0 test bundle..."
	python3 - << 'EOF'
import pathlib, shutil, zipfile
base = pathlib.Path('.')
dest = pathlib.Path('/tmp/phase-0-bundle')
if dest.exists():
    shutil.rmtree(dest)
dirs = [
    dest/'agents/sub-agents/effort-cost-estimator',
    dest/'agents/sub-agents/roi-analyst',
    dest/'agents/sub-agents/strategic-alignment-scorer',
    dest/'agents/sub-agents/delivery-risk-assessor',
    dest/'agents/sub-agents/dependency-impact-analyser',
    dest/'agents/sub-agents/demand-classifier',
    dest/'agents/sub-agents/steering-brief-generator',
    dest/'agents/sub-agents/vendor-engagement-coordinator',
    dest/'skills', dest/'schema', dest/'gate', dest/'example-outputs',
]
for d in dirs: d.mkdir(parents=True, exist_ok=True)
shutil.copy(base/'agents/demand-intake/AGENT.md', dest/'agents/demand-intake.md')
for sub in ['effort-cost-estimator','roi-analyst','strategic-alignment-scorer',
            'delivery-risk-assessor','dependency-impact-analyser','demand-classifier',
            'steering-brief-generator','vendor-engagement-coordinator']:
    shutil.copy(base/f'agents/demand-intake/sub-agents/{sub}/AGENT.md',
                dest/f'agents/sub-agents/{sub}/AGENT.md')
for skill in ['demand-scorer','demand-router','it-leader-notify']:
    shutil.copy(base/f'shared/skills/{skill}/SKILL.md', dest/f'skills/{skill}.md')
shutil.copy(base/'shared/schemas/demand/demand-schema.md', dest/'schema/demand-schema.md')
shutil.copy(base/'shared/artefacts/demands/scoring-config.yaml', dest/'schema/scoring-config.yaml')
shutil.copy(base/'shared/artefacts/demands/scoring-legend.md', dest/'schema/scoring-legend.md')
shutil.copy(base/'shared/artefacts/abbreviation-guide.md', dest/'schema/abbreviation-guide.md')
c = (base/'orchestration/gates/gate-agents.md').read_text()
end = c.find('\n# Gate 1\u21921')
(dest/'gate/gate-0-1.md').write_text(c[:end] if end > 0 else c)
for f in ['DEM-0074-demand-record.yaml','DA-0074-demand-assessment.yaml',
          'DTR-0074-track-record.yaml','scoring-sub-agent-outputs.md',
          'gate-0-1-result-and-notifications.md','phase-0-communications.md',
          'phase-0-executive-report.html','DSC-0074-demand-summary-card.html']:
    shutil.copy(base/f'docs/examples/phase-0-b2b-portal/{f}', dest/f'example-outputs/{f}')
out = base/'ssb-phase-0-bundle.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(dest.rglob('*')):
        if f.is_file(): zf.write(f, f.relative_to(dest.parent))
print(f"Bundle: {out} ({out.stat().st_size//1024}KB)")
EOF

lint:
	ruff check src/ tests/ run_pipeline.py release.py

clean:
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	rm -f tests/suite/results.json
