# Planning — ServiceNow Idea Triage Classifier

**Status:** Scoping
**Author:** Architecture team
**Last updated:** 2026-05-11

---

## Summary

A standalone Claude agent that classifies raw ServiceNow Idea records before
they enter the architecture pipeline. For each Idea it outputs: should it become
a full Demand or a lightweight Enhancement, which team should own it, and what
information is missing. It is **not** part of the SSB Architecture Agent Suite —
it sits one step earlier, between Idea submission and Demand promotion in
ServiceNow.

Years of historical Idea data exist. This is the training signal that makes the
classifier viable without traditional ML — Claude with the right prompt and
examples does the job.

---

## Why build this

**Today, every Idea is reviewed manually by the submitter's manager or the
Delivery Pipeline Coordinator.** They decide whether the Idea has enough shape
to be promoted to a Demand, which team should own it, and whether to push back
for more information. This is judgment work at low volume — and the volume is
growing.

**Three concrete pain points:**

1. **Inconsistent triage.** Different reviewers make different calls on similar
   Ideas. Some get promoted too early (back into the queue at QQ stage). Some
   sit in Ideas indefinitely because no one knows who should own them.

2. **No memory.** When a new Idea looks like one that was rejected six months
   ago, nobody catches it. The classifier can surface similar past Ideas with
   their outcomes.

3. **Reviewer load.** Manager triage is a tax on busy people. Most Ideas have
   clear answers — the classifier can handle high-confidence cases and surface
   only the genuinely ambiguous ones to humans.

---

## Scope — what it does

**Inputs (per Idea):**
- ServiceNow Idea record (HTML or structured fields)
- Submitter name and department
- Free-text description and business justification
- Any structured fields the submitter filled in (category, priority, affected
  systems, requested completion)

**Outputs:**

```yaml
idea_triage:
  idea_id: IDEA-XXXX
  classified_at: 2026-05-11T14:32:00Z

  # Primary decision
  recommendation: enhancement | demand | reject | needs-more-info
  confidence: high | medium | low
  reasoning: |
    One paragraph explaining the recommendation, what features of the Idea
    drove it, and what would change the recommendation.

  # Routing
  suggested_value_stream: <one of 9 SSB value streams>
  suggested_owner_team: <IT team name>
  cross_team_dependencies: [<team names if any>]

  # Sizing signal
  estimated_complexity: small | medium | large
    # small: feels like an enhancement (≤160hrs typical scope)
    # medium: project-sized, 200–500hrs
    # large: program-sized, 500hrs+
  complexity_basis: |
    What in the description signals this size? Similar past Ideas?

  # Quality signals
  information_completeness: complete | partial | sparse
  missing_information:
    - benefit_owner: not named
    - affected_systems: not specified
    - expected_outcome: described in feelings, not measurable terms

  # Pattern matching
  similar_past_ideas:
    - id: IDEA-0123
      outcome: promoted-to-demand (DEM-0045 — delivered Q2 2025)
      similarity: "Same Shopify B2B enhancement pattern"
    - id: IDEA-0456
      outcome: rejected (insufficient business case)
      similarity: "Similar scope, no benefit owner named"

  # Flags for human attention
  flags:
    - touches_multiple_teams
    - regulatory_signal
    - high_complexity_low_information
    - duplicate_of_active_demand: DEM-XXXX

  # Action
  next_step: auto-promote | route-to-manager-for-review | request-clarification | reject
  next_step_actor: dpc | submitter-manager | submitter
```

**What it does not do:**
- Score the Idea (that's Phase 0's job once promoted to Demand)
- Estimate cost or timeline in detail (Phase 0 again)
- Make the final decision (DPC or manager still does for non-high-confidence cases)
- Touch the demand record schema (Ideas are pre-pipeline)

---

## What makes this viable

**The training data already exists.** Years of historical Ideas with their
outcomes (promoted, rejected, sat-in-queue) are the labelled dataset. Even
~100 well-labelled examples is enough for Claude to learn the SSB-specific
patterns of what "feels like" an enhancement vs a demand at SSB.

**The taxonomy is in place.** The nine SSB value streams are defined. The
enhancement eligibility rules (six conditions, 160hr threshold, CapEx-only)
are in `scoring-config.yaml`. The classifier doesn't need to invent classification
logic — it applies the existing rules to a less-structured input.

**Claude handles this class of problem well.** This is prompt-based classification
with reasoning — not a regression or a generative task. The model reads the Idea,
applies the rules, returns a structured output. No fine-tuning required.

**Graceful degradation already designed.** When information is sparse, the
classifier marks `confidence: low` and routes to a human. The pipeline already
handles `[NOT DOCUMENTED]` markers and incomplete information — same pattern.

---

## What makes this hard

**The enhancement/demand boundary requires judgment.** A raw Idea doesn't have
effort hours. The classifier has to estimate whether it *feels* like ≤160hrs
based on description complexity, scope breadth, and patterns in past Ideas.
Wrong calls in either direction have cost — over-promotion adds queue noise,
under-promotion delays good work.

**Team routing is ambiguous when Ideas touch multiple domains.** Most non-trivial
Ideas hit two or three teams. The classifier needs to surface the primary owner
*and* flag cross-team dependencies — without making the human ignore the flags.

**Ideas are noisy text.** Submitter quality varies. Some Ideas are detailed and
well-structured. Many are one paragraph with key context missing. The classifier
must handle thin inputs without inventing what's not there.

**Distribution shift.** SSB's mix of Idea types changes year to year as the
business changes. A classifier trained on 2023 patterns may be wrong about 2026
patterns. Re-evaluation against recent Ideas needs to be part of the operating model.

---

## Architecture — where this sits

```
[Submitter creates Idea in ServiceNow]
        ↓
[idea-triage agent runs]                  ← THIS
        ↓
   ┌────┴────┬────────┬──────────┐
   ↓         ↓        ↓          ↓
auto-     route to  request   reject
promote   manager   info      with
to        for       from      reason
Demand    review    submitter
   ↓         ↓        ↓
[Demand record created in ServiceNow]
        ↓
[SSB Architecture Agent Suite — Phase 0]   ← existing pipeline
```

**The classifier is its own agent in its own repo.** Sharing terminology
(value streams, enhancement rules) with the architecture suite is fine — those
are SSB-wide concepts, not suite-specific. But the classifier has different
inputs (Ideas, not Demands), different outputs (triage recommendations, not
demand assessments), and a different audience (Ideas reviewers, not the
architecture pipeline).

Keeping it separate also lets it evolve independently. If the architecture suite
changes its enhancement rules, the classifier reads the same `scoring-config.yaml`
and adapts. If the classifier needs a model fine-tune or a different platform,
it doesn't affect the suite.

---

## Implementation plan

### Phase 1 — Data prep (1–2 days)

**Goal:** Labelled dataset of historical Ideas with outcomes.

**Steps:**
1. Export Ideas from ServiceNow with these fields: ID, submitted_date, submitter,
   department, short_description, description, category, priority, affected_systems,
   state (resolved/canceled/promoted), promoted_to_demand_id, outcome_reason.
2. Filter to Ideas from the last 2–3 years where the outcome is known
3. Label each Idea with its actual outcome:
   - `promoted-to-enhancement` (became ENH-XXXX)
   - `promoted-to-demand` (became DEM-XXXX, completed Phase 0)
   - `rejected-by-manager` (closed without promotion)
   - `sat-in-queue` (>180 days no action — effectively rejected)
   - `needs-more-info` (was returned to submitter for development)
4. For each Idea, capture the team that ultimately owned it
5. Export as JSON for use as classifier examples and held-out test set

**Output:** `ideas-dataset.json` with ~300–500 labelled records (depending on
volume).

**Needed from SSB:** ServiceNow Idea export with appropriate filtering. Should be
possible to do as a ServiceNow report export. DPC time to validate outcome labels
on ~20 ambiguous cases.

---

### Phase 2 — Classifier agent spec (1 day)

**Goal:** A full AGENT.md for `idea-triage` following the same structure as
existing SSB suite agents.

**Required sections:**
- Identity, model, version
- What you receive (Idea record + scoring-config.yaml + value stream registry)
- What you produce (output schema above)
- Classification logic (decision tree for enhancement/demand/reject/needs-more-info)
- Routing logic (value stream → team mapping)
- MUST NOT rules (don't invent fields, don't auto-promote at low confidence,
  don't reject without specific reason)
- Gap handling ([NOT DOCUMENTED] markers — same pattern as suite)
- Output template

**Reuse from suite:**
- Nine value streams (taxonomy)
- Enhancement eligibility rules (scoring-config.yaml)
- `[NOT DOCUMENTED]` gap marker convention
- Output discipline rules from QC methodology

---

### Phase 3 — Classification prompt + tuning (1–2 days)

**Goal:** Working classifier with confidence calibration tested against held-out data.

**Steps:**
1. Build the classification prompt using 5–10 representative Ideas as
   few-shot examples
2. Run against held-out test set (~50 Ideas not used in prompt)
3. Measure: accuracy on recommendation, accuracy on team routing, calibration of
   confidence (high-confidence calls should be ≥90% accurate)
4. Tune prompt for cases where the classifier is systematically wrong
5. Add edge case examples (sparse description, multi-team scope, regulatory signal)

**Success criteria:**
- ≥85% accuracy on recommendation against held-out historical outcomes
- ≥80% accuracy on team routing
- High-confidence calls (model says "high") are ≥90% accurate (otherwise the
  auto-promote pathway is unsafe)

---

### Phase 4 — Team routing table (0.5 days)

**Goal:** Lookup table mapping value streams + demand type signals to IT team owners.

**Inputs needed from SSB:**
- IT org chart current as of 2026
- Owner team for each of the nine value streams
- Override rules for cross-team scenarios (e.g. "Shopify integration → eCommerce
  IT leads, Integration IT consulted")

**Output:** `team-routing.yaml` consumed by the classifier.

---

### Phase 5 — Integration (0.5 days)

**Goal:** The classifier output drives downstream action.

**Two integration paths:**

**A. ServiceNow webhook (preferred long-term)**
- New Idea created → webhook fires → classifier runs → output written to Idea record
- High-confidence enhancements/demands auto-promote
- Medium-confidence routes to manager queue with classifier reasoning
- Low-confidence routes to submitter with clarification questions

**B. Batch mode (short-term)**
- Classifier runs daily on un-triaged Ideas
- Output sent to DPC as a daily triage queue email
- DPC reviews and confirms each recommendation

Phase B is the right first step. Webhook integration is its own work item once
the classifier is proven.

---

### Phase 6 — Testing and validation (1 day)

**Goal:** Confidence the classifier won't break things in production.

**Tests:**
- Tier 1 static checks (same pattern as suite test runner): the agent spec is
  well-formed, references valid value streams, has all MUST NOT rules
- Tier 2 logic checks: classification rules apply correctly to fixture inputs
- Tier 3 historical validation: re-run against a fresh held-out set of recent
  Ideas, measure accuracy drift

**Pilot mode:** Run in parallel with human triage for 4 weeks. Classifier output
is advisory only — human still makes the call. Compare disagreements. Adjust prompt.
After pilot, classifier becomes primary with human-in-the-loop on low confidence.

---

## Effort summary

| Phase | Work | Days | Dependencies |
|---|---|---|---|
| 1 | Data prep — labelled dataset | 1–2 | ServiceNow export, DPC time for ambiguous cases |
| 2 | Agent spec | 1 | Phase 1 outputs |
| 3 | Classification prompt + tuning | 1–2 | Labelled dataset, ~50 test examples |
| 4 | Team routing table | 0.5 | IT org chart, value stream owners |
| 5 | Integration (batch mode) | 0.5 | DPC workflow integration |
| 6 | Testing + pilot setup | 1 | Phases 1–5 |
| **Total** | | **5–7 days** | |

Pilot phase: 4 weeks of advisory operation before primary cutover.

---

## Open questions for SSB

1. **Where does the classifier output live?** Written back to the ServiceNow
   Idea record? A separate triage queue? A dashboard?

2. **What's the auto-promote threshold?** Is "high confidence" enough to bypass
   human review, or does every Idea go through a human regardless? My recommendation:
   start with human-always for first 4 weeks (pilot), then move to auto-promote
   for high confidence only after track record is established.

3. **Who maintains the team routing table?** This needs an owner — IT org changes,
   teams reorganise. Probably the DPC or the EA team.

4. **What's the policy on stale Ideas?** The classifier could surface Ideas that
   have sat unactioned for >X days. Today no one is doing this. Is there appetite
   for an auto-close rule on truly abandoned Ideas?

5. **Do enhancements skip Phase 0 entirely?** Currently the suite says enhancements
   get a brief and go straight to delivery. The classifier could recommend
   `enhancement` and bypass Phase 0 — confirm this is desired behavior, not just
   a faster path through Phase 0.

---

## What this is not

- **Not a fine-tuned model.** Claude with a good prompt and few-shot examples
  is sufficient. Save fine-tuning for if accuracy plateaus below target.

- **Not a replacement for the architecture suite.** It feeds the suite by
  improving the quality of Demands entering Phase 0.

- **Not a substitute for the human reviewer entirely.** It's an assistant that
  handles high-confidence cases and surfaces the genuinely ambiguous ones to humans.

- **Not a permanent solution.** As SSB processes mature and the demand backlog
  becomes more structured at submission time, this classifier becomes less
  necessary. It's a transitional tool for the current state where Ideas are noisy.

---

## Decision needed

Build it? The 5–7 day estimate is contingent on having the labelled dataset and
team routing inputs. If those take longer to gather from SSB, the build itself
remains 3 days of agent work.

**Recommended next step:** If yes, start with Phase 1 (data export). The dataset
is the long pole — everything downstream depends on it. Build the classifier
prototype against a subset (~50 examples) while the full export is being prepared.
