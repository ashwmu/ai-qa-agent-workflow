---
name: generate-web-tests
description: Automate a DEMO story's Published AIO test cases as Playwright Pytest tests, run them, and open a pull request. Use after cases are published in AIO.
---

Input: a Jira story key in space DEMO (e.g. DEMO-5). If none is given, ask for it; never guess.

1. Fetch the story's AIO cases fresh (don't rely on earlier results). Automate only cases
   with status "Published" AND Automation status "To Be Automated". If a Published case has
   an empty or other automation status, list it in the report and skip it. Stop if none qualify.
   Skip cases already automated (search tests/ for their case marker).
2. Create a branch: qa-test/DEMO-X-<short-name>.
3. Use the Playwright MCP server to confirm real selectors on saucedemo.com. Add new
   selectors to framework/locators/ and new actions (with docstrings) to framework/pages/.
4. Write tests in tests/web/ following CLAUDE.md: one test per AIO case, tagged
   @pytest.mark.story("DEMO-X") and @pytest.mark.case("<AIO key>"); test docstrings
   start with "AC n:" or "S-n:"; the file docstring lists every AC as covered or not
   covered yet.
5. Run: python -m pytest --story DEMO-X --count=3 -v. All must pass 3 times. If one
   fails, fix the test or report a possible bug; never weaken an assertion.
6. Commit, push the branch, and open a pull request titled "DEMO-X: <summary>" listing
   the AIO cases automated, any skipped (with the reason), and any not automated (with the reason).
7. Comment the pull request link on the Jira story, ending with "Posted by the AI
   test-case agent." Don't change the story or AIO cases. Stop; do not merge.