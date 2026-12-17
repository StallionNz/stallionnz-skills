# Changelog

Notable changes to the skill collection. Skill folders themselves keep their
own StallionNz MIT licence; see `PROVENANCE.md` and `LICENCES.md`.

## [Unreleased]

## [1.2.0] - 2026-12-18

### Added

- `tools/model_evals.py` builds a Promptfoo config to test skill routing with a model. The first run is recorded in `docs/model-evals.md`.
- A unit test for the routing config generator.

## [1.1.0] - 2026-12-18

### Added

- Prompt-budget warning in `tools/validate.py` when a `SKILL.md` is over 200 lines.
- Short `HANDOFF.md` template shipped with `resume-or-advance`, plus one line in the skill to read and write it.
- Eval case for the HANDOFF step in `resume-or-advance`.
- Tests that the `check_docs.py` copies match and that `Makefile`, CI and `docs/smoke-test.md` command lists agree.

### Fixed

- `make check` now runs the unit tests.
- `docs/MAINTENANCE.md` lists the `check_docs.py` copy pair, and the repo copy's usage line is corrected.
- `tools/run_evals.py` no longer hides `skill-creator` scripts: scripts with no `--help` flag are listed explicitly.
- The sweep test-gap label now says it is a naming signal, not a coverage measure.
- The longest `SKILL.md` count in the research doc is now 83 lines.

## [1.0.0] - 2026-12-18

### Added

- Root repository licence, `.gitattributes`, `.editorconfig`, contribution, security and conduct docs.
- `tools/validate.py`, `tools/check_links.py`, `tools/run_evals.py`, `tools/new_skill.py` and a `Makefile`.
- CI workflow running strict index checks, validation, link checks and deterministic eval checks.
- `catalog.json` machine-readable skill catalogue plus JSON Schema for frontmatter.
- Provenance manifest (`provenance.json` / `PROVENANCE.md`) recording sources and local modifications.
- Repository docs: skill chooser, glossary, recipes, compatibility matrix, smoke-test guide and ADRs.
- `evals/evals.json` for every skill (all 53 skills curated by the end of this pass; 136 eval items total).
- Per-skill README licence/source/backlink sections and related-skill pointers.
- Scope/guardrail and "when not to use" sections in high-risk and overlapping skills (review, triage, implement, hooks, merge conflicts, DJ archive, debugging, grilling, architecture).
- `templates/SKILL_README_TEMPLATE.md`.
- GitHub issue templates and PR template.
- Generated `docs/HEALTH.md` status table (trigger/eval/yaml/licence/local changes) wired into the index and validation.
- Curated eval sets for 14 key skills (ask-stallionnz, code-review, tdd, systematic-debugging, diagnosing-bugs, implement, to-spec, to-tickets, triage, research, skill-creator, writing-for-agents, setup-stallionnz-skills, improve-codebase-architecture).
- Curated eval sets for the remaining 28 skills (all 53 skills now have curated evals; 136 eval items total).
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

### Audit fixes (2026-12-17)

- Evals now carry `type` and `should_trigger`; every skill has at least one near-miss eval (136 items total). `tools/run_evals.py` and `tools/validate.py` enforce this.
- `ask-stallionnz` is model-callable again; its duplicate Quick table is removed. `tdd` now teaches red-green-refactor everywhere, including its eval.
- `implement` and `dj-archive-track` ask before they commit. `dj-new-track` links `verify_track.py` and the templates.
- `android-cli` drops the Google LLC author metadata. `setup-ts-deep-modules` uses the shipped config file name.
- 16 skills now link their hidden support files from `SKILL.md`. `systematic-debugging` files moved to `references/`; author test artefacts deleted.
- New `tools/check_skill_files.py` check. Every skill has `license: MIT` and `agents/openai.yaml`.
- `dj-setup`, `dj-new-track`, `dj-archive-track` and `install_git_hooks.sh` support `--dry-run`.
- Docs: fixed stale claims in ADR 0002, README wording, `LICENCES.md` typo and compatibility table. Added DJ vs issue flow guidance.
- `.gitignore` covers scan outputs. Added unit tests under `tests/` and a `make test` target.
- Shared-tool copies are documented in `docs/MAINTENANCE.md`.

### New methods (2026-12-17)

- New `tools/check_triggers.py` offline trigger check. It scores 47 near-miss prompts against skill descriptions, with no model and no network. It fails when a prompt matches the wrong skill more than the named skill. Wired into `make check` and CI.
- `ask-stallionnz` now asks the agent to end with `Skill: <name>`. `docs/choosing-a-skill.md` now names `teach`, `to-questionnaire` and each `python-*` skill.
- New shared-rule registry `rules/guardrails.md` with five rules: `ask-before-commit`, `no-secrets-in-commits`, `no-secrets-in-output`, `verify-before-claim` and `route-with-router`. Each rule has one sentence.
- New `tools/check_rules.py` drift check. It fails when a skill states a rule without citing `rule:<id>`, or cites an unknown rule. Skills now cite the rule IDs. Wired into `make check` and CI. `ask-stallionnz` now adds the rule ID to the `Skill:` line.
- New `docs/research/section-4-proposals.md` note records why most section 4 ideas were skipped and lists four new methods.
- `research` sample link no longer looks like a dead link. `improvement-advisor` typo fixed. `project-xray`, `improve-codebase-architecture` and other skills link their references and state their scope.
- `per-skill` additions: examples, links and guardrails across most skills (see the audit report).

### Living docs check (2026-12-17)

- New `tools/check_docs.py` and `tools/docs_check.json`. The check verifies links, stale phrases and required phrases across 14 living docs. Wired into `make check` and CI.
- `docs/smoke-test.md` now lists `tools/check_rules.py` and `tools/check_docs.py`, and states the current count of 136 eval items.
- `living-docs-check` engine: links in docs below the repo root now resolve from the doc's own folder.

### Rule check fails closed (2026-12-17)

- `tools/check_rules.py` now fails when it finds zero `rule:<id>` citations, so a broken scan cannot pass.
- New tests cover rule drift, an unknown rule ID and zero citations.

### Rule IDs in installed skills (2026-12-17)

- `ask-stallionnz` now lists each shared rule ID with its sentence, so an installed copy can explain a `rule:<id>` line without the repo `rules/` folder.
- New test checks that every registry rule ID and sentence appears in `ask-stallionnz`.

### Check policies recorded (2026-12-17)

- `TESTED.md` notes the 4 known trigger tie warnings and when to revisit them.
- `rules/guardrails.md` records that the rule scan covers `SKILL.md` files only.

### More failure-path tests (2026-12-17)

- New test checks that a near-miss naming an unknown skill fails.

### Split-line rule bypass fixed (2026-12-17)

- `tools/check_rules.py` joins wrapped lines in a paragraph before matching, so a rule split across two lines must still cite its ID.
- New test covers the split-line case.
