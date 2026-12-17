---
name: grill-me
description: Run a short, relentless interview to sharpen a plan or design. Use when you want your plan stress-tested and you are not working in a repo.
license: MIT
disable-model-invocation: true
---

# Grill me

Run a **`grilling`** session. Do not write files. Give no recommended changes until the user confirms they understand the plan. This skill is the no-files wrapper over `grilling`. Use `grilling` directly for a general interview.

- Work in rounds. Ask the questions you can ask now.
- Number each question. Give your recommended answer.
- Wait for the answers before the next round.
- Stop when no open questions remain and the user confirms the plan.

## When not to use

- Inside a repo when you want ADRs and a glossary: use `grill-with-docs`.
- For workflow specs in this workspace: use `loop-me`.
- If the user wants something built or fixed: route with `ask-stallionnz` (`rule:route-with-router`).
