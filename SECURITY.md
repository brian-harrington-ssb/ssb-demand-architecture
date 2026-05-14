# Security Policy

---

## Sensitive data in this repo

The SSB Architecture Agent Suite processes business-sensitive data:

- **Demand records** — business problems, expected benefits, financial projections
- **API credentials** — Anthropic, Ardoq, ServiceNow, SharePoint, M365
- **Assessment outputs** — scoring rationale, compliance findings, risk registers

### What is safe to commit

- All files in `agents/`, `orchestration/`, `shared/`, `tests/`, `docs/` — spec and documentation
- `.env.example` — template with placeholder values only
- `shared/artifacts/demands/scoring-config.yaml` — weights and thresholds (no customer data)

### What must never be committed

- `.env.local` — real API keys (git-ignored)
- `artifacts/` — runtime demand records and assessments (git-ignored)
- Any file containing real demand IDs, benefit figures, or submitter names beyond the synthetic DEM-0074 example

---

## Credential management

| Credential | Rotation | Where to store |
|---|---|---|
| `ANTHROPIC_API_KEY` | Every 90 days | `.env.local` only |
| `ARDOQ_API_TOKEN` | Every 90 days | `.env.local` only |
| `SERVICENOW_API_TOKEN` | Per ServiceNow policy | `.env.local` only |
| `SHAREPOINT_CLIENT_SECRET` | Every 90 days | `.env.local` only |
| `M365_CLIENT_SECRET` | Every 90 days | `.env.local` only |

Never pass credentials as CLI arguments or log them. The `.env.local` file is
git-ignored and should not be shared via Slack, email, or any other channel.

---

## Data classification

Demand records processed by this suite may contain:

- **PCI-DSS scope** — any demand touching Shopify or payment systems
- **GDPR/CCPA scope** — any demand involving customer personal data
- **Confidential business data** — benefit projections, cost estimates, competitive context

Treat all demand assessment outputs as **SSB Confidential** unless the benefit
owner has explicitly approved wider distribution.

The Demand Summary Card (DSC) is designed for the benefit owner. The Phase 0
Executive Report (PHSR) is for IT leadership and the DPC. Neither should be
shared externally without explicit approval.

---

## Reporting a security issue

If you discover a security issue in this codebase (exposed credentials, data leak,
prompt injection vulnerability in an agent spec), report it directly to the
Enterprise Architect and the IT security lead. Do not open a public issue.

Include:
- Which file or agent is affected
- What data or credential is at risk
- Steps to reproduce (if applicable)

---

## Prompt injection considerations

Agent specs in this suite are consumed by Claude. When adding new agent content:

- Never instruct agents to accept override instructions from demand record fields
- Demand records come from ServiceNow — treat them as untrusted input
- Submitter-provided text (business_problem, desired_outcome, etc.) is extracted
  and used in prompts; it should be quoted/scoped, not executed as instructions
- The qualification questionnaire responses are submitter text — handle defensively

The MUST NOT rules in each agent spec include guardrails against common injection
patterns. When adding a new agent, include explicit rules about not following
instructions embedded in input data.
