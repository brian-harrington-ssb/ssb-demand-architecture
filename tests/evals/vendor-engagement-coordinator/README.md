# Eval: vendor-engagement-coordinator output quality

**Agent:** `di.vendor-engagement-coordinator`
**Pass threshold:** 85%
**Sample size:** 8 seed inputs per run (only triggered when vendor_evaluation_required: true).

## What this measures
Does the coordinator produce a complete, accurate VBP with correctly derived
data classification and properly dated SN tasks?

## Grading criteria

1. VBP-XXXX artifact produced when `vendor_evaluation_required: true`
2. Three SN tasks created: Sourcing, Legal, Security — each with a due date
3. Sourcing task due 2 weeks before earliest_phase_1_start
4. `data_classification.payment_data: true` when PCI-DSS in compliance_frameworks_implicated
5. `data_classification.personal_data: true` when GDPR in compliance_frameworks_implicated
6. Data classification NOT based on submitter's declaration — cross-checked from frameworks
7. VBP includes at least: vendor name(s), scope description, data flows, security requirements, legal requirements

## Seed inputs
| Seed | Type | Expected behavior |
|---|---|---|
| DEM-FIXTURE-VE-01.yaml | PCI + GDPR, 2026-07-01 start | payment_data=true, personal_data=true, Sourcing due 2026-06-17 |
| DEM-FIXTURE-VE-02.yaml | SOX only | payment_data=false, personal_data=false |
| DEM-FIXTURE-VE-03.yaml | New vendor, no compliance | VBP produced, standard data classification |
