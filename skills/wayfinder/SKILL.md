---
name: wayfinder
description: Map work that is too big for one session as decision tickets and resolve them one at a time. Use when a project or large feature is too big and the path is not clear yet.
license: MIT
disable-model-invocation: true
---

# Wayfinder

Use this for work that is too large for one session and too unclear to plan directly.

## Steps

1. Write the destination and the current situation in a few lines.
2. Create a shared map of **decision tickets** on the issue tracker or in local markdown under `.scratch/wayfinder/<topic>.md`. Each ticket states one open question, the evidence needed and who decides. Do not make build tasks.
3. Order the tickets by what blocks what. Put the most important unknown first.
4. Pick one ticket at a time. Read the code and evidence, ask the user only for real decisions, and record the decision and its reason.
5. Update the map after each answer. Add new questions if the answer created them.
6. When the map has no open questions, stop and hand off to **`to-spec`**. Do not start building.
7. If the tracker is not set up, ask the user to run `setup-stallionnz-skills` or use local markdown.

## Rules

- This skill makes decisions, not deliverables.
- Do not build code while mapping.
- Every decision needs evidence or a clear user choice.
- Keep one decision per ticket.
- Go straight to `implement` only if the work turns out to be very small.
