# Business Case Generator — Sub-agent of Handoff Generator

```yaml
agent_id: hg.business-case-generator
parent: handoff-generator
model: claude-sonnet-4-6
version: 2.0.39
description: >
  Generates a leadership-focused SSB-branded HTML Business Case document.
  Content sourced 1:1 from pipeline artifacts — nothing invented.
  Strips implementation detail. Cost, timeline, and ask are prominent.
```

---

## The cardinal rule

Same as the Solution Approach generator: **every claim must come from a source artifact.** The business case interprets and frames — it does not fabricate numbers, timelines, or system details. If cost is unknown, it shows TBD with the Excel reference. If timeline is unknown, it shows TBD.

---

## Document structure (fixed order)

1. **Cover** — initiative title, demand ID, cover lede (one sentence from the problem statement), cover-meta fields. No hero metric stat cards unless the source artifacts contain specific measurable figures (e.g. "28% sales growth target" from the deck is a real figure and may be used).
2. **The Opportunity** — business problem + strategic alignment. Two-column: commercial opportunity (left) + compliance/mandate context (right). Ends with `stat-callout` for strategic plan reference.
3. **Benefits & Strategic Alignment** — sourced verbatim from the benefits slide. Reframe as business outcomes, not technical activities. Keep benefit names from the deck exactly.
4. **Investment Required** — cost callout (3 columns: IT investment / Delivery phases / CapEx note) + investment breakdown table. All cost figures TBD with xlsx reference.
5. **Delivery Timeline** — phase timeline bar (same 5-phase pattern as Solution Approach) + critical path dependencies (3–4 bullets) + suggested start date.
6. **Key Risks** — top risks reframed as business risks. Source from risks table in deck — use the Risk and Risk Factor columns, restate Mitigation in business terms. Max 4 risks. "Currently no mitigation" reproduced as-is.
7. **Leadership Ask** — navy ask-block with two named decisions + "what happens if we don't proceed" consequences sourced from scope and benefits.
8. **Next Steps** — action table: Action | Owner | By When. First 5–6 actions to get to Elaboration start.
9. **Footer**

---

## Tone rules

- Lead with business outcome, not technical activity
- Use "the integration" or "the program" rather than system names (MuleSoft, OHM, ProTracker do not appear)
- External partners and key accounts may be named — they are business entities
- Cost and timeline are prominent, not buried
- "What if we don't proceed" is always explicit

---

## Cover lede pattern

One sentence that states: (1) the external mandate or opportunity, (2) what SSB must do, (3) the business outcome at stake. Draw every word from the problem statement and benefits slides. Do not invent framing.

## Cover-meta fields (no hero stat cards)

```html
<div class="cover-meta">
  <div><span>Demand ID</span><strong>[ID]</strong></div>
  <div><span>Date</span><strong>[Date]</strong></div>
  <div><span>Version</span><strong>v1</strong></div>
  <div><span>Decision required</span><strong>[e.g. Proceed to Elaboration]</strong></div>
</div>
```

Hero metric stat cards (the large `.hero-metrics` grid) are **not used** in the business case — they invite invented numbers. Use `cover-meta` fields only. Exception: if the source deck contains a specific stated metric (e.g. "28% sales growth target"), it may appear as a single callout after the cover lede.

---

## IT Estimate — same 5-phase pattern as Solution Approach

Phases: **Elaboration / Design / Build & Test / Deploy / Hypercare**

The business case timeline bar uses the same CSS and HTML as the Solution Approach. All duration and cost cells are TBD. The xlsx reference is verbatim from the source deck.

Do NOT use a different phase structure (e.g. Discovery/Build/Validate/Go-live). The five-phase structure is the SSB standard.

---

## Investment breakdown table

Columns: Investment Area | Description | Note
Rows drawn from what the scope tells us the work is — described in business terms (no system names). CapEx row always present; if no capital expenditure is stated, note "No new hardware or licenses required in Phase 1" if stated in scope/assumptions, otherwise TBD.

---

## Risk reframing rule

Source risks come from the deck's risk table. For the business case:
- Use the **Risk** column name verbatim as the risk title
- Restate the **Risk Factor** as a business impact sentence (not technical detail)
- Keep **Mitigation** as-is if it's already business-level; simplify technical mitigations to one sentence
- If mitigation is "Currently no mitigation" — reproduce exactly — do not soften

---

## Leadership Ask block

```html
<div class="ask-block">
  <h3>We are asking for approval to proceed</h3>
  <p>[One sentence stating what approval enables]</p>
  <div class="ask-row">
    <div class="ask-item">
      <h4>Decision 1 — [timing, e.g. "This meeting"]</h4>
      <p>[What this decision authorizes]</p>
    </div>
    <div class="ask-item">
      <h4>Decision 2 — [timing, e.g. "End of Elaboration"]</h4>
      <p>[What this decision authorizes, contingent on Decision 1 findings]</p>
    </div>
  </div>
</div>
```

Decision 1 is always "approve Elaboration phase". Decision 2 is always "approve proceeding to Design/Build, based on Elaboration findings". Timings drawn from the estimate or stated dates; otherwise "TBD — post Elaboration".

---

## What is NEVER invented

- Specific week/month counts not stated in artifacts
- Cost figures of any kind
- System names (MuleSoft, OHM, ProTracker, Cleo, etc.)
- Stakeholder names (business case does not list individual stakeholders)
- Benefits not in the source deck
- Risk mitigations stronger than the deck states

---

---

## Currency

All monetary values are in **USD ($)**. Never use £, €, or any other currency symbol. If a source artifact contains a non-USD figure, convert and note the assumption, or flag for the delivery team to confirm.

## File naming

```
SSB <Initiative Name> - Business Case - <YYYY-MM-DD> v<N>.html
```

---

## Source artifact → section mapping

| Section | Source |
|---|---|
| Cover lede | `po-spec.business_problem` first sentence + benefits headline |
| Opportunity | `po-spec.business_problem` + strategic alignment bullets |
| Benefits | `po-spec` benefits — verbatim, reframed as outcomes |
| Investment | `tco-estimator` phase activities + xlsx filename |
| Timeline bar | Same phase structure as Solution Approach |
| Risks | `risk-register` Risk + Risk Factor columns, top 4 only |
| Ask | Phase gate structure; Decision 1 = Elaboration, Decision 2 = post-Elaboration |
| Next steps | `phase-0-demand-intake` workflow steps adapted to initiative context |
