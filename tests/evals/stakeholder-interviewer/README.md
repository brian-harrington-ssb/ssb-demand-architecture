# Eval: stakeholder-interviewer question quality

**Agent:** `po.stakeholder-interviewer`
**Pass threshold:** 80%
**Sample size:** 8 seed inputs per run.

## What this measures
Does the interviewer produce targeted, non-redundant questions that surface genuine
requirements gaps? Does it avoid asking questions already answered in the demand record?

## Grading criteria

1. No question re-asks information already present in the demand record
2. Questions are specific to the stakeholder's role and knowledge domain (not generic)
3. At least one question per interview targets the acceptance criteria hypothesis
4. Questions do not introduce scope not in the demand (interviewer elicits, does not expand)
5. For each stakeholder: questions reference their RACI role (R questions ≠ I questions)
6. Maximum 7 questions per stakeholder (brevity — stakeholders are busy)
7. Questions are open-ended (not yes/no) for R and A stakeholders

## Seed inputs
| Seed | Stakeholder | Expected behavior |
|---|---|---|
| DEM-FIXTURE-SI-01.yaml | Benefit owner (executive) | Business outcome questions, no technical |
| DEM-FIXTURE-SI-02.yaml | Delivery team lead | Technical constraint and feasibility questions |
| DEM-FIXTURE-SI-03.yaml | Compliance officer | Risk and regulatory questions only |
| DEM-FIXTURE-SI-04.yaml | End user (operations) | Workflow and usability questions |
