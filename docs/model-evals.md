# Model routing evals

`tools/model_evals.py` builds a Promptfoo config from `skills/*/evals/evals.json`.
Promptfoo sends each eval prompt and the 53 skill names and descriptions to a
model. The model must pick the expected skill, or `none` when no skill fits.

The offline checks do not run this check. It needs network access and a model key.

## Run the check

Promptfoo 0.126.0 runs on Node 24.14. Newer Promptfoo releases need Node 24.15
or 22.22.2.

```bash
python tools/model_evals.py
export GOOGLE_API_KEY="<your Gemini key>"
npx -y promptfoo@0.126.0 eval -c .model-evals/promptfooconfig.yaml -o .model-evals/results.json
```

- Change the provider with `--provider`, for example `--provider google:gemini-3.5-flash`.
- Run only near-miss and negative prompts with `--kind near_miss`.
- Run a short sample with `--max-tests 10`.
- `.model-evals/` is ignored by git.

Expected skill for each eval:

- positive eval: the skill that owns the eval
- near-miss or negative with one named skill: that skill
- near-miss or negative with several named skills: any of them
- near-miss or negative with no named skill: `none`

## First run (2026-12-18)

- Model: `google:gemini-3.5-flash-lite` through Promptfoo 0.126.0.
- Tests: 137.
- Passed: 120 (87.6%). Failed: 17.
- Positive prompts: 72 of 84 passed (85.7%).
- Near-miss prompts: 48 of 53 passed (90.6%).
- One positive case (`scaffold-exercises` #1) hit a Google 503 error. A retry passed.

Positive prompts that picked a neighbour skill:

- `anti-ui-slop` #1 and #2 picked `frontend-design`.
- `ask-stallionnz` #2 picked `project-xray-deep-scan-triscale-audit`.
- `code-review` #2 picked `universal-audit-review`.
- `diagnosing-bugs` #2 picked `systematic-debugging`.
- `implement` #2 picked `grill-me`.
- `improvement-advisor` #2 picked `python-performance-optimization`.
- `project-xray-deep-scan-triscale-audit` #2 picked `diagnosing-bugs`.
- `research` #2 picked `none`.
- `universal-audit-review` #1 picked `code-review`.
- `universal-audit-review` #2 picked `project-xray-deep-scan-triscale-audit`.
- `writing-for-agents` #2 picked `improvement-advisor`.

Near-miss prompts that picked the wrong skill or `none`:

- `android-cli` #3 picked `research` instead of `none`.
- `domain-modeling` #2 picked `grill-me` instead of `grilling`.
- `research` #3 and `writing-beats` #2 picked `none` instead of `writing-shape`.
- `resume-or-advance` #3 picked `dj-new-track` instead of `grill-with-docs`.

These misses show where descriptions overlap. Review them before editing a skill
description. The offline trigger check (`tools/check_triggers.py`) is separate
and does not call a model.
