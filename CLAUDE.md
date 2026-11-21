# ai-agent-qa-demo

Playwright + Pytest tests for https://www.saucedemo.com, generated from Jira stories in space DEMO
(site: test-qa-demo.atlassian.net).

## Layout
- framework/locators/  one file per screen; ALL selectors live here
- framework/pages/     page objects (one class per screen); actions only, no assertions
- framework/data/      test users and data
- tests/web/           tests only; one file per feature
- test-cases/          markdown test cases, one file per Jira story (DEMO-X.md)
- conftest.py          repo root; adds the --story option

## How to run
- All tests: python -m pytest -v
- One story: python -m pytest --story DEMO-X -v
- One file: python -m pytest tests/web/test_login.py -v
- Flaky check: python -m pytest --count=3 -v

## Rules for tests
- Use page objects; never put selectors or page.locator/fill/click in tests.
- Add new selectors to framework/locators/; prefer [data-test='...'] attributes.
- In page objects, create Locators in __init__, then call .fill()/.click() on them.
- Every test asserts a real outcome (URL, title, text, badge count, error message), not just "no error".
- Tag each test with its story: @pytest.mark.story("DEMO-X").
- Every test file starts with a docstring naming the Jira story and the acceptance
  criteria (ACs) it covers, numbered as in the story's "Acceptance criteria" list.
  List uncovered ACs too.
- Every test has a docstring starting with its AC number, e.g. "AC 2: ...".
  See tests/web/test_login.py for the format.
- Use Arrange / Act / Assert comments.
- Cover each acceptance criterion: positive path, negative path, one edge case.
- Reuse existing page objects, methods and test users before adding new ones.
- Add docstrings to new page objects and methods.

## Jira rules
- Read stories and add comments only.
- Never edit summaries, descriptions or acceptance criteria.
- Never change status, assignee or priority; never delete.

## Never
- Weaken, delete or skip existing assertions to make a test pass.
- Push to main, merge, or force-push. Always work on a branch and open a pull request.
- Commit secrets, .env, .playwright-mcp/ or other temporary files.

## When unsure
Stop and ask instead of guessing.