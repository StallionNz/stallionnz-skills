# ADR 0001: Repository structure and source-of-truth rules

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The collection has 53 in-house skills maintained by StallionNz under the MIT
licence and written in plain English. The root README is hand-curated; the
category pages are generated from it plus frontmatter. There is no runtime or package build, only Markdown and standard-library
Python helper scripts. We need the repo to stay navigable and honest as skills are
added, refreshed or fixed.

## Decisions

1. **`README.md` is the source of truth for category membership and one-line
   purposes.** `categories/*.md` and `catalog.json` are generated; never edit them
   by hand.
2. **Folder name is the stable skill id.** Frontmatter `name` matches the folder.
3. **Every skill has `SKILL.md`, `README.md`, `evals/evals.json`, and a licence
   file recorded in `LICENCES.md`.** Validation enforces presence.
4. **Every skill uses the StallionNz MIT licence.** `LICENSE` and `LICENCES.md`
   record the same terms; `provenance.json` records the in-house source.
5. **`description` is a single line with an explicit trigger clause**
   (`Use when` / `Use whenever` / `Use for`); the trigger table is not truncated.
6. **Tooling is standard-library Python** so checks run anywhere with Python 3.10+
   (no PyYAML, pytest or network dependency).
7. **Root licence and all skill licences are MIT (© 2026 StallionNz).**
8. **Evals are specs first.** All 53 skills now have curated evals (83 items as of
   2026-12-15). Deterministic script checks run offline; agent-in-the-loop runs
   require a model harness and are tracked separately.
9. **Automation:** `make check` (and CI) runs strict index check, validation, link
   check and deterministic eval checks.
10. **Category names describe the work:** "Review, testing and debugging" includes
    `tdd`; categories are generated from README headings.

## Consequences

- Adding/renaming a skill requires README table + heading count + per-skill README +
  eval + licence/provenance updates; `tools/new_skill.py` scaffolds most of it.
- Trigger descriptions must be edited carefully to keep the one-line YAML rule.
- All skill text is plain English and each folder has the same MIT licence.
- Every skill has curated evals (83 items total).
