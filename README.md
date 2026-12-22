# ai-qa-agent-workflow

An AI agent that turns Jira stories into reviewed test cases in AIO Tests and Playwright tests,
with human review at every step and CI guardrails. Demo system under test:
https://www.saucedemo.com (a public demo store).

The goal is not "AI writes all the tests." It's an agent the team can trust: it drafts, a person
approves, and enforced limits stop it from doing anything a reviewer wouldn't see.

## How it works

1. **Jira** holds the stories and acceptance criteria (space `DEMO`).
2. **The agent** (Claude Code) reads a story and drafts test cases in **AIO Tests** with status
   "AI Draft", plus suggested scenarios the story missed (tagged `qa-suggested`).
3. **A person** reviews the cases in AIO and sets each to Published or Deprecated.
4. **The agent** automates only Published cases as Playwright + Pytest tests, on a
   `qa-test/DEMO-X-...` branch, and opens a pull request.
5. **CI** (GitHub Actions) runs the tests and guardrail checks. A person reviews and merges.
6. **Nightly**, the full suite runs. If tests fail, the triage skill classifies each failure
   as flaky, a broken locator, or a possible product bug, with evidence and the linked story.

## Stack

- Python, Pytest, pytest-playwright (sync API), pytest-repeat
- Claude Code with three MCP servers: Atlassian (Jira), AIO Tests, Playwright
- AIO Tests for test cases, Jira for stories, GitHub Actions for CI

## Agent skills

| Skill | What it does | Where it runs |
| --- | --- | --- |
| `generate-test-cases` | Reads a Jira story and drafts AIO cases (AI Draft), then stops for review | Laptop only |
| `generate-web-tests` | Automates Published AIO cases as Playwright tests, runs them 3 times, opens a PR | Laptop or GitHub |
| `self-heal` | Diagnoses a failing test and fixes it only if the cause is a broken locator | Laptop or GitHub |
| `triage` | Classifies failing tests as flaky, broken locator, or possible product bug, with evidence (read-only) | Nightly CI or laptop |
| `story-status` | Summarizes a story's ACs and its AIO cases with status and automation status (read-only) | Laptop or GitHub |

## Repo layout

```text
framework/locators/      selectors, one file per screen
framework/pages/         page objects (actions only, no assertions)
framework/data/          test users and data
tests/web/               tests grouped by feature
conftest.py              adds the --story option
CLAUDE.md                agent instructions and rules
.mcp.json                MCP servers the project uses
.claude/settings.json    agent permissions (allow / ask / deny)
.claude/skills/          the five agent skills above
.github/workflows/       web tests, nightly run with triage, @claude on issues and PRs
scripts/                 Jira and AIO scripts for CI, where MCP sign-in isn't available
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

On the laptop, in Claude Code:

```text
/generate-test-cases DEMO-5    # drafts AIO cases (AI Draft) and stops for review
/generate-web-tests DEMO-5     # automates Published cases and opens a pull request
```

On GitHub, comment on an issue or pull request (write access required):

```text
@claude Use the self-heal skill on this PR.
@claude Use the story-status skill for DEMO-4.
@claude Use the triage skill.
```

## Guardrails

1. **`CLAUDE.md`:** how the agent works and why. Every test asserts a real outcome, each
   assertion maps to an expected result in the approved AIO case, and the agent never weakens,
   deletes, or skips assertions to make a test pass.
2. **`.claude/settings.json`:** enforced tool limits. Reads and AIO drafts are allowed. Jira
   edits and status changes, AIO updates, pushes to `main`, merges, and force-pushes are denied.
3. **Self-healing is limited to locators,** never assertions or test steps, so a fix can't
   change what a test checks.
4. **Account permissions:** the agent uses its own QA Agent account with Jira User access only.
5. **GitHub branch protection:** `main` requires a pull request and passing checks.
6. **Human review:** a person publishes AIO cases and merges every pull request.

## Accounts and access

The agent uses its own Atlassian account, **QA Agent** (Jira User role only), for both
Jira and AIO. Comments, cases, and other actions appear under that name.

| MCP server | Signed in as | Where to check or revoke |
| --- | --- | --- |
| atlassian | QA Agent | QA Agent's Atlassian account: Connected apps |
| aio | QA Agent (sign-in lasts about 30 days) | AIO Tests → My settings → MCP authorizations |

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
| Published | Approved and ready to automate | People |
| Deprecated | Rejected or retired | People |

## Design decisions

- **The agent drafts, people approve.** Test cases start as "AI Draft" and are automated only
  after a person publishes them, so nothing reaches the suite without review.
- **Suggestions are labeled, not mixed in.** Scenarios the story missed are drafted as
  `S-n` suggestions tagged `qa-suggested`, never presented as acceptance criteria.
- **Assertions trace to approved cases.** Each `expect(...)` quotes the AIO expected result it
  checks, so reviewers can see exactly what a test verifies.
- **CI uses scripts, not MCP.** MCP servers can't sign in from GitHub Actions, so CI reads Jira
  and AIO through small scripts with read access and limited comments.
