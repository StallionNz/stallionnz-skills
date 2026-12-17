# First Concept

StallionNz Skills is a curated collection of Agent Skills. Each skill is a folder with a `SKILL.md` file: frontmatter (`name`, `description`) plus instructions. The repo holds 53 skills in 9 categories, maintained in-house by StallionNz under the MIT licence.

# Product Vision

Make a small, plain-English skill library that AI coding agents can load with confidence. Every skill must say when to use it, every rule must have one wording, and every claim about the repo must match what is committed.

# Target Users

- StallionNz, as the maintainer of the collection
- Developers who use AI coding agents (Claude Code, Freebuff and similar tools)
- Contributors who add, refresh or retire skills

# Core Goals

- Keep the skill contract simple: one folder, one `SKILL.md`, one `README.md`, one `LICENSE`, one eval file.
- Keep all checks offline and dependency-free, using only the Python standard library.
- Keep shared safety rules in one place (`rules/guardrails.md`) so skills cannot drift.
- Keep links, counts and generated pages true to the files on disk.

# Key Features

- 53 skills across 9 categories: planning, session continuity, DJ tracks, review, design, Python, TypeScript tooling, writing and research.
- One command, `make check`, runs all offline checks: index sync, validation, plain English, links, skill files, triggers, shared rules, evals.
- Generated artefacts: category pages under `categories/`, `catalog.json` and `docs/HEALTH.md`.
- Trigger routing check (`tools/check_triggers.py`) and rule drift check (`tools/check_rules.py`).
- Skill scaffold tool (`tools/new_skill.py`) and deterministic evals (`tools/run_evals.py`).

# Technology Approach

- Primary content: Markdown files with YAML frontmatter.
- Tooling: Python 3 standard library scripts under `tools/` and `tests/`.
- No build and no runtime. The artefacts are Markdown, JSON and Python helper scripts.
- Shared rule registry in `rules/guardrails.md`, cited by ID (`rule:<id>`).

# Non-Functional Requirements

- Reliability: every check fails loudly on drift and names the stale file.
- Security: no secrets in the repo, no network calls in the check suite.
- Maintainability: plain English with short sentences, checks under 25 words in instructions.
- Portability: works on Linux CI and Windows with Git Bash.

# Project Status

Progress is tracked in `dj/tracks.md`; each track has its own plan and spec under `dj/tracks/` (active) or `dj/archive/` (archived).

## Archived Tracks
*(No tracks archived yet)*

## Active Tracks
*(No active tracks yet. Use `dj-new-track` to create the first track)*
