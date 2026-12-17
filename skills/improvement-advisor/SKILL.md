---
name: improvement-advisor
description: Give clear, evidence-backed advice on what to improve or build next in a project. Use when the user asks what to improve, add, rewrite or make better, even without using those words.
license: MIT
---

# Improvement advisor

Give a ranked list of useful changes, backed by real files and lines.

## Steps

1. Run the survey if it is available:
   ```bash
   python <skill-dir>/scripts/repo_survey.py --root .
   ```
   Read what it finds. Do not trust a claim you have not checked (`rule:verify-before-claim`).
2. Read the files that matter. Verify each finding against the code, tests and config.
3. Sort ideas into three groups:
   - **Enhance:** make existing code better.
   - **Extend:** add something the project needs.
   - **Rework:** replace a design that no longer fits.
4. For each idea, give:
   - a short title and group;
   - proof with `path:line`;
   - the problem and what it costs;
   - the change and why it matters;
   - score (impact x confidence / effort x risk), scope and a verification step.
5. Remove weak ideas: guesses, taste-only notes, things already enforced by a linter, or work with no clear gain.
6. Pick a shortlist. Include one cheap win. Note what you rejected and why.
7. Check citations before sending:
   ```bash
   python <skill-dir>/scripts/check_citations.py --report <report>.md --root .
   ```
   For a chat report, check your cited paths and lines by hand.

## Rules

- Never cite a file or line you did not read.
- Answer in chat unless the user asks for a file. Do not add unsolicited docs.
- Keep the report short and useful. Lead with the top choice.
- Use [references/analysis-playbook.md](references/analysis-playbook.md) for analysis ideas, [references/prioritization.md](references/prioritization.md) for scoring, [references/report-format.md](references/report-format.md) for the report shape and [assets/recommendation-template.md](assets/recommendation-template.md) for one block.
