# Jira Worklog Exporter

Export Jira worklogs into a timesheet-friendly CSV with:

```csv
date,ticket_link,hours_logged
Jan-01-2000,https://your-company.atlassian.net/browse/ABC-123,2.5
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
JIRA_URL=https://your-company.atlassian.net
JIRA_EMAIL=you@example.com
JIRA_API_TOKEN=your_api_token
```

Create an Atlassian API token from your Atlassian account security settings.

## Usage

Export one day:

```bash
python jira_worklogs.py --date 2026-06-01 --user you@example.com
```

Export a date range:

```bash
python jira_worklogs.py --from 2026-06-01 --to 2026-06-15 --user you@example.com
```

Choose output filename:

```bash
python jira_worklogs.py --date 2026-06-01 --user you@example.com --out june-01.csv
```

Include extra columns for checking/debugging:

```bash
python jira_worklogs.py --date 2026-06-01 --user you@example.com --full
```

## User matching notes

Jira Cloud may hide user email addresses depending on privacy settings. For exporting other people’s logs, the most reliable input is their Jira `accountId`:

```bash
python jira_worklogs.py --date 2026-06-01 --user 712020:abc123-example-account-id
```

Display name or email may work if your Jira instance exposes them.

## Output columns

Default CSV:

- `date`
- `ticket_link`
- `hours_logged`

With `--full`:

- `date`
- `ticket_link`
- `hours_logged`
- `ticket_key`
- `ticket_summary`
- `author_display_name`
- `author_account_id`
- `author_email`

## How it works

The script searches issues using JQL filters for `worklogDate` and optionally `worklogAuthor`, then fetches each issue’s worklogs and filters them again locally by date and author. This second filter avoids false matches when an issue has multiple people logging work across multiple dates.
