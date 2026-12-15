## What changed and why

<!-- One or two sentences. Link the issue if one exists. -->

## Type of change

- [ ] New skill
- [ ] Fix to an existing skill or script
- [ ] Repository tooling, docs or CI
- [ ] Rename / move / removal (state old and new install ids)

## Checklist

- [ ] `make check` passes (index strict check, validate, link check, evals)
- [ ] Every skill has `SKILL.md`, `README.md`, `evals/evals.json`, a licence file matching `LICENCES.md`, and a `provenance.json` entry
- [ ] Frontmatter has `name`, single-line `description` ≤ 1024 chars with an explicit `Use when` / `Use whenever` / `Use for` trigger
- [ ] Relative links resolve; no secrets or personal paths added
- [ ] Generated files (`categories/`, `catalog.json`, `docs/HEALTH.md`) are regenerated and committed
- [ ] If a skill was renamed or removed: README, docs, evals, provenance and cross-references updated
- [ ] If evals changed: `docs/EVALS.md` regenerated
- [ ] Every skill has the StallionNz MIT licence file
