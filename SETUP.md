# Setup Guide — SSB Architecture Agent Suite

---

## First time setup

### 1. Clone and install

```bash
git clone https://github.com/your-org/ssb-arch-agents
cd ssb-arch-agents

# Install Python dependencies
pip install -r requirements.txt --break-system-packages

# Copy env template
cp .env.example .env.local
```

### 2. Fill in `.env.local`

Open `.env.local` and set at minimum:

```bash
ANTHROPIC_API_KEY=sk-ant-...        # Required — get from console.anthropic.com
ARDOQ_API_TOKEN=...                  # For brownfield classification (Phase 0)
SERVICENOW_API_TOKEN=...             # For effort estimates and task creation
```

Everything else can stay as default to start. See `.env.example` for all options
with descriptions.

### 3. Verify

```bash
# Run the test suite — should show 120/120 passing
make test

# Or directly:
python3 tests/suite/run_tests.py
```

---

## Pushing to GitHub (first time)

If you're starting from the zip file rather than a clone:

```bash
cd ssb-arch-agents

# Initialize git if not already done
git init
git add .
git commit -m "feat: initial commit — SSB Architecture Agent Suite v2.0.39"

# Create the repo on GitHub first (github.com → New repository)
# Then:
git remote add origin https://github.com/your-org/ssb-arch-agents.git
git branch -M main
git push -u origin main
```

Recommended GitHub repo settings:
- **Visibility:** Private (demand records are SSB Confidential)
- **Branch protection on `main`:** Require PR review when the team grows
- **No secrets in the repo** — `.env.local` is git-ignored, never commit credentials

---

## Working with Claude Code (recommended)

Claude Code gives Claude direct access to the repo — reads all files, runs bash,
edits files, and commits without you pasting context manually.

### Install Claude Code

```bash
npm install -g @anthropic-ai/claude-code
```

Or via the [Claude desktop app](https://claude.ai/download) → open Claude Code.

### Start a session

```bash
cd ssb-arch-agents
claude
```

Claude reads `CLAUDE.md` automatically at session start — all project conventions,
terminology rules, and workflow are loaded without any briefing from you.

### Typical session flow

```
You:    "Add a MUST NOT rule to the effort-cost-estimator for X"
Claude: reads the agent, makes the change, runs make test, commits
You:    "Now update the example outputs to match"
Claude: updates the example files, runs make test again
You:    "Ship it"
Claude: python3 release.py "fix: ..." → v2.0.39
```

---

## Day-to-day workflow

### Starting a session

```bash
git pull                    # get latest from remote
make test                   # confirm clean baseline
```

### Making changes

```bash
# Work on files...

# Run tests before committing
make test

# Commit + version bump + zip
make release MSG="feat: description of what changed"

# Push to remote
git push
```

### Shorthand

```bash
make help                   # show all make targets
make test-tier1             # fast static checks only (~2 seconds)
make test-tier2             # logic checks only
make dashboard              # open test results in browser
```

---

## Continuing in claude.ai chat (without Claude Code)

If you're working in this interface rather than Claude Code:

**Option A — Upload the zip each session**
1. Download the latest zip from releases
2. Start a new claude.ai conversation
3. Upload the zip
4. Claude reads `CLAUDE.md` and has full context
5. At the end, download the new zip

**Option B — Paste key files**
For smaller changes, paste just what's needed:
```
Here is CLAUDE.md for context.
[paste CLAUDE.md]

I want to change X in agents/demand-intake/AGENT.md.
[paste the file]
```

---

## Adding another team member

1. Add them as a collaborator on the GitHub repo
2. They clone and follow the first-time setup above
3. Point them to `CLAUDE.md` first, then `CONTRIBUTING.md`
4. They get their own `.env.local` with their own API keys

---

## Environment variables reference

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Claude API key |
| `ARDOQ_API_TOKEN` | For Phase 0 | Brownfield classification, stakeholder mapping |
| `SERVICENOW_API_TOKEN` | For Phase 0 | Effort actuals, task creation |
| `SHAREPOINT_*` | Phase 4 | HTML deliverable publishing |
| `M365_*` | Planned | Automated email communications |
| `LOG_LEVEL` | No | DEBUG/INFO/WARNING/ERROR (default: INFO) |
| `MAX_RETRIES` | No | QC retry rounds before escalation (default: 3) |
| `ARCH_MODEL_LEAD` | No | Model for orchestrators (default: claude-sonnet-4-6) |
| `ARCH_MODEL_SUB` | No | Model for sub-agents (default: claude-sonnet-4-6) |
| `ARCH_ASYNC_EXECUTION` | No | true/false parallel scoring (default: false) |
| `ARCH_ARTIFACT_STORAGE` | No | file/servicenow (default: file) |
| `ARCH_ARTIFACT_PATH` | No | Path for file artifacts (default: ./artifacts) |

Full descriptions with examples in `.env.example`.

---

## Troubleshooting

**Tests failing after a pull**
```bash
python3 tests/suite/run_tests.py --json
# Open tests/suite/dashboard.html to see which checks failed
# The failure detail tells you exactly what's wrong
```

**`release.py` fails**
Usually a git conflict or uncommitted changes. Check `git status` first.

**Anthropic API errors**
Check your `ANTHROPIC_API_KEY` in `.env.local`. Rotate if needed — keys expire every 90 days per the security policy.

**MCP connection errors**
Phase 0 runs in graceful degradation mode without MCP — estimates use wide ranges
and brownfield defaults to `unknown`. See `docs/operations/runbook.md` F01 and F02
for details.
