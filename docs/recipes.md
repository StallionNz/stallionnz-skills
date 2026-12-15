# Recipes

Worked combinations of skills. Each chain is a suggestion, not a requirement —
skip a step if its job is already done.

## 1. Idea to shipped feature (StallionNz pack flow)

`grill-with-docs` → (optional `prototype` with handoff notes) → `to-spec` →
`to-tickets` → `implement` (internally `tdd`, then `code-review`) →

1. Sharpen the idea and record domain decisions (`CONTEXT.md`, ADRs).
2. If a question is hard to settle on paper, build a throwaway `prototype`, then
   write a handoff note back to the main thread.
3. Turn the conversation into a spec, then into tickets with blocking edges.
4. For each ticket (fresh context): `implement`; inside it follow `tdd` and
   finish with `code-review`.
5. Use `diagnosing-bugs` if something breaks; `systematic-debugging` keeps the fix
   disciplined.

## 2. Hard bug to verified fix

`diagnosing-bugs` (obtain a red reproduction) → `systematic-debugging` (root cause,
one change, verify) → `tdd` (failing regression test first) → `code-review` →
`resolving-merge-conflicts` if a merge/rebase conflicted along the way.

## 3. Inherited repo triage

`project-xray-deep-scan-triscale-audit` or `universal-audit-review` (repo mode) →
`improvement-advisor` for priorities → `dj-setup` → `dj-new-track` for the top
finding → `implement` → `dj-archive-track`.

## 4. Architecture refresh

`improve-codebase-architecture` → `codebase-design` (vocabulary) →
`grill-with-docs` → `to-spec` → `to-tickets` → `tdd` slices → `code-review`.

## 5. Documentation truth pass

`living-docs-check` to add a pre-commit checker → after shipping features run it
→ `continuity` skills if a session drops mid-way.

## 6. New UI surface

`frontend-design` (direction) → `anti-ui-slop` (contract, states, finish gate) →
`emil-design-eng` (motion and component polish) → `universal-audit-review` (ui
mode) before shipping.

## 7. Python module clean-up

`python-project-structure` / `python-code-style` → `python-error-handling` →
`python-testing-patterns` → `monolith-split` if the file is too large →
`python-performance-optimization` when measurements show a need.

## 8. Write an article

`writing-fragments` (explore raw material) → `writing-beats` (assemble a journey
of beats, grounding terms) → `writing-shape` (shape paragraph by paragraph).

## 9. New skill in this repo

`skill-creator` (draft + evals) → `writing-for-agents` (agent-facing prose) →
`python tools/new_skill.py` → `tools/validate.py` → `tools/run_evals.py`.

## 10. Research feeding a decision

`research` (cited Markdown note in repo) → `to-questionnaire` if a human holds the
missing fact → `grill-with-docs` → `to-spec`.

## 11. Session recovery and continuity

Dropped turn → `resume-or-advance`. Reply did not land → `wait-what`. Before a
context boundary, read `skills/ask-stallionnz/PHASE-BOUNDARIES.md`.

## 12. Platform / AI work

`wizard` for human-only credentials/CI steps → `ai` for provider-portable AI
features. `android-cli` for Android build/install/emulator/UI automation.
