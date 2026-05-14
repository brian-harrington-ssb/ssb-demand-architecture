"""
ardoq.py — Ardoq MCP client for the arch-agents pipeline.

Connects to the Ardoq MCP endpoint at:
  https://sertasimmons.us.ardoq.com/mcp/

Credentials are loaded exclusively from .env.local (never hardcoded).

Usage:
    from arch_agents.tools.ardoq import ArdoqClient

    client = ArdoqClient()

    # Search for people / stakeholders
    people = client.search_people(query="checkout")

    # Get all components in a workspace
    components = client.get_components(workspace_name="SSB Enterprise Architecture")

    # Get a specific component by name or ID
    component = client.get_component(name="Order Management")

    # Get a presentation (Ardoq presentation URL → structured data)
    presentation = client.get_presentation(url="https://sertasimmons.us.ardoq.com/presentation/...")

    # Search for stakeholders relevant to an initiative keyword
    stakeholders = client.find_stakeholders(initiative_keywords=["checkout", "payment", "portal"])
"""

from __future__ import annotations

import json
import os
import pathlib
from typing import Any

import httpx

# ── Load credentials from .env.local ─────────────────────────────────────────

def _load_env() -> dict[str, str]:
    """
    Load .env.local from the repo root (two levels up from this file).
    Falls back to actual environment variables if .env.local is absent —
    useful in CI/CD where secrets are injected as real env vars.
    """
    env: dict[str, str] = {}

    repo_root = pathlib.Path(__file__).parent.parent.parent.parent
    env_file = repo_root / ".env.local"

    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            env[key.strip()] = value.strip()

    # Real env vars always win over .env.local
    for key in ["ARDOQ_MCP_URL", "ARDOQ_API_TOKEN"]:
        if os.environ.get(key):
            env[key] = os.environ[key]

    return env


_ENV = _load_env()
ARDOQ_MCP_URL: str = _ENV.get("ARDOQ_MCP_URL", "https://sertasimmons.us.ardoq.com/mcp/")
ARDOQ_API_TOKEN: str = _ENV.get("ARDOQ_API_TOKEN", "")


# ── MCP JSON-RPC helper ───────────────────────────────────────────────────────

class ArdoqMCPError(Exception):
    pass


class ArdoqClient:
    """
    Thin client for the Ardoq MCP endpoint.

    The Ardoq MCP server implements the Model Context Protocol — it accepts
    JSON-RPC 2.0 calls over HTTP POST and returns structured tool results.

    All methods raise ArdoqMCPError on failure.
    """

    def __init__(
        self,
        mcp_url: str | None = None,
        api_token: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.mcp_url = (mcp_url or ARDOQ_MCP_URL).rstrip("/")
        self.api_token = api_token or ARDOQ_API_TOKEN

        if not self.api_token:
            raise ArdoqMCPError(
                "ARDOQ_API_TOKEN is not set. "
                "Add it to .env.local:\n"
                "  ARDOQ_API_TOKEN=your-token-here\n"
                "Obtain your token from: "
                "https://sertasimmons.us.ardoq.com/app/settings/apikeys"
            )

        self._http = httpx.Client(
            base_url=self.mcp_url,
            headers={
                "Authorization": f"Token token={self.api_token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=timeout,
        )
        self._req_id = 0

    def _rpc(self, method: str, params: dict[str, Any] | None = None) -> Any:
        """Send a JSON-RPC 2.0 request to the MCP endpoint."""
        self._req_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._req_id,
            "method": method,
            "params": params or {},
        }
        try:
            resp = self._http.post("/", json=payload)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ArdoqMCPError(
                f"Ardoq MCP HTTP {exc.response.status_code}: {exc.response.text[:400]}"
            ) from exc
        except httpx.RequestError as exc:
            raise ArdoqMCPError(f"Ardoq MCP connection error: {exc}") from exc

        body = resp.json()
        if "error" in body:
            raise ArdoqMCPError(f"Ardoq MCP error: {body['error']}")
        return body.get("result")

    def _tool_call(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """Call a named MCP tool."""
        return self._rpc("tools/call", {"name": tool_name, "arguments": arguments})

    # ── High-level methods ────────────────────────────────────────────────────

    def list_tools(self) -> list[dict]:
        """List all available MCP tools on this Ardoq server."""
        result = self._rpc("tools/list")
        return result.get("tools", []) if result else []

    def search_components(
        self,
        query: str,
        workspace_name: str | None = None,
        component_type: str | None = None,
        limit: int = 20,
    ) -> list[dict]:
        """
        Search Ardoq components by name or keyword.

        Args:
            query: Search string (name, description, tag)
            workspace_name: Optionally filter to a specific workspace
            component_type: Optionally filter by component type (e.g. 'Person', 'Application')
            limit: Max results to return

        Returns:
            List of component dicts with id, name, type, workspace, fields
        """
        args: dict[str, Any] = {"query": query, "limit": limit}
        if workspace_name:
            args["workspace"] = workspace_name
        if component_type:
            args["type"] = component_type

        result = self._tool_call("search_components", args)
        if not result:
            return []
        # MCP tool results come back as content blocks
        if isinstance(result, dict) and "content" in result:
            for block in result["content"]:
                if block.get("type") == "text":
                    try:
                        return json.loads(block["text"])
                    except (json.JSONDecodeError, KeyError):
                        return [{"raw": block["text"]}]
        return result if isinstance(result, list) else []

    def search_people(
        self,
        query: str = "",
        workspace_name: str | None = None,
        limit: int = 50,
    ) -> list[dict]:
        """
        Find people / stakeholder components in Ardoq.

        Returns components where type = 'Person' or similar, with fields
        for name, role, email, team, and any custom fields.
        """
        return self.search_components(
            query=query,
            workspace_name=workspace_name,
            component_type="Person",
            limit=limit,
        )

    def get_component(
        self,
        component_id: str | None = None,
        name: str | None = None,
    ) -> dict | None:
        """
        Get a single component by ID or exact name.
        Returns None if not found.
        """
        if not component_id and not name:
            raise ValueError("Provide component_id or name")

        args: dict[str, Any] = {}
        if component_id:
            args["id"] = component_id
        if name:
            args["name"] = name

        result = self._tool_call("get_component", args)
        if not result:
            return None
        if isinstance(result, dict) and "content" in result:
            for block in result["content"]:
                if block.get("type") == "text":
                    try:
                        return json.loads(block["text"])
                    except (json.JSONDecodeError, KeyError):
                        return {"raw": block["text"]}
        return result

    def get_workspace(self, workspace_name: str) -> dict | None:
        """Get workspace metadata and component counts."""
        result = self._tool_call("get_workspace", {"name": workspace_name})
        if not result:
            return None
        if isinstance(result, dict) and "content" in result:
            for block in result["content"]:
                if block.get("type") == "text":
                    try:
                        return json.loads(block["text"])
                    except (json.JSONDecodeError, KeyError):
                        pass
        return result

    def get_presentation(self, url: str) -> dict | None:
        """
        Fetch structured data from an Ardoq presentation URL.
        Returns the components and relationships in the presentation view.
        """
        result = self._tool_call("get_presentation", {"url": url})
        if not result:
            return None
        if isinstance(result, dict) and "content" in result:
            for block in result["content"]:
                if block.get("type") == "text":
                    try:
                        return json.loads(block["text"])
                    except (json.JSONDecodeError, KeyError):
                        return {"raw": block["text"]}
        return result

    def find_stakeholders(
        self,
        initiative_keywords: list[str],
        systems: list[str] | None = None,
        limit: int = 30,
    ) -> list[dict]:
        """
        Find stakeholders relevant to an initiative.

        Searches Ardoq for Person components associated with the
        keywords and/or systems provided. Returns a ranked list
        of people with their roles, teams, and Ardoq IDs.

        Args:
            initiative_keywords: Keywords from the initiative title/problem
            systems: Specific system names to find owners for
            limit: Max stakeholders to return

        Returns:
            List of stakeholder dicts ready for the stakeholder-mapper sub-agent
        """
        all_people: list[dict] = []
        seen_ids: set[str] = set()

        # Search by each keyword
        for kw in initiative_keywords:
            people = self.search_people(query=kw, limit=limit)
            for p in people:
                pid = p.get("id", p.get("name", ""))
                if pid not in seen_ids:
                    seen_ids.add(pid)
                    all_people.append(p)

        # Search by system ownership
        if systems:
            for sys_name in systems:
                # Find the system component
                sys_components = self.search_components(
                    query=sys_name,
                    component_type="Application",
                    limit=5,
                )
                for comp in sys_components:
                    # Get people related to this component
                    related = self.search_people(
                        query=comp.get("name", sys_name),
                        limit=10,
                    )
                    for p in related:
                        pid = p.get("id", p.get("name", ""))
                        if pid not in seen_ids:
                            seen_ids.add(pid)
                            p["_found_via_system"] = comp.get("name", sys_name)
                            all_people.append(p)

        return all_people[:limit]

    def get_components_for_initiative(
        self,
        presentation_url: str | None = None,
        workspace_name: str | None = None,
        initiative_name: str | None = None,
    ) -> dict:
        """
        Get all architecture components associated with an initiative.

        Tries in order:
        1. If presentation_url given: fetch from the Ardoq presentation
        2. If workspace_name given: fetch workspace components
        3. If initiative_name given: search for a matching initiative component

        Returns a dict with keys: applications, people, processes, relationships
        """
        result: dict[str, list] = {
            "applications": [],
            "people": [],
            "processes": [],
            "relationships": [],
        }

        if presentation_url:
            pres = self.get_presentation(presentation_url)
            if pres:
                components = pres.get("components", [])
                for c in components:
                    ctype = (c.get("type") or "").lower()
                    if "person" in ctype or "stakeholder" in ctype:
                        result["people"].append(c)
                    elif "process" in ctype or "flow" in ctype:
                        result["processes"].append(c)
                    else:
                        result["applications"].append(c)
                result["relationships"] = pres.get("references", [])
                return result

        if initiative_name:
            comps = self.search_components(query=initiative_name, limit=50)
            for c in comps:
                ctype = (c.get("type") or "").lower()
                if "person" in ctype:
                    result["people"].append(c)
                elif "process" in ctype:
                    result["processes"].append(c)
                else:
                    result["applications"].append(c)

        return result

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "ArdoqClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


# ── Convenience function for one-off calls ────────────────────────────────────

def ardoq_find_stakeholders(
    initiative_keywords: list[str],
    systems: list[str] | None = None,
) -> list[dict]:
    """
    One-call helper. Creates a client, finds stakeholders, closes the client.

    Example:
        stakeholders = ardoq_find_stakeholders(
            initiative_keywords=["checkout", "payment", "portal"],
            systems=["Order Management", "MuleSoft"],
        )
    """
    with ArdoqClient() as client:
        return client.find_stakeholders(
            initiative_keywords=initiative_keywords,
            systems=systems,
        )
