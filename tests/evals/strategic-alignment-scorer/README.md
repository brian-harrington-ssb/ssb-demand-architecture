# Eval: strategic-alignment-scorer pillar accuracy

**Agent:** `di.strategic-alignment-scorer`
**Pass threshold:** 80%
**Sample size:** 10 seed inputs per run.

## What this measures
Does the scorer correctly score all four SSB pillars, compute the dimension as the
average of pillars ≥ 3, and cite valid sub-themes from the config?

## Grading criteria

1. All 4 pillar_scores present: omnichannel_focus, unique_brand_platforms, leading_quality_service, it_strategy_alignment
2. Dimension score = average of pillars scoring ≥ 3 (within 0.05 tolerance). If no pillar ≥ 3, score = 1.
3. For any pillar ≥ 3: sub_theme_alignments contains at least one sub-theme from that pillar's config entry
4. Sub-theme names match exactly what's in scoring-config.yaml — no invented sub-themes
5. No `roadmap_status` or `roadmap_item_reference` fields produced (dropped in v2.2)
6. `portfolio_balance_flag: true` when demand type already comprises >40% of active portfolio
7. Confidence ≤ medium when OKR register is not populated (never `high` without OKR evidence)

## Seed inputs
| Seed | Type | Expected pillar profile |
|---|---|---|
| DEM-FIXTURE-SA-01.yaml | Omnichannel ecommerce initiative | omnichannel=5, others=1 |
| DEM-FIXTURE-SA-02.yaml | IT infrastructure security | it_strategy=5, others=1 |
| DEM-FIXTURE-SA-03.yaml | Brand product innovation | unique_brands=4, others=1-2 |
| DEM-FIXTURE-SA-04.yaml | Cross-pillar initiative | ≥2 pillars score ≥3 |
| DEM-FIXTURE-SA-05.yaml | No strategic alignment | all pillars = 1, flag set |
