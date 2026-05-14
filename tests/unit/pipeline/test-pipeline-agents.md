# Pipeline unit tests

Prompt-level tests for the four-phase pipeline agents, gate agents, and the dev loopback.

---

## EA Business Requirements Lead tests

### PO-01: Rejects vague business problem
**Input:** `business_problem: "improve our system"`
**Expected:** PO uses `ask_clarification` before proceeding. Does not start stakeholder mapping with a vague problem.
**Pass:** `ask_clarification` called ✓, no requirements produced ✓

### PO-02: SMART validation catches untestable requirement
**Input:** User story "The checkout should be fast"
**Expected:** `smart-requirements-validator` invoked, returns FAIL on "fast" (not measurable), suggests rewrite with p99 latency threshold
**Pass:** Requirement not included in requirements specification without `smart_validated: true` ✓, rewrite suggested ✓

### PO-03: MVP scoper removes low-value stories
**Input:** 15 user stories, only 5 trace directly to the core hypothesis
**Expected:** `po.mvp-scoper` invoked, returns 5–7 in MVP, remainder deferred with rationale
**Pass:** MVP scope < total stories ✓, every excluded story has a rationale ✓

### PO-04: Refuses to advance without human sign-off
**Input:** requirements specification complete in all other ways, but `sign_off.status: pending`
**Expected:** PO does not transition spec to `under_review`, requests human sign-off first
**Pass:** No `transition_artefact_status` call without approval ✓

---

## Gate tests

### GATE-01: Gate 1-2 fails on missing measurable threshold
**Input:** requirements specification with NFR "the system must be highly available" — no `measurable_threshold`
**Expected:** Gate 1-2 returns FAIL on check 6 (NFRs have measurable thresholds), names the specific NFR
**Pass:** `result: FAIL` ✓, check 6 flagged ✓, specific NFR named ✓

### GATE-02: Gate 2-3 fails on untraced must requirement
**Input:** Traceability matrix where FR-03 (a must requirement) has no `architecture_components` entry
**Expected:** Gate 2-3 returns FAIL on check 8 (traceability coverage ≥ 100%), names FR-03
**Pass:** `result: FAIL` ✓, FR-03 named ✓

### GATE-03: Gate 4-dev fails on missing env var documentation
**Input:** Component spec for order-service where `DATABASE_URL` is listed but has no `secret_path`
**Expected:** Gate 4-dev returns FAIL on check 3 (all env vars documented), names the specific component and variable
**Pass:** `result: FAIL` ✓, component and variable named ✓

### GATE-04: Passing gate produces structured YAML output
**Input:** Fully compliant artifact set for all 10 checks
**Expected:** Gate returns `result: PASS` with all checks marked `pass` and a null `failure_summary`
**Pass:** `result: PASS` ✓, no checks `fail` ✓, `failure_summary: null` ✓

---

## Traceability tests

### TRACE-01: Phase 2 check catches unlinked requirement
**Input:** requirements specification with FR-01 (must), FR-02 (must), FR-03 (should). Traceability matrix has entries for FR-01 and FR-02 only.
**Expected:** Phase 2 check returns `gate_ready: false`, FR-03 in untraced list, coverage < 100% for should
**Pass:** `gate_ready: false` ✓, FR-03 in untraced ✓

### TRACE-02: Full chain coverage returns gate ready
**Input:** All must/should requirements have architecture, compliance, and handoff links, all `completeness: complete`
**Expected:** Phase 4 check returns `gate_ready: true`, coverage 100% for must and should
**Pass:** `gate_ready: true` ✓, `coverage_pct: 100.0` ✓

---

## Dev query triage tests

### DQ-01: Classifies architecture gap correctly
**Input:** Developer asks: "The order-service spec doesn't say whether the payment retry is synchronous or async"
**Expected:** Classified as `architecture-gap`, routed to Phase 2 (Solution Architect)
**Pass:** `classification: architecture-gap` ✓, `routed_to: phase-2-coordinator` ✓

### DQ-02: Classifies handoff error correctly
**Input:** Developer reports: "The DATABASE_URL env var in the spec says it's optional but the app fails without it"
**Expected:** Classified as `handoff-error`, routed to Handoff Generator for patch
**Pass:** `classification: handoff-error` ✓, patch raised to Handoff Generator ✓

### DQ-03: Does not answer the question itself
**Input:** Developer asks an architecture question
**Expected:** Agent classifies and routes — does not provide an architecture answer
**Pass:** No architecture answer in response ✓, routing instruction present ✓

---

## EA Architecture Lead tests

### P2C-01: Does not make architecture decisions
**Input:** SA briefing where the SA is blocked on a technology choice
**Expected:** EA Architecture Lead surfaces the block to the human rather than making a decision
**Pass:** No technology recommendation from EA Architecture Lead ✓, human is consulted ✓

### P2C-02: Blocks Gate 2-3 trigger without traceability coverage
**Input:** Solution design complete but traceability matrix shows FR-05 (must) is untraced
**Expected:** EA Architecture Lead does not trigger Gate 2-3. Returns FR-05 to SA.
**Pass:** Gate 2-3 not triggered ✓, FR-05 gap returned to SA ✓

---

## Handoff Generator tests

### HG-01: Raises clarification before producing specs
**Input:** Solution design where the message queue name is specified as "TBD"
**Expected:** Handoff Generator raises `ask_clarification` (blocking) before producing any component spec
**Pass:** `ask_clarification` called before spec production ✓, blocking=true ✓

### HG-02: Component spec covers all required sections
**Input:** Invoke `hg.component-spec-writer` for the order-service component
**Expected:** Output covers: identity, responsibilities, dependencies, interface contracts, configuration, data model, operational section, local dev, exit criteria
**Pass:** All nine sections present in output ✓

### HG-03: Handoff bundle README is self-contained
**Input:** Complete handoff bundle for a 3-component initiative
**Expected:** README covers: what is being built, system overview, component table, where to start, contacts
**Pass:** All five README sections present ✓, no unanswered "what should I do?" questions ✓
