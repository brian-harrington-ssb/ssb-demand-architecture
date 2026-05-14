# Four-Phase Requirements Elicitation

**Purpose**: A structured interview methodology for gathering business requirements when no formal specification exists. Produces a complete requirements document through progressive discovery, weighted by section importance.

---

## When to Use

- Starting a new initiative with no documented requirements
- Business stakeholder has "an idea" but no formal spec
- Requirements exist informally (in heads, emails, scattered notes)
- Transitioning from concept to formal requirements documentation

---

## The Four Phases

```
┌─────────────────────────────────────────────────────────────┐
│ PHASE 1: FOUNDATION (~5 min)                               │
│ Business Context + Stakeholders                            │
│ "What problem are you solving? For whom?"                  │
├─────────────────────────────────────────────────────────────┤
│ PHASE 2: VALUE & BOUNDARIES (~10 min)                      │
│ Business Objectives + Constraints                          │
│ "What does success look like? What are the limits?"        │
├─────────────────────────────────────────────────────────────┤
│ PHASE 3: BEHAVIOR (~15 min)                                │
│ Use Cases + User Stories                                   │
│ "Walk me through how users will interact..."               │
├─────────────────────────────────────────────────────────────┤
│ PHASE 4: EXPERIENCE & MEASUREMENT (~8 min)                 │
│ UX Requirements + Success Metrics                          │
│ "How should it feel? How will you measure success?"        │
└─────────────────────────────────────────────────────────────┘
```

---

## Section Weights

Not all sections are equally important. Weight reflects downstream impact:

| Section | Weight | Phase | Rationale |
|---------|--------|-------|-----------|
| Use Cases | 2.5 | Phase 3 | Drives all design decisions |
| Business Constraints | 2.0 | Phase 2 | Hard boundaries, expensive if missed |
| Business Objectives | 1.5 | Phase 2 | Defines success criteria |
| Business Context | 1.0 | Phase 1 | Important but recoverable |
| UX Requirements | 1.0 | Phase 4 | User experience expectations |
| Success Metrics | 1.0 | Phase 4 | Measurable outcomes |
| Stakeholders & Users | 0.5 | Phase 1 | Foundational but brief |
| User Stories | 0.5 | Phase 3 | Supplementary to use cases |
| **Total** | **10.0** | | |

**Implication**: Invest most interview depth in Phase 2 (Value & Boundaries) and Phase 3 (Behavior).

---

## Phase 1: Foundation

**Duration**: ~5 minutes
**Sections**: Business Context (1.0), Stakeholders & Users (0.5)
**Goal**: Understand the business problem, market context, and who's involved

### Opening

Start broad, let stakeholder tell their story:

> "Tell me about the business problem you're trying to solve."

### Topics to Cover

| Topic | Example Questions |
|-------|-------------------|
| **Problem Statement** | "How is this problem being solved today? What's the cost of not solving it?" |
| **Market Context** | "Is this for internal users, customers, or both? What's the competitive landscape?" |
| **Strategic Alignment** | "How does this fit into broader company strategy? What initiatives does it support?" |
| **Stakeholders** | "Who owns this initiative? Who needs to approve? Who will be affected?" |
| **Users** | "Who are the primary users? Any secondary user groups? What are their pain points?" |

### Probing Techniques

**Clarify vague statements**:
```yaml
Statement: "We need to improve customer experience"
Probe: "Which specific aspect of customer experience? What's wrong with it today?"
```

**Quantify impact**:
```yaml
Statement: "This is causing problems"
Probe: "How big is the problem? How many users affected? What's the cost?"
```

### Minimum Requirements

Before moving to Phase 2:
- [ ] Problem statement is clear and specific
- [ ] Target users are identified
- [ ] Key stakeholders are named
- [ ] Strategic context is understood

---

## Phase 2: Value & Boundaries

**Duration**: ~10 minutes
**Sections**: Business Objectives (1.5), Business Constraints (2.0)
**Goal**: Define what success looks like and what boundaries exist

### Transition

> "Now that I understand the problem and who's involved, let's talk about what success looks like and what constraints we're working within."

### Business Objectives

**Make objectives SMART**: Specific, Measurable, Achievable, Relevant, Time-bound

| Vague Objective | SMART Objective |
|-----------------|-----------------|
| "Improve efficiency" | "Reduce order processing time from 4 hours to 30 minutes by Q3" |
| "Increase revenue" | "Generate $2M additional revenue from new channel by end of year" |
| "Better user experience" | "Achieve NPS score of 50+ within 6 months of launch" |

**Key Questions**:
- "What does success look like in 6 months? 12 months?"
- "How will you know this initiative succeeded?"
- "What's the primary business metric this should move?"
- "What's the expected ROI? How was it calculated?"

### Business Constraints

**Categories of Constraints**:

| Category | Example Questions |
|----------|-------------------|
| **Budget** | "What's the approved budget? Any contingency? Who controls it?" |
| **Timeline** | "When must this launch? Hard deadline or target? What drives the date?" |
| **Technical** | "Any required technologies? Forbidden technologies? Integration requirements?" |
| **Regulatory** | "Any compliance requirements? GDPR? HIPAA? Industry-specific regulations?" |
| **Organizational** | "Team constraints? Skills available? Vendor restrictions?" |
| **Operational** | "Support hours? SLA requirements? Maintenance windows?" |

**Probing for Hidden Constraints**:
```yaml
Probe: "What could kill this project?"
Probe: "What's non-negotiable?"
Probe: "If we had to cut scope, what absolutely cannot be cut?"
Probe: "Any political or organizational sensitivities?"
```

### Minimum Requirements

Before moving to Phase 3:
- [ ] At least 2-3 quantified business objectives
- [ ] Budget range documented
- [ ] Timeline with hard vs soft deadlines
- [ ] Regulatory/compliance requirements listed
- [ ] Technical constraints identified

---

## Phase 3: Behavior

**Duration**: ~15 minutes (deepest phase)
**Sections**: Use Cases (2.5), User Stories (0.5)
**Goal**: Understand how users will interact with the system

### Transition

> "Now let's walk through how users will actually use this system. I'll ask you to describe scenarios step by step."

### Use Case Elicitation

**Scenario Walking Technique**:

> "Let's follow a user through the most important workflow. A customer wants to place an order. What's the first thing they do?"

**Progressive Probing**:
```yaml
Step 1: "What happens first?"
Step 2: "Then what?"
Step 3: "What information do they need to provide?"
Step 4: "What does the system do with that?"
Step 5: "How do they know it worked?"
```

**For Each Use Case, Capture**:

| Element | Questions |
|---------|-----------|
| **Actor** | "Who initiates this? What role?" |
| **Preconditions** | "What must be true before this can happen?" |
| **Main Flow** | "Walk me through the happy path step by step" |
| **Alternative Flows** | "What if they want to do X instead?" |
| **Error Handling** | "What could go wrong? What should happen then?" |
| **Postconditions** | "When this is done, what has changed?" |

### Negative Probing

**Explore failure scenarios**:

> "What happens if the payment fails?"
> "What if the user enters invalid data?"
> "What if the system is slow or unavailable?"
> "What if the user abandons halfway through?"

### Use Case Count Heuristic

**Number of use cases indicates architecture complexity**:

| Use Case Count | Typical Complexity |
|----------------|-------------------|
| 1-3 | Simple, focused solution |
| 4-7 | Moderate complexity |
| 8-15 | Complex system |
| 15+ | Consider phasing or splitting |

### User Stories (Supplementary)

**Format**: "As a [role], I want [capability] so that [benefit]"

```yaml
Examples:
  - As a customer, I want to view my order history so that I can track past purchases
  - As an admin, I want to export reports so that I can analyze trends in Excel
  - As a support agent, I want to see customer context so that I can resolve issues faster
```

**User Stories vs Use Cases**:
- Use Cases: Detailed interaction flows (primary)
- User Stories: High-level capability statements (supplementary)

### Minimum Requirements

Before moving to Phase 4:
- [ ] All primary use cases documented with full flows
- [ ] Alternative flows for critical paths
- [ ] Error scenarios identified
- [ ] Actors clearly defined
- [ ] Use case count reflects expected complexity

---

## Phase 4: Experience & Measurement

**Duration**: ~8 minutes
**Sections**: UX Requirements (1.0), Success Metrics (1.0)
**Goal**: Define user experience expectations and measurable outcomes

### Transition

> "We've covered what the system does. Now let's talk about how it should feel and how we'll measure success."

### UX Requirements

**Performance Expectations**:

| Dimension | Questions |
|-----------|-----------|
| **Speed** | "How fast should pages load? What's acceptable wait time?" |
| **Availability** | "When must it be available? 24/7? Business hours? Planned downtime OK?" |
| **Reliability** | "How often can it fail? What's acceptable error rate?" |
| **Capacity** | "How many concurrent users? Peak load? Growth expectations?" |

**Usability Expectations**:

| Dimension | Questions |
|-----------|-----------|
| **Accessibility** | "Any accessibility requirements? WCAG compliance level?" |
| **Device Support** | "Desktop only? Mobile? Tablet? Which browsers?" |
| **Localization** | "Multiple languages? Regions? Currencies?" |
| **Learning Curve** | "How intuitive must it be? Training available?" |

**Quantify When Possible**:
```yaml
Vague: "It should be fast"
Quantified: "Page load < 2 seconds at p95, API response < 200ms at p99"

Vague: "Highly available"
Quantified: "99.9% uptime (43 min downtime/month max)"

Vague: "Easy to use"
Quantified: "New users complete core task within 3 minutes without help"
```

### Success Metrics

**Define measurable KPIs**:

| Metric Type | Examples |
|-------------|----------|
| **Business Metrics** | Revenue, conversion rate, cost savings, time saved |
| **User Metrics** | NPS, task completion rate, support tickets, churn |
| **Technical Metrics** | Uptime, response time, error rate, throughput |
| **Adoption Metrics** | Active users, feature usage, retention |

**For Each Metric, Capture**:
- Current baseline (if known)
- Target value
- Measurement method
- Measurement frequency
- Owner/accountable party

```yaml
Example:
  Metric: Order processing time
  Baseline: 4 hours average
  Target: 30 minutes average
  Measurement: Average time from order placed to fulfilled
  Frequency: Weekly dashboard
  Owner: Operations Manager
```

### Minimum Requirements

Before concluding:
- [ ] Performance expectations quantified (response time, availability)
- [ ] At least 3 success metrics with baselines and targets
- [ ] Measurement methods defined
- [ ] UX expectations documented (devices, accessibility, localization)

---

## Probing Techniques

### Technique 1: Scenario Walking

Walk through specific scenarios step by step:

```yaml
Interviewer: "A customer wants to return a product. What do they do first?"
Stakeholder: "They go to their orders page"
Interviewer: "What do they see there?"
Stakeholder: "A list of orders with a 'Return' button next to each"
Interviewer: "They click Return. Then what?"
...continue until flow is complete...
```

### Technique 2: Quantification

Convert vague statements to specific values:

```yaml
Stakeholder: "It needs to be really fast"
Interviewer: "How fast? Under 1 second? Under 5 seconds?"
Stakeholder: "Definitely under 2 seconds"
Interviewer: "For all pages or just key pages?"
Stakeholder: "Key pages like checkout under 2s, others under 5s"
```

### Technique 3: Negative Probing

Explore what should NOT happen:

```yaml
Interviewer: "What should definitely NOT happen?"
Interviewer: "What would make users abandon the process?"
Interviewer: "What errors have you seen in similar systems?"
Interviewer: "What's the worst-case scenario we need to prevent?"
```

### Technique 4: Industry Defaults

When stakeholder doesn't know, offer reasonable defaults:

```yaml
Stakeholder: "I'm not sure what the response time should be"
Interviewer: "For e-commerce, 2-3 seconds is typical for page loads.
              Under 1 second feels instant. Over 5 seconds, users abandon.
              Does 2 seconds for key pages sound right for your users?"
Stakeholder: "Yes, that sounds reasonable"
# Record: "2 seconds (industry default, accepted by stakeholder)"
```

### Technique 5: Open Questions

Leave space for unknowns:

```yaml
Interviewer: "What haven't I asked that I should know?"
Interviewer: "What are you most worried about?"
Interviewer: "What would surprise me about this project?"
Interviewer: "Anything else on your mind?"
```

---

## Discovery Summary

Before drafting the full document, produce a **Discovery Summary**:

```yaml
Discovery Summary:

1. Business Context (Confidence: High)
   - Problem: Manual order processing taking 4+ hours
   - Impact: Customer complaints, lost sales
   - Strategic fit: Part of digital transformation initiative

2. Stakeholders & Users (Confidence: High)
   - Owner: VP Operations (Jane Smith)
   - Users: 50 warehouse staff, 10K daily customers
   - Approval: CTO sign-off required

3. Business Objectives (Confidence: High)
   - Reduce processing time to 30 min (from 4 hr)
   - Handle 50% volume increase without adding staff
   - ROI: $500K annual savings

4. Use Cases (Confidence: Medium)
   - UC1: Place Order (detailed)
   - UC2: Track Order (detailed)
   - UC3: Return Product (needs alternative flows)
   - UC4: Bulk Import (mentioned, needs detail)

5. Constraints (Confidence: High)
   - Budget: $250K
   - Timeline: Q3 launch (hard deadline, holiday season)
   - Must integrate with SAP ERP

6. Success Metrics (Confidence: Medium)
   - Processing time baseline needs verification
   - NPS baseline not established

Open Questions:
   - Q1: What's current order error rate?
   - Q2: Are there seasonal volume spikes?
   - Q3: SAP integration - which modules?
```

**Confirm with stakeholder** before drafting full document.

---

## Gap Loop

If discovery is incomplete (score < threshold):

```yaml
Gap Loop Process:

1. Calculate Score:
   - Weighted completeness across 8 sections
   - Threshold: 7.5/10 for readiness

2. If Score < 7.5:
   - Identify lowest-scoring high-weight sections
   - Generate targeted follow-up questions
   - Conduct mini-interview (focus on gaps)
   - Re-score

3. Repeat until:
   - Score ≥ 7.5, OR
   - 3 iterations reached

4. If still < 7.5 after 3 iterations:
   - Document remaining gaps explicitly
   - Flag for stakeholder attention
   - Proceed with documented assumptions
```

---

## Output: Requirements Document

Final deliverable structure:

```markdown
# Product Requirements Specification

**Version**: 1.0
**Date**: YYYY-MM-DD
**Status**: Draft | Ready for Review | Approved
**Score**: X.X / 10

## Section 1: Business Context
[Extracted from Phase 1]

## Section 2: Stakeholders & Users
[Extracted from Phase 1]

## Section 3: Business Objectives
[Extracted from Phase 2]

## Section 4: Use Cases
[Extracted from Phase 3 - detailed flows]

## Section 5: User Stories
[Extracted from Phase 3 - supplementary]

## Section 6: UX Requirements
[Extracted from Phase 4]

## Section 7: Business Constraints
[Extracted from Phase 2]

## Section 8: Success Metrics
[Extracted from Phase 4]

## Appendix A: Open Questions
[Unresolved items requiring follow-up]

## Appendix B: Assumptions
[Stated assumptions made during elicitation]
```

---

## Summary

The Four-Phase Elicitation methodology:

1. **Foundation** (Phase 1): Establishes problem and stakeholders
2. **Value & Boundaries** (Phase 2): Defines success and constraints
3. **Behavior** (Phase 3): Captures detailed user interactions
4. **Experience & Measurement** (Phase 4): Sets expectations and metrics

**Key principles**:
- Invest depth where weight is highest (Phases 2 & 3)
- Quantify everything possible
- Use probing techniques to deepen answers
- Confirm Discovery Summary before full draft
- Loop on gaps until threshold reached
