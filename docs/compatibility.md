# Compatibility and harness notes

## What a skill is

A skill is a folder with `SKILL.md` (YAML frontmatter plus Markdown
instructions) and optional supporting files. Any harness that reads
`SKILL.md` can load it; the instructions themselves are plain Markdown.

## Discovery

- `npx skills add StallionNz/stallionnz-skills --list` is the intended
  discovery/install path.
- Folder name `skills/<name>/` is the stable `--skill <name>` id. Frontmatter
  `name` matches the folder name.
- CI includes a best-effort `skills add ... --list` smoke step (allowed to fail
  when the network/npm CLI is unavailable).

## Frontmatter fields in this repo

| Field | Used by | Meaning |
| --- | --- | --- |
| `name` | all 53 | Skill id; matches the folder name. |
| `description` | all 53 | Single-line trigger summary; must contain "Use when/whenever/for". |
| `license` | 4 skills | SPDX id; MIT for all skills. |
| `disable-model-invocation` | some skills | Manual/explicit invocation only. |
| `argument-hint` | 2 skills (`loop-me`, `teach`) | Hint text for harnesses that support arguments. |
| `metadata` | `android-cli` | Extra tool metadata. |

`agents/openai.yaml` ships with 33 skills. When present it mirrors
`disable-model-invocation` via `policy.allow_implicit_invocation`; `tools/validate.py`
checks this consistency. Skills without it still work as plain `SKILL.md`
folders.

## Host-specific notes

- Some skills assume a harness with subagents, a clear or compact command, and slash-command invocation. Where a skill refers to a harness
  command, substitute the equivalent in your host; the underlying procedure is
  unchanged.
- `skill-creator` includes Claude.ai and Cowork sections and refers to the
  `claude` CLI for description-optimisation loops. Those steps are skipped or
  adapted on other harnesses; its `quick_validate.py` is stdlib-only and portable.
- `anti-ui-slop` works without UIZZE or any external catalogue; references can be
  any real screens the user provides.
- `wizard` generates bash; Windows users need Git Bash/WSL to run the generated
  script.
- Shipped Python scripts target the standard library (3.10+ recommended). No
  PyYAML, pytest or network access is required for the repository's own checks.

## Not verified here

This repository's checks are offline. Actual trigger behaviour in each harness,
network installation via `npx skills`, and model-driven eval runs have not been
verified in this environment. Record manual verification dates in PR notes.
