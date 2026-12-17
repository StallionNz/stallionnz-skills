---
name: monolith-split
description: Split an oversized single-file Python module into smaller mixin modules without breaking imports or tests. Use when a Python file has grown too big and the user wants it split safely.
license: MIT
---

# Split a monolith module

Split a big Python file into smaller cohesive modules while keeping imports and behaviour the same.

## Steps

1. Run the tests first. Record the baseline. If there are no tests, ask or write small checks before moving code.
2. Read the file. List groups of methods that belong together and module-level helpers. Ask the user to confirm the groups and new file names.
3. Create one module per group. Move methods into a mixin class or helper module. Keep imports at the top and avoid circular imports.
4. Keep the public import working:
   ```python
   from app import App
   ```
   Re-export the class from the original file. Keep helpers that callers import in the same place.
5. Keep shared helpers in one place. Do not copy them into each module.
6. Run tests after each group of moves. Run the full suite at the end.
7. To compare against a known-good version in a clean copy:
   ```bash
   HEADCHECK="$(mktemp -d)/headcheck"
   git worktree add "$HEADCHECK" HEAD
   (cd "$HEADCHECK" && python -m pytest <failing files> -q)
   git worktree remove "$HEADCHECK" --force
   ```
8. Report the new files, what moved, and the test results.

## Rules

- Do not change behaviour while moving code.
- Do not rename public classes or functions unless the user asks.
- Delete the old code only after tests pass.
- Check imports after each move: `python -c "import app"`.
- Watch for shared classmethods, dataclasses and constants before you split a class.
