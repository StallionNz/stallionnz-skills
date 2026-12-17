---
name: setup-stallionnz-skills
description: Set up a repo for the engineering skills: issue tracker, triage labels and domain docs. Use when configuring a repo for these skills for the first time.
license: MIT
disable-model-invocation: true
---

# Set up the engineering skills in a repo

Prepare one repo so the other skills know where issues, triage labels and domain docs live.

## Steps

1. Explore first. Check git remotes (is it GitHub?), `AGENTS.md`, `CLAUDE.md`, `CONTEXT.md`, `CONTEXT-MAP.md`, `docs/adr/`, `docs/agents/`, `.scratch/`, and monorepo files such as `pnpm-workspace.yaml`. Check whether the `triage` skill is installed.
2. Present what you found and what is missing. For each section below, lead with a recommended answer so the user can accept in one word. Ask one section at a time and wait.
3. **Issue tracker.** Where issues live. GitHub by default; local markdown under `.scratch/` is a supported fallback. Use the format in `issue-tracker-github.md`, `issue-tracker-gitlab.md` or `issue-tracker-local.md` shipped in this folder.
4. **Triage labels.** Map the five triage roles to the real label names in this repo. Use `triage-labels.md` as a guide.
5. **Domain docs.** Where `CONTEXT.md` and ADRs live and how agents should read them. Use `domain.md` as a guide.
6. Write the agreed files under `docs/agents/` and create any missing domain doc placeholders. Do not invent facts about the repo.
7. Add a short pointer in `AGENTS.md` or `CLAUDE.md` if one exists. Do not overwrite existing content.
8. Tell the user what was written and what still needs a human choice.

## Rules

- Explore before asking. Skip a section if the repo already answers it.
- Ask before overwriting or deleting existing docs.
- Keep the files short and simple. Use the user's real tracker names.
