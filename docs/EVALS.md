# Evals

All 53 skills have `evals/evals.json` (83 eval items total: 53 skills with curated evals, 0 with baseline starter evals).

- **Curated** evals were written with skill-specific prompts, expected outputs and expectations.
- **Baseline** evals are auto-generated starter cases (one prompt/expected output each, flagged `"baseline": true`); none remain currently, but new skills scaffolded by `tools/new_skill.py` start baseline until curated.
- `python tools/run_evals.py` validates all eval files and runs offline deterministic checks (living-docs-check fixture, dj-setup init/verify + CHANGELOG, skill-creator validator on all 53 folders, `--help` on shipped scripts).
- Agent-in-the-loop eval runs require a model harness and are not executed by the repository checks.

| Skill | Items | Kind |
| --- | --- | --- |
| `ai` | 3 | curated |
| `android-cli` | 2 | curated |
| `anti-ui-slop` | 2 | curated |
| `ask-stallionnz` | 2 | curated |
| `code-review` | 2 | curated |
| `codebase-design` | 1 | curated |
| `diagnosing-bugs` | 2 | curated |
| `dj-archive-track` | 2 | curated |
| `dj-new-track` | 2 | curated |
| `dj-setup` | 2 | curated |
| `domain-modeling` | 1 | curated |
| `emil-design-eng` | 2 | curated |
| `frontend-design` | 1 | curated |
| `grill-me` | 1 | curated |
| `grill-with-docs` | 1 | curated |
| `grilling` | 1 | curated |
| `implement` | 2 | curated |
| `improve-codebase-architecture` | 1 | curated |
| `improvement-advisor` | 2 | curated |
| `living-docs-check` | 2 | curated |
| `loop-me` | 1 | curated |
| `migrate-to-shoehorn` | 1 | curated |
| `monolith-split` | 2 | curated |
| `project-xray-deep-scan-triscale-audit` | 3 | curated |
| `prototype` | 1 | curated |
| `python-code-style` | 1 | curated |
| `python-error-handling` | 1 | curated |
| `python-performance-optimization` | 1 | curated |
| `python-project-structure` | 1 | curated |
| `python-testing-patterns` | 1 | curated |
| `research` | 2 | curated |
| `resolving-merge-conflicts` | 2 | curated |
| `resume-or-advance` | 2 | curated |
| `scaffold-exercises` | 2 | curated |
| `setup-pre-commit` | 1 | curated |
| `setup-stallionnz-skills` | 1 | curated |
| `setup-ts-deep-modules` | 1 | curated |
| `skill-creator` | 2 | curated |
| `systematic-debugging` | 2 | curated |
| `tdd` | 2 | curated |
| `teach` | 1 | curated |
| `to-questionnaire` | 1 | curated |
| `to-spec` | 2 | curated |
| `to-tickets` | 2 | curated |
| `triage` | 2 | curated |
| `universal-audit-review` | 3 | curated |
| `wait-what` | 1 | curated |
| `wayfinder` | 1 | curated |
| `wizard` | 1 | curated |
| `writing-beats` | 1 | curated |
| `writing-for-agents` | 2 | curated |
| `writing-fragments` | 1 | curated |
| `writing-shape` | 1 | curated |

