---
name: ask-stallionnz
description: Route a request to the right skill in this collection. Use when you know the job but not which skill or flow should handle it.
license: MIT
---

# Ask StallionNz

Pick the skill that fits the job. If you already know the skill name, open `skills/<name>/SKILL.md` directly.

## Main idea-to-ship flow

1. **`grill-with-docs`** to sharpen an idea inside a repo. Use `grill-me` when there is no repo.
2. If a question needs a runnable answer, write a short handoff note, use **`prototype`**, then write a second note with what you learned.
3. For work across sessions, use **`to-spec`**, then **`to-tickets`**, then **`implement`** per ticket in a fresh context. For small work, use **`implement`** in the same session.
4. **`implement`** uses **`tdd`** for each slice and finishes with **`code-review`** before the commit.

Keep the grilling, spec and tickets in one context window. At phase boundaries, read [PHASE-BOUNDARIES.md](PHASE-BOUNDARIES.md). Clear or compact only at a boundary.

## Other routes

- Incoming issues or PRs: **`triage`**. Do not triage tickets you created with `to-tickets`.
- Hard bug or regression: **`diagnosing-bugs`**. For a strict pre-fix checklist, use **`systematic-debugging`**.
- Huge or foggy work: **`wayfinder`**, then hand off to **`to-spec`** when the map is clear.
- Codebase health:
  - **`improve-codebase-architecture`** for deep-module ideas.
  - **`universal-audit-review`** for one review across many modes.
  - **`project-xray-deep-scan-triscale-audit`** for a whole-project scan.
  - **`improvement-advisor`** for ranked ideas.
- Domain language and decisions: **`domain-modeling`**. Module design words: **`codebase-design`**.
- Plan or design stress-test: **`grilling`**; with docs: **`grill-with-docs`**; for workflows in this workspace: **`loop-me`**.
- Merge conflict: **`resolving-merge-conflicts`**. Dropped session: **`resume-or-advance`**. Confusing reply: **`wait-what`**.
- Docs that drift: **`living-docs-check`**. DJ framework: **`dj-setup`** -> **`dj-new-track`** -> **`dj-archive-track`**.
- UI: **`frontend-design`**, **`emil-design-eng`**, **`anti-ui-slop`**.
- Python: the **`python-*`** skills or **`monolith-split`**.
- Writing docs or skills: **`skill-creator`**, **`writing-for-agents`**. Articles: **`writing-fragments`** -> **`writing-beats`** -> **`writing-shape`**.
- Research: **`research`**. Human-only steps: **`wizard`**. Android: **`android-cli`**. AI features: **`ai`**.
- Learning: **`teach`**. Question to ask another person: **`to-questionnaire`**.
- First-time setup for the engineering flow: **`setup-stallionnz-skills`**.

## DJ or the issue flow

- Use the issue flow above for one spec and small tickets.
- Use DJ for a long multi-phase plan with manual checks: `dj-setup`, `dj-new-track` or `dj-archive-track`.

If no skill fits, ask the user one clear question. Do not guess.

## Name the skill you ran

End the final answer with one line like `Skill: tdd`.
Use the name of the skill you loaded.
When a shared rule shaped the answer, add its ID: `Skill: implement; rule: ask-before-commit`.

## Rule IDs

Each ID has one meaning:

- `rule:ask-before-commit` — Ask the user before you commit or push, and wait for a clear yes.
- `rule:no-secrets-in-commits` — Never commit or push secret values.
- `rule:no-secrets-in-output` — Never print, paste or copy a secret value into your answer or a file.
- `rule:verify-before-claim` — Run the check before you say it works, and report only what you saw.
- `rule:route-with-router` — When no skill fits, route with `ask-stallionnz` instead of guessing.
