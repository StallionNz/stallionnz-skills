---
name: living-docs-check
description: Build and run a checker that keeps project docs honest against the code. Use when docs, plans or feature lists go stale, or when asked for a doc check or linter.
license: MIT
---

# Living docs check

Keep docs that describe a moving codebase from drifting.

## How it works

- `scripts/check_docs.py` is a stdlib-only Python checker.
- A JSON config lists the docs, tables and claims to check.
- Drift exits 1 and prints `path:line: message`.

## Steps

1. Read the docs. List claims that can be checked against code or build files: status marks, versions, test counts, links and cross-references. Drop claims that nothing in the repo can contradict.
2. Write the JSON config first. For each claim, choose what can prove it wrong. See `references/config.md`.
3. Copy `scripts/check_docs.py` into the target project, for example `tools/check_docs.py`. Put the config at `tools/docs_check.json`. See `references/checks.md`.
4. Prove each rule by breaking it. Make the drift the rule should catch, confirm exit 1 and a clear message, then restore it. The small fixture is here:
   ```bash
   python <skill-dir>/scripts/check_docs.py --root <skill-dir>/evals/fixtures/drift --config <skill-dir>/evals/fixtures/drift/docs_check.json
   ```
5. Ask the user before installing the commit hook. The hook template is [scripts/git-hooks/pre-commit](scripts/git-hooks/pre-commit):
   ```sh
   sh <skill-dir>/scripts/install_git_hooks.sh
   ```
   On Windows, run this in Git Bash or WSL. Also add the check to CI when the project has CI.
6. When a check fires on purpose, skip that line or path in the config. Do not weaken the rule for everything.

## Checks you can build

- Feature list and backlog agree on done/open.
- README claims match the feature list.
- Plan steps match their backing items.
- Versions match build files.
- Test counts and class lists match the tests.
- Links, section refs and class names exist.
- Old phrases do not return.

## Guardrails

- Ask before installing a hook or changing CI. Mention `git commit --no-verify` for a one-off bypass.
- Do not overwrite an existing config or hook without showing the change.
- Do not change docs to match a broken check. Decide which side is wrong with evidence.
- Do not print secrets from build files or env content (`rule:no-secrets-in-output`).
