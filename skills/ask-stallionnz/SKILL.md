---
name: ask-stallionnz
description: Route a request to the right skill in this collection. Use when you know the job but not which skill or flow should handle it.
disable-model-invocation: true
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
- First-time setup for the engineering flow: **`setup-stallionnz-skills`**.

## Quick table

| Job | Skill |
| --- | --- |
| Fuzzy idea in a repo | `grill-with-docs` |
| Fuzzy idea outside a repo | `grill-me` |
| Stress-test a plan | `grilling` |
| Plan -> tickets -> build | `to-spec` -> `to-tickets` -> `implement` |
| Build test-first | `tdd` |
| Diagnose a bug | `diagnosing-bugs` / `systematic-debugging` |
| Review a change | `code-review` / `universal-audit-review` |
| Audit a whole repo | `project-xray-deep-scan-triscale-audit` |
| Find improvements | `improvement-advisor` / `improve-codebase-architecture` |
| UI design or polish | `frontend-design`, `emil-design-eng`, `anti-ui-slop` |
| Research with sources | `research` |
| Not sure? | Ask here |
