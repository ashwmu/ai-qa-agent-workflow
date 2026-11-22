---
name: triage
description: Classify failing web tests as flaky, broken locator or possible product bug, with evidence and the linked story and AIO case. Read-only. Use after a failed test run.
---

Input: the failing run (in CI, the current checkout); optionally test names.

1. Run python -m pytest tests/web -v to find the failing tests.
2. Group failures by error message. For each group, rerun one test 3 times
   (python -m pytest <test> --count=3):
   - Fails 3 of 3: deterministic; the whole group has one cause.
   - Passes at least once: possibly flaky; rerun every test in that group 3 times
     and report each test's result separately.
3. Classify each failure, using the self-heal skill's definitions:
   - Flaky: passes on some reruns without changes.
   - Broken locator: the selector matches nothing on the live site, but the feature works.
   - Possible product bug: the page behaves differently from the case's expected result.
   Confirm on saucedemo.com with Playwright.
4. For each failure, take its story and AIO case from the test's story and case markers.
   Confirm them: in CI, with python scripts/jira.py get DEMO-X and python scripts/aio.py
   cases DEMO-X (see CLAUDE.md "Jira and AIO in CI"); on the laptop, with the MCP servers.
5. Report a table with these columns, in this order: test, story, case, classification,
   evidence (error message, what the page showed), suggested next step.
   Next steps: flaky → investigate timing; broken locator → run the self-heal skill;
   product bug → confirm with the product owner, then file a Jira bug.
6. Change no code, push nothing, and don't update Jira or AIO.