---
name: generate-web-tests
description: Automate a DEMO story's Published AIO test cases as Playwright Pytest tests, run them, and open a pull request. Use after cases are published in AIO.
---

Input: a Jira story key in space DEMO (e.g. DEMO-5). If none is given, ask for it; never guess.

In CI, read Jira and AIO with the scripts listed in CLAUDE.md ("Jira and AIO in CI").

1. Fetch the story's AIO cases fresh (don't rely on earlier results).
   - Automate only cases with status "Published" AND automation status "To Be Automated".
   - If a Published case has an empty or other automation status, list it in the report and skip it.
   - Skip cases already automated (search tests/ for their case marker).
   - Stop if none qualify.
2. Create a branch: qa-test/DEMO-X-<short-name>.
3. Use the Playwright MCP server to confirm real selectors on saucedemo.com.
   - Add new selectors to framework/locators/.
   - Add new actions (with docstrings) to framework/pages/. Page objects never assert.
4. Write tests in tests/web/<feature>/ following CLAUDE.md:
   - File: add to the existing file for that feature if there is one; otherwise create one
     with a unique file name. If the story isn't in the file docstring's
     "Jira stories covered:" list, add it.
   - Existing tests: update them in place when a story changes behavior they already
     cover; never duplicate them.
   - One test per AIO case, tagged @pytest.mark.story("DEMO-X") and
     @pytest.mark.case("<AIO key>").
   - Docstring: format "DEMO-X AC n: ..." or "DEMO-X S-n: ..." with the real numbers
     (e.g. "DEMO-4 AC 2: ...").
   - Assertions: one per expected-result bullet of the step that is the point of the test,
     in AIO order, each with that bullet quoted in a comment above it (format and
     which steps to assert: CLAUDE.md, "Rules for tests"). Don't add assertions the case
     doesn't list; if one seems needed, list it in the PR as a suggested change to the case.
   - When you edit an existing test, add any missing assertion comments.
5. Run: python -m pytest --story DEMO-X --count=3 -v.
   - All must pass 3 times.
   - If one fails, fix the test or report a possible bug; never weaken an assertion.
6. Commit, push the branch, and open a pull request titled "DEMO-X: <summary>".
   Use .github/pull_request_template.md as the body and fill in every section:
   - AIO cases automated
   - Cases skipped, with the reason
   - Cases not automated, with the reason
   - Suggested changes to cases, if any
   Tick only the checklist items you actually checked; leave the rest for the reviewer.
7. Comment the pull request link on the Jira story, ending with
   "Posted by the AI test-case agent."
   - Don't change the story or AIO cases.
   - Stop; do not merge.