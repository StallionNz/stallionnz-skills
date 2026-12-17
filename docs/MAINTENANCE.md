# Maintenance checklist

Run `make check` before every commit. On a quarterly check:

- [ ] Run `make check` and `python tools/run_evals.py --list`. Confirm 53 skills, 9 categories and eval coverage.
- [ ] Review `docs/HEALTH.md` for missing triggers, evals or licence files.
- [ ] Review `LICENCES.md` and `PROVENANCE.md`. Every skill should say MIT and in-house.
- [ ] Review `docs/EVALS.md`. Add or improve a case when you fix a bug.
- [ ] Check `docs/smoke-test.md` links and commands still work.
- [ ] Run `python tools/check_docs.py`. Update `tools/docs_check.json` when a doc claim or required sentence changes.
- [ ] Review open issues and PRs for skill ideas using `CONTRIBUTING.md`.
- [ ] Check that skill text is still plain English and has no stale paths or commands.

## When you change tools or scripts

- [ ] Keep `tools/` and `skills/*/scripts/*.py` standard-library only where possible.
- [ ] Run `python tools/validate.py`, `python tools/run_evals.py` and `python tools/check_docs.py`.
- [ ] Keep `Makefile`, `.github/workflows/check.yml` and `docs/smoke-test.md` commands in step.

## Shared and near-duplicate tools

Each skill installs on its own, so it carries its own tools. These copies must
stay in sync when you fix a bug in one:

- Citation checkers: `skills/improvement-advisor/scripts/check_citations.py`,
  `skills/universal-audit-review/scripts/check_citations.py` and
  `skills/project-xray-deep-scan-triscale-audit/scripts/check_report_citations.py`.
- Sweeps: `skills/universal-audit-review/scripts/audit_sweep.py` and
  `skills/project-xray-deep-scan-triscale-audit/scripts/xray_sweep.py`.
- Doc checks: `tools/check_docs.py` and `skills/living-docs-check/scripts/check_docs.py`
  (these two copies must stay identical; `tests/test_skill_scripts.py` checks this).

Each has a different report format and CLI, so do not merge them yet. Fix the
same root cause in every copy, and note the change in `CHANGELOG.md`.

## Release hygiene

- [ ] Update `CHANGELOG.md`.
- [ ] Tag a release for large changes; list breaking renames or removals.
- [ ] Commit generated files (`categories/`, `catalog.json`, `docs/HEALTH.md`).
