#!/usr/bin/env python3
"""
test_ardoq.py — verify your Ardoq MCP connection is working.

Run from the repo root:
    python scripts/test_ardoq.py

This script:
  1. Loads credentials from .env.local
  2. Lists available MCP tools on the Ardoq server
  3. Searches for people matching a test keyword
  4. Prints a summary — no data is written anywhere

Safe to run at any time. No side effects.
"""

import sys
import pathlib

# Allow running from repo root without installing the package
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src"))

from arch_agents.tools.ardoq import ArdoqClient, ArdoqMCPError, ARDOQ_MCP_URL


def main() -> None:
    print("\n── Ardoq MCP connection test ───────────────────────────────")
    print(f"  MCP URL : {ARDOQ_MCP_URL}")

    try:
        client = ArdoqClient()
    except ArdoqMCPError as e:
        print(f"\n✗ Configuration error:\n  {e}\n")
        sys.exit(1)

    # 1. List tools
    print("\n[1] Listing available MCP tools...")
    try:
        tools = client.list_tools()
        if tools:
            print(f"  ✓ {len(tools)} tools available:")
            for t in tools:
                name = t.get("name", "?")
                desc = t.get("description", "")[:60]
                print(f"      • {name}: {desc}")
        else:
            print("  ⚠ No tools returned — check token permissions")
    except ArdoqMCPError as e:
        print(f"  ✗ Error: {e}")

    # 2. Search for people
    print("\n[2] Searching for people (keyword: 'IT')...")
    try:
        people = client.search_people(query="IT", limit=5)
        if people:
            print(f"  ✓ {len(people)} people found (showing up to 5):")
            for p in people:
                name = p.get("name", p.get("id", "unknown"))
                role = p.get("type", p.get("componentType", ""))
                print(f"      • {name}  [{role}]")
        else:
            print("  ⚠ No people returned for query 'IT'")
            print("    This may be normal if 'IT' does not match any Person components.")
            print("    Try a different keyword relevant to your Ardoq workspace.")
    except ArdoqMCPError as e:
        print(f"  ✗ Error: {e}")

    # 3. Test stakeholder finder
    print("\n[3] Testing find_stakeholders(['checkout', 'ecommerce'])...")
    try:
        stakeholders = client.find_stakeholders(
            initiative_keywords=["checkout", "ecommerce"],
            systems=[],
        )
        print(f"  ✓ {len(stakeholders)} stakeholders found")
    except ArdoqMCPError as e:
        print(f"  ✗ Error: {e}")

    client.close()
    print("\n── Test complete ───────────────────────────────────────────\n")


if __name__ == "__main__":
    main()
