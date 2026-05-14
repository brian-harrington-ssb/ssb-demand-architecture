# Quality Control Methodology for AI Agent Workflows

**Purpose**: A reusable methodology for implementing quality control, deviation detection, anti-pattern prevention, and guardrails in AI agent workflows that produce structured documentation or artifacts.

**Audience**: Agent framework designers, workflow architects, prompt engineers

---

## Core Philosophy

**Defense in Depth**: Quality control works best when multiple layers catch different issue types. No single layer catches everything. Each layer has a specific purpose and cost profile.

**Fail Fast, Fail Explicitly**: When quality issues are detected, stop immediately with clear remediation guidance. Don't let bad output propagate downstream.

**Evidence Over Assertion**: Validation must prove compliance with evidence (grep output, extracted data, cross-references), not just assert "passed."

**Zero Tolerance for Format Violations**: When agents communicate via structured output (YAML, JSON), format violations cause cascading failures. Enforce strict output contracts.

---

## The Five-Layer Quality Control Model

### Layer 1: Structural Validation (Automated Rules)

**Purpose**: Fast, deterministic checks that enforce structure, naming conventions, and presence of required elements.

**Characteristics**:
- Runs BEFORE semantic review (cheap gate before expensive checks)
- Zero false positives (either matches pattern or doesn't)
- Catches hygiene issues (placeholders, missing sections, formatting)
- Implemented via regex/grep patterns executed by the agent

**What to Check**:

1. **Required Elements Present**
   - All mandatory sections exist
   - Required fields populated
   - Expected element count matches actual

2. **Hygiene Rules**
   - No placeholder text (`[TBD]`, `[TODO]`, `[PLACEHOLDER]`, `FIXME`, `XXX`)
   - No empty sections
   - Consistent formatting (heading levels, list styles)

3. **Naming Conventions**
   - Element names follow allowed patterns
   - No custom elements beyond allowed set
   - Consistent numbering/ordering

4. **Cross-Reference Integrity**
   - All internal links point to existing targets
   - Referenced IDs exist
   - No orphaned references

**Implementation Pattern**:

```yaml
# Define rules with explicit detection commands
Rule:
  id: STRUCT-01
  name: "All required sections present"
  severity: BLOCKING
  detection: |
    grep -E '^## (Section 1|Section 2|Section 3)' document.md | wc -l
  pass_criterion: "Output equals 3"
  fail_message: "Missing required section(s). Expected: Section 1, Section 2, Section 3"

Rule:
  id: HYGIENE-01
  name: "No placeholder text"
  severity: BLOCKING
  detection: |
    grep -niE '\[(tbd|todo|placeholder|fixme)\]|<TODO>|TODO:|XXX' document.md
  pass_criterion: "Zero matches"
  fail_message: "Placeholder text found at line {line}: {excerpt}. Replace with concrete content."
```

**Anti-Self-Attestation Rule**: Each rule's validation report MUST include the actual grep/command output. Agents cannot simply claim "passed" without evidence. If evidence is missing, treat as FAIL.

**Execution Pattern**:
1. Run rules in defined order
2. Halt on first BLOCKING failure
3. Regenerate offending content
4. Re-run from first rule
5. Cap at 3 rounds, then escalate to user

---

### Layer 2: Semantic Validation (LLM-Based Review)

**Purpose**: Human-like judgment calls that pattern matching cannot make. Evaluates meaning, intent, coherence, and domain appropriateness.

**Characteristics**:
- Runs AFTER Layer 1 passes (don't waste expensive LLM calls on structurally broken content)
- Requires context (cross-references other documents, domain knowledge)
- Makes nuanced judgment calls
- Higher cost, higher value for subtle issues

**What to Check**:

1. **Decision vs. Outcome**
   - Is this a decision rule (constrains choices) or an outcome statement (describes results)?
   - Decision: "We accept X cost/complexity to achieve Y"
   - Outcome: "We achieve 99.9% availability" (not actionable)

2. **Specificity**
   - Does content reference specific, verifiable details from the actual system?
   - Generic: "We use a container orchestrator"
   - Specific: "We use Kubernetes 1.28 with Istio 1.19 service mesh"

3. **Internal Consistency**
   - Do different sections contradict each other?
   - Example: Section A says "single database" while Section B says "database per service"

4. **Domain Appropriateness**
   - Does content make sense for the declared context type?
   - Example: 3-tier architecture shouldn't mention "database-per-service" patterns

5. **Honesty in Trade-offs**
   - Are stated trade-offs real costs, or disguised benefits?
   - Bad: "Trade-offs: We get scalability AND reliability AND simplicity"
   - Good: "Trade-offs: +$50K/year infrastructure cost, +2ms latency, requires 24/7 on-call"

6. **Cross-Document Alignment**
   - Do references match their targets?
   - Example: Principle cites "ADR-007 Security" but ADR-007 is about "Multi-region deployment"

**Reviewer Agent Pattern**:

```yaml
Reviewer Agent:
  name: "Semantic Quality Reviewer"
  personality: "Precise, evidence-anchored, unbending on standards"
  mode: read-only  # Never modifies content

  checks:
    - id: decision-rule
      question: "Does this constrain a design choice, or state an outcome?"
      BLOCKING_if: "States only an outcome with no decision verb"
      PASS_if: "Clearly says 'we accept X cost/constraint to achieve Y'"

    - id: specificity
      question: "Does this reference actual system details, not generic mentions?"
      BLOCKING_if: "Tech mentioned but not present in system's declared stack"
      PASS_if: "Every reference is grounded in declared system context"

    - id: cross-consistency
      question: "Does this contradict other sections?"
      BLOCKING_if: "Direct contradiction exists (document evidence)"
      WARNING_if: "Tension is plausible but not certain"
      PASS_if: "All sections compose coherently"
```

**Output Pattern**:

```yaml
SEMANTIC_REVIEW_RESULT:
  status: FAIL  # or PASS
  findings:
    - check: decision-rule
      element: "Section 3, Item 2"
      severity: BLOCKING
      location: "Line 67"
      evidence: "'We achieve 99.9% availability with multi-region deployment.'"
      issue: "Outcome statement, not decision rule. No 'we accept X to get Y' structure."
      recommendation: "Rewrite as: 'We deploy to 3 regions (cost: $X/mo, latency trade-off) to achieve 99.9% availability.'"
```

---

### Layer 3: Domain-Specific Validation (Expert Validators)

**Purpose**: Subject matter experts that validate against domain-specific standards. Each domain has different requirements, patterns, and anti-patterns.

**Characteristics**:
- One validator per domain (Security, Performance, Compliance, Data, etc.)
- Each has domain expertise encoded in prompts
- Returns structured verdicts per requirement item
- Provides domain-specific remediation guidance

**Validator Anatomy**:

```yaml
Domain Validator:
  domain: "security"
  personality:
    name: "The Sentinel"
    voice: "Vigilant, zero-trust mindset, speaks in threats and controls"
    perspective: "Assume breach. Verify everything. Trust nothing."
    when_data_missing: "Undocumented security control is an assumed vulnerability"

  validation_items:
    - id: SEC-01
      category: "Authentication"
      question: "Is the authentication method documented?"
      PASS: "Mechanism explicitly documented (OAuth2, SAML, OIDC, mTLS, API keys)"
      FAIL: "User-facing services with no authentication documented"
      N/A: "Internal batch process with no user interaction"
      UNKNOWN: "Authentication mentioned but method not specified"

    - id: SEC-05
      category: "Encryption"
      question: "Is TLS 1.2+ enforced for data in transit?"
      PASS: "TLS 1.2 or 1.3 explicitly required for all communication"
      FAIL: "TLS 1.0/1.1 or plaintext communication allowed"
      N/A: "Air-gapped system with no network communication"
      UNKNOWN: "TLS mentioned but minimum version not specified"
```

**Evidence Collection Pattern**:

```yaml
# Define grep patterns per domain to find evidence
Evidence Patterns:
  security:
    authentication: '(?i)(oauth|saml|oidc|openid\s*connect|ldap|active\s*directory)'
    encryption: '(?i)(tls\s*1\.[23]|ssl|https|certificate|encrypt)'
    secrets: '(?i)(vault|secrets?\s*manager|key\s*vault|ssm\s*parameter)'
    hardcoded_creds: '(?i)(password|api.key|secret|credential|connection.string)'

  performance:
    latency: '(?i)(\d+\s*(ms|millisecond|second)|p\d+|percentile|latency)'
    throughput: '(?i)(\d+\s*(rps|tps|qps|req/s)|throughput|capacity)'
    sla: '(?i)(sla|slo|sli|availability|uptime|\d+\.\d+%)'
```

**Validator Output Pattern**:

```yaml
VALIDATION_RESULT:
  domain: security
  total_items: 16
  pass: 10
  fail: 4
  na: 1
  unknown: 1
  status: FAIL  # FAIL if any item is FAIL

  items:
    | ID     | Category       | Status  | Evidence |
    | SEC-01 | Authentication | PASS    | OAuth2 with Auth0 documented, line 45 |
    | SEC-05 | Encryption     | FAIL    | TLS 1.0 allowed — line 89 |
    | SEC-14 | Secrets        | FAIL    | No secrets vault documented |

  deviations:
    - SEC-05: TLS 1.0/1.1 allowed — BLOCKING: Must enforce TLS 1.2+
    - SEC-14: No secrets vault — BLOCKING: Implement secrets management

  recommendations:
    - SEC-05: Update to enforce TLS 1.2 minimum; update load balancer config
    - SEC-14: Add secrets management; document vault tool, rotation policy
```

**Verdict Rules**:
- **PASS**: Requirement met with documented evidence
- **FAIL**: Requirement not met OR anti-pattern detected
- **N/A**: Not applicable to this context
- **UNKNOWN**: Mentioned but not detailed enough to assess

**Status Derivation**: `status: PASS` only when `fail == 0`. UNKNOWN items do not fail (flag for human review).

---

### Layer 4: Output Contract Enforcement (Agent Interoperability)

**Purpose**: Ensure agents produce output that downstream consumers can reliably parse. When agents communicate via structured output, format violations break the pipeline.

**The Problem**: Orchestrators typically parse agent output via literal string scanning (not LLM parsing). If an agent produces malformed output:
- Orchestrator cannot extract the result
- Orchestrator silently degrades to fallback
- Agent's work is wasted
- User gets worse result

**Hard Rules for Structured Output**:

1. **Designated header starts the output**
   - First line MUST be the header (e.g., `VALIDATION_RESULT:`, `REVIEW_RESULT:`)
   - No greeting, preamble, thinking-out-loud, or markdown heading before it

2. **Exactly one structured block follows**
   - Opened with designated fence (e.g., ` ```yaml `)
   - Closed with matching fence
   - Block contains valid, well-formed structured data

3. **No prose contamination**
   - No prose before the header
   - No prose between header and fence
   - No prose inside the fence (outside designated string fields)
   - No "in summary", "let me know if you need", or follow-up commentary after the fence

4. **Designated trailer only (if any)**
   - Only specific, pre-defined notes are allowed after the fence
   - Example: "Note: 3 files lack metadata. Run /backfill to add."

**Self-Check Gate Pattern**:

Before emitting output, agent must verify:
- [ ] First character of output is the header start (e.g., `V` for `VALIDATION_RESULT:`)
- [ ] Exactly one fenced block exists
- [ ] Structured data is well-formed (consistent indentation, valid syntax)
- [ ] Zero prose outside designated locations

If any check fails → regenerate before sending.

**Anti-Patterns to Document in Agent Prompts**:

```yaml
Anti-Patterns:
  - pattern: "Here is the result..."
    issue: "Prose preamble before header"
    fix: "Start directly with header"

  - pattern: "## Result\nVALIDATION_RESULT:"
    issue: "Markdown heading before header"
    fix: "Remove heading, start with header"

  - pattern: "In summary, the validation shows..."
    issue: "Prose synthesis after block"
    fix: "Remove trailer, block is the answer"

  - pattern: "Based on my analysis, I found..."
    issue: "Answering the question instead of surfacing evidence"
    fix: "Emit structured evidence, let caller synthesize"
```

**Silent Degradation Pattern**:

When orchestrator cannot parse agent output:
1. Log the parsing failure (for debugging)
2. Use hardcoded fallback (conservative default)
3. Continue workflow (don't crash)
4. User gets degraded but functional result

This prevents cascading failures when sub-agents misbehave.

---

### Layer 5: Post-Generation Validation (Automated Pipeline)

**Purpose**: Code-based validation that runs after content generation, before user sees the result. Catches issues that slipped through earlier layers and applies automated fixes where possible.

**Characteristics**:
- Fast, deterministic (code, not LLM)
- Runs on generated artifact, not source content
- Can auto-fix some issues
- BLOCKING errors prevent artifact publication

**What to Validate**:

1. **Table Format Integrity**
   - Correct column count
   - Required columns present
   - Values in allowed set (e.g., Status: only `Compliant`, `Partial`, `Gap`, `N/A`)

2. **Calculation Accuracy**
   - Percentages match actual counts
   - Sums add up correctly
   - Rounding is consistent (recommend largest-remainder/Hamilton method for integer %)

3. **Completeness**
   - All placeholders replaced
   - No `[TBD]`, `[TODO]`, `[FIXME]` remaining
   - Required sections populated

4. **Structure Enforcement**
   - Only allowed sections present
   - No forbidden sections (e.g., no Section A.5 when only A.1-A.4 allowed)
   - Correct section order

5. **Cross-Reference Validity**
   - All internal links resolve
   - External references are well-formed
   - No broken anchors

**Validation Error Structure**:

```typescript
interface ValidationError {
  errorId: string;
  severity: 'BLOCKING' | 'WARNING' | 'INFO';
  validationArea: string;
  lineNumber?: number;
  location: string;
  expected: string;
  found: string;
  fix: string;
}
```

**Auto-Fix Pattern**:

Some issues can be fixed automatically:
- Recalculate percentages from actual counts
- Apply consistent rounding
- Auto-populate derived fields
- Normalize formatting

After auto-fix, re-run validation to confirm fix worked.

**Enforcement**:
- BLOCKING error → artifact not published → retry generation once → if still fails, escalate with detailed error report
- WARNING → artifact published with warnings noted → user informed
- INFO → logged for analytics, no action required

---

## Anti-Pattern Detection Strategies

### Strategy 1: Explicit Blocklists

**Purpose**: Catch known bad patterns with zero tolerance.

**Implementation**: Maintain curated lists of forbidden text, then grep for matches.

**Example Blocklists**:

```yaml
Platitudes:
  - "industry best practice"
  - "industry standard"
  - "we follow best practices"
  - "enterprise-grade"
  - "world-class"
  - "state of the art"
  - "robust solution"
  - "cutting edge"
  - "battle-tested"
  - "future-proof"
  - "as needed"
  - "where applicable"
  - "as appropriate"

Placeholders:
  - "[TBD]"
  - "[TODO]"
  - "[PLACEHOLDER]"
  - "[FIXME]"
  - "[your X here]"
  - "[describe X]"
  - "<TODO>"
  - "TODO:"
  - "XXX"

Weasel Words:
  - "may"
  - "might"
  - "could"
  - "should consider"
  - "it is recommended"
  - "best effort"
  - "when possible"
  - "if applicable"
```

**Detection Pattern**:
```bash
grep -niE 'industry best practice|world-class|robust solution|future[- ]proof' document.md
```

**Pass Criterion**: Zero matches (for BLOCKING blocklists)

---

### Strategy 2: Quantification Requirements

**Purpose**: Force specificity by requiring measurable, verifiable details.

**The Problem**: Generic prose sounds good but provides no actionable information.

**Solution**: Require minimum count of "system-specific tokens" per section.

**System-Specific Token Types**:

1. **Technology name** that exists in declared system context
2. **Version number**: `\b\d+\.\d+(\.\d+)?\b` (e.g., "Spring Boot 3.1.5", "TLS 1.3")
3. **Percentage**: `\b\d+(\.\d+)?\s*%\b` (e.g., "99.9%", "80%")
4. **Integer with unit**: `\b\d+\s*(ms|s|min|hr|GB|TB|MB|KB|RPS|TPS|QPS|node|pod|replica)\b`
5. **Meaningful acronym**: `\b[A-Z]{3,}\b` (not in blocklist like TBD/TODO/N/A)
6. **Config path or key**: backtick-quoted identifiers (e.g., `` `application.yaml` ``)

**Requirement**: ≥2 tokens per implementation section, ≥1 per trade-off section.

**Detection Pattern**:
```bash
grep -E '\b\d+(\.\d+)?\s*(%|ms|s|min|GB|MB|RPS|TPS|node|pod|replica)\b|\b[A-Z]{3,}\b|`[^`]+`' section.md
```

**Fail Message**: "Section has only {K} system-specific tokens (need ≥2). Add concrete tech names, versions, percentages, units, or config paths."

---

### Strategy 3: Cross-Document Consistency

**Purpose**: Ensure different parts of the documentation agree with each other.

**Consistency Checks**:

1. **Technology Cross-Reference**
   - If content mentions "Kubernetes", verify Kubernetes is in declared tech stack
   - If tech not in stack → BLOCKING (tech-name-dropping)

2. **Reference Alignment**
   - If content cites "Decision Record 007", verify DR-007 exists
   - If exists, verify topic matches citation context

3. **Metric Conflation**
   - If content states "99.9% availability", check if this is a metric (what we measure) or a decision (how we achieve it)
   - Metrics belong in metrics section, decisions belong in principles section

4. **Contradiction Detection**
   - Collect key assertions from each section
   - Check for logical contradictions
   - Example: "stateless design" + "session stored in application memory" = contradiction

**Implementation**: Semantic reviewer loads all relevant documents, builds assertion index, checks for conflicts.

---

### Strategy 4: Context-Type Sanity

**Purpose**: Ensure content is appropriate for the declared context type.

**The Problem**: Different architecture types have different valid patterns. Advice for microservices doesn't apply to monoliths.

**Pattern Matrix**:

| Context Type | Valid Patterns | Invalid Patterns |
|--------------|----------------|------------------|
| Microservices | Database-per-service, API gateway, service mesh | Shared database, monolithic deployment |
| 3-Tier | Shared database, load balancer, session affinity | Database-per-service, event sourcing |
| Event-Driven | Message queues, eventual consistency, sagas | Synchronous-only, strong consistency assumed |
| Serverless | Stateless functions, managed services | Long-running processes, local file storage |

**Implementation**:
1. Detect context type from document metadata
2. Load valid/invalid pattern lists for that type
3. Scan content for pattern mentions
4. BLOCKING if invalid pattern present, WARNING if valid pattern missing

---

### Strategy 5: Evidence-Based Validation

**Purpose**: Require proof, not just assertions.

**The Problem**: Agents can claim "all requirements met" without verification.

**Solution**: For each validation item, require:
1. **Search for evidence** using defined grep patterns
2. **Quote the evidence** in the validation report
3. **Evaluate evidence** against requirement criteria
4. **Verdict with citation** (not just PASS/FAIL)

**Anti-Self-Attestation Rule**: Validation reports that say "PASS" without quoting evidence are treated as FAIL by the orchestrator.

**Evidence Format**:
```yaml
item:
  id: SEC-05
  status: PASS
  evidence: "TLS 1.3 enforced — docs/security.md line 89: 'All external traffic must use TLS 1.3'"
  # NOT: evidence: "TLS configuration is documented"  # Too vague, no citation
```

---

## "Things Not to Do" — Guardrail Documentation

### Template for Agent Guardrails

Every agent prompt should include explicit NEVER and ALWAYS rules:

```yaml
# In agent system prompt:

## Guardrails

### NEVER:
- ❌ Invent values not present in source documents
- ❌ Replace extracted values with "see X for details" links
- ❌ Add fields beyond what source documents contain
- ❌ Modify template structure (add/remove/reorder sections)
- ❌ Exit silently without returning result block
- ❌ Write prose preambles or summaries outside designated fields
- ❌ Use industry defaults as substitutes for missing values
- ❌ Guess when data is ambiguous (mark UNKNOWN instead)

### ALWAYS:
- ✅ Emit designated result block even on failure
- ✅ Quote evidence with source location (file, line)
- ✅ Mark missing data explicitly (e.g., `[NOT DOCUMENTED]`)
- ✅ Self-check output format before sending
- ✅ Preserve exact template structure
- ✅ Extract and embed values (self-contained output)
```

### Common Anti-Patterns by Agent Type

**Generator Agents** (create documents from templates):
- ❌ Generating from scratch instead of filling template
- ❌ Adding creative content beyond extracted data
- ❌ Reformatting or restructuring template sections
- ❌ Converting tables to other formats (lists, prose)

**Validator Agents** (assess compliance):
- ❌ Passing without evidence
- ❌ Conflating UNKNOWN with PASS
- ❌ Inventing evidence that wasn't found
- ❌ Soft-pedaling failures ("mostly compliant" instead of FAIL)

**Explorer Agents** (discover and catalog):
- ❌ Answering questions (should surface evidence only)
- ❌ Ranking or curating results (should list everything)
- ❌ Expanding search scope beyond defined boundaries
- ❌ Paraphrasing discovered content (should quote verbatim)

**Reviewer Agents** (assess quality):
- ❌ Passing borderline content to avoid conflict
- ❌ Making changes (should be read-only)
- ❌ Providing generic feedback without specific citations
- ❌ Missing contradictions by reviewing sections in isolation

---

## Enforcement Mechanisms

### Multi-Round Revision Loop

**Pattern**:
```
Generate → Validate → If FAIL: Regenerate → Validate → If FAIL: Regenerate → Validate → If still FAIL: Escalate
```

**Configuration**:
- Max rounds: 3 (prevents infinite loops)
- On each failure: Provide specific feedback for regeneration
- On max rounds exceeded: Escalate to user with all reports

**Escalation Format**:
```yaml
Escalation:
  reason: "Failed validation after 3 rounds"
  rounds:
    - round: 1
      failures: ["STRUCT-01: Missing Section 3", "HYGIENE-01: Placeholder at line 42"]
    - round: 2
      failures: ["HYGIENE-01: Placeholder at line 42"]
    - round: 3
      failures: ["HYGIENE-01: Placeholder at line 42"]
  persistent_issue: "Placeholder text not being replaced despite regeneration"
  user_action_required: "Manually provide content for line 42 or approve with known gap"
```

### Severity Levels

**BLOCKING**: Must be fixed. Stops the workflow. Cannot proceed until resolved.

**WARNING**: Should be addressed. Doesn't stop workflow. Logged and reported to user for decision.

**INFO**: Informational. No action required. Logged for analytics and improvement.

**Decision Matrix**:

| Severity | Stops Workflow? | Requires Fix? | User Notified? |
|----------|-----------------|---------------|----------------|
| BLOCKING | Yes | Yes | Yes (with details) |
| WARNING | No | Recommended | Yes (summary) |
| INFO | No | No | No (logged only) |

### Silent Degradation

**When to Use**: When sub-agent failure shouldn't crash the entire workflow.

**Pattern**:
1. Attempt to parse agent output
2. If parsing fails → log failure details
3. Use hardcoded fallback (conservative default)
4. Continue workflow
5. User gets functional (but degraded) result

**Trade-off**: User gets worse result but workflow doesn't crash. Appropriate for non-critical sub-agents.

### User Escalation

**When to Escalate**:
- After max revision rounds exceeded
- When BLOCKING issue cannot be auto-resolved
- When multiple WARNINGs accumulate
- When human judgment is required

**Escalation Content**:
- What was attempted
- What failed (with evidence)
- What options the user has
- Recommended action

---

## Validation Report Schema

Standardized format for all validation results:

```yaml
VALIDATION_REPORT:
  validator: "{validator_name}"
  version: "{validator_version}"
  timestamp: "{ISO8601}"
  target: "{what was validated}"

  summary:
    total_checks: {N}
    passed: {N}
    failed: {N}
    warnings: {N}
    unknown: {N}

  status: PASS | FAIL | WARNING
  # PASS: failed=0 AND warnings=0
  # FAIL: failed>0
  # WARNING: failed=0 AND warnings>0

  findings:
    - id: "{check_id}"
      severity: BLOCKING | WARNING | INFO
      category: "{category}"
      location: "{where in document}"
      expected: "{what should be there}"
      found: "{what was actually there}"
      evidence: "{quoted text or grep output}"
      fix: "{how to remediate}"

  recommendations:
    - "{actionable recommendation 1}"
    - "{actionable recommendation 2}"
```

---

## Implementation Checklist

When implementing quality control in your agent workflow:

### Layer 1 (Structural)
- [ ] Define required elements and their patterns
- [ ] Create hygiene blocklists (placeholders, etc.)
- [ ] Implement naming convention rules
- [ ] Add cross-reference integrity checks
- [ ] Document grep commands for each rule
- [ ] Enforce evidence in validation reports

### Layer 2 (Semantic)
- [ ] Define judgment criteria for each check type
- [ ] Create reviewer agent with read-only constraint
- [ ] Implement cross-document context loading
- [ ] Define BLOCKING vs WARNING thresholds
- [ ] Design structured output format

### Layer 3 (Domain-Specific)
- [ ] Identify domains requiring validation
- [ ] Define validation items per domain
- [ ] Create evidence collection patterns (grep)
- [ ] Define PASS/FAIL/N/A/UNKNOWN criteria
- [ ] Design validator personalities (optional but effective)

### Layer 4 (Output Contract)
- [ ] Define structured output format for each agent type
- [ ] Document hard rules (header, fence, no prose)
- [ ] Create self-check gate criteria
- [ ] Document anti-patterns explicitly in prompts
- [ ] Implement silent degradation fallbacks

### Layer 5 (Post-Generation)
- [ ] Identify calculations that need verification
- [ ] Define table format requirements
- [ ] Implement auto-fix where possible
- [ ] Create validation error schema
- [ ] Design retry-then-escalate flow

### Enforcement
- [ ] Implement multi-round revision loop (max 3)
- [ ] Define severity levels and their behaviors
- [ ] Design user escalation format
- [ ] Implement logging for analytics

---

## Metrics to Track

Monitor quality control effectiveness:

1. **First-Pass Success Rate**: % of generations that pass validation on first attempt
2. **Revision Round Distribution**: How many rounds typically needed (1, 2, 3, escalated)
3. **Failure by Rule**: Which rules fail most often (indicates content generation issues)
4. **Failure by Domain**: Which domain validators fail most (indicates documentation gaps)
5. **Escalation Rate**: % of workflows requiring user intervention
6. **Silent Degradation Rate**: % of sub-agent calls falling back to defaults
7. **False Positive Rate**: % of BLOCKING findings that users override as acceptable

Use these metrics to:
- Identify rules that are too strict or too loose
- Find content generation patterns that need improvement
- Prioritize which validators to enhance
- Measure quality improvement over time

---

## Summary

Effective quality control in AI agent workflows requires:

1. **Multiple layers** — structural, semantic, domain-specific, format, post-generation
2. **Explicit rules** — documented with detection commands and pass criteria
3. **Evidence-based validation** — proof, not just assertions
4. **Strict output contracts** — format violations cause cascading failures
5. **Graceful degradation** — sub-agent failures don't crash workflows
6. **Bounded revision** — max 3 rounds, then escalate
7. **Clear escalation** — user knows what failed and what options exist

The goal is **defense in depth** — no single layer catches everything, but together they catch most issues before they reach the user.

---

## Extended Methodology — Gaps in the Original Five Layers

The five-layer model above addresses single-agent output quality well. The following sections extend it to cover gaps that become critical in multi-agent, multi-phase pipeline architectures.

---

## Layer 0: Input Contract Validation

**The gap in the original methodology**: All five layers validate what agents *produce*. None validate what they *receive*. In a pipeline where agents consume structured inputs from upstream sources (ServiceNow, Ardoq, prior agents), bad input produces correctly-structured garbage that passes all five layers.

**Purpose**: Validate every agent's inputs before the agent runs. Fail fast at the boundary, not after expensive generation.

**What to check**:

1. **Required input fields present**
   - Every field the agent's spec declares as required must be non-null
   - Format must be valid (ISO dates are dates, not strings; IDs match expected pattern)

2. **Input contract compliance**
   - If agent B consumes `preliminary_estimate` from agent A, verify the block exists and has the correct schema before agent B runs
   - If `preliminary_estimate.confidence` is null, agent B must handle that — not assume a value

3. **Upstream dependency integrity**
   - Inputs from prior agents must themselves have passed their output contract validation
   - Propagating unvalidated inputs through the pipeline is the primary source of cascading failures

4. **Data type and range checks**
   - Dates are in the past or future as appropriate
   - Numeric ranges are plausible (0–100 for percentages, positive integers for hours)
   - Enum values are in the defined allowed set

**Implementation pattern**:

```yaml
InputContract:
  agent: di.roi-analyst
  required_inputs:
    - field: preliminary_estimate
      source: di.effort-cost-estimator
      type: yaml_block
      required_fields: [effort_hours, it_delivery_usd, total_3yr_usd, confidence]
      validation: preliminary_estimate.confidence must not be null
    - field: demand.expected_benefit
      source: demand-record
      type: object
      required_fields: [type, confidence]
      validation: type must be one of [revenue-uplift, cost-savings, cost-avoidance, risk-reduction, compliance, mixed, unknown]

  on_input_failure:
    severity: BLOCKING
    action: halt — do not run agent
    message: "Input contract violation: {field} is {issue}. Cannot proceed."
```

**Anti-garbage-in rule**: An agent that receives invalid input and produces output anyway is worse than an agent that fails — because the output looks valid and propagates the error downstream. Agents MUST validate their inputs and refuse to run on invalid input, not silently compensate.

---

## Layer 6: Cross-Agent Consistency Validation

**The gap in the original methodology**: The five layers validate individual agent outputs. Parallel agent architectures introduce a new failure mode — agents producing individually valid outputs that contradict each other. No single agent's Layer 1–5 validation catches this.

**Purpose**: After all parallel agents complete, validate that their combined outputs are internally consistent before the orchestrator assembles them.

**When to run**: After all parallel agents in a group complete, before the orchestrator uses their outputs.

**What to check**:

1. **Numeric consistency**
   - If the dependency analyzer scores blast radius 2 (contained) but lists 6 high-impact teams, that is a contradiction
   - If the risk assessor says "technology readiness: proven" but the demand touches a system the estimator has no actuals for, that is a tension worth flagging

2. **Authority conflicts**
   - Only one agent should set each field. If two agents both set `architecture_impact` to different values, the orchestrator must have a defined resolution rule — not silently pick one
   - Identify all shared fields and confirm single-authority assignment before pipeline runs

3. **Score direction consistency**
   - A demand with ROI score 5 (Compelling) and Risk score 5 (Critical) in the same scoring round is unusual — flag for human review, not automatic rejection
   - A demand with Strategic Alignment score 1 (Misaligned) and Dependency Impact score 1 (Isolated) likely has a good composite — confirm the math

4. **Evidence cross-reference**
   - If the ROI analyst cites SN-0183 as comparable and the estimator also cites SN-0183, verify they drew consistent conclusions from it
   - Conflicting interpretations of the same evidence should be flagged

**Implementation pattern**:

```yaml
CrossAgentValidator:
  runs_after: [di.roi-analyst, di.strategic-alignment-scorer, di.delivery-risk-assessor, di.dependency-impact-analyzer, di.effort-cost-estimator]
  
  consistency_rules:
    - id: CA-01
      check: blast_radius_vs_team_count
      condition: dependency_impact.score <= 2 AND len(impacted_teams WHERE impact_level='high') > 3
      severity: WARNING
      message: "Blast radius score ({score}) may be inconsistent with {count} high-impact teams. Review dependency analysis."

    - id: CA-02
      check: technology_readiness_vs_actuals
      condition: delivery_risk.technology_readiness = 'proven' AND estimator.actuals_sn_records = []
      severity: WARNING
      message: "Technology rated 'proven' but no ServiceNow actuals found. Verify readiness claim."

    - id: CA-03
      check: authority_conflicts
      condition: COUNT(agents_setting_architecture_impact) > 1
      severity: BLOCKING
      message: "Multiple agents set architecture_impact. Only di.demand-classifier is authorized. Remove from other agent outputs."

  on_failure:
    WARNING: flag in demand assessment, surface in PHSR report, human reviewer notified
    BLOCKING: halt assembly, return conflicts to orchestrator for resolution
```

---

## Hallucination and Citation Integrity

**The gap in the original methodology**: The evidence-based validation principle (Strategy 5) requires that agents quote evidence. It does not verify that the evidence *exists* or *supports the claim*.

**This is the highest-risk failure mode in agentic pipelines**: an agent can write "based on ServiceNow actuals SN-0183 and SN-0171" and never have queried ServiceNow. The output looks credible, passes structural validation, and propagates fabricated evidence to every downstream artifact.

**Three citation failure modes**:

1. **Fabricated reference** — cites a source that does not exist (SN-0183 was never queried)
2. **Misapplied reference** — cites a source that exists but doesn't support the claim ("SN-0183 showed 1,650 hours" when it actually showed 800 hours)
3. **Stale reference** — cites a source that existed when an earlier similar demand was run, but was not re-queried for this demand

**Detection and prevention**:

```yaml
CitationIntegrityRules:
  
  - id: CIT-01
    name: Tool call verification
    rule: >
      Any agent that claims to have queried an external system (ServiceNow, Ardoq, OKR register)
      must have a tool call record in its execution trace. Claiming to have queried without a
      recorded tool call is fabrication.
    detection: Check execution trace for tool_call events matching claimed sources
    on_fail: BLOCKING — mark all citations as UNVERIFIED, do not use as evidence

  - id: CIT-02
    name: Record existence check
    rule: >
      ServiceNow record IDs cited in estimates (e.g. SN-0183) must resolve to actual records.
      The orchestrator verifies record existence after the agent produces its output.
    detection: Re-query ServiceNow for each cited record ID
    on_fail: WARNING — flag citation as unverified, lower confidence to 'low'

  - id: CIT-03
    name: No actuals = no tight ranges
    rule: >
      An agent that found zero comparable actuals MUST produce wide ranges and set
      confidence: low. Tight ranges (conservative = base × 1.1) without actuals are fabrication.
      Minimum spread: conservative must be at least 1.5× optimistic when no actuals exist.
    detection: If actuals_sn_records = [] AND (conservative / optimistic) < 1.5 → FAIL
    on_fail: BLOCKING — reject estimate, request regeneration with explicit "no actuals" acknowledgement

  - id: CIT-04
    name: OKR and principle reference validation
    rule: >
      Any OKR ID cited (e.g. OKR-2026-02) must exist in the OKR register.
      Any principle cited (e.g. PRIN-0001-P02) must exist in the principles register.
      Citing non-existent IDs is fabrication regardless of how plausible the content seems.
    detection: Cross-reference cited IDs against registers before assembling demand assessment
    on_fail: WARNING — flag as unverified reference, lower strategic alignment confidence to 'medium'
```

**Agent rule (add to all agents that cite external sources)**:
> "If you cannot confirm a source was queried, you MUST NOT cite it. Write 'no actuals found' or 'OKR register not yet populated (TODO T01)' rather than inventing references. A missing citation is honest. A fabricated citation is a pipeline integrity failure."

---

## Confidence Calibration

**The gap in the original methodology**: The methodology uses confidence levels extensively but does not define what they mean, how agents should derive them, or how to prevent confidence inflation.

**The problem**: LLMs trend toward confident outputs. An agent that found no contradictions will report "high confidence" — meaning "I didn't find evidence against this" rather than "I have strong positive evidence for this." These are not the same.

**Confidence must be earned, not assumed**:

```yaml
ConfidenceDefinitions:

  high:
    meaning: Multiple independent sources confirm this. Evidence is direct, not inferred.
    minimum_conditions:
      - Two or more ServiceNow actuals confirm the estimate range
      - OR audited external evidence (financial reports, contracts) supports the benefit claim
      - AND no contradicting signals were found
    agents_that_can_use: di.effort-cost-estimator (when 3+ actuals found), di.roi-analyst (when benefit is 'stated')

  medium:
    meaning: One source confirms this, or inference is reasonable but not verified.
    minimum_conditions:
      - One ServiceNow actual exists in the range
      - OR submitter provided an 'estimated' benefit with reasonable basis
      - OR industry patterns support the assessment
    agents_that_can_use: All agents as default when some evidence exists

  low:
    meaning: No direct evidence. Inference or assumption only.
    minimum_conditions:
      - No ServiceNow actuals found
      - OR submitter benefit confidence is 'rough-guess' or 'unknown'
      - OR Ardoq is unavailable for brownfield classification
    agents_that_can_use: All agents — this is the honest floor when evidence is absent

ConfidenceCapRules:
  - If no tool calls were made to external systems → maximum confidence is 'medium'
  - If actuals_sn_records is empty → maximum confidence is 'low' for estimates
  - If OKR register is not populated → maximum strategic alignment confidence is 'medium'
  - If Ardoq is unavailable → brownfield classification confidence is 'low'
  - If benefit confidence is 'unknown' → ROI score maximum is 3 (Acceptable)

AntiInflationRule: >
  Confidence is not "I didn't find anything wrong." Confidence is "I found positive evidence."
  Absence of contradictions is not evidence of correctness. When in doubt, use 'medium'.
  Never use 'high' without citing the specific positive evidence that earns it.
```

---

## Business Logic Validation

**The gap in the original methodology**: Domain logic — scoring formulas, override rules, eligibility criteria — sits between structural (Layer 1) and semantic (Layer 2) validation. It is too specific to be caught by grep patterns but too deterministic to require LLM judgment. It needs its own validation type.

**What business logic validation covers**:

1. **Scoring formula correctness**
   ```
   expected_composite = (roi × 0.30) + (strategic × 0.35) + (6 - risk) × 0.20 + (6 - dep) × 0.15
   actual_composite = demand_assessment.composite_score
   tolerance = 0.01
   if abs(expected - actual) > tolerance → BLOCKING
   ```

2. **Override rule completeness**
   - Were all override rules from scoring-config.yaml checked?
   - If regulatory_flag is true AND regulatory_complexity is 'high', was the escalation override applied?
   - If roadmap_status is 'on-roadmap' AND composite_band is 'C', was the promotion override applied?

3. **Enhancement track eligibility**
   - All six conditions must be true (hours ≤ 160, investment type, band ≥ C, completeness, funding, benefit owner)
   - If any one is false, is_enhancement must be false
   - This is a deterministic check — it should never be wrong

4. **Gate prerequisite chain**
   - Gate 0→1 cannot pass if human_reviewer_approved is null for Band A/B demands
   - Gate 0→1 cannot pass if INIT-XXXX has not been created
   - These are sequencing rules that structural validation cannot catch

**Implementation pattern**:

```yaml
BusinessLogicValidator:
  id: BLV
  runs_after: demand-scorer skill
  runs_before: demand-assessment assembly

  rules:
    - id: BLV-01
      name: Scoring formula verification
      check: |
        expected = (roi*0.30) + (strategic*0.35) + (6-risk)*0.20 + (6-dep)*0.15
        assert abs(expected - composite_score) <= 0.01
      severity: BLOCKING

    - id: BLV-02
      name: Enhancement track eligibility
      check: |
        if is_enhancement == true:
          assert all([hours_baseline <= 160, investment_type in [capex, mixed],
                      band >= C, completeness == complete,
                      funding_confirmed == true, benefit_owner_confirmed == true])
      severity: BLOCKING

    - id: BLV-03
      name: Override rule completeness
      check: All override rules in scoring-config.yaml were evaluated, not just the first matching one
      severity: WARNING

    - id: BLV-04
      name: Band D rejection enforcement
      check: if composite_band == D → recommendation must be 'reject', cannot be 'proceed-phase-1'
      severity: BLOCKING
```

---

## Agent Identity and Persona Drift

**The gap in the original methodology**: The methodology has no mechanism for detecting when an agent has drifted from its defined role mid-run — taking on another agent's responsibilities, making decisions outside its authority, or producing artifacts it was not asked for.

**Why this happens**: LLMs are helpful by nature. A scoring agent that notices the demand record has an incomplete affected_systems list will try to complete it — even though that is the demand intake agent's job. This looks helpful but creates authority conflicts and undefined behavior.

**Detection patterns**:

```yaml
PersonaDriftChecks:

  - id: PD-01
    name: Output scope check
    rule: >
      Each agent produces exactly the output blocks defined in its Output Template.
      If an agent's output contains blocks not in its template, those blocks must be
      stripped before the orchestrator uses the output.
    detection: Compare output field names against allowed output schema for agent type
    on_fail: WARNING — strip extra fields, log drift event

  - id: PD-02
    name: Field authority check
    rule: >
      Agents must not set fields owned by other agents. The authority map is defined
      in the agent registry. Any field set by an unauthorised agent is ignored.
    authority_map:
      architecture_impact: di.demand-classifier
      impacted_teams: di.dependency-impact-analyzer
      preliminary_estimate: di.effort-cost-estimator
      timeline_estimate: di.effort-cost-estimator
      composite_score: demand-scorer skill
      routing.recommendation: demand-router skill
    on_fail: BLOCKING for scoring fields, WARNING for informational fields

  - id: PD-03
    name: External tool call scope
    rule: >
      Agents may only call the tools listed in their Tool Access section.
      A risk assessor calling ServiceNow capacity is expected.
      A strategic alignment scorer calling ServiceNow is a drift signal.
    detection: Audit tool call trace against agent's declared tool grants
    on_fail: WARNING — log unexpected tool call, do not prevent it (may be legitimate)
```

**Rule to add to every agent prompt**:
> "If you notice something outside your scope that needs to be done, record it in `flags_for_demand_intake_agent` or `notes` — do not do it yourself. Your job is to do your job well, not to do everyone else's job."

---

## Context Window and Memory Management

**The gap in the original methodology**: No guidance on handling context window limitations, state decay in multi-turn conversations, or quality degradation as context fills.

**Why this matters for multi-phase pipelines**: A Phase 4 agent running with the full context of Phases 0–3 will have severely degraded instruction-following compared to a fresh Phase 0 agent. This is structural, not a prompt quality issue.

**Strategies**:

1. **Context compression between phases**
   - Each phase should produce a structured summary artifact (the phase report serves this purpose)
   - The next phase receives the summary, not the full prior conversation
   - Raw conversation history is NOT passed between phases

2. **Critical instruction anchoring**
   - The most important rules (MUST NOT rules, output format) should appear at the END of the system prompt, not the beginning — LLMs attend more strongly to recent context
   - For long-running agents, re-state critical rules at the start of each major step

3. **Quality decay detection**
   - If an agent's output in step N is significantly shorter or less structured than its output in step N-3 on a comparable demand, this is a context pressure signal
   - Gate agents should check for minimum output length as a proxy for quality — a 3-line demand assessment is a red flag regardless of whether it's structurally valid

4. **Idempotency and resumability**
   - Every agent invocation should be restartable from the beginning without side effects
   - Artifacts produced must be overwriteable (not append-only mid-run)
   - The demand track record is the exception — it is append-only by design

5. **State handoff contracts**
   - When an agent passes control to the next, it must produce a structured handoff block summarizing what was done, what decisions were made, and what remains
   - The receiving agent reads the handoff block, not the prior conversation

---

## Temporal and Version Consistency

**The gap in the original methodology**: No concept of artifact staleness, version consistency across phases, or change propagation when upstream inputs are amended.

**The problem in pipelines**: A demand record amended in Phase 1 (e.g. affected_systems updated after architect review) invalidates the brownfield classification, the impacted teams list, and potentially the scoring from Phase 0. The pipeline has no mechanism to detect this.

**Required additions**:

1. **Artifact versioning**
   - Every artifact carries a version number and a `source_artifacts` list of what it was derived from
   - When a source artifact is updated, all derived artifacts are marked `stale: true`

2. **Change propagation rules**
   - Define which fields, when changed, invalidate which downstream artifacts
   - Example: `affected_systems` changed → `brownfield_greenfield`, `impacted_teams`, `architecture_impact` all stale

3. **Staleness handling**
   - `stale: true` artifact — the gate agent fails the check for that artifact
   - Delivery Pipeline Coordinator is notified: "These artifacts are stale due to upstream change. Re-run from [step]."

4. **Cross-phase consistency check**
   - At each gate, verify that all artifacts in scope were derived from the same version of their source artifacts
   - A Gate 2→3 check should verify the solution design was built on the Phase 1 requirements spec that the Enterprise Architect approved — not an earlier draft

**Implementation pattern**:
```yaml
ArtifactVersioning:
  schema:
    id: DA-0074
    version: 1.2.0
    created_at: 2026-04-30T14:22:00Z
    last_updated: 2026-04-30T16:38:00Z
    source_artifacts:
      - id: DEM-0074
        version: 1.1.0
        hash: abc123   # content hash for change detection
    stale: false
    stale_reason: null

  StalenessRule:
    trigger: source artifact version or hash changes
    action: set stale: true on all artifacts that list this source
    notification: Delivery Pipeline Coordinator via ServiceNow task
```

---

## Graceful Degradation — Partial Output Handling and Recovery

**The gap in the original methodology**: The silent degradation pattern covers sub-agent *failure* (agent crashes or returns malformed output). It does not cover *partial success* — an agent that produces 4 of 7 required artifacts before running out of context, or a Phase 0 that completed Steps 1–9 before a tool call failed.

**Three degradation scenarios**:

1. **Partial artifact production** — agent produces some but not all required outputs
   - Detection: Step 15 self-check catches this (artifacts 1–6 produced, artifact 7 missing)
   - Recovery: Re-invoke the agent with the existing artifacts in context, asking only for the missing ones
   - Do NOT re-run the entire phase — preserve completed work

2. **Mid-phase tool call failure** — ServiceNow or Ardoq MCP unavailable mid-run
   - Detection: Tool call returns error or timeout
   - Recovery: Proceed with graceful degradation values (`brownfield_greenfield: unknown`, `actuals_sn_records: []`)
   - Document the failure in the track record (EVT: tool-call-failed)
   - Flag in demand assessment: `assessment_quality.tool_failures: [servicenow_unavailable]`

3. **Phase restart after failure**
   - Idempotency requirement: re-running a Phase 0 on a demand that partially completed must produce the same result as a fresh run
   - Artifacts from the prior run that are structurally valid should be preserved, not regenerated
   - The track record shows both runs (EVT: phase-0-restarted, EVT: artifacts-preserved: [list])

**Recovery decision tree**:
```
Phase 0 fails mid-run
        │
        ├─ Which step failed?
        │   ├─ Steps 1–5 (pre-scoring) → restart from Step 1
        │   ├─ Step 6a (estimator) → restart estimator only, proceed to 6b
        │   ├─ Steps 6b (scoring) → restart only failed scorer(s), proceed to Step 7
        │   └─ Steps 7–15 (post-scoring) → restart from Step 7 with cached scoring outputs
        │
        └─ Can failed artifact be preserved?
            ├─ Yes (structurally valid) → preserve, skip re-generation
            └─ No (stale or invalid) → regenerate only that artifact
```

**Human checkpoint quality** — the methodology assumes human checkpoints are genuine. Three rules to add:

1. **Approval cannot be self-issued** — the submitter cannot approve their own demand
2. **Approval requires a named reviewer** — null reviewer name is not a valid approval
3. **Band D override audit** — if a human approves a Band D demand, a mandatory override justification is recorded in the track record and flagged to the Enterprise Architect

---

## Updated Implementation Checklist

Add these checks to the original implementation checklist:

### Layer 0 (Input Validation) — NEW
- [ ] Define input contract for every agent (required fields, types, sources)
- [ ] Implement input validation before agent runs — halt on contract violation
- [ ] Document anti-garbage-in rule explicitly in each agent spec
- [ ] Define what "invalid input" looks like per agent

### Layer 6 (Cross-Agent Consistency) — NEW
- [ ] Map all fields set by multiple agents — assign single authority per field
- [ ] Define consistency rules for parallel agent outputs
- [ ] Implement cross-agent validator after each parallel group completes
- [ ] Define WARNING vs BLOCKING thresholds for inconsistencies

### Hallucination and Citation Integrity — NEW
- [ ] Require tool call trace verification for all external citations
- [ ] Implement CIT-03: no tight ranges without actuals
- [ ] Add OKR/principle reference validation before demand assessment assembly
- [ ] Add "no actuals = no citation" rule to all agents that query external systems

### Confidence Calibration — NEW
- [ ] Define high/medium/low confidence criteria per agent type
- [ ] Implement confidence cap rules (no actuals → max low, no OKR register → max medium)
- [ ] Add anti-inflation rule to all scoring agents
- [ ] Review all existing confidence values against the new definitions

### Business Logic Validation — NEW
- [ ] Implement BLV-01: scoring formula verification
- [ ] Implement BLV-02: enhancement track eligibility check
- [ ] Implement BLV-04: Band D rejection enforcement
- [ ] Define complete business logic rule set per phase

### Agent Identity and Persona Drift — NEW
- [ ] Define output schema per agent (allowed fields only)
- [ ] Build authority map for all shared fields
- [ ] Add "flag don't fix" rule to all agent prompts
- [ ] Implement tool call scope audit

### Context Window Management — NEW
- [ ] Implement context compression at phase boundaries (phase reports serve this)
- [ ] Anchor critical rules at end of system prompts
- [ ] Define minimum output length thresholds as quality proxy
- [ ] Implement structured handoff contracts between phases

### Temporal Consistency — NEW
- [ ] Implement artifact versioning schema
- [ ] Define change propagation rules per field
- [ ] Implement staleness detection at gate checks
- [ ] Add cross-phase version consistency check to all gates

### Graceful Degradation — NEW
- [ ] Define partial output recovery procedure per phase
- [ ] Implement mid-phase tool failure handling with graceful defaults
- [ ] Ensure idempotency: re-running a phase produces same result
- [ ] Add human checkpoint quality rules (no self-approval, named reviewer required, Band D audit)

---

## Updated Metrics

Add these to the original metrics list:

8. **Input contract violation rate** — % of agent invocations rejected due to invalid input
9. **Citation verification failure rate** — % of cited sources that fail existence check
10. **Cross-agent conflict rate** — % of parallel scoring rounds with consistency warnings
11. **Confidence calibration accuracy** — % of 'high confidence' outputs later found to be wrong
12. **Persona drift rate** — % of agent outputs containing fields outside their authority
13. **Partial completion rate** — % of phase runs requiring partial recovery
14. **Stale artifact rate** — % of gate checks blocked due to stale artifacts
15. **Human checkpoint override rate** — % of approvals that override a system recommendation
16. **Business logic violation rate** — % of demand assessments with formula or rule errors

