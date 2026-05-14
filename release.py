#!/usr/bin/env python3
"""
release.py — commit, bump patch version, repackage zip.
Usage: python3 release.py "your commit message"
"""
import subprocess, sys, pathlib, re, shutil

base = pathlib.Path(__file__).parent
out = pathlib.Path('/mnt/user-data/outputs')

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=base, **kw)

if len(sys.argv) < 2:
    print("Usage: python3 release.py \"commit message\"")
    sys.exit(1)

msg = sys.argv[1]

# ── 1. Find current version ───────────────────────────────────────────────
arch = base / 'ARCHITECTURE.md'
m = re.search(r'\*\*Version:\*\* (\d+)\.(\d+)\.(\d+)', arch.read_text())
if not m:
    print("Could not find version in ARCHITECTURE.md"); sys.exit(1)
major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
old_ver = f"{major}.{minor}.{patch}"
new_ver = f"{major}.{minor}.{patch + 1}"
print(f"Version: {old_ver} → {new_ver}")

# ── 2. Bump version in all files ──────────────────────────────────────────
files = list(base.rglob('*.md')) + list(base.rglob('*.html')) + list(base.rglob('*.yaml'))
bumped = 0
for f in files:
    if '.git' in str(f): continue
    try:
        c = f.read_text()
        new_c = c.replace(f'v{old_ver}', f'v{new_ver}') \
                  .replace(f'version: {old_ver}', f'version: {new_ver}') \
                  .replace(f'**Version:** {old_ver}', f'**Version:** {new_ver}')
        if new_c != c:
            f.write_text(new_c)
            bumped += 1
    except Exception:
        pass
print(f"Bumped {bumped} files")

# ── 3. Stage, commit ──────────────────────────────────────────────────────
run(['git', 'add', '-A'])
commit_result = run(['git', 'commit', '-m', f"{msg}\n\nVersion: {old_ver} → {new_ver}"])
if commit_result.returncode != 0:
    print(f"Commit failed: {commit_result.stderr}"); sys.exit(1)

# Get new commit hash
sha = run(['git', 'rev-parse', '--short', 'HEAD']).stdout.strip()
file_count = len(run(['git', 'ls-files']).stdout.strip().split('\n'))

# Update exec overview footer with new commit hash
eo = base / 'docs/suite/executive-overview.html'
if eo.exists():
    c = eo.read_text()
    # Replace any existing short SHA (7 hex chars) after "commit <code>"
    c = re.sub(r'commit <code>[0-9a-f]{7}</code>', f'commit <code>{sha}</code>', c)
    c = re.sub(r'(\d+) files', f'{file_count} files', c)
    eo.write_text(c)
    run(['git', 'add', str(eo)])
    run(['git', 'commit', '--amend', '--no-edit'])
    sha = run(['git', 'rev-parse', '--short', 'HEAD']).stdout.strip()

# ── 4. Package zip ────────────────────────────────────────────────────────
zip_path = out / f'ssb-architecture-agent-suite-v{new_ver}.zip'
excludes = [
    '--exclude', 'arch-agents-bundle/.git/*',
    '--exclude', 'arch-agents-bundle/.env.local',
    '--exclude', 'arch-agents-bundle/src/arch_agents/__pycache__/*',
    '--exclude', 'arch-agents-bundle/src/arch_agents/tools/__pycache__/*',
]
result = subprocess.run(
    ['zip', '-r', str(zip_path), 'arch-agents-bundle/'] + excludes + ['-q'],
    cwd='/home/claude'
)
if result.returncode != 0:
    print("Zip failed"); sys.exit(1)

size = zip_path.stat().st_size // 1024
commits = len(run(['git', 'log', '--oneline']).stdout.strip().split('\n'))
print(f"✓ {zip_path.name} — {size}KB · {commits} commits · {file_count} files · {sha}")
