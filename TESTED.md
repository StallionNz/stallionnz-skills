# Tested with

Honest record of what has and has not been verified for this repository.

## Offline checks (verified)

- Environment: Termux/Android, Python 3.14.10, bash; no `make`, `pytest`, `shellcheck`, `claude` CLI or PyYAML assumed.
- Verified on 2026-12-15:
  - `python tools/build_index.py --check --strict` — pass
  - `python tools/validate.py` — pass (53 skills, 0 errors, 0 warnings)
  - `python tools/check_plain_english.py` — pass (0 errors, 0 warnings)
  - `python tools/check_links.py` — pass
  - `python tools/run_evals.py` — pass (all eval specs valid; deterministic fixture/script checks pass)
  - `python tools/new_skill.py` scaffolder tested in a throwaway repo copy
  - `python skills/living-docs-check/scripts/check_docs.py` fixture exits 1 with exactly two problems
  - `python skills/dj-setup/scripts/init_dj.py` + `verify_dj.py` pass in a throwaway directory and create `CHANGELOG.md`
  - `python skills/skill-creator/scripts/quick_validate.py` accepts all 53 skill folders without PyYAML
- Smoke-test steps 1–5 passed on 2026-12-15 (step 3 fixture exited 1 with the 2 expected problems; step 4 passed in a writable temp directory, since `/tmp` is not writable in this Termux environment).
- CI (`.github/workflows/check.yml`) mirrors the offline checks. Its `npx skills add ... --list` step is best-effort and could not be verified: `npx` exited 127 in this environment.

## Offline checks after audit fixes (verified)

- Environment: Windows, Python 3.14.6, Git Bash.
- Verified on 2026-12-17:
  - `python tools/build_index.py --check --strict` — pass
  - `python tools/validate.py` — pass (53 skills, 0 errors; shell syntax skipped with 5 Windows warnings)
  - `python tools/check_plain_english.py` — pass (0 errors, 0 warnings)
  - `python tools/check_links.py` — pass
  - `python tools/check_skill_files.py` — pass (92 files)
  - `python tools/check_triggers.py` — pass (53 skills, 47 near-miss routes checked, 6 skip near-misses, 4 tie warnings)
    - The 4 tie warnings are known and expected: a near-miss prompt scores the same as another skill. Do not edit a good description only to raise word overlap. Revisit a prompt only if a real mis-route shows up.
  - `python tools/check_rules.py` — pass (5 rules, 33 citations in 53 SKILL.md files, 0 warnings)
  - `python tools/check_docs.py` — pass (64 checks, 14 docs)
  - `python tools/run_evals.py` — pass (136 eval items)
  - `python -m unittest discover -s tests -v` — pass (18 tests)
  - `bash -n` on all 5 shell files — pass

## Offline checks after scan follow-up (verified)

- Environment: Windows, Python 3.14.6, Git Bash.
- Verified on 2026-12-18:
  - `python tools/build_index.py --check --strict` — pass
  - `python tools/validate.py` — pass (53 skills, 0 errors; shell syntax skipped with 5 Windows warnings)
  - `python tools/check_plain_english.py` — pass (0 errors, 0 warnings)
  - `python tools/check_links.py` — pass
  - `python tools/check_skill_files.py` — pass (93 files)
  - `python tools/check_triggers.py` — pass (53 skills, 47 near-miss routes checked, 6 skip near-misses, 4 tie warnings)
  - `python tools/check_rules.py` — pass (5 rules, 33 citations in 53 SKILL.md files, 0 warnings)
  - `python tools/check_docs.py` — pass (64 checks, 14 docs)
  - `python tools/run_evals.py` — pass (137 eval items)
  - `python -m unittest discover -s tests -v` — pass (21 tests)

## Not verified here

- Actual model-harness execution of the 53 evals (`evals/evals.json`); these are specs for an agent-in-the-loop runner.
- Trigger/selection behaviour in Claude Code, Codex, Cursor, Copilot or other harnesses.
- Network installation via `npx skills add StallionNz/stallionnz-skills` (CLI/network unavailable in the build environment).
- Windows execution of generated bash scripts/tools (POSIX/bash assumed; use Git Bash or WSL).
- Model-harness eval runs: not run here; the repo checks eval specs and deterministic cases only.
- Browser/visual checks of generated docs (no screenshot/browser review performed).
