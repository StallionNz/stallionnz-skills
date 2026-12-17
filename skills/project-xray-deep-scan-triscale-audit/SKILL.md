---
name: project-xray-deep-scan-triscale-audit
description: Run a full project audit at three scales, critique it three times and write a dated SCAN_REPORT file. Use when the user wants a whole-project scan, deep review or list of what to fix and build next.
license: MIT
---

# Project X-ray

Produce one report file: `SCAN_REPORT_<PROJECT>_<YYYYMMDD>.md` in the scanned project root. Use `universal-audit-review` for a diff, security, API, performance or UI review. Use this skill for a whole-project scan with a dated report.

## Rules

- Cover every file and every character in the mechanical scan. In the judgment passes, say exactly which files you read in full.
- Every finding needs `file:line` evidence, a clear consequence, and a command to verify it. Remove anything you cannot prove.
- Never print secrets (`rule:no-secrets-in-output`). Record the path, line and pattern name only.
- The scan is read-only. The only writes are `_xray_scan/` and the report. Ask before changing `.gitignore`.
- Delete `_xray_scan/` after the report, or add it to `.gitignore`.

## Phase 0: run the sweep

```bash
python <skill-dir>/scripts/xray_sweep.py --root . --out _xray_scan
```

Use `--temp` for a temp folder. Use `--diff <base-ref>` for a change-only scan.

Read `_xray_scan/digest.md` first. Query `inventory.json` for details. Then check:

1. `bulk_dirs`: make sure skipped folders are machine output, not real code.
2. Enforced tools: do not report style issues a linter or CI already catches.
3. Coverage table: find the tier 1 files you must read in full.
4. Git state: note uncommitted changes in the report.
5. Anomalies and credential hits: verify by hand. Never copy a secret value (`rule:no-secrets-in-output`).

## Phase 1: macro scan

Describe the whole project: what it is, how it builds, tests and ships, and where the code and size sit. Also note what is missing, such as CI, a lockfile, a changelog or a licence. Verify each claim before writing it (`rule:verify-before-claim`).

## Phase 2: micro scan

Read every tier 1 file in full. Read tier 2 files that carry important claims or behaviour. For tier 3, use the inventory and ask why large files exist. If tier 1 is too big for one context, use sub-agents for each module. Or work in modules across passes and keep a list in `_xray_scan/findings.md`. Never hide sampling.

## Phase 3: pico scan

Review the sweep's character, symbol and number tables. The full list is in [references/scan-taxonomy.md](references/scan-taxonomy.md). Look for hidden/bidi characters, smart quotes in source, mixed line endings, missing final newline, string control flow, fragile regex, magic numbers and unit mistakes. Verify with targeted reads.

## Phase 4: direct critique (Pass A)

Tag findings as:

- `[improved]` existing code has a defect or cost.
- `[upgraded]` same feature, better quality or performance.
- `[new feature]` a missing capability users need.
- `[UI/GUI/UX/GUX]` interface, usability, accessibility or adaptive behaviour.

Each finding needs the record fields in `references/report-template.md`: evidence, consequence, confidence, impact/effort/risk, proposed change, verify command and proposed track. Say so if a tag has no findings. Apply a taste filter and try to disprove each finding before keeping it. Mark uncertain items `needs_validation` with an exposure tag.

## Phase 5: persona critiques (Pass B)

Read `references/personas.md`. Pick 5 to 7 personas when sub-agents are available, mostly independent. With one context, use 2 or 3 personas such as breaker, maintainer and user. Each persona must give one new finding, one disagreement with Pass A, and state what it cannot judge. Keep them independent.

## Phase 6: synthesis (Pass C)

Do these steps in order. Merge duplicate findings. Fix contradictions with evidence. Check for blind spots against the machine data. Rank by impact / (effort x risk), then by confidence. List rejected options. Name the single best next action.

## Phase 7: write and check the report

Copy the structure from `references/report-template.md` into the root file name above. Fill every field. Use `Unknown` only when you truly do not know. Validate citations:

```bash
python <skill-dir>/scripts/check_report_citations.py --report SCAN_REPORT_*.md --root .
```

Fix every citation it rejects.

## Phase 8: DJ handoff

Read `references/dj-bridge.md`. Detect whether `dj/` exists and record the status in the report. Ask the user which findings should become tracks before creating any.

## Reply to the user

Give the report path, files profiled, files read in full, the top three ideas, and any limit that changes how to read the report. Do not paste the whole report in chat. Mention `_xray_scan/`.
