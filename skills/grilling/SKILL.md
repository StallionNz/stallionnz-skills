---
name: grilling
description: Stress-test a plan, decision or idea with a focused interview. Use when the user wants to be grilled about their thinking.
license: MIT
---

# Grilling

Interview the user until you both understand the plan the same way.

## How

1. Treat the plan as a tree of decisions. Each decision can lead to more decisions.
2. Each round, ask only the questions whose earlier answers are already known. This is the current frontier.
3. Number each question. Put your recommended answer below it.
4. Wait for the user's answers. Then work out the next frontier.
5. If a question needs a fact from the repo or environment, look it up yourself. Do not ask the user for facts you can check.
6. Stop when no questions remain and the user confirms the plan is clear.

## Format

```
Q1 - Short title: question body with choices if needed
Suggested answer: ...
```

Example first round: the goal, the users and the scope.

## Rules

- One round at a time. Wait for answers.
- Do not act on the plan until the user confirms.
- If the user wants building or fixing instead, route with `ask-stallionnz` (`rule:route-with-router`).
- With a repo and docs to write: use `grill-with-docs`. Without a repo: use `grill-me`. For workflows: use `loop-me`.
