# Categories

The 53 skills in [the root index](../README.md), split into 9 groups. Start with the group that matches the job, then load the one skill you need.

| Category | Skills | Use it for |
| --- | --- | --- |
| [Docs, specs and planning](docs-specs-and-planning.md) | 15 | Decide what to build and get it written down before any code moves: turn a conversation into a spec, break that spec into tickets, map a chunk of work too big for one session, sharpen a plan by being grilled about it, and keep the living project docs honest against the code. |
| [Session continuity](session-continuity.md) | 2 | Carry work across a context limit, a dropped session or a message that did not land: resume from verified state, or re-pitch the last thing you said. |
| [DJ tracks](dj-tracks.md) | 3 | Bootstrap and run the DJ spec-driven framework: set the repo up once, scaffold a feature/refactor/bugfix track, then verify and archive it when it ships. |
| [Review, testing and debugging](review-testing-and-debugging.md) | 9 | Check work before it ships and work out why something is broken: two-axis reviews, whole-repo audits, prioritised improvement and architecture reports, and diagnosis and testing discipline before any fix is proposed. |
| [Design and UI](design-and-ui.md) | 3 | Set a visual direction and hold it: distinctive design choices, interface polish and motion, and a hard gate against templated UI. |
| [Python](python.md) | 6 | Write, organise, test and speed up Python: style and docstrings, error handling, project layout and public API, pytest, profiling, and splitting an oversized module. |
| [TypeScript, tooling and git](typescript-tooling-and-git.md) | 6 | The tooling around a codebase: deep module boundaries and dependency rules in TypeScript, test type assertions, commit gates, merge conflicts and exercise scaffolding. |
| [Skill authoring and writing](skill-authoring-and-writing.md) | 5 | Write the documents agents read, and the skills themselves: skill creation and evals, frontmatter and progressive disclosure, plus the fragments -> beats -> shape writing flow. |
| [Research and platform](research-and-platform.md) | 4 | Go and find something out, or drive a platform: sourced research filed into the repo, human-in-the-loop wizards, the android CLI and AI features. |

## Finding a skill in three steps

1. **Root README** (`../README.md`) lists every skill with a one-line purpose, grouped the same way as above.
2. **Category page** (this folder) narrows to one group and gives each skill its trigger and a link.
3. **`skills/<name>/SKILL.md`** is the skill itself — frontmatter plus instructions, sometimes with `scripts/`, `references/` and `assets/` beside it.

For picking between overlapping skills, see [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md).

Regenerate these pages after changing the README or a skill's frontmatter:

```bash
python tools/build_index.py
```
