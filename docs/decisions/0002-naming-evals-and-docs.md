# ADR 0002: Names, curated evals and generated health docs

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The collection needed clearer routing, complete eval coverage, simple wording
and one consistent licence.

## Decisions

1. **Skill ids and licences use StallionNz branding** (`ask-stallionnz`,
   `setup-stallionnz-skills`, MIT © 2026 StallionNz). `LICENCES.md` and
   `provenance.json` record the same in-house licence.
2. **Renames/removals are recorded in `docs/DEPRECATIONS.md`** and `CHANGELOG.md`;
   old ids are not reused.
3. **Every skill has curated evals** (at least one prompt/expected output/
   expectations). Baseline auto-generated evals were upgraded for all skills on
   2026-12-15. `docs/EVALS.md` remains the generated coverage summary; the schema
   is `schemas/eval.schema.json`.
4. **`docs/HEALTH.md` is generated** by `tools/build_index.py` alongside
   `categories/` and `catalog.json`; hand edits fail `--check`.
5. **Per-skill READMEs include Invocation metadata** derived from frontmatter
   (`disable-model-invocation`, `argument-hint`) and a Local changes line that must
   match `provenance.json` (enforced by validation).
6. **`SKILL.md` files stay under 400 lines.** `tools/validate.py` keeps an
   exception list, which is currently empty. It warns over 200 lines to guard
   the prompt budget. Long detail goes in linked reference files.
7. **Repo-owned docs use British spelling and sentence-case table rows**; validation
   checks README table purposes end with a full stop and warns on American spellings
   in repo-owned docs/tools.

## Consequences

- Adding/updating a skill requires README, eval, licence/provenance and generated
  doc updates; `make check` enforces the mechanical parts.
- Model-harness eval results remain a manual/external step; the repo owns the specs
  and deterministic checks only.
