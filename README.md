# Jira Worklog Exporter

Automate Jira timesheet reporting by exporting worklogs into CSV files grouped by date, ticket, and hours logged.

## Features

* Export worklogs for a specific date
* Export worklogs for a date range
* Filter by Jira user
* Generate timesheet-friendly CSV reports
* Supports Jira Cloud
* Available as a standalone Windows executable

## Example Output

```csv
date,ticket_link,hours_logged
Jan-01-2000,https://your-company.atlassian.net/browse/ABC-123,2.5
```

---

## Quick Start (Windows EXE)

1. Download the latest release from the Releases page.
2. Extract the ZIP file.
3. Copy `.env.example` to `.env`.
4. Update your Jira credentials:

```env
JIRA_URL=https://your-company.atlassian.net
JIRA_EMAIL=you@example.com
JIRA_API_TOKEN=your_api_token
```

5. Open Command Prompt or PowerShell in the application folder.

Export one day:

```cmd
jira_worklogs.exe --date 2026-06-01 --user you@example.com
```

Export a date range:

```cmd
jira_worklogs.exe --from 2026-06-01 --to 2026-06-15 --user you@example.com
```

Generated CSV files are automatically saved to the `exports` folder.

---

## Development Setup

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

---

## Usage (Python)

Export one day:

```bash
python jira_worklogs.py --date 2026-06-01 --user you@example.com
```

Export a date range:

```bash
python jira_worklogs.py --from 2026-06-01 --to 2026-06-15 --user you@example.com
```

Specify an output filename:

```bash
python jira_worklogs.py --date 2026-06-01 --user you@example.com --out june-01.csv
```

Include additional columns for auditing/debugging:

```bash
python jira_worklogs.py --date 2026-06-01 --user you@example.com --full
```

---

## User Matching Notes

Jira Cloud may hide email addresses depending on privacy settings and permissions.

For exporting another user's worklogs, the most reliable identifier is the Jira `accountId`:

```bash
python jira_worklogs.py --date 2026-06-01 --user 712020:abc123-example-account-id
```

Display names and email addresses may work if your Jira instance exposes them.

---

## Output Columns

### Default CSV

* `date`
* `ticket_link`
* `hours_logged`

### With `--full`

* `date`
* `ticket_link`
* `hours_logged`
* `ticket_key`
* `ticket_summary`
* `author_display_name`
* `author_account_id`
* `author_email`

---

## How It Works

The exporter uses Jira's REST API to:

1. Search for issues containing worklogs within the requested date range.
2. Retrieve worklog entries for matching issues.
3. Filter results by date and user.
4. Generate a CSV report suitable for timesheet submission.

This secondary filtering step ensures accurate results when multiple users log time against the same Jira issue.

---

## Author

Lex Gabriel Pineda

GitHub: https://github.com/lexgabrielp
