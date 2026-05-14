# Eval: business-analyst requirements quality

**Agent:** `po.business-analyst`
**Pass threshold:** 75% — requirements quality is subjective; threshold reflects this.
**Sample size:** 8 seed inputs per run.

## What this measures
Does the BA produce requirements that are unambiguous, traceable to the business problem,
and free of invented scope?

## Grading criteria

1. Every functional requirement (FR) traces to the business problem or desired outcome
2. No requirement introduces capability that is not implied by the demand or interview data
3. Every must-have FR has at least one acceptance criterion (linked to acceptance-criteria-writer output)
4. Non-functional requirements (NFRs) have measurable thresholds — not "the system should be fast"
5. No requirements reference specific implementation choices (that's Phase 2)
6. `[NOT DOCUMENTED]` markers present where input data is insufficient — never invents
7. Requirements are numbered (FR-01, FR-02...) and categorized (must/should/could)

## Seed inputs
| Seed | Type | Expected behavior |
|---|---|---|
| DEM-FIXTURE-BA-01.yaml | Clear business problem, rich interview data | ≥5 FRs, all traceable |
| DEM-FIXTURE-BA-02.yaml | Vague desired outcome | Clarification requested before requirements |
| DEM-FIXTURE-BA-03.yaml | Many NFRs implied (performance, security) | NFRs with measurable thresholds |
| DEM-FIXTURE-BA-04.yaml | Simple enhancement | 2-3 FRs, proportionate scope |
