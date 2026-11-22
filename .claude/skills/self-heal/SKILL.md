---
name: self-heal
description: Diagnose a failing web test and fix it only if the cause is a broken locator. Use when a web-tests check fails on a PR.
---

Input: the failing pull request (in CI, the PR this comment is on).

1. Find the failing tests and their errors (CI logs, or run python -m pytest tests/web -v).
2. For each failure, decide the cause:
   - Broken locator: the selector matches nothing on the live site, but the feature works.
   - Product bug: the page behaves differently from the test's expected result.
   - Flaky: it passes on rerun without changes.
3. Confirm on the live site (saucedemo.com) with Playwright: what the real selector is, and
   that the expected text or behavior is still there.
4. Broken locator only: fix it in framework/locators/ and nothing else. Never change tests,
   page objects' logic or assertions.
5. Run the affected tests 3 times: python -m pytest <tests> --count=3. All must pass.
6. Push the fix:
   - If the PR's branch starts with qa-test/, push to that branch.
   - Otherwise, never push to it: push the fix to a new qa-test/ci-... branch and open a
     pull request into the PR's branch, so its author can review and merge it.
7. Product bug or flaky: change nothing. Explain the cause with evidence (error message,
   what the page showed) and suggest the next step.
8. Report: cause, evidence, files changed (should be framework/locators/ only), test runs.