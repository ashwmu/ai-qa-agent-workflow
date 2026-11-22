# Asking the QA agent on GitHub

Write these as a comment on the issue or PR. Only people with write access can trigger Claude.

| Need | Comment |
|---|---|
| A web-tests check failed on this PR | `@claude Use the self-heal skill on this PR.` |
| Coverage of a story | `@claude Use the story-status skill for DEMO-4.` |
| Tests for a story (Published cases) | `@claude Use the generate-web-tests skill for DEMO-6.` |
| Tests failed and you want to know why | `@claude Use the triage skill.` |

Drafting AIO test cases (generate-test-cases) runs only on the laptop.