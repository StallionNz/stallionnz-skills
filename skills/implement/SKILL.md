---
name: implement
description: Implement work from a spec or tickets. Use when you have a spec or tickets to implement.
license: MIT
disable-model-invocation: true
---

# Implement

Build what the spec or tickets ask for. Use **`tdd`** where possible, at agreed seams.

## Steps

1. Read the spec or ticket. Find the acceptance criteria and the files involved. Read `CONTEXT.md` and ADRs if they exist.
2. Agree on test seams if they are not clear.
3. Work in small slices: one failing test, then the smallest code to pass it.
4. Run type checks often and single test files often. Run the full test suite at the end.
5. Use **`code-review`** before finishing.
6. Ask before you commit (`rule:ask-before-commit`). If the user agrees, commit to the current branch. Do not commit secrets (`rule:no-secrets-in-commits`).

## Guardrails

- Do only what the ticket asks. Note other ideas separately.
- Ask before destructive actions such as force-push, hard reset, history rewrite or deleting data.
- Never skip hooks or weaken tests to get green.
- If tests or type checks cannot run, say so and list what is unverified.
- State which checks you ran and what they showed (`rule:verify-before-claim`).
- Stop and ask if the spec is unclear or contradicts itself.
