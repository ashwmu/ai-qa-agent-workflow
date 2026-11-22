---
name: story-status
description: Summarize a Jira story's ACs and its AIO cases with status and automation status, read-only. Use to check coverage for a DEMO story.
---

Input: a Jira story key (e.g. DEMO-4). If none is given, ask for it; never guess.

1. Read the story (laptop: Jira MCP; CI: python scripts/jira.py get DEMO-X).
2. List its AIO cases (laptop: AIO MCP; CI: python scripts/aio.py cases DEMO-X).
3. Report a table: case key, title, status, automation status. Then list ACs with no case,
   and cases whose automation status looks out of date compared with the tests in tests/
   (search for their case marker).
4. Change nothing.