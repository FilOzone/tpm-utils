# FilOz TPM Utilities

This repository contains various scripts and documentation to help [FilOz](https://www.filoz.org/) Technical Program Managers (TPMs) with weekly reporting, investigations, and other operational tasks.

## Overview

FilOz TPMs regularly need to:
- Generate reports on GitHub pull requests and development activity
- Find and analyze Filecoin Slack conversations related to specific miner IDs
- Track storage provider issues and communications
- Investigate technical problems across the Filecoin ecosystem

This repository provides tools and workflows to streamline these tasks.

## Available Tools & Documentation

### 📊 GitHub PR Report Generator
**File:** [GITHUB_PR_REPORT_GENERATOR.md](GITHUB_PR_REPORT_GENERATOR.md)

Generate comprehensive reports of GitHub pull requests across repositories, with filtering capabilities for date ranges, repositories, and specific criteria. Useful for weekly development activity summaries.

### 🔍 Slack Miner ID Search Workflow
**File:** [FINDING_MINERIDS_ON_SLACK.md](FINDING_MINERIDS_ON_SLACK.md)

Complete workflow for finding relevant Filecoin Slack messages related to specific miner IDs. Includes:
- Automated searching across Slack channels
- Filtering out automated chain messages
- Post-processing to focus on human conversations
- Clean markdown report generation

This is particularly useful for investigating storage provider issues and tracking community discussions.

### 📢 FOC-WG PR Notifier
[`foc_wg_pr_notifier.py`](foc_wg_pr_notifier.py) posts a P1 review queue to `#foc-bots` at 14:00 UTC on weekdays. It finds open PRs awaiting review or re-review and shows the project, epic, and delivery ticket behind each review request.

Add one clickable GitHub issue URL per line to the **GitHub epics** Text property in the [Notion release candidates view](https://app.notion.com/p/filecoindev/402dc41950c181318bb6dc23fa75034e?v=402dc41950c181159dce000c16b6ee8f). The pilot reads Product release milestones and skips the **Released**, **Launched**, **Cancelled**, and **Engineering complete** stages. Add delivery tickets as GitHub sub-issues of any listed epic and use GitHub’s linked PRs on those tickets. Epics, tickets, and PRs can span repositories.

The [GitHub Actions workflow](.github/workflows/foc-wg-pr-notifier.yml) uses these repository secrets:

| Secret | Required access |
| --- | --- |
| `FOC_WG_NOTION_TOKEN` | Read access to the underlying **Product & Marketing timeline** Notion database |
| `FOC_WG_NOTIFIER_PAT` | Read access to issues and pull requests in the tracked repositories |
| `SLACK_WEBHOOK_URL` | Incoming webhook for `#foc-bots`, needed for posting |

Once the Notion and GitHub secrets are set, open [FOC-WG PR Notifier](https://github.com/FilOzone/tpm-utils/actions/workflows/foc-wg-pr-notifier.yml) in Actions, click **Run workflow**, select the branch to preview, and set `dry_run` to `true`. The public Actions log shows aggregate counts of eligible PRs and diagnostic notes. A failed source read makes the run fail and prevents a Slack post.

To see the full digest and diagnostics privately, install `requirements.txt` locally, set `GITHUB_TOKEN` and `NOTION_TOKEN` in your environment, then run:

```bash
python3 foc_wg_pr_notifier.py --dry-run
```

### 📋 FOC PR report (Markdown)
**Directory:** [foc-pr-report/](foc-pr-report/)

Generates a Markdown table of PR workload on [Project 14 / View 2](https://github.com/orgs/FilOzone/projects/14/views/2): counts per GitHub user and board status (excludes Done and Todo), with deep links for each cell. Run with **`uv`**:

```bash
cd foc-pr-report && uv sync && GITHUB_TOKEN=your_token uv run foc-pr-report -o report.md
```

See [foc-pr-report/README.md](foc-pr-report/README.md).

### 🧾 FOC Problems Weekly Report
**File:** `foc_problems_report.py`

Generates a Markdown weekly activity report for [FilOzone/foc-problems](https://github.com/FilOzone/foc-problems), covering new reports, existing reports updated during the window, and open items that need attention.

```bash
GITHUB_TOKEN=$(gh auth token) python foc_problems_report.py --days 7 -o foc-problems-weekly-report.md
```

This report also runs every Tuesday morning via [`.github/workflows/foc-problems-weekly-report.yml`](.github/workflows/foc-problems-weekly-report.yml). The workflow writes the Markdown to the Actions job summary and uploads it as an artifact.

### 📤 GitHub project TSV export
**Directory:** [github-project-export/](github-project-export/)

Export board items from an organization Project (v2) to **TSV** using a **JSON** file (filter, columns, and stdout vs file path all live in the config—no duplicate CLI flags). Uses the REST list-items API with server-side `q`, shared with the FOC PR report client.

```bash
cd github-project-export && uv sync && GITHUB_TOKEN=$(gh auth token) uv run github-project-export examples/export.example1.json
```

See [github-project-export/README.md](github-project-export/README.md).

### 🎯 GitHub Milestone Manager
**Directory:** [github-milestone-creator/](github-milestone-creator/)

Tool for creating and updating GitHub milestones across multiple repositories from a JSON configuration file. Supports syncing milestones from reference repositories, automatic milestone matching, renaming, and detailed change tracking.

**Key Features:**
- Create/update milestones across multiple repos
- Sync milestones from reference repositories (source of truth)
- Automatic milestone matching by name
- Milestone renaming support
- JSON schema validation with comment support
- Dry-run mode for safe testing
- Detailed output showing previous → new values

See the [README](github-milestone-creator/README.md) for full documentation and usage instructions.

### 🤖 FilOzzy MCP Server
**Directory:** [filozzy-mcp/](filozzy-mcp/)

MCP server for managing GitHub Projects v2 boards via LLMs. Configurable via environment variables to work with any org/project. Fills the gap that GitHub's official MCP and `gh` CLI don't cover: reading and setting project-level field values (Status, Cycle Theme, Dev Days Estimate, etc.).

**Key Features:**
- Context-efficient responses (~200-300 bytes per item vs ~8KB from GitHub's MCP)
- Field name resolution (`"Status"` → `"Done"`, no raw IDs needed)
- Comprehensive filter syntax reference in tool descriptions
- Audit logging with old/new values
- Configurable for any GitHub Projects v2 board

See [filozzy-mcp/README.md](filozzy-mcp/README.md).

### 📦 GitHub Projects v2 Client Library
**Directory:** [github-projects-client/](github-projects-client/)

Reusable Python client for GitHub Projects v2 boards. Context-efficient (~200-300 bytes per item vs ~8KB from GitHub's API). Used by `filozzy-mcp`, `foc-pr-report`, and `github-project-export`.

See [github-projects-client/README.md](github-projects-client/README.md).

### 🚀 Network Upgrade Coordination Doc Tools
**Directory:** [network-upgrades/](network-upgrades/)

`uv` script that lets agents read and update tasks in the Filecoin network upgrade coordination Google Doc (one heading per task) via `gog`: list and show tasks, change status, set or append field values, and assign testers, with emoji-safe index math and revision-guarded writes.

See [network-upgrades/README.md](network-upgrades/README.md).

### 🗓️ Weekly Engineering Sync
**Directory:** [weekly-engineering-sync/](weekly-engineering-sync/)

Tooling for the FOC weekly engineering sync doc. First tool: a doc-bound Apps Script that adds a "🗄️ FOC → Prepare for next meeting" menu, which turns a duplicated Meeting tab into next meeting's blank agenda with a live checklist of what it did.

See [weekly-engineering-sync/README.md](weekly-engineering-sync/README.md).

## Running Tests

Run all package tests from the repo root:

```bash
./scripts/test-all.sh
```

This runs integration tests across `github-projects-client`, `filozzy-mcp`, and `foc-pr-report`, reporting a unified pass/fail summary. Requires `GITHUB_TOKEN` (auto-detected from `gh auth token`).

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/FilOzone/tpm-utils.git
   cd tpm-utils
   ```

2. **Enable the pre-commit lint hook** (runs the same `ruff` checks as CI).
   Requires [`uv`](https://docs.astral.sh/uv/getting-started/installation/) (provides `uvx`).
   ```bash
   git config core.hooksPath .githooks
   ```

3. **Review the documentation** for the specific tool you need
4. **Set up any required dependencies** (Python 3, jq, etc.)
5. **Follow the workflow steps** outlined in each documentation file

## Contributing

If you have additional tools or improvements to existing workflows:
1. Fork the repository
2. Create a feature branch
3. Add your tools with appropriate documentation
4. Submit a pull request

## Support

For questions or issues with these tools, please open an issue in this repository or reach out to the FilOz team.

---

*Part of the [FilOz](https://www.filoz.org/) Technical Program Management toolkit*
