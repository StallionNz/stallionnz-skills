# Changelog

Notable changes to the skill collection. Skill folders themselves keep their
own StallionNz MIT licence; see `PROVENANCE.md` and `LICENCES.md`.

## [Unreleased]

### Added

- Root repository licence, `.gitattributes`, `.editorconfig`, contribution, security and conduct docs.
- `tools/validate.py`, `tools/check_links.py`, `tools/run_evals.py`, `tools/new_skill.py` and a `Makefile`.
- CI workflow running strict index checks, validation, link checks and deterministic eval checks.
- `catalog.json` machine-readable skill catalogue plus JSON Schema for frontmatter.
- Provenance manifest (`provenance.json` / `PROVENANCE.md`) recording sources and local modifications.
- Repository docs: skill chooser, glossary, recipes, compatibility matrix, smoke-test guide and ADRs.
- `evals/evals.json` for every skill (all 53 skills curated by the end of this pass; 83 eval items total).
- Per-skill README licence/source/backlink sections and related-skill pointers.
- Scope/guardrail and "when not to use" sections in high-risk and overlapping skills (review, triage, implement, hooks, merge conflicts, DJ archive, debugging, grilling, architecture).
- `templates/SKILL_README_TEMPLATE.md`.
- GitHub issue templates and PR template.
- Generated `docs/HEALTH.md` status table (trigger/eval/yaml/licence/local changes) wired into the index and validation.
- Curated eval sets for 14 key skills (ask-stallionnz, code-review, tdd, systematic-debugging, diagnosing-bugs, implement, to-spec, to-tickets, triage, research, skill-creator, writing-for-agents, setup-stallionnz-skills, improve-codebase-architecture).
- Curated eval sets for the remaining 28 skills (all 53 skills now have curated evals; 83 eval items total).
- Per-skill README Invocation metadata, eval JSON Schema (`schemas/eval.schema.json`), `tools/search.py` catalogue search, refresh/deprecation/maintenance/tested docs, and ADR 0002.
- Validation: README structure fields, fixture hygiene, shebang checks, oversized-skill exception list, house-style full stops and US-spelling warnings.
- `tools/check_plain_english.py` checks skill prose, references, templates, evals, and script comments/docstrings for jargon and wordy phrases. Long sentences fail in `SKILL.md` and warn in supporting files. Wired into `make check` and CI.

### Changed

- Category "Review, audit and debugging" renamed to "Review, testing and debugging" so `tdd` is correctly placed.
- `build_index.py`: understands "Use when/whenever/for", parses quoted and nested frontmatter, no longer truncates triggers at 190 chars, adds strict checks and emits `catalog.json`.
- All 53 skills now use the StallionNz MIT licence; old `LICENSE.txt` files were folded into `LICENSE`.
- All `SKILL.md` files, supporting references, templates and eval prompts were rewritten in plain English; old author attribution was removed from docs and records.
- Repaired broken references, stale paths, invalid snippets and portability issues across skills (see `PROVENANCE.md` for the exact list).
- `ask-stallionnz` now routes the whole 53-skill collection and no longer references the missing `/handoff` skill.
- `research`, `anti-ui-slop` and `emil-design-eng` content clarified/expanded; `android-cli` help dump moved to `references/cli-help.md`.
- `dj-setup` now scaffolds a root `CHANGELOG.md` so `dj-archive-track` has the file it instructs the agent to edit.

### Fixed

- `systematic-debugging` stale `superpowers:*` references.
- Broken `advanced-patterns.md` links in two Python reference files.
- Missing `import os` and `ValidationError` imports in Python snippets.
- `project-xray` report filename mismatch (`SCAN_REPORT_<PROJECT>_<YYYYMMDD>.md`).
- `living-docs-check` references to an unshipped home-repo config now point at the shipped fixture.
- `skill-creator/scripts/quick_validate.py` no longer requires PyYAML; host-specific temp/Downloads paths made portable.
- `scaffold-exercises` documents the external lint dependency and aligns its rule list.
