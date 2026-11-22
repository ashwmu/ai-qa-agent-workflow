---
name: story-status
description: Summarize a Jira story's ACs and its AIO cases with status and automation status, read-only. Use to check coverage for a DEMO story.
---

Input: a Jira story key (e.g. DEMO-4). If none is given, ask for it; never guess.

1. Read the story (laptop: Jira MCP; CI: python scripts/jira.py get DEMO-X).
2. List its AIO cases (laptop: AIO MCP; CI: python scripts/aio.py cases DEMO-X).
3. Report a table with these columns, in this order: case key, title, status,
   automation status, test in tests/ (yes/no, found by its case marker).
   Then:
   - ACs with no case: match cases to ACs by "DEMO-X AC n" at the start of the case title.
   - QA suggestions: list S-n cases ("DEMO-X S-n" in the title) separately; they don't
     count as AC coverage.
   - Out-of-date automation status: cases whose status doesn't match the tests
     (e.g. "To Be Automated" but a test exists).
4. Change nothing.