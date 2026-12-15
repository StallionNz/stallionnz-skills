# TypeScript, tooling and git

The tooling around a codebase: deep module boundaries and dependency rules in TypeScript, test type assertions, commit gates, merge conflicts and exercise scaffolding.

6 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill setup-ts-deep-modules --skill migrate-to-shoehorn --skill setup-pre-commit --skill resolving-merge-conflicts --skill scaffold-exercises --skill setup-stallionnz-skills
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`setup-ts-deep-modules`](../skills/setup-ts-deep-modules/SKILL.md) | Wire dependency-cruiser so each TS package is a deep module — implementation hidden in subfolders, reachable only through entry points. | Use when a TS repo needs module boundary rules. |
| 2 | [`migrate-to-shoehorn`](../skills/migrate-to-shoehorn/SKILL.md) | Replace `as` type assertions in tests with `@total-typescript/shoehorn` and partial test data. | Use when the user mentions shoehorn or wants to remove `as` casts from tests. |
| 3 | [`setup-pre-commit`](../skills/setup-pre-commit/SKILL.md) | Husky plus lint-staged (Prettier), type checking and tests on every commit. | Use when the user wants pre-commit hooks or commit-time checks. |
| 4 | [`resolving-merge-conflicts`](../skills/resolving-merge-conflicts/SKILL.md) | Work through an in-progress merge or rebase conflict. | Use when a git merge or rebase is paused with conflicts. |
| 5 | [`scaffold-exercises`](../skills/scaffold-exercises/SKILL.md) | Exercise directory structures — sections, problems, solutions, explainers — that pass linting. | Use when the user wants to scaffold exercises or set up a course section. |
| 6 | [`setup-stallionnz-skills`](../skills/setup-stallionnz-skills/SKILL.md) | One-time setup for the engineering skills: issue tracker, triage label vocabulary, domain doc layout. | Use when configuring a repo for these skills for the first time. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder. See [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md) for related-skill disambiguation.
