# Choosing a skill

The root [`README.md`](../README.md) lists all 53 skills by category, and
[`categories/README.md`](../categories/README.md) groups them into 9 pages. This
page is the missing middle layer: **which skill do I load for this situation,
and which overlapping skill should I pick instead?**

## By situation

| Situation | Start with | Then / alternatives |
| --- | --- | --- |
| Fuzzy idea, inside a repo | `grill-with-docs` | `prototype` for runnable questions |
| Fuzzy idea, nowhere near a repo | `grill-me` | `grilling` for the bare interview |
| Plan or design to stress-test | `grilling` | `grill-me` or `grill-with-docs` if you want persistence |
| Work too big for one session | `wayfinder` | `to-spec` once decisions are clear |
| Conversation ready to become a spec | `to-spec` | `to-tickets` next |
| Spec/plan ready to split | `to-tickets` | `triage` is for incoming issues, not your own tickets |
| Incoming issues/PRs piling up | `triage` | `implement` once briefs are ready |
| Ready to build from tickets | `implement` | `tdd` per slice, `code-review` before commit |
| Concrete behaviour to build test-first | `tdd` | `code-review` before merge |
| Hard bug or regression | `diagnosing-bugs` | `systematic-debugging` for the discipline checklist before any fix |
| Quick discipline before a proposed fix | `systematic-debugging` | `diagnosing-bugs` for hard bugs |
| Review a diff/PR/branch | `code-review` | `universal-audit-review` for more modes (security, spec, perf, UI, API, release) |
| Audit a whole repo | `universal-audit-review` (repo mode) | `project-xray-deep-scan-triscale-audit` for the tri-scale scan and report |
| Find improvements or next features | `improvement-advisor` | `improve-codebase-architecture` for architecture deepening |
| Deepen a codebase's modules | `improve-codebase-architecture` | `codebase-design` for vocabulary |
| Docs drifting from code | `living-docs-check` | — |
| Merge/rebase conflict | `resolving-merge-conflicts` | — |
| Dropped turn / cutoff | `resume-or-advance` | `wait-what` for a reply that did not land |
| Message didn't land | `wait-what` | — |
| Setup before StallionNz pack flows | `setup-stallionnz-skills` | `setup-pre-commit`, `setup-ts-deep-modules` |
| Design direction / UI polish | `frontend-design` | `emil-design-eng` for motion/detail, `anti-ui-slop` for the finish gate |
| Python style, formatting and linting | `python-code-style` | `monolith-split` for oversized modules |
| Python errors and validation | `python-error-handling` | — |
| Python project layout and module boundaries | `python-project-structure` | — |
| Python tests, pytest, fixtures and mocks | `python-testing-patterns` | `tdd` for test-first work |
| Python slow code and profiling | `python-performance-optimization` | — |
| Set up pre-commit gates | `setup-pre-commit` | — |
| TS deep module boundaries | `setup-ts-deep-modules` | — |
| Replace `as` assertions in tests | `migrate-to-shoehorn` | — |
| Scaffold course exercises | `scaffold-exercises` | — |
| Create/improve a skill | `skill-creator` | `writing-for-agents` for docs/skills writing |
| Write an article from raw material | `writing-fragments` → `writing-beats` → `writing-shape` | — |
| Research a question with sources | `research` | — |
| Human-only steps / credentials / dashboards | `wizard` | — |
| Android CLI automation | `android-cli` | — |
| Learn a skill or concept instead of done-for-you work | `teach` | — |
| Question only another person can answer | `to-questionnaire` | — |
| Build an AI feature | `ai` | — |
| DJ framework | `dj-setup` → `dj-new-track` → `dj-archive-track` | — |
| Not sure? | `ask-stallionnz` | — |

## Overlapping clusters

### Interview family: `grilling`, `grill-me`, `grill-with-docs`, `loop-me`
These all run the same relentless interview primitive. Choose by side effects:
- `grilling` — no wrapper, no files.
- `grill-me` — stateless, for plans outside a repo.
- `grill-with-docs` — stateful, writes ADRs and `CONTEXT.md` in a repo.
- `loop-me` — grills specs for workflows you want to build inside this workspace.

### Debugging: `systematic-debugging` vs `diagnosing-bugs`
`systematic-debugging` is a discipline checklist to follow before proposing a fix
(root cause, one change at a time, verify). `diagnosing-bugs` is an active loop for
hard bugs and performance regressions, built around obtaining a tight reproduction
first. Use the former as a guardrail, the latter as the investigation process; they
pair well.

### Audit and review: `code-review`, `universal-audit-review`, `project-xray`, `improvement-advisor`, `improve-codebase-architecture`
- `code-review` — only diff/branch, two axes (Standards + Spec).
- `universal-audit-review` — eight modes (diff, repo, security, spec, perf, ui, api, release) with evidence/coverage rules.
- `project-xray-deep-scan-triscale-audit` — whole project, three passes plus persona critique, writes a dated `SCAN_REPORT`.
- `improvement-advisor` — prioritised Enhance/Extend/Rework recommendations.
- `improve-codebase-architecture` — deepening opportunities with an HTML report and grilling loop.

Prefer the smallest one that matches your scope: diff → `code-review`; whole repo
with a report → `project-xray` or `universal-audit-review`; ideas for what to build
next → `improvement-advisor`; module boundaries → `improve-codebase-architecture`.

### Planning: `to-spec`, `to-tickets`, `wayfinder`, `triage`
`wayfinder` resolves unknowns via decision tickets; `to-spec` synthesises a
conversation into a spec; `to-tickets` splits into tracer-bullet tickets; `triage`
handles issues you did not create.

### Writing: `writing-fragments`, `writing-beats`, `writing-shape`, `writing-for-agents`
The first three are the article pipeline (explore → assemble beats → shape).
`writing-for-agents` is for skills and agent instruction documents.

### Setup: `setup-stallionnz-skills`, `setup-pre-commit`, `setup-ts-deep-modules`
One configures issue tracker/domain docs for the StallionNz pack flows, one wires Husky
and commit gates, one wires dependency-cruiser boundaries in TypeScript. They are
independent and can all be used in one repo.

### UI: `frontend-design`, `emil-design-eng`, `anti-ui-slop`
Visual direction → motion and component craft → design contract and finish gate.

### DJ tracks vs the issue flow

Both hold a spec and a plan, so pick by size and shape:

- Use the issue flow (`to-spec` -> `to-tickets` -> `implement`) for one feature,
  one spec and small tickets.
- Use DJ (`dj-setup` -> `dj-new-track` -> `dj-archive-track`) for a long
  multi-phase plan with manual checks and an archived record.
- Do not run both for the same work.

## Related pages

- [`categories/README.md`](../categories/README.md) — category index.
- [`docs/recipes.md`](recipes.md) — worked chains of skills.
- [`docs/glossary.md`](glossary.md) — terms used across the repo.
