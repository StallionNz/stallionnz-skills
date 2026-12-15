# Maintenance checklist

Run `make check` before every commit. On a quarterly check:

- [ ] Run `make check` and `python tools/run_evals.py --list`. Confirm 53 skills, 9 categories and eval coverage.
- [ ] Review `docs/HEALTH.md` for missing triggers, evals or licence files.
- [ ] Review `LICENCES.md` and `PROVENANCE.md`. Every skill should say MIT and in-house.
- [ ] Review `docs/EVALS.md`. Add or improve a case when you fix a bug.
- [ ] Check `docs/smoke-test.md` links and commands still work.
- [ ] Review open issues and PRs for skill ideas using `CONTRIBUTING.md`.
- [ ] Check that skill text is still plain English and has no stale paths or commands.

## When you change tools or scripts

- [ ] Keep `tools/` and `skills/*/scripts/*.py` standard-library only where possible.
- [ ] Run `python tools/validate.py` and `python tools/run_evals.py`.
- [ ] Keep `Makefile`, `.github/workflows/check.yml` and `docs/smoke-test.md` commands in step.

## Release hygiene

- [ ] Update `CHANGELOG.md`.
- [ ] Tag a release for large changes; list breaking renames or removals.
- [ ] Commit generated files (`categories/`, `catalog.json`, `docs/HEALTH.md`).
