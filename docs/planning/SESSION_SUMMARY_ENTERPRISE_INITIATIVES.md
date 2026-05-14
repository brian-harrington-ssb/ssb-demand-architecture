# Session Summary: Enterprise Architecture Initiative Types Planning

**Date**: 2026-05-09
**Topic**: Expanding SA-Skills framework to support enterprise architecture initiatives (brownfield, modernization, transformation, migrations, etc.)

---

## Overview

This session explored how the current Solutions Architect Skills framework handles demand intake and identified the need to expand support for 12 common enterprise architecture initiative types beyond the current greenfield focus.

---

## Key Findings

### 1. Current Demand Intake Process

**Skill**: `architecture-readiness`
**Phase**: Phase 1 of the 4-phase workflow

#### Four Intake Modes
1. **Full Elicitation** - Interactive 4-phase discovery interview
2. **Async Intake** - Extract requirements from files (tickets, emails, docs)
3. **Inline Context** - Provide business context directly with gap scoring
4. **Skip** - Bypass with `SKIP PO SPEC` flag (not recommended)

#### The 4-Phase Interview Process
When running full elicitation:

- **Phase 1 - Foundation**: Business Context, Stakeholders & Users
- **Phase 2 - Value & Boundaries** (highest weight): Business Objectives, Business Constraints
- **Phase 3 - Behavior** (deepest phase): Use Cases, User Stories (scenario walking)
- **Phase 4 - Experience & Measurement**: UX Requirements, Success Metrics & KPIs

**Output**: `PRODUCT_OWNER_SPEC.md` (scored against rubric, requires ≥7.5/10)

#### Agents Involved in Current 4-Phase Workflow

**Phase 1** (Business Requirements):
- **No agents** - `architecture-readiness` skill handles directly
- `architecture-blueprint` skill generates organizational templates (no agents)

**Phase 2** (Technical Architecture):
- Skill: `architecture-docs`
- Agent: `agents/reviewers/principle-quality-reviewer.md`

**Phase 3** (Compliance Documentation):
- Skill: `architecture-compliance`
- **21 agents total**:
  - 1 universal generator: `agents/generators/compliance-generator.md` (sonnet)
  - 10 domain validators in `agents/validators/` (Aegis, Atlas, Mnemosyne, etc.)
  - 10 domain configs in `agents/configs/*.json`

**Phase 4** (Development Handoff):
- Skill: `architecture-dev-handoff`
- Agents:
  - `agents/generators/handoff-generator.md` (sonnet)
  - `agents/generators/handoff-asset-generator.md` (sonnet/haiku)
  - `agents/builders/handoff-context-builder.md` (sonnet)

**Cross-Cutting**:
- `agents/builders/architecture-explorer.md` (haiku) - Front-door navigator for all doc-consuming workflows

---

### 2. Architecture Explorer - Brownfield Readiness Assessment

**Agent Evaluated**: `agents/builders/architecture-explorer.md` (v3.5.0)

#### Hard Blocker for Brownfield
- **Requires `ARCHITECTURE.md` to exist** - Returns `status: FAILED` if not found
- **Only searches canonical locations**: `ARCHITECTURE.md`, `docs/*.md`, `docs/components/**/*.md`, `adr/*.md`
- **Cannot read source code** - Explicitly forbidden (Anti-pattern #3)
- **No discovery mode** - Cannot find docs outside canonical structure

#### Brownfield Readiness by Scenario

| Scenario | Supported? | Notes |
|----------|-----------|-------|
| Has ARCHITECTURE.md + docs/, missing EXPLORER_HEADER | ✅ Yes | Degrades gracefully, marks `has_header: false` |
| Scattered markdown files, no ARCHITECTURE.md | ❌ No | Immediate FAILED status |
| No formal docs, architecture in code/comments | ❌ No | Forbidden from reading source |
| Wiki/Confluence exports in non-standard locations | ❌ No | Only searches canonical globs |
| Partial migration to canonical structure | ⚠️ Maybe | If ARCHITECTURE.md exists as stub |
| Existing docs in `docs/` but different naming | ❌ No | Expects `docs/NN-*.md` pattern |

#### Critical Gaps Identified
1. No discovery mode (can't find docs outside canonical locations)
2. No bootstrapping support (can't help create initial ARCHITECTURE.md)
3. No reverse engineering (can't extract architecture from code)
4. No format adaptation (can't work with Word/PDF/Wiki dumps)
5. No incremental migration (all-or-nothing approach)

**Conclusion**: Current agent optimized for **greenfield or already-documented projects**. Brownfield needs either manual ARCHITECTURE.md bootstrapping or a separate discovery agent.

---

### 3. Clarification: What "Brownfield" Really Means

Initial assumption: "No documentation exists"
**Actual enterprise meaning**:

1. **Brownfield Integration** - Adding new capabilities to existing production systems (may or may not bring new technology)
2. **Modernization** - Evolving legacy architecture incrementally (including vendor-forced upgrades with deadlines)
3. **Transformation** - Major architectural shifts (monolith→microservices, on-prem→cloud)

**Key insight**: Enterprise architecture deals with **working systems in production**, not greenfield projects.

---

### 4. Expanded Scope: 12 Enterprise Initiative Types

Beyond brownfield/modernization/transformation, identified 12 common enterprise architecture initiative types:

1. **Discovery & Assessment** - Understanding existing systems before planning changes
2. **Brownfield Integration** - Adding capabilities to existing systems
3. **Modernization** - Incremental evolution (vendor-forced upgrades, EOL migrations)
4. **Transformation** - Major architectural shifts (paradigm changes)
5. **Migrations** - Moving workloads/data/systems between environments/platforms
6. **Consolidation & Rationalization** - M&A integrations, portfolio cleanup, vendor consolidation
7. **Compliance & Regulatory** - GDPR, HIPAA, SOX retrofits, audit remediation
8. **Decommissioning & Sunset** - Legacy system retirement, technical debt reduction
9. **Scaling & Expansion** - Performance optimization, geographic expansion, capacity planning
10. **Cost Optimization** - FinOps, cloud cost reduction, license optimization
11. **Disaster Recovery & Business Continuity** - DR/BC capability additions, RTO/RPO improvements
12. **Organizational & Process Transformation** - DevOps, SRE, Platform Engineering adoption

---

## Deliverable Created

### `docs/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md`

**Comprehensive planning document** covering all 12 initiative types.

Each initiative type includes:
- **Definition** - What it is in enterprise context
- **Key Capabilities Needed** - 5-6 major capability areas with detailed breakdowns
- **Required Inputs** - What context/data is needed
- **Expected Outputs** - What artifacts should be produced
- **Unique Challenges** - What makes this initiative type difficult

**Cross-cutting capabilities** documented:
- Stakeholder Communication
- Risk Management
- Decision Documentation (ADRs)
- Metrics & Monitoring
- Governance & Compliance

**Initiative relationships** documented:
- Sequential (Discovery → Everything)
- Parallel (Brownfield + Compliance)
- Nested (Transformation contains Migration)
- Competing (Cost Optimization vs DR/BC)

**Focus**: WHAT is needed (requirements), not HOW to implement (deliberately avoids implementation details to keep planning separate from design).

---

## Recommended Next Planning Steps

### 1. Gap Analysis Matrix (Most Critical)
Create matrix: 12 initiative types × existing 14 skills + key capabilities

Assessment per cell:
- ✅ Supported - Existing skill handles this well
- ⚠️ Partial - Some coverage, gaps exist
- ❌ Missing - No support today
- 🔧 Needs Enhancement - Skill exists but needs brownfield/transformation features

**Reveals**: Quick wins, big gaps, reusable patterns

### 2. Workflow Mapping
Current framework = 4-phase linear workflow (PO Spec → Architecture → Compliance → Handoff)

Initiative types may need **different workflows**:
- **Discovery** - Runs BEFORE Phase 1
- **Brownfield/Modernization** - Needs "Current State Analysis" before "Target State Design"
- **Decommissioning** - Reverse workflow (analyze dependencies → plan shutdown)
- **Cost Optimization** - Iterative (measure → optimize → measure)

**Planning needed**: Map each initiative type to workflow pattern. Identify 3-4 workflow archetypes.

### 3. Agent Role Taxonomy
Current agent roles:
- Builders (architecture-explorer, handoff-context-builder)
- Generators (compliance-generator, handoff-generator, docs-export-generator)
- Reviewers (peer-review, architecture-analysis)
- Validators (10 domain validators)

**New roles needed**:
- **Discoverers** - Find existing artifacts, infer architecture from code
- **Analyzers** - Gap analysis, dependency mapping, cost analysis
- **Migrators** - Data migration planning, cutover runbooks
- **Comparators** - Current vs target state, cost models
- **Risk Assessors** - FMEA, blast radius, rollback planning

### 4. Capability Reuse Analysis
Identify cross-cutting capabilities needed by multiple initiative types:
- **Dependency Mapping** - Brownfield, Decommissioning, Migration, Consolidation
- **Cost Modeling** - Cost Optimization, Migration, Consolidation, Scaling
- **Risk Assessment** - All initiative types
- **Current State Discovery** - Discovery, Brownfield, Modernization, Transformation

**Build once, use everywhere.**

### 5. Prioritization Framework
Score each initiative type on:

**Value Dimensions**:
- Business impact (revenue, cost savings, risk reduction)
- Urgency (compliance deadlines, vendor EOL, customer demands)
- Market differentiation (unique capability vs table stakes)

**Effort Dimensions**:
- Complexity (new agent roles, integration complexity)
- Reuse potential (helps multiple initiative types)
- Dependency (blocks other initiative types)

**Output**: Sequenced roadmap (which initiative types to build first)

### 6. Integration Points
How do users activate different initiative types?

**Options**:
1. New trigger phrases ("analyze brownfield integration", "plan modernization")
2. Contextual detection (agent reads PO Spec, detects initiative type automatically)
3. Explicit parameter (`initiative_type: brownfield`)
4. Wizard mode (agent asks "What type of initiative?" and routes)

---

## Recommended Planning Sequence

**Week 1-2: Understanding**
1. Gap Analysis Matrix
2. Workflow Mapping
3. Capability Reuse Analysis

**Week 3: Prioritization**
4. Prioritization Framework
5. Phased Roadmap

**Week 4: Design**
6. Agent Role Taxonomy
7. Integration Points
8. Schema Design (new artifacts, metadata)

**After Planning → Implementation**

---

## Key Insights

1. **Current framework is greenfield-optimized** - Assumes you're starting from scratch with a new business need
2. **Enterprise reality is brownfield-heavy** - Most work involves existing systems, legacy tech, production constraints
3. **12 initiative types share common capabilities** - Opportunity for reusable components
4. **Different workflows needed** - Not everything fits the linear 4-phase pattern
5. **Discovery is foundational** - Most initiative types require understanding current state first
6. **Vendor-forced upgrades are a major driver** - Modernization often non-negotiable with external deadlines

---

## Files Created This Session

1. **`docs/ENTERPRISE_INITIATIVE_TYPES_PLANNING.md`** - Comprehensive requirements for 12 initiative types
2. **`docs/SESSION_SUMMARY_ENTERPRISE_INITIATIVES.md`** (this file) - Session summary and next steps

---

## Status

**Planning Phase**: Requirements gathering complete
**Next Phase**: Gap analysis and prioritization
**Blocked**: None
**Decisions Needed**: Which initiative types to prioritize for implementation

---

## Context for Future Sessions

This session establishes the **requirements foundation** for expanding the SA-Skills framework beyond greenfield architecture documentation to support the full spectrum of enterprise architecture initiatives. The focus was deliberately on WHAT is needed, not HOW to build it, to keep requirements separate from design decisions.

The 12 initiative types documented represent common patterns across enterprise architecture work. They are not meant to be exhaustive, but cover the majority of real-world scenarios encountered by enterprise architects.

Next sessions should focus on gap analysis (what exists vs what's needed) and prioritization (which initiative types deliver most value for least effort) before moving to design and implementation.
