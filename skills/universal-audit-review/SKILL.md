---
name: universal-audit-review
description: Audit or review a diff, branch, repo, security boundary, spec, API, performance path or UI with evidence and clear findings. Use when asked to review, audit, check or run a pre-ship gate.
license: MIT
---

# Universal audit and review

Choose one mode, read its references, then work. An audit gives findings and a verdict. It does not edit code.

## Pick a mode

| Mode | Use for | Output |
| --- | --- | --- |
| `diff` | PR, branch, commit, staged or uncommitted changes | chat report |
| `repo` | whole project audit | `AUDIT_<PROJECT>_REPO_<date>.md` |
| `security` | security review, trust boundary | `AUDIT_<PROJECT>_SECURITY_<date>.md` |
| `spec` | does code match the issue or spec | chat report |
| `perf` | slow code, memory, throughput | chat report |
| `ui` | screens, UX, accessibility | chat report |
| `api` | OpenAPI, gRPC, migrations, breaking changes | chat report |
| `release` | ready to ship, dependencies, CI | chat report |

If no mode is named, use `diff` when there are uncommitted changes or a base ref, otherwise `repo`.

Read the references for your mode:
- `references/modes.md` - steps and scope for each mode
- `references/checklists.md` - what to check
- `references/finding-standard.md` - what makes a finding valid
- `references/report-format.md` - report shape and file names
- `references/security-pipeline.md` - deep security mode
- `references/reception.md` - how to handle findings from others
- `references/sources.md` - where the rules came from

## Rules

1. **Read-only.** Do not fix, commit, push or change issues unless asked.
2. **Evidence or remove it.** Every finding needs `path:line`, a real trigger, and the consequence.
3. **Keep scope.** In `diff` mode, report what this change breaks. List older problems under "Pre-existing".
4. **Keep checks separate.** Correct, safe, fast, tested, standards and spec each stand alone.
5. **Severity needs proof.** If a fact is missing, mark it `needs_validation` with an exposure tag and no severity.
6. **Verify again.** Re-check each confirmed finding in a separate pass or an adversarial re-read. Merge duplicates by root cause.
7. **State coverage.** Record what you read in full, skimmed or not at all.
8. **Check citations before sending.** Use `scripts/check_citations.py`.
9. **Never print secrets.** Record path, line and pattern name only (`rule:no-secrets-in-output`).
10. **Stay in the sandbox.** Do not run code against live services, production data or the network.
11. **Use plain English.** Explain technical terms once.
12. **Tools win ties.** Do not report style issues a linter or CI already catches.

## Steps

1. **Scope:** name the target, base ref, files and assumed load.
2. **Mechanise:** run the sweep.
   ```bash
   python <skill-dir>/scripts/audit_sweep.py --root . --temp
   ```
   For a diff:
   ```bash
   python <skill-dir>/scripts/audit_sweep.py --root . --diff <base-ref> --temp
   ```
   Read `digest.md` first. Query `inventory.json` for details. Confirm skipped bulk folders are machine output.
3. **Read:** spend time on entry points, auth, money, data writes, concurrency, migrations and callers of changed code. Mark every file as read, skimmed or unread.
4. **Judge:** walk the checklist. Drop findings that are guesses, taste, tooling-enforced, unreachable or pre-existing. Keep a discard list.
5. **Verify:** merge duplicate causes, give each a stable id, and re-check it. Run:
   ```bash
   python <skill-dir>/scripts/check_citations.py --report <report>.md --root .
   ```
   Use `--report -` for stdin reports, `--relaxed-lines` for active branches, `--sarif` for SARIF, or `--github-pr` for PR comments. Fix rejected citations; do not delete them to pass.
6. **Report:** lead with the verdict. Write a file for `repo` and `security` modes, and answer in chat for the others unless asked for a file. State what you did not check.

## Before you send

- Scope, base ref and assumed load are stated.
- Every file is in the coverage list.
- Every finding has evidence, scenario, consequence, fix and confidence.
- Numbers are measured, not guessed.
- Uncertain items are separate and unranked.
- Rejections and gaps are listed.
- No secret value appears anywhere (`rule:no-secrets-in-output`).

## Handling findings from others

Read `references/reception.md`. Check first, restate the issue, push back with evidence when needed, and never weaken a test or check to make a finding go away.
