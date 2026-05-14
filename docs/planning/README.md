# Planning documents

This directory contains planning and research documents that inform the
SSB Architecture Agent Suite roadmap. These are input documents — they
describe WHAT is needed, not HOW the pipeline implements it.

## Files

### `QUALITY_CONTROL_METHODOLOGY.md`
Quality control methodology for AI agent workflows. Original five-layer model
(Structural, Semantic, Domain, Output Contract, Post-Generation) extended with
ten additional sections covering gaps critical to multi-agent pipelines:
Layer 0 (Input Contract Validation), Layer 6 (Cross-Agent Consistency),
Hallucination and Citation Integrity, Confidence Calibration, Business Logic
Validation, Agent Identity/Persona Drift, Context Window Management, Temporal
and Version Consistency, Graceful Degradation, and Human Checkpoint Quality.

**Status:** Reference document — implementation begins in the suite layer by layer.
**Used by:** All Phase 0 agent QC work (output contracts, blocklists, validators, gate rules).

### `ENTERPRISE_INITIATIVE_TYPES_PLANNING.md`
Comprehensive requirements for 12 common enterprise architecture initiative
types: Discovery & Assessment, Brownfield Integration, Modernization,
Transformation, Migrations, Consolidation & Rationalization,
Compliance & Regulatory, Decommissioning & Sunset, Scaling & Expansion,
Cost Optimization, DR/BC, and Organizational & Process Transformation.

For each type: definition, key capabilities needed, required inputs,
expected outputs, and unique challenges.

**Status:** Requirements complete. Gap analysis and prioritization in progress.
**References:** TODO.md T13–T15, PLANNING.md — Enterprise initiative types section,
ADR-006 (program vs demand layer)

### `SESSION_SUMMARY_ENTERPRISE_INITIATIVES.md`
Session summary from 2026-05-09 covering the analysis that produced the
planning document above. Includes: current SA-Skills framework assessment,
architecture explorer brownfield readiness gaps, recommended next planning
steps (gap analysis matrix, workflow mapping, agent role taxonomy,
capability reuse analysis, prioritization framework), and recommended
4-week planning sequence.

**Key insight:** Current pipeline is greenfield-optimized. Enterprise reality
is brownfield-heavy. 12 initiative types share common capabilities — build
once, use everywhere.

## How to use these documents

These files are reference material for:
- Agents specifying new demand types (T13–T15)
- Designing the program layer (ADR-006)
- Expanding the demand_type enum beyond the current 10 values
- Building the gap analysis matrix (PLANNING.md)

The enterprise initiative type labels shown in brackets throughout the pipeline
(e.g. `enhance-existing` [Brownfield Integration]) are sourced from the
taxonomy defined in `ENTERPRISE_INITIATIVE_TYPES_PLANNING.md`.
