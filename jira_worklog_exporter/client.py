from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional

import requests
from requests.auth import HTTPBasicAuth


class JiraError(RuntimeError):
    pass


@dataclass(frozen=True)
class JiraConfig:
    base_url: str
    email: str
    api_token: str

    def normalized_base_url(self) -> str:
        return self.base_url.rstrip("/")


class JiraClient:
    def __init__(self, config: JiraConfig, timeout: int = 30) -> None:
        self.config = config
        self.timeout = timeout
        self.session = requests.Session()
        self.session.auth = HTTPBasicAuth(config.email, config.api_token)
        self.session.headers.update({"Accept": "application/json"})

    @property
    def base_url(self) -> str:
        return self.config.normalized_base_url()

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        response = self.session.get(url, params=params, timeout=self.timeout)
        if response.status_code >= 400:
            raise JiraError(f"Jira API error {response.status_code}: {response.text}")
        return response.json()

    def search_issues(self, jql: str, fields: Iterable[str] = ("summary",), max_results: int = 100) -> List[Dict[str, Any]]:
        """Search issues with JQL.

        Uses the currently documented enhanced JQL endpoint first, then falls back
        to the older search endpoint for Jira sites that have not enabled it.
        """
        all_issues: List[Dict[str, Any]] = []
        next_page_token: Optional[str] = None
        fields_param = ",".join(fields)

        # Enhanced search uses nextPageToken instead of startAt.
        while True:
            params: Dict[str, Any] = {"jql": jql, "fields": fields_param, "maxResults": max_results}
            if next_page_token:
                params["nextPageToken"] = next_page_token
            try:
                data = self.get("/rest/api/3/search/jql", params=params)
            except JiraError:
                return self._search_issues_legacy(jql, fields_param, max_results)

            issues = data.get("issues", [])
            all_issues.extend(issues)
            next_page_token = data.get("nextPageToken")
            if not next_page_token or data.get("isLast", False):
                break

        return all_issues

    def _search_issues_legacy(self, jql: str, fields_param: str, max_results: int) -> List[Dict[str, Any]]:
        all_issues: List[Dict[str, Any]] = []
        start_at = 0
        while True:
            data = self.get("/rest/api/3/search", params={
                "jql": jql,
                "fields": fields_param,
                "startAt": start_at,
                "maxResults": max_results,
            })
            issues = data.get("issues", [])
            all_issues.extend(issues)
            start_at += len(issues)
            if start_at >= data.get("total", 0) or not issues:
                break
        return all_issues

    def issue_worklogs(self, issue_key: str, max_results: int = 100) -> List[Dict[str, Any]]:
        worklogs: List[Dict[str, Any]] = []
        start_at = 0
        while True:
            data = self.get(f"/rest/api/3/issue/{issue_key}/worklog", params={
                "startAt": start_at,
                "maxResults": max_results,
            })
            batch = data.get("worklogs", [])
            worklogs.extend(batch)
            start_at += len(batch)
            if start_at >= data.get("total", 0) or not batch:
                break
        return worklogs
