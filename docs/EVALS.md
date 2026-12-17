# Evals

All 53 skills have `evals/evals.json` (137 eval items total: 84 positive cases and 53 near-miss cases).

- **Positive** evals ask for something the skill should handle. They have `"type": "positive"` and `"should_trigger": true`.
- **Near-miss** and **negative** evals ask for something a neighbour skill should handle instead. They have `"type": "near_miss"` or `"negative"` and `"should_trigger": false`.
- Every skill must have at least one positive and at least one near-miss or negative case. `tools/run_evals.py` and `tools/validate.py` enforce this.
- **Curated** evals are written for the skill. **Baseline** evals are auto-generated starter cases. None remain currently, but new skills scaffolded by `tools/new_skill.py` start baseline until curated.
- `python tools/run_evals.py` validates all eval files and runs offline deterministic checks (living-docs-check fixture, dj-setup init/verify + CHANGELOG, skill-creator validator on all 53 folders, `--help` on shipped scripts).
- Agent-in-the-loop eval runs need a model harness and are not run by the repository checks. [Model routing evals](model-evals.md) gives the optional Promptfoo check and its first result.

| Skill | Items | Positive | Near-miss | Kind |
| --- | --- | --- | --- | --- |
| `ai` | 4 | 3 | 1 | curated |
| `android-cli` | 3 | 2 | 1 | curated |
| `anti-ui-slop` | 3 | 2 | 1 | curated |
| `ask-stallionnz` | 3 | 2 | 1 | curated |
| `code-review` | 3 | 2 | 1 | curated |
| `codebase-design` | 2 | 1 | 1 | curated |
| `diagnosing-bugs` | 3 | 2 | 1 | curated |
| `dj-archive-track` | 3 | 2 | 1 | curated |
| `dj-new-track` | 3 | 2 | 1 | curated |
| `dj-setup` | 3 | 2 | 1 | curated |
| `domain-modeling` | 2 | 1 | 1 | curated |
| `emil-design-eng` | 3 | 2 | 1 | curated |
| `frontend-design` | 2 | 1 | 1 | curated |
| `grill-me` | 2 | 1 | 1 | curated |
| `grill-with-docs` | 2 | 1 | 1 | curated |
| `grilling` | 2 | 1 | 1 | curated |
| `implement` | 3 | 2 | 1 | curated |
| `improve-codebase-architecture` | 2 | 1 | 1 | curated |
| `improvement-advisor` | 3 | 2 | 1 | curated |
| `living-docs-check` | 3 | 2 | 1 | curated |
| `loop-me` | 2 | 1 | 1 | curated |
| `migrate-to-shoehorn` | 2 | 1 | 1 | curated |
| `monolith-split` | 3 | 2 | 1 | curated |
| `project-xray-deep-scan-triscale-audit` | 4 | 3 | 1 | curated |
| `prototype` | 2 | 1 | 1 | curated |
| `python-code-style` | 2 | 1 | 1 | curated |
| `python-error-handling` | 2 | 1 | 1 | curated |
| `python-performance-optimization` | 2 | 1 | 1 | curated |
| `python-project-structure` | 2 | 1 | 1 | curated |
| `python-testing-patterns` | 2 | 1 | 1 | curated |
| `research` | 3 | 2 | 1 | curated |
| `resolving-merge-conflicts` | 3 | 2 | 1 | curated |
| `resume-or-advance` | 4 | 3 | 1 | curated |
| `scaffold-exercises` | 3 | 2 | 1 | curated |
| `setup-pre-commit` | 2 | 1 | 1 | curated |
| `setup-stallionnz-skills` | 2 | 1 | 1 | curated |
| `setup-ts-deep-modules` | 2 | 1 | 1 | curated |
| `skill-creator` | 3 | 2 | 1 | curated |
| `systematic-debugging` | 3 | 2 | 1 | curated |
| `tdd` | 3 | 2 | 1 | curated |
| `teach` | 2 | 1 | 1 | curated |
| `to-questionnaire` | 2 | 1 | 1 | curated |
| `to-spec` | 3 | 2 | 1 | curated |
| `to-tickets` | 3 | 2 | 1 | curated |
| `triage` | 3 | 2 | 1 | curated |
| `universal-audit-review` | 4 | 3 | 1 | curated |
| `wait-what` | 2 | 1 | 1 | curated |
| `wayfinder` | 2 | 1 | 1 | curated |
| `wizard` | 2 | 1 | 1 | curated |
| `writing-beats` | 2 | 1 | 1 | curated |
| `writing-for-agents` | 3 | 2 | 1 | curated |
| `writing-fragments` | 2 | 1 | 1 | curated |
| `writing-shape` | 2 | 1 | 1 | curated |
