# TypeScript, tooling and git

The tooling around a codebase: deep module boundaries and dependency rules in TypeScript, test type assertions, commit gates, git guardrails, merge conflicts and exercise scaffolding.

7 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill setup-ts-deep-modules --skill migrate-to-shoehorn --skill setup-pre-commit --skill git-guardrails-claude-code --skill resolving-merge-conflicts --skill scaffold-exercises --skill setup-matt-pocock-skills
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`setup-ts-deep-modules`](../skills/setup-ts-deep-modules/SKILL.md) | Wire dependency-cruiser so each TS package is a deep module — implementation hidden in subfolders, reachable only through entry points. | Wire dependency-cruiser into a TypeScript repo so each package is a deep module — implementation hidden in subfolders, reachable only through its entry-point files. User-invoked. |
| 2 | [`migrate-to-shoehorn`](../skills/migrate-to-shoehorn/SKILL.md) | Replace `as` type assertions in tests with `@total-typescript/shoehorn` and partial test data. | Use when user mentions shoehorn, wants to replace `as` in tests, or needs partial test data. |
| 3 | [`setup-pre-commit`](../skills/setup-pre-commit/SKILL.md) | Husky plus lint-staged (Prettier), type checking and tests on every commit. | Use when user wants to add pre-commit hooks, set up Husky, configure lint-staged, or add commit-time formatting/typechecking/testing. |
| 4 | [`git-guardrails-claude-code`](../skills/git-guardrails-claude-code/SKILL.md) | Claude Code hooks that block dangerous git commands (push, reset --hard, clean, branch -D) before they run. | Use when user wants to prevent destructive git operations, add git safety hooks, or block git push/reset in Claude Code. |
| 5 | [`resolving-merge-conflicts`](../skills/resolving-merge-conflicts/SKILL.md) | Work through an in-progress merge or rebase conflict. | Use when you need to resolve an in-progress git merge/rebase conflict. |
| 6 | [`scaffold-exercises`](../skills/scaffold-exercises/SKILL.md) | Exercise directory structures — sections, problems, solutions, explainers — that pass linting. | Use when user wants to scaffold exercises, create exercise stubs, or set up a new course section. |
| 7 | [`setup-matt-pocock-skills`](../skills/setup-matt-pocock-skills/SKILL.md) | One-time setup for the engineering skills: issue tracker, triage label vocabulary, domain doc layout. | Configure this repo for the engineering skills — set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before first use of the other engineering skills. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder.
