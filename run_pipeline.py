#!/usr/bin/env python3
"""
run_pipeline.py — run an initiative through the four-phase delivery pipeline.

This runner handles:
  - Initiative registration
  - Phase lead invocation (PO, Phase 2 Coordinator, EA, Handoff Generator)
  - Gate agent execution
  - Human checkpoint prompts
  - Dev loopback routing

Usage:
    # Start a new initiative
    python run_pipeline.py start \
        --name "Checkout optimization" \
        --problem "Customers abandon at payment step, 34% abandonment rate" \
        --stakeholder "Sarah Chen (Head of Product)"

    # Advance an initiative through a phase
    python run_pipeline.py phase --initiative INIT-0001 --phase 1
    python run_pipeline.py phase --initiative INIT-0001 --phase 2
    python run_pipeline.py phase --initiative INIT-0001 --phase 3
    python run_pipeline.py phase --initiative INIT-0001 --phase 4

    # Run a specific gate
    python run_pipeline.py gate --initiative INIT-0001 --gate 1

    # Submit a developer query (loopback)
    python run_pipeline.py query --initiative INIT-0001 \
        --component "order-service" \
        --question "What is the timeout for the Stripe API call?"

    # Get initiative status
    python run_pipeline.py status --initiative INIT-0001
"""

import anthropic
import argparse
import json
import os
import pathlib
import uuid
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).parent
MODEL = "claude-sonnet-4-6"

PHASE_AGENTS = {
    1: "product-owner",
    2: "phase-2-coordinator",
    3: "enterprise-architect",
    4: "handoff-generator",
}

GATE_AGENTS = {
    1: "gate-1-2",
    2: "gate-2-3",
    3: "gate-3-4",
    4: "gate-4-dev",
}


def load_agent(agent_id: str) -> str:
    """Load agent system prompt from its merged AGENT.md."""
    paths = [
        REPO_ROOT / "agents" / agent_id / "AGENT.md",
        REPO_ROOT / "orchestration" / "gates" / "gate-agents.md",
    ]
    for p in paths:
        if p.exists():
            return p.read_text()
    raise FileNotFoundError(f"No AGENT.md found for {agent_id}")


def new_initiative_id() -> str:
    registry = REPO_ROOT / "shared" / "artifacts" / "initiatives" / "REGISTRY.md"
    if registry.exists():
        content = registry.read_text()
        existing = [l for l in content.split('\n') if l.startswith('| INIT-')]
        return f"INIT-{len(existing) + 1:04d}"
    return "INIT-0001"


def run_agent(agent_id: str, messages: list, max_tokens: int = 8096) -> str:
    client = anthropic.Anthropic()
    system = load_agent(agent_id)
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=messages,
    )
    return "\n".join(b.text for b in response.content if b.type == "text")


def cmd_start(args):
    """Register a new initiative and kick off Phase 1."""
    client = anthropic.Anthropic()
    initiative_id = new_initiative_id()
    
    print(f"\n[pipeline] Registering initiative {initiative_id}: {args.name}")
    
    # Create initiative record
    initiative = {
        "initiative_id": initiative_id,
        "name": args.name,
        "business_problem": args.problem,
        "status": "phase-1",
        "current_phase": 1,
        "initiated_by": args.stakeholder,
        "initiated_at": datetime.now(timezone.utc).isoformat(),
        "gate_results": {"gate_1_2": "pending", "gate_2_3": "pending",
                         "gate_3_4": "pending", "gate_4_dev": "pending"},
        "human_checkpoints": {
            "po_spec_sign_off": "pending", "architecture_sign_off": "pending",
            "compliance_contract_signed": "pending", "handoff_sign_off": "pending"
        },
        "artefact_links": {},
        "loop_backs": [],
    }
    
    initiative_path = REPO_ROOT / "shared" / "artifacts" / "initiatives" / f"{initiative_id}.md"
    initiative_path.write_text(f"---\n{json.dumps(initiative, indent=2)}\n---\n")
    
    print(f"[pipeline] Initiative registered. Starting Phase 1 with Product Owner...\n")
    
    # Brief the Product Owner
    result = run_agent("product-owner", [{
        "role": "user",
        "content": json.dumps({
            "initiative_id": initiative_id,
            "intent": "begin_phase_1",
            "business_problem": args.problem,
            "named_stakeholder": args.stakeholder,
            "instructions": (
                "A new initiative has been registered. Begin Phase 1 by identifying "
                "what information you need from the stakeholder, running stakeholder "
                "mapping, and outlining the requirements elicitation plan. "
                "State what you need from the human to proceed."
            )
        })
    }])
    
    print(result)
    print(f"\n[pipeline] Initiative {initiative_id} is in Phase 1.")
    print("[pipeline] Provide the Product Owner's requests above to your stakeholders,")
    print(f"[pipeline] then run: python run_pipeline.py phase --initiative {initiative_id} --phase 1")


def cmd_phase(args):
    """Continue an initiative through a specified phase."""
    initiative_path = REPO_ROOT / "shared" / "artifacts" / "initiatives" / f"{args.initiative}.md"
    if not initiative_path.exists():
        print(f"Initiative {args.initiative} not found.")
        return
    
    agent_id = PHASE_AGENTS[args.phase]
    print(f"\n[pipeline] Running Phase {args.phase} ({agent_id}) for {args.initiative}...\n")
    
    # Load context from prior phases
    context_files = list((REPO_ROOT / "shared" / "artifacts").rglob("*.md"))
    initiative_context = initiative_path.read_text()
    
    result = run_agent(agent_id, [{
        "role": "user",
        "content": json.dumps({
            "initiative_id": args.initiative,
            "phase": args.phase,
            "intent": f"run_phase_{args.phase}",
            "initiative_record": initiative_context,
            "instructions": f"Execute Phase {args.phase} for this initiative. "
                          f"Follow the phase workflow in orchestration/workflows/phases/phase-workflows.md. "
                          f"State what you are doing at each step and what human input you need."
        })
    }])
    
    print(result)


def cmd_gate(args):
    """Run a gate check for an initiative."""
    gate_num = args.gate
    print(f"\n[pipeline] Running Gate {gate_num}→{gate_num+1} for {args.initiative}...\n")
    
    gate_agent_id = GATE_AGENTS[gate_num]
    initiative_path = REPO_ROOT / "shared" / "artifacts" / "initiatives" / f"{args.initiative}.md"
    initiative_context = initiative_path.read_text() if initiative_path.exists() else ""
    
    result = run_agent("gate-1-2", [{   # Gate agents share a file; system prompt identifies which gate
        "role": "user",
        "content": json.dumps({
            "gate": f"gate-{gate_num}-{gate_num+1}",
            "initiative_id": args.initiative,
            "intent": "run_gate_check",
            "initiative_record": initiative_context,
            "instructions": f"Run gate {gate_num}→{gate_num+1} checklist for initiative {args.initiative}. "
                          f"Return a structured PASS or FAIL result with specific failure details."
        })
    }], max_tokens=4096)
    
    print(result)
    
    if "PASS" in result.upper() and "FAIL" not in result.upper():
        print(f"\n[pipeline] Gate {gate_num} PASSED.")
        print(f"[pipeline] HUMAN CHECKPOINT REQUIRED before Phase {gate_num+1} starts.")
        print(f"[pipeline] Review the output above and confirm approval.")
        approval = input(f"[pipeline] Approve Phase {gate_num+1}? (yes/no): ").strip().lower()
        if approval == "yes":
            print(f"[pipeline] Phase {gate_num+1} approved. Run: python run_pipeline.py phase "
                  f"--initiative {args.initiative} --phase {gate_num+1}")
        else:
            reason = input("[pipeline] Rejection reason: ")
            print(f"[pipeline] Phase {gate_num+1} rejected. Feedback recorded. "
                  f"Return to Phase {gate_num} for revision.")
    else:
        print(f"\n[pipeline] Gate {gate_num} FAILED. Address the failures above before re-running the gate.")


def cmd_query(args):
    """Route a developer query through the loopback mechanism."""
    print(f"\n[pipeline] Processing developer query for {args.initiative}...\n")
    
    result = run_agent("dev-query-triage", [{
        "role": "user",
        "content": json.dumps({
            "initiative_id": args.initiative,
            "component": args.component,
            "question": args.question,
            "intent": "classify_and_route",
            "instructions": "Classify this developer query and determine the correct routing."
        })
    }], max_tokens=2048)
    
    print(result)


def cmd_status(args):
    """Show initiative status."""
    initiative_path = REPO_ROOT / "shared" / "artifacts" / "initiatives" / f"{args.initiative}.md"
    if initiative_path.exists():
        print(initiative_path.read_text())
    else:
        print(f"Initiative {args.initiative} not found.")


def main():
    parser = argparse.ArgumentParser(description="Four-phase architecture delivery pipeline")
    subparsers = parser.add_subparsers(dest="command")
    
    p_start = subparsers.add_parser("start", help="Register a new initiative and start Phase 1")
    p_start.add_argument("--name", required=True)
    p_start.add_argument("--problem", required=True, help="Business problem statement")
    p_start.add_argument("--stakeholder", required=True, help="Named human stakeholder for sign-off")
    
    p_phase = subparsers.add_parser("phase", help="Run a pipeline phase")
    p_phase.add_argument("--initiative", required=True)
    p_phase.add_argument("--phase", required=True, type=int, choices=[1, 2, 3, 4])
    
    p_gate = subparsers.add_parser("gate", help="Run a gate check")
    p_gate.add_argument("--initiative", required=True)
    p_gate.add_argument("--gate", required=True, type=int, choices=[1, 2, 3, 4])
    
    p_query = subparsers.add_parser("query", help="Route a developer query (loopback)")
    p_query.add_argument("--initiative", required=True)
    p_query.add_argument("--component", required=True)
    p_query.add_argument("--question", required=True)
    
    p_status = subparsers.add_parser("status", help="Show initiative status")
    p_status.add_argument("--initiative", required=True)
    
    args = parser.parse_args()
    
    commands = {
        "start": cmd_start,
        "phase": cmd_phase,
        "gate": cmd_gate,
        "query": cmd_query,
        "status": cmd_status,
    }
    
    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
