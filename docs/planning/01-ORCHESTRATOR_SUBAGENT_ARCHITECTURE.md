# Orchestrator + Sub-Agent Architecture

**Purpose**: A scalable pattern for AI agent workflows where a main orchestrator delegates heavy work to isolated sub-agents, keeping context budgets manageable and enabling parallel execution.

---

## The Problem

When AI agents process multiple items (documents, components, records), naive implementations:

1. **Accumulate context** — Each item adds to the context window, eventually hitting limits
2. **Re-read shared files** — Same reference files loaded repeatedly per item
3. **Execute serially** — One item at a time, slow wall-clock time
4. **Risk cross-contamination** — Context from Item A bleeds into Item B processing

**Example**: Processing 10 components, each requiring 7 shared reference files plus component-specific data:
- Naive: 10 × (7 shared + 1 specific) = 80 file reads, ~750KB–2.7MB redundant context
- With this pattern: 7 shared reads + 10 parallel sub-agent spawns = 7 + 10 = 17 operations

---

## The Pattern

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    MAIN ORCHESTRATOR                        │
│  - Thin context (~80-120 KB)                               │
│  - Reads shared files ONCE                                 │
│  - Slices per-item payloads                                │
│  - Spawns sub-agents in parallel batches                   │
│  - Aggregates results                                      │
└─────────────────────────────────────────────────────────────┘
                              │
            ┌─────────────────┼─────────────────┐
            ▼                 ▼                 ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │  SUB-AGENT   │  │  SUB-AGENT   │  │  SUB-AGENT   │
    │  Item A      │  │  Item B      │  │  Item C      │
    │  ~25-40 KB   │  │  ~25-40 KB   │  │  ~25-40 KB   │
    │  Isolated    │  │  Isolated    │  │  Isolated    │
    └──────────────┘  └──────────────┘  └──────────────┘
            │                 │                 │
            ▼                 ▼                 ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │   RESULT A   │  │   RESULT B   │  │   RESULT C   │
    └──────────────┘  └──────────────┘  └──────────────┘
```

### Key Principles

1. **Orchestrator stays thin** — Only orchestration logic, no per-item processing
2. **Read once, slice many** — Shared files loaded once, then sliced into per-item payloads
3. **Isolated contexts** — Each sub-agent has fresh context, no bleed-over
4. **Parallel execution** — Sub-agents spawn in batches for speed
5. **Structured handoff** — Payload schema defines orchestrator → sub-agent contract

---

## Implementation

### Phase 1: Orchestrator Setup

**Responsibilities**:
- Detect items to process (enumerate components, documents, records)
- Load shared reference files (once only)
- Build per-item payloads
- Manage sub-agent lifecycle
- Aggregate results

**Context Budget**: ~80-120 KB regardless of item count

```yaml
Orchestrator Context:
  - Workflow logic: ~10 KB
  - Shared file cache: ~50-80 KB (loaded once)
  - Item enumeration: ~5-10 KB
  - Result aggregation: ~10-20 KB
  # Total: ~80-120 KB (FLAT, doesn't grow with item count)
```

### Phase 2: Shared File Loading

**Strategy**: Load all shared reference files at orchestrator start, extract relevant portions for payloads.

```yaml
Shared Files (examples):
  - Configuration/settings
  - Reference data
  - Templates
  - Schemas
  - Common context (project metadata, glossary, etc.)

Loading Pattern:
  1. Read each shared file once
  2. Extract portions needed for sub-agent work
  3. Store in memory for payload construction
  4. Never re-read during item processing
```

**Anti-Pattern**: Loading shared files inside the per-item loop

```yaml
# BAD - Reads shared files N times
for item in items:
  shared_context = read_shared_files()  # ❌ Redundant read
  process(item, shared_context)

# GOOD - Reads shared files once
shared_context = read_shared_files()  # ✅ Single read
for item in items:
  payload = build_payload(item, shared_context)
  spawn_subagent(payload)
```

### Phase 3: Payload Construction

**Payload Schema**: Define explicit contract between orchestrator and sub-agent.

```yaml
Payload Structure:
  metadata:
    item_id: string
    item_name: string
    batch_index: number
    total_items: number

  item_specific:
    # Data unique to this item
    content: string
    attributes: object
    relationships: array

  shared_context:
    # Sliced portions of shared files relevant to this item
    relevant_config: object
    applicable_rules: array
    reference_data: object

  instructions:
    # What the sub-agent should do
    task: string
    output_format: string
    constraints: array
```

**Slicing Strategy**: Don't send entire shared files — extract only what's relevant.

```yaml
# Full shared file: 50 KB
# Sliced for Item A: 5 KB (only relevant sections)
# Sliced for Item B: 7 KB (different relevant sections)

Slicing Techniques:
  - Filter by item type/category
  - Extract referenced sections only
  - Include only applicable rules
  - Omit unused reference data
```

### Phase 4: Sub-Agent Spawning

**Batch Parallelism**: Spawn multiple sub-agents per batch, not one at a time.

```yaml
Parallelism Configuration:
  default_batch_size: 4
  max_batch_size: 8
  rate_limit_aware: true

Execution Pattern:
  items: [A, B, C, D, E, F, G, H]
  batch_size: 4

  Batch 1: [A, B, C, D] → spawn 4 sub-agents simultaneously
  Wait for Batch 1 completion
  Batch 2: [E, F, G, H] → spawn 4 sub-agents simultaneously
  Wait for Batch 2 completion
```

**Why Batching**:
- Respects API rate limits
- Provides progress checkpoints
- Enables partial failure recovery
- Balances speed vs resource consumption

### Phase 5: Sub-Agent Execution

**Sub-Agent Characteristics**:
- Fresh context (no history from other items)
- Receives only its payload (no access to other items)
- Executes independently
- Returns structured result

```yaml
Sub-Agent Context Budget: ~25-40 KB
  - Payload: ~15-25 KB
  - Template/instructions: ~5-10 KB
  - Working space: ~5-10 KB
  # Fixed per item, doesn't accumulate
```

**Sub-Agent Contract**:
- Input: Structured payload (defined schema)
- Output: Structured result (defined schema)
- Behavior: Read-only on payload, write result only
- Constraints: No side effects, no cross-item communication

### Phase 6: Result Aggregation

**Orchestrator collects and combines results**:

```yaml
Aggregation Pattern:
  results: []

  for batch in batches:
    batch_results = await spawn_batch(batch)
    for result in batch_results:
      validate(result)  # Check result schema
      results.append(result)

  final_output = aggregate(results)
  generate_summary(final_output)
```

**Result Schema**:

```yaml
Sub-Agent Result:
  status: SUCCESS | FAILURE | PARTIAL
  item_id: string

  output:
    # The actual generated content/data
    content: string | object
    artifacts: array

  metadata:
    processing_time: number
    warnings: array

  errors:  # Only if status != SUCCESS
    - code: string
      message: string
      recoverable: boolean
```

---

## Configuration Options

### Parallelism Tuning

```yaml
Parallelism Settings:
  batch_size:
    default: 4
    min: 1
    max: 8
    description: "Number of sub-agents spawned per batch"

  considerations:
    - API rate limits (higher batch = more concurrent calls)
    - Memory constraints (more parallel = more concurrent contexts)
    - Error recovery (smaller batches = finer-grained checkpoints)
    - Wall-clock time (larger batches = faster completion)
```

### Model Selection

```yaml
Model Strategy:
  orchestrator:
    model: "high-capability"  # Needs reasoning for orchestration
    rationale: "Complex coordination, error handling"

  sub_agents:
    model: "balanced"  # Can be lighter-weight
    rationale: "Focused task, structured input/output"

  cost_optimization:
    - Use lighter models for sub-agents when task is well-defined
    - Reserve high-capability models for orchestration decisions
    - Consider task complexity when selecting sub-agent model
```

### Error Handling

```yaml
Error Strategies:
  sub_agent_failure:
    retry_count: 1
    retry_delay: "exponential_backoff"
    on_persistent_failure: "mark_failed_continue"

  batch_failure:
    partial_success_threshold: 0.75  # Continue if 75%+ succeed
    on_below_threshold: "abort_with_report"

  orchestrator_failure:
    checkpoint_frequency: "per_batch"
    resume_capability: true
```

---

## Anti-Patterns to Avoid

### 1. Context Accumulation

```yaml
# BAD - Context grows with each item
for item in items:
  result = process_in_main_context(item)
  # Context now includes item + result
  # Next iteration has even more context

# GOOD - Each item processed in isolated context
for item in items:
  payload = build_payload(item)
  result = spawn_subagent(payload)
  # Main context stays flat
```

### 2. Serial Execution When Parallel is Possible

```yaml
# BAD - One at a time
for item in items:
  result = await spawn_subagent(item)
  results.append(result)
  # Wall-clock: N × per-item-time

# GOOD - Batched parallel
for batch in chunk(items, batch_size):
  batch_results = await spawn_batch(batch)
  results.extend(batch_results)
  # Wall-clock: (N / batch_size) × per-item-time
```

### 3. Redundant File Reads

```yaml
# BAD - Reads shared files per item
for item in items:
  config = read_file("config.yaml")      # ❌ Read N times
  schema = read_file("schema.json")      # ❌ Read N times
  payload = build_payload(item, config, schema)

# GOOD - Reads shared files once
config = read_file("config.yaml")        # ✅ Read once
schema = read_file("schema.json")        # ✅ Read once
for item in items:
  payload = build_payload(item, config, schema)
```

### 4. Monolithic Payloads

```yaml
# BAD - Sends entire shared context to every sub-agent
payload = {
  item: item_data,
  all_config: entire_config_file,        # ❌ 50 KB, item needs 5 KB
  all_schemas: all_schema_files,         # ❌ 100 KB, item needs 10 KB
}

# GOOD - Slices relevant portions
payload = {
  item: item_data,
  relevant_config: extract_relevant(config, item),  # ✅ 5 KB
  applicable_schema: get_schema_for(item),          # ✅ 10 KB
}
```

### 5. Cross-Item Dependencies in Sub-Agents

```yaml
# BAD - Sub-agent needs results from other items
sub_agent_task: "Process Item B, referencing Item A's result"
# Requires serial execution, breaks isolation

# GOOD - Sub-agents are independent
sub_agent_task: "Process Item B using provided context"
# Can run in parallel, isolated

# If cross-item dependencies exist:
# Option 1: Handle in orchestrator (post-aggregation)
# Option 2: Two-phase: independent processing, then cross-reference phase
```

---

## Metrics to Track

```yaml
Performance Metrics:
  - total_items_processed: count
  - total_wall_clock_time: duration
  - average_time_per_item: duration
  - sub_agent_spawn_count: count
  - batch_count: count

Efficiency Metrics:
  - shared_file_read_count: count (should equal unique file count, not N × files)
  - context_size_orchestrator: bytes (should stay flat)
  - context_size_per_subagent: bytes (should be consistent)
  - parallelism_utilization: batch_size vs actual concurrent

Quality Metrics:
  - sub_agent_success_rate: percentage
  - retry_count: count
  - partial_failure_rate: percentage
```

---

## When to Use This Pattern

**Good Fit**:
- Processing multiple independent items (documents, components, records)
- Items share common reference context
- Items can be processed in parallel
- Context budget is a concern
- Wall-clock time matters

**Poor Fit**:
- Single-item processing (overhead not justified)
- Items have complex interdependencies (can't parallelize)
- Shared context is minimal (no benefit from caching)
- Sub-agent overhead exceeds benefit (very small items)

---

## Summary

The Orchestrator + Sub-Agent pattern enables scalable AI workflows by:

1. **Keeping orchestrator thin** — Flat context regardless of item count
2. **Reading shared files once** — Eliminates redundant I/O
3. **Slicing payloads** — Sub-agents receive only what they need
4. **Executing in parallel** — Batched spawning reduces wall-clock time
5. **Maintaining isolation** — No cross-contamination between items

This pattern transforms O(N × shared_context) into O(shared_context + N × item_context), dramatically improving scalability for multi-item workflows.
