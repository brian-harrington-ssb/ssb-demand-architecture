# Operations Runbook — SSB Architecture Agent Suite

**Audience:** Delivery Pipeline Coordinator, IT operations
**Scope:** Phase 0 failure handling and recovery. Phases 1–4 runbooks pending specification.

---

## Phase 0 failure modes and recovery

### F01 — ServiceNow MCP unavailable

**Symptom:** Phase 0 starts but the effort-cost estimator returns no actuals.
The estimator logs `actuals_sn_records: []` and `confidence: low`.

**Impact:** Phase 0 continues in graceful degradation mode:
- Effort estimates use wide ranges (conservative ≥ 1.5× optimistic)
- Enhancement track classification proceeds at `confidence: low` (if `actuals_unavailable_fallback: conditional`)
- Brownfield classification falls back to `unknown`

**Action:**
1. Phase 0 completes — do not halt.
2. DA-XXXX will carry `assessment_quality.tool_failures: [servicenow_unavailable]`
3. Human reviewer is notified automatically — flag for Phase 1 scope validation
4. Resolve ServiceNow connectivity before the next demand enters Phase 0

**When to halt:** Only if `actuals_unavailable_fallback: strict` in scoring-config.yaml.
Check config before deciding.

---

### F02 — Ardoq MCP unavailable

**Symptom:** Demand classifier returns `brownfield_greenfield: unknown` and
`ardoq_available: false`.

**Impact:** Brownfield/greenfield classification is deferred. Brownfield documentation
debt defaults to +10% (unknown rate). Phase 0 continues.

**Action:**
1. Phase 0 completes — do not halt.
2. Phase 1 EA Business Requirements Lead must confirm brownfield status in Step 1.
3. Resolve Ardoq connectivity before the next demand.

---

### F03 — Phase 0 fails mid-run (partial artifacts)

**Symptom:** The Step 15 self-check fails — fewer than 8 required artifacts produced.

**Recovery decision tree:**

```
Which step failed?
├── Steps 1–5 (pre-scoring)     → Restart from Step 1 with same demand record
├── Step 6a (estimator only)    → Re-run estimator only, reuse QQ responses
├── Steps 6b (one scorer)       → Re-run failed scorer only, reuse others
├── Steps 6b (2+ scorers)       → Halt, escalate to DPC, manual review required
└── Steps 7–15 (post-scoring)   → Restart from Step 7 using cached scoring outputs
```

**Key rule:** Preserve completed artifacts from the partial run. Only regenerate
what failed — do not re-run the full Phase 0 from scratch if scoring is complete.

**Track record:** Add `EVT: phase-0-partial-complete` and `EVT: phase-0-resumed`
to DTR-XXXX when restarting.

---

### F04 — Gate 0→1 fails after 3 retry cycles

**Symptom:** Gate 0→1 returns FAIL on the third attempt. `gate_retry_count: 3`.

**Impact:** Pipeline is blocked. Demand cannot advance to Phase 1.

**Action:**
1. DPC escalates to program sponsor automatically (IT demand governance)
2. DPC reviews the persistent failure — which check is failing?
3. If the check is a data gap (e.g. benefit owner not named): contact submitter
4. If the check is a spec gap (e.g. a new edge case the gate doesn't handle): raise a TODO item
5. Human override available: DPC can approve with documented justification in DTR-XXXX

**Never:** Disable the gate check to unblock a demand. Raise a spec issue instead.

---

### F05 — Estimator failure (critical — halts Phase 0)

**Symptom:** `di.effort-cost-estimator` fails to produce `preliminary_estimate` block.

**Impact:** Halts Phase 0. ROI analyst and risk assessor cannot run without estimator output.

**Action:**
1. Check ServiceNow MCP connectivity (most common cause)
2. Check Anthropic API status
3. If MCP down: wait for resolution, then re-run from Step 6a
4. If API down: wait, do not retry immediately (rate limits)
5. Notify submitter: "Your demand is being processed — a temporary system issue
   caused a brief delay. No action needed from you."

---

### F06 — Enhancement brief not dispatched (parked demand aging)

**Symptom:** `status: enhancement-parked` demand has been in the queue for >10 business days.

**Impact:** Enhancement brief is ready but blocked on funding or benefit owner confirmation.

**Action:**
1. Day 10: DPC sends reminder to submitter (automated — check ServiceNow task exists)
2. Day 15: DPC escalates to submitter's manager
3. Day 20: DPC marks demand `status: expired-enhancement-parked` and closes with reason
4. Submitter may re-submit once funding and benefit owner are confirmed

---

### F07 — Human reviewer unavailable (Band A/B demands)

**Symptom:** Band A/B demand awaiting human review for >8 business days.
`human_review_status: pending` with no response.

**Action:**
1. Day 8: Reassign reviewer (automated — check DTR for `EVT: reviewer-reassigned`)
2. If no alternate reviewer available: escalate to EA
3. EA can approve or designate a reviewer within 2 business days
4. If still unresolved: escalate to program sponsor

---

## Monitoring checklist (daily)

DPC should check at the start of each day:

| Check | Where to look | Healthy state |
|---|---|---|
| Demands in Phase 0 | ServiceNow demand queue | None sitting >5 business days without progress |
| Parked enhancements | `status: enhancement-parked` in queue | None >10 days |
| Gate failures | DTR events with `gate-retry` | Count ≤ 2 (3rd means escalation needed) |
| MCP connectivity | `assessment_quality.tool_failures` in recent DAs | Empty (no failures) |
| Human review queue | Band A/B demands awaiting approval | None >8 days |

---

## SLA reference

| Milestone | Target | Hard limit |
|---|---|---|
| Questionnaire sent after demand received | 24 hrs | 48 hrs |
| Scoring complete after QQ responses | 48 hrs | 72 hrs |
| Routing decision after scoring | 72 hrs | 96 hrs |
| Phase 0 total (submission → gate pass) | 5 business days | 7 business days |

All SLA targets are tracked in DTR-XXXX timestamps and reported in PHSR-XXXX.

---

## Escalation contacts

| Issue | First contact | Escalate to |
|---|---|---|
| MCP integration failure | IT infrastructure lead | DPC |
| Gate persistent failure | DPC | Enterprise Architect |
| Demand backlog > 10 | DPC | Program sponsor |
| Scoring accuracy concern | EA | Architecture lead |
| Security incident | IT security lead | CISO |

*Fill in named contacts before production deployment.*
