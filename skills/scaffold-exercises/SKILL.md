---
name: scaffold-exercises
description: Create course exercise folders with sections, problems, solutions and explainers. Use when the user wants to scaffold exercises or set up a course section.
license: MIT
---

# Scaffold exercises

Create exercise folders that match the course rules.

## Names

- Sections: `exercises/XX-section-name/`, for example `05-memory-skill-building`.
- Exercises: `XX.YY-exercise-name/`, for example `05.02-short-term-memory`.
- Use lowercase letters, numbers and hyphens.

## Variant folders

Each exercise needs at least one of:

- `problem/` for the student work with TODOs.
- `solution/` for the reference answer.
- `explainer/` for reading material.

Each variant folder needs a `readme.md` with real content (at least a title and a line). If a folder has code, it also needs a `main.ts` with more than one line. A readme-only stub is fine.

## Steps

1. Read the plan and list sections, exercises and variant types.
2. Create the folders with `mkdir -p`.
3. Write a short `readme.md` in each variant folder.
4. Run the linter if the external tool is installed:
   ```bash
   pnpm ai-hero-cli internal lint
   ```
   Fix every error. If the CLI is not installed, follow the rules here by hand and tell the user the lint step was skipped.
5. Rename or move with `git mv` so history stays.

## Lint rules

- Each exercise has at least one variant folder.
- Every variant folder has a non-empty `readme.md`.
- No `.gitkeep` or `speaker-notes.md`.
- No broken links in readmes.
- No `pnpm run exercise` commands in readmes.
- Code folders include `main.ts` unless readme-only.

## Example

For section 05 with exercises 05.01 and 05.02, create:

```bash
mkdir -p exercises/05-memory-skill-building/05.01-introduction-to-memory/explainer
mkdir -p exercises/05-memory-skill-building/05.02-short-term-memory/{explainer,problem,solution}
```

Then add a `readme.md` in each variant folder.
