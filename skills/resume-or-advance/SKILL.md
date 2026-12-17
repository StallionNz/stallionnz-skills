---
name: resume-or-advance
description: Continue after a dropped turn or failed tool call, or move to the next job if the last one finished cleanly. Use when a session was cut off and the user says continue or resume.
license: MIT
---

# Resume or advance

## If the last turn was cut off

Read `HANDOFF.md` in the project root first, if it exists. Write one with [assets/templates/HANDOFF.md.template](assets/templates/HANDOFF.md.template) when work stops mid-task.

1. Find the last completed step. Check the todo list, file state, shell output and `git status` or `git log`.
2. Confirm what is done before doing it again. Do not repeat steps that already succeeded.
3. If a file write or commit was half done, check its real state first.
4. Continue from the first unfinished step. Tell the user briefly what state you found and what you will do next.

## If the last turn finished

Take the next task from the plan, ticket or todo list. If there is no next task, say so and ask what to do.

## Rules

- Verify state; do not assume. Do not create duplicate commits, files or messages.
- Do not claim a step worked without checking (`rule:verify-before-claim`).
- If the state is unclear or conflicts with the user's memory, stop and ask.
- Keep the user informed in one short line while you work.
