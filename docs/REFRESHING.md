# Updating and removing skills

All 53 skills are maintained in-house by StallionNz under the MIT licence and
written in plain English.

## Updating a skill

1. Read `skills/<name>/SKILL.md` and its `README.md`.
2. Keep instructions short and clear. Keep commands, flags, file names and safety
   rules exact.
3. Keep the frontmatter contract: single-line `description` under 1024 characters
   with a `Use when` / `Use whenever` / `Use for` clause, and `name` equal to the
   folder name.
4. Keep or add a useful `evals/evals.json` case for the change.
5. Keep `LICENSE`, `LICENCES.md` and `provenance.json` in step (MIT, in-house).
6. Run `make check` and fix anything it reports.
7. Add a short note in `CHANGELOG.md` for a notable change.

## Renaming or removing a skill

Folder name is the install id (`--skill <name>`). Renames and removals affect
users.

1. Update the README row, regenerate the index, and update evals, links, docs and
   `provenance.json`.
2. Record the change in `docs/DEPRECATIONS.md` and `CHANGELOG.md`.
3. Never reuse an old id for a different skill.
4. Keep the same StallionNz MIT licence with any replacement.
