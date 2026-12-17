---
name: setup-ts-deep-modules
description: Use dependency-cruiser to keep TypeScript packages as deep modules with entry-point-only imports. Use when a TS repo needs module boundary rules.
license: MIT
disable-model-invocation: true
---

# Set up deep module boundaries

Use `dependency-cruiser` to block imports that reach into another package's internal files.

## Steps

1. Inspect the workspace layout: packages, each package's entry point (`index.ts` or `src/index.ts`), path aliases and existing imports.
2. Install `dependency-cruiser` as a dev dependency if needed.
3. Add a `dependency-cruiser` config (or edit the existing one). Use [dependency-cruiser.config.cjs](dependency-cruiser.config.cjs) as a starting point. Add rules that:
   - allow imports from a package's public entry point;
   - forbid imports from inside another package's `src/` or internal folders;
   - allow tests and config files where they need access;
   - forbid circular imports between packages.
4. Copy the shipped `dependency-cruiser.config.cjs` to the repo root as `.dependency-cruiser.cjs`, or pass its path with `--config`. Add a script such as `"depcruise": "depcruise --config dependency-cruiser.config.cjs packages"` and run it.
5. Fix or report current violations. Do not change public entry points without asking.
6. Add the check to CI or a hook if the repo uses them.
7. Show the user the rule names and how to run the check.

## Rules

- Keep the rules simple at first. Add an exception only with a clear reason.
- Do not break valid public imports.
- Run type checks and tests after config changes.
