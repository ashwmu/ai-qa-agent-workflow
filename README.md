# ai-agent-qa-demo

An AI agent that turns Jira stories into reviewed test cases in AIO Tests and Playwright tests,
with human review and CI guardrails. Demo on https://www.saucedemo.com.

## How it works

1. **Jira** holds the stories and acceptance criteria (space `DEMO`).
2. **The agent** (Claude Code) reads a story and drafts test cases in **AIO Tests** with status
   "AI Draft", plus suggested scenarios the story missed (tagged `qa-suggested`).
3. **A person** reviews the cases in AIO and sets each to Published or Deprecated.
4. **The agent** automates only Published cases as Playwright + Pytest tests, on a
   `qa-test/DEMO-X-...` branch, and opens a pull request.
5. **CI** (GitHub Actions, no AI) runs the tests and guardrail checks; a person reviews and merges.

## Stack

- Python, Pytest, pytest-playwright (sync API), pytest-repeat
- Claude Code with three MCP servers: Atlassian (Jira), AIO Tests, Playwright
- AIO Tests for test cases; Jira for stories; GitHub Actions for CI

## Repo layout

```text
framework/locators/   selectors, one file per screen
framework/pages/      page objects (actions only, no assertions)
framework/data/       test users and data
tests/web/            tests only, one file per feature
conftest.py           adds the --story option
CLAUDE.md             agent instructions and rules
.mcp.json             MCP servers the project uses
.claude/settings.json agent permissions (allow / ask / deny)
.claude/skills/       generate-test-cases, generate-web-tests
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### AIO MCP server URL

Set `AIO_MCP_URL` to your AIO MCP server URL
(AIO Tests → My settings → MCP authorizations → MCP server URL):

```bash
echo 'export AIO_MCP_URL="<your AIO MCP server URL>"' >> ~/.zshrc
source ~/.zshrc
```

Start `claude` from a terminal where the variable is set.

### Connect the MCP servers

1. Run `claude` in the repo and approve the project's MCP servers.
2. `/mcp` → **atlassian** → Authenticate, then the same for **aio**. Sign in as the
   **QA Agent** account (see below), not your own.

## Running tests

```bash
python -m pytest -v                          # all tests
python -m pytest --story DEMO-4 -v           # one Jira story
python -m pytest --story DEMO-4 --count=3 -v # flaky check
python -m pytest -v --headed --slowmo 500    # watch the browser
```

## Using the agent

```text
/generate-test-cases DEMO-5    # drafts AIO cases (AI Draft) and stops for review
/generate-web-tests DEMO-5     # automates Published cases and opens a pull request
```

## Guardrails

1. `CLAUDE.md`: how the agent works, and why.
2. `.claude/settings.json`: enforced tool limits. Reads and AIO drafts allowed; Jira comments
   ask first; Jira edits and status changes, AIO updates, catch-all writes, pushes to `main`,
   merges and force-pushes denied.
3. Account permissions: the agent uses its own QA Agent account with Jira User access only.
4. GitHub branch protection: `main` requires a pull request and passing checks.
5. Human review: a person publishes AIO cases and merges pull requests.

## Accounts and access

The agent uses its own Atlassian account, **QA Agent** (Jira User role only), for both
Jira and AIO. Comments, cases and other actions appear under that name.

| MCP server | Signed in as | Expires | Where to check or revoke |
| --- | --- | --- | --- |
| atlassian | QA Agent | Varies (Atlassian sets it) | QA Agent's Atlassian account: Connected apps |
| aio | QA Agent | 30 days (next: Dec 20, 2026) | AIO Tests → My settings → MCP authorizations |

**Re-authenticate when a sign-in expires** (or if MCP calls fail with an auth error):
1. In Claude Code: `/mcp` → select the server → Clear authentication → Authenticate.
2. Open the sign-in link in a browser window signed in as **QA Agent** (incognito or a
   separate profile), not your own account.
3. Approve, then check: "Using the atlassian MCP server, who am I signed in as?"

## AIO case statuses

| Status | Meaning | Set by |
| --- | --- | --- |
| Draft | A person's private work in progress (owner only) | People |
| AI Draft | Created by the agent, waiting for review (visible to all, not runnable) | Agent, at creation |
| Under Review | Being reviewed | People |
| Published | Approved; ready to automate | People |
| Deprecated | Rejected or retired | People |

## Results

| Story | Cases drafted | Kept | Changed | Deprecated | Suggestions | Tests generated | Review minutes | Cost ($) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEMO-5 | 4 | | | | 2 | | | |

## Lessons

- (add after each run)