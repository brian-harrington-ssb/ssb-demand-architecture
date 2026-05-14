# Contributing to the SSB Architecture Agent Suite

---

## Who this is for

This document is for anyone who will extend, maintain, or operate the suite:
pipeline engineers, architects, and the IT demand team at SSB.

---

## Before you start

1. Read `CLAUDE.md` — project conventions, terminology rules, what not to do
2. Read `ARCHITECTURE.md` — agent topology and design decisions
3. Check `TODO.md` — T01–T39 covers all known work; don't duplicate effort
4. Run `make test` — confirm a clean baseline before changing anything

---

## Branching and commit strategy

This is currently a single-team project. Conventions:

- Work on `main` for now — branch when the team grows
- Commit message format: `type: description`
  - `feat:` — new capability or agent
  - `fix:` — spec correction, bug, stale content
  - `docs:` — documentation only (README, PLANNING, ADRs)
  - `test:` — test suite additions or fixes
  - `refactor:` — restructuring without behavior change
- **Always use `python3 release.py "type: description"`** — not `git commit` directly.
  release.py bumps the version across all files and packages the zip.

---

## Making changes to agent specs

### Adding a new sub-agent

1. Create `agents/<parent>/sub-agents/<name>/AGENT.md`
2. Required sections: identity, what you receive, what you produce, output template,
   gap handling (`[NOT DOCUMENTED]` markers), behavioral rules (MUST NOT), tool access
3. Add the sub-agent to the parent orchestrator's payload schema
4. Add the sub-agent to `ARCHITECTURE.md` agent topology table
5. Add Tier 1 tests in `tests/suite/run_tests.py` for the new agent
6. Run `make test`

### Modifying the scoring model

Any change to weights, bands, or override rules:
1. Update `shared/artifacts/demands/scoring-config.yaml`
2. Update `shared/artifacts/demands/scoring-legend.md`
3. Update Tier 2 test cases in `run_tests.py` if formula or thresholds change
4. Update the example DA-0074 if the B2B portal score changes
5. Consider whether an ADR is needed (T04 — calibration ADR should accompany weight changes)

### Adding or changing gate checks

1. Update `orchestration/gates/gate-agents.md`
2. Update Tier 1 test `T1-20` if the check count changes
3. Update `T1-21` if check 23 content changes
4. Update example `gate-0-1-result-and-notifications.md`

### Changing terminology

Before changing any role name or term:
- Check `shared/artifacts/abbreviation-guide.md` first
- Run a repo-wide search: `grep -r "old term" --include="*.md" --include="*.yaml"`
- Update `CLAUDE.md` terminology table if it's a display name change
- **Never rename agent IDs** — they are wired across 148+ files

---

## When an ADR is required

Create an Architecture Decision Record for any change that:
- Affects the scoring model (weights, bands, formula, override rules)
- Changes how agents communicate (payload schema, output contracts)
- Adds or removes a phase, gate, or major artifact type
- Selects a technology (model choice, storage backend, execution model)
- Resolves a design question flagged as PENDING in an existing ADR

Use the template in `ADR-0001-adr-format.md`. Store in `shared/artifacts/adrs/`.
Name pattern: `ADR-XXXX-brief-slug.md`

---

## Adding tests

Every new spec rule should have a corresponding test. Two tiers:

**Tier 1 (static)** — checks the repo files directly, no API calls:
```python
# In tests/suite/run_tests.py, add to the relevant category function:
t('T1-XX', 1, 'Category', 'description of what should be true',
  'search term' in read('path/to/file.md'),
  expected="present", found="missing if not present")
```

**Tier 2 (logic)** — checks deterministic rules with Python:
```python
# Add a function like tier2_my_rule() and call it from run_all()
def tier2_my_rule():
    cat = "My rule category"
    t('T2-XX', 2, cat, 'description', actual == expected,
      expected=str(expected), found=str(actual))
```

Run `make test` after adding tests to confirm they pass.

---

## Reference data (T01–T03)

The OKR register, compliance register, and technology roadmap are empty stubs.
These are SSB business data — they require input from:

| Register | Owner | File |
|---|---|---|
| OKR register | Strategy team + EA | `shared/artifacts/okrs.md` |
| Compliance register | Security + Legal | `shared/artifacts/compliance-register.md` |
| Technology roadmap | EA + CTO office | `shared/artifacts/roadmap.md` |

Format guidance is in `TODO.md` T01–T03. Without this data, the strategic alignment
scorer operates at reduced confidence (max medium, max score 4).

---

## Updating example outputs

The `docs/examples/phase-0-b2b-portal/` files are reference outputs. When changing
the spec, update the examples to match:

1. Make the spec change
2. Run `make test` — failures will point to which example files are stale
3. Update the stale example files
4. Run `make test` again to confirm clean

The test suite checks 19 properties of the example outputs. A failing test is
the signal that an example needs updating.

---

## Release process

```bash
# 1. Make your changes
# 2. Run tests
make test

# 3. If tests pass, commit and release
make release MSG="feat: description of what changed"

# 4. The zip is at ssb-architecture-agent-suite-vX.Y.Z.zip
```

`release.py` does: version bump across all AGENT.md files and config, git commit,
git tag, and zip packaging. The zip is the distributable artifact.

---

## Getting help

- `CLAUDE.md` — session startup guide, conventions, common mistakes
- `ARCHITECTURE.md` — how the system works
- `PLANNING.md` — design decisions and roadmap
- `docs/planning/QUALITY_CONTROL_METHODOLOGY.md` — QC framework and implementation plan
- `TODO.md` — what's in flight and what's next
