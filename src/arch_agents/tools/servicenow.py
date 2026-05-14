"""
servicenow.py — ServiceNow MCP client for the arch-agents pipeline.

Serves two purposes:
  1. Intake  — create qualification tasks, update records with routing outcomes,
               receive demand submissions from ServiceNow Ideas/Demands
  2. Actuals — query historical project effort data to anchor Phase 0 sizing

Credentials loaded from .env.local:
  SERVICENOW_INSTANCE_URL  e.g. https://sertasimmons.service-now.com
  SERVICENOW_API_TOKEN     or use SERVICENOW_CLIENT_ID + SERVICENOW_CLIENT_SECRET for OAuth

Usage:
    from arch_agents.tools.servicenow import ServiceNowClient

    client = ServiceNowClient()

    # Query project actuals for sizing
    actuals = client.query_project_actuals(
        demand_type="enhance-existing",
        affected_systems=["MuleSoft", "OHM"],
        max_results=10,
    )

    # Create qualification task on originating SN record
    task = client.create_qualification_task(
        parent_record_id="INC0001234",
        questions=["What is the cost of inaction?", "Who owns the benefit post-go-live?"],
    )

    # Update SN record with routing outcome
    client.update_record(
        record_id="INC0001234",
        fields={
            "work_notes": "Demand assessed: Band B (score 3.65). Earliest Phase 1 start: June 2026.",
            "state": "3",  # In Progress
        }
    )
"""

from __future__ import annotations

import json
import os
import pathlib
from typing import Any

import httpx


def _load_env() -> dict[str, str]:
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
    for key in ["SERVICENOW_INSTANCE_URL", "SERVICENOW_API_TOKEN",
                "SERVICENOW_CLIENT_ID", "SERVICENOW_CLIENT_SECRET"]:
        if os.environ.get(key):
            env[key] = os.environ[key]
    return env


_ENV = _load_env()
SN_INSTANCE_URL: str = _ENV.get("SERVICENOW_INSTANCE_URL", "")
SN_API_TOKEN:    str = _ENV.get("SERVICENOW_API_TOKEN", "")


class ServiceNowError(Exception):
    pass


class ServiceNowClient:
    """
    Client for ServiceNow REST API and MCP integration.

    Authentication: Bearer token (SERVICENOW_API_TOKEN) or OAuth2
    client credentials (SERVICENOW_CLIENT_ID + SERVICENOW_CLIENT_SECRET).
    """

    def __init__(
        self,
        instance_url: str | None = None,
        api_token: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.instance_url = (instance_url or SN_INSTANCE_URL).rstrip("/")
        self.api_token = api_token or SN_API_TOKEN

        if not self.instance_url:
            raise ServiceNowError(
                "SERVICENOW_INSTANCE_URL not set. Add to .env.local:\n"
                "  SERVICENOW_INSTANCE_URL=https://sertasimmons.service-now.com"
            )
        if not self.api_token:
            raise ServiceNowError(
                "SERVICENOW_API_TOKEN not set. Add to .env.local:\n"
                "  SERVICENOW_API_TOKEN=your-token-here"
            )

        self._http = httpx.Client(
            base_url=self.instance_url,
            headers={
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

    def _get(self, path: str, params: dict | None = None) -> Any:
        try:
            resp = self._http.get(path, params=params)
            resp.raise_for_status()
            return resp.json().get("result", resp.json())
        except httpx.HTTPStatusError as exc:
            raise ServiceNowError(f"SN HTTP {exc.response.status_code}: {exc.response.text[:400]}") from exc
        except httpx.RequestError as exc:
            raise ServiceNowError(f"SN connection error: {exc}") from exc

    def _post(self, path: str, body: dict) -> Any:
        try:
            resp = self._http.post(path, json=body)
            resp.raise_for_status()
            return resp.json().get("result", resp.json())
        except httpx.HTTPStatusError as exc:
            raise ServiceNowError(f"SN HTTP {exc.response.status_code}: {exc.response.text[:400]}") from exc
        except httpx.RequestError as exc:
            raise ServiceNowError(f"SN connection error: {exc}") from exc

    def _patch(self, path: str, body: dict) -> Any:
        try:
            resp = self._http.patch(path, json=body)
            resp.raise_for_status()
            return resp.json().get("result", resp.json())
        except httpx.HTTPStatusError as exc:
            raise ServiceNowError(f"SN HTTP {exc.response.status_code}: {exc.response.text[:400]}") from exc

    # ── Actuals queries ───────────────────────────────────────────────────

    def query_project_actuals(
        self,
        demand_type: str | None = None,
        affected_systems: list[str] | None = None,
        max_results: int = 10,
    ) -> list[dict]:
        """
        Query completed project records from ServiceNow for effort sizing.

        Returns projects with fields: sys_id, short_description, actual_hours,
        phase_breakdown (if available), demand_type, affected_systems, completed_at.
        """
        query_parts = ["active=false", "state=3"]  # Closed/complete
        if demand_type:
            query_parts.append(f"u_demand_type={demand_type}")

        params = {
            "sysparm_query": "^".join(query_parts),
            "sysparm_fields": "sys_id,short_description,u_actual_hours,u_demand_type,u_affected_systems,closed_at,u_phase_breakdown",
            "sysparm_limit": max_results,
        }

        results = self._get("/api/now/table/pm_project", params=params)
        if not isinstance(results, list):
            return []

        # Filter by affected_systems overlap if provided
        if affected_systems:
            filtered = []
            for r in results:
                sys_field = r.get("u_affected_systems", "")
                if any(s.lower() in sys_field.lower() for s in affected_systems):
                    filtered.append(r)
            return filtered if filtered else results  # Fall back to unfiltered if no matches

        return results

    # ── Intake operations ─────────────────────────────────────────────────

    def create_qualification_task(
        self,
        parent_record_id: str,
        parent_table: str = "u_demand",
        questions: list[str] | None = None,
        deadline_hours: int = 72,
    ) -> dict:
        """
        Create a qualification Task on a ServiceNow record.
        The task is assigned back to the submitter with the qualification questions.
        """
        description = "Please answer the following questions to help us assess your demand:\n\n"
        if questions:
            description += "\n".join(f"{i+1}. {q}" for i, q in enumerate(questions))
        else:
            description += (
                "1. What specifically needs to happen, and what is the measurable outcome you expect?\n"
                "2. What is the cost of inaction if SSB does not act on this?\n"
                "3. Which SSB systems or business processes are involved?\n"
                "4. Are there regulatory, legal, or contractual drivers behind this request?\n"
                "5. Is there a confirmed budget or funding source?\n"
                "6. Who is accountable for delivering the stated benefit after go-live?\n"
                "7. What is the most likely reason this initiative would fail?"
            )

        body = {
            "short_description": "Demand qualification — please respond",
            "description": description,
            "parent": parent_record_id,
            "parent_table": parent_table,
            "type": "Qualification",
            "due_date": f"javascript:gs.hoursAgoStart(-{deadline_hours})",
        }
        return self._post("/api/now/table/task", body)

    def update_record(
        self,
        record_id: str,
        table: str = "u_demand",
        fields: dict | None = None,
    ) -> dict:
        """Update a ServiceNow record — used for routing outcome and submitter message."""
        return self._patch(f"/api/now/table/{table}/{record_id}", fields or {})

    def get_record(self, record_id: str, table: str = "u_demand") -> dict | None:
        """Fetch a single ServiceNow record."""
        try:
            return self._get(f"/api/now/table/{table}/{record_id}")
        except ServiceNowError:
            return None

    def get_demand_submissions(
        self,
        since_hours: int = 24,
        state: str | None = None,
    ) -> list[dict]:
        """
        Poll for new demand/idea submissions from ServiceNow.
        Used for automation — polls for records created in the last N hours.
        """
        query_parts = [f"sys_created_onONLast {since_hours} hours@javascript:gs.hoursAgoStart({since_hours})@javascript:gs.hoursAgoEnd(0)"]
        if state:
            query_parts.append(f"state={state}")

        params = {
            "sysparm_query": "^".join(query_parts),
            "sysparm_fields": "sys_id,short_description,description,u_business_problem,u_desired_outcome,u_affected_systems,u_estimated_hours,u_urgency,caller_id,sys_created_on",
            "sysparm_limit": 50,
            "sysparm_order_by": "sys_created_on",
        }
        result = self._get("/api/now/table/u_demand", params=params)
        return result if isinstance(result, list) else []

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "ServiceNowClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
