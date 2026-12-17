---
name: setup-pre-commit
description: Set up Husky, lint-staged, Prettier, type checks and tests to run before each commit. Use when the user wants pre-commit hooks or commit-time checks.
license: MIT
---

# Set up pre-commit checks

## Steps

1. Inspect the repo: package manager and lockfile (`pnpm`, `npm`, `yarn`, `bun`), scripts in `package.json`, formatter/linter config, type checker, and test command.
2. Ask before changing existing hooks or scripts.
3. Install dev tools if missing: `husky`, `lint-staged`, and `prettier` (unless the repo already has a formatter).
4. Enable Husky and create the pre-commit hook. Run on staged files:
   - formatting with Prettier (through `lint-staged`),
   - type check (for example `tsc --noEmit`),
   - tests (or the repo's fast test command).
5. Add `lint-staged` config for formatting staged files. Add any needed scripts to `package.json`.
6. Test it with a small staged change. Show the user what runs on commit and how to bypass once with `git commit --no-verify`.

## Rules

- Do not skip or remove existing checks.
- If checks are slow, tell the user and offer a fast check for pre-commit plus full checks in CI.
- Never commit secrets or hook bypasses (`rule:no-secrets-in-commits`).
- For Python or other repos without Husky, use the `pre-commit` framework or a plain `.git/hooks/pre-commit` script.
