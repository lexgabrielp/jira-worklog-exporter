from __future__ import annotations

import argparse
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from .client import JiraClient, JiraConfig
from .exporter import export_worklogs, write_csv

# Create exports folder if it doesn't exist
Path("exports").mkdir(exist_ok=True)

def _valid_date(value: str) -> str:
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use YYYY-MM-DD, e.g. 2026-06-01") from exc
    return value

default_filename = (
    f"exports/jira_worklogs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
)

def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Export Jira worklogs to a timesheet-friendly CSV.")
    parser.add_argument("--date", type=_valid_date, help="Single worklog date, format YYYY-MM-DD")
    parser.add_argument("--from", dest="date_from", type=_valid_date, help="Start date, format YYYY-MM-DD")
    parser.add_argument("--to", dest="date_to", type=_valid_date, help="End date, format YYYY-MM-DD")
    parser.add_argument("--user", help="Jira accountId, display name, or email. AccountId is most reliable.")
    parser.add_argument("--out", default=default_filename)
    parser.add_argument("--full", action="store_true", help="Include ticket key, summary, and author columns")
    args = parser.parse_args()

    if args.date:
        date_from = date_to = args.date
    elif args.date_from and args.date_to:
        date_from, date_to = args.date_from, args.date_to
    else:
        parser.error("Provide either --date or both --from and --to")

    config = JiraConfig(
        base_url=os.environ.get("JIRA_URL", ""),
        email=os.environ.get("JIRA_EMAIL", ""),
        api_token=os.environ.get("JIRA_API_TOKEN", ""),
    )

    missing = [name for name, value in {
        "JIRA_URL": config.base_url,
        "JIRA_EMAIL": config.email,
        "JIRA_API_TOKEN": config.api_token,
    }.items() if not value]
    if missing:
        parser.error(f"Missing environment variables: {', '.join(missing)}")

    client = JiraClient(config)
    rows = export_worklogs(client, date_from=date_from, date_to=date_to, user=args.user)
    write_csv(rows, args.out, minimal=not args.full)
    print(f"Exported {len(rows)} row(s) to {args.out}")


if __name__ == "__main__":
    main()
