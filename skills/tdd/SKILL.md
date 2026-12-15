---
name: tdd
description: Build features and fix bugs test-first using the red-green loop. Use when the user asks for TDD, a failing test first, or integration tests.
---

# Test-driven development

TDD is a loop: write a failing test, then write the smallest code to pass it. Repeat.

## What makes a good test

- Test behaviour through a public interface, not private details.
- It should read like a rule: "user can checkout with a valid cart".
- It should survive refactoring. If a refactor breaks the test without changing behaviour, the test is too tied to details.
- Expected values must come from a separate source: a known value, a worked example, or the spec. Do not compute the expected value the same way as the code.

## Where to test

- Agree on the test seams with the user before writing tests.
- Test at public boundaries, not internal helpers.
- When the module shape is unclear, use the `codebase-design` skill for words like interface, depth and seam.

## The loop

1. Pick one seam and one behaviour.
2. Write one failing test. Run it and see it fail for the right reason.
3. Write the smallest code to pass it. Run the test.
4. Repeat with the next behaviour.

## Avoid

- **Too close to code:** mocks internal helpers, tests private methods or checks the database instead of the public result.
- **Tautological tests:** assert a value computed in the same way as the code, or snapshots made by copying the output.
- **Horizontal slices:** writing all tests first, then all code. Work in thin vertical slices instead: test -> code -> repeat.
- **Refactoring inside the loop.** Refactoring belongs in review with `code-review`, not in the red-green cycle.

See [tests.md](tests.md) and [mocking.md](mocking.md).
