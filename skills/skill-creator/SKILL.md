---
name: skill-creator
description: Create new skills, improve existing ones and test them with evals. Use when the user wants to build, edit or measure a skill.
license: MIT
---

# Skill creator

Help the user turn a workflow into a small, clear skill, then test it.

## Steps

1. **Understand the goal.** Ask what the skill should do, when to load it (real user phrases), the output shape, and whether evals are useful. If the task can be checked by file output or tests, add evals.
2. **Check existing skills.** Look for an existing skill that already does the job. Improve that one if so.
3. **Draft the skill.** Create `SKILL.md` with frontmatter:
   - `name`: short kebab-case.
   - `description`: one line, under 1024 characters, with an explicit `Use when` / `Use whenever` / `Use for` clause and no angle brackets.
   Then write short instructions: steps, examples, output contract and guardrails. Move long detail to `references/`.
4. **Write evals.** Add `evals/evals.json` with realistic positive prompts and near-miss negative prompts. Set `type` and `should_trigger` on each item. Every skill needs at least one positive and one near-miss eval. Include expected outputs and checks. Use the shape in `references/schemas.md`.
5. **Validate.** Run:
   ```bash
   python <skill-dir>/scripts/quick_validate.py <skill-folder>
   ```
   This script uses only the Python standard library.
6. **Test and improve.** If a model harness is available, run the eval loop or review runs. If not, say that model tests were not run and review the skill by hand.
7. **Keep it small.** Cut repeated text. Keep one job per skill. Update the skill's `README.md` and licence if you add a skill to this repo.

## Tools in this folder

- `scripts/run_eval.py`, `scripts/run_loop.py` and `scripts/aggregate_benchmark.py` run and combine evals.
- `scripts/improve_description.py` and `scripts/generate_report.py` help refine the trigger text and show results.
- `scripts/package_skill.py` bundles a skill folder for sharing.
- `scripts/utils.py` holds shared helpers. `scripts/__init__.py` marks the scripts as a package.
- `eval-viewer/generate_review.py` and `eval-viewer/viewer.html` show eval runs, with `assets/eval_review.html` as the page template.
- `agents/analyzer.md`, `agents/comparator.md` and `agents/grader.md` hold the reviewer agent prompts.

## Host notes

- Some scripts in this folder use the `claude` CLI, sub-agents or a browser. Use them only when your harness has them.
- Copy the skill to a writable temp folder before editing if the installed path is read-only (use `$TMPDIR` or `mktemp -d`).
- The Claude.ai and Cowork notes in the older docs only apply on those hosts. Skip steps that need tools you do not have.

## Rules

- Do not overwrite a skill's licence or invent licence text.
- Do not claim triggering is fixed without tests (`rule:verify-before-claim`).
- Keep descriptions concrete and testable.
