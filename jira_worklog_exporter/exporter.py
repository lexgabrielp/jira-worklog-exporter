from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Optional

from .client import JiraClient


@dataclass(frozen=True)
class WorklogRow:
    date: str
    ticket_link: str
    hours_logged: float
    ticket_key: str
    ticket_summary: str
    author_display_name: str
    author_account_id: str
    author_email: str


def _quote_jql_value(value: str) -> str:
    return value.replace('"', '\\"')


def _matches_user(author: Dict, user: Optional[str]) -> bool:
    if not user:
        return True
    needle = user.strip().lower()
    candidates = [
        author.get("accountId", ""),
        author.get("displayName", ""),
        author.get("emailAddress", ""),
        author.get("name", ""),  # for older Jira/DC-like payloads
        author.get("key", ""),
    ]
    return needle in [str(c).lower() for c in candidates if c]


def _format_date(iso_date: str) -> str:
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime("%b-%d-%Y")


def build_jql(date_from: str, date_to: str, user: Optional[str]) -> str:
    parts = [f'worklogDate >= "{date_from}"', f'worklogDate <= "{date_to}"']
    if user:
        # Works best with Jira accountId. Display names/emails can be blocked by privacy settings.
        parts.append(f'worklogAuthor = "{_quote_jql_value(user)}"')
    return " AND ".join(parts)


def export_worklogs(
    client: JiraClient,
    date_from: str,
    date_to: str,
    user: Optional[str],
) -> List[WorklogRow]:
    jql = build_jql(date_from, date_to, user)
    issues = client.search_issues(jql, fields=("summary",))
    rows: List[WorklogRow] = []

    for issue in issues:
        key = issue["key"]
        summary = issue.get("fields", {}).get("summary", "")
        for worklog in client.issue_worklogs(key):
            started = worklog.get("started", "")[:10]
            if not started or not (date_from <= started <= date_to):
                continue

            author = worklog.get("author", {})
            if not _matches_user(author, user):
                continue

            rows.append(WorklogRow(
                date=_format_date(started),
                ticket_link=f"{client.base_url}/browse/{key}",
                hours_logged=round(float(worklog.get("timeSpentSeconds", 0)) / 3600, 2),
                ticket_key=key,
                ticket_summary=summary,
                author_display_name=author.get("displayName", ""),
                author_account_id=author.get("accountId", ""),
                author_email=author.get("emailAddress", ""),
            ))

    rows.sort(key=lambda r: (datetime.strptime(r.date, "%b-%d-%Y"), r.ticket_key))
    return rows


def write_csv(rows: Iterable[WorklogRow], output_path: str, minimal: bool = True) -> None:
    rows = list(rows)
    if minimal:
        fields = ["date", "ticket_link", "hours_logged"]
    else:
        fields = [
            "date",
            "ticket_link",
            "hours_logged",
            "ticket_key",
            "ticket_summary",
            "author_display_name",
            "author_account_id",
            "author_email",
        ]

    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            data = row.__dict__
            writer.writerow({field: data[field] for field in fields})
