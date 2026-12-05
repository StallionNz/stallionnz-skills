---
name: universal-audit-review
description: Audits or reviews anything a software project contains — a diff, a branch, a whole repository, a security boundary, a spec, an API contract or migration, a performance path, or a UI — and returns evidence-backed, severity-ranked findings with an explicit coverage statement. Merges this machine's review and audit skills (differential-review, ponytail-review/audit, security-audit, rust-review, project-xray, two-axis code-review, improvement-advisor, review-agent, product-design audit) with OWASP secure-code-review, Google eng-practices and OpenSSF Scorecard practice. Use when asked to review a PR, commit or WIP change, audit a codebase, check security or trust boundaries, verify a spec, review performance or UI, run a pre-ship gate, or produce an audit report.
---

# Universal audit & review

One law, eight modes. Pick the mode, read the one reference it names, then work.
Nothing here edits code: an audit produces findings and a verdict, not a patch.

## 0. Pick the mode first

| Mode | Trigger | Artifact |
|---|---|---|
| `diff` | PR, branch, commit, "review this", staged/WIP changes | inline report |
| `repo` | "audit the codebase", "whole project", "what to fix next", inherited repo | `AUDIT_<PROJECT>_REPO_<date>.md` |
| `security` | "security review", "find vulnerabilities", trust boundary, pen-test posture | `AUDIT_<PROJECT>_SECURITY_<date>.md` |
| `spec` | "does this match the issue/spec", standards conformance | inline report |
| `perf` | "why is this slow", latency, memory, throughput | inline report |
| `ui` | flows, screens, UX, accessibility, "review my UI" | inline report |
| `api` | OpenAPI, Protobuf/gRPC, breaking changes, database migrations, semver | inline report |
| `release` | "ready to ship", pre-release gate, dependency and CI hygiene | inline report |

Default when unnamed: `diff` if there are uncommitted changes or a base ref,
otherwise `repo`. If the two readings would produce different work and the
difference matters (a 40-file diff versus a 2,000-file tree), ask one question.

Read now, and only now:
- `references/modes.md` — the chosen mode's exact steps and scope rules
- `references/checklists.md` — what to look for on every axis
- `references/finding-standard.md` — the bar a finding must clear
- `references/report-format.md` — the output shape and file naming
- `references/security-pipeline.md` — the deep security pipeline (`security` mode)
- `references/reception.md` — acting on findings you did not produce
- `references/sources.md` — what this skill merged, and from where

## 1. The law

These twelve hold in every mode. Mode files add steps, never exceptions.

1. **Read-only.** Findings and reports only. Do not fix, refactor, revert,
   commit, push, comment on a PR, or scaffold follow-up work unless asked.
2. **Evidence or delete.** Every finding cites `path:line`, names the concrete
   input or situation that triggers it, and states the consequence. No
   reproducible case, no finding — delete it rather than softening it.
3. **Blame the scope, not the world.** In `diff` mode report what the change
   breaks or leaves undone. Pre-existing problems go in a separate
   `Pre-existing (not introduced here)` list, never mixed into the verdict.
4. **Axes stay separate.** Correct, safe, holds under load, tested, fast, lean,
   standards, spec. One axis must not mask another: code can follow every
   convention and implement the wrong thing, or do exactly what was asked and
   break the project's rules. Do not rerank across axes into a single winner.
5. **No severity without demonstration.** Severity describes demonstrated
   impact, not plausibility. A hypothesis blocked by a missing fact is
   `needs_validation`, carries no severity, and is assigned an explicit
   exposure tag (`public`, `boundary`, `internal`) to guide engineering triage.
6. **Verify independently.** Every `confirmed` finding is re-checked by a pass
   that did not produce it — a fresh subagent when available, or a deliberate
   adversarial second read. In single-agent sessions, execute the Refutation Protocol
   in your drafting/thinking phase *before* committing the finding to the user-facing
   report (countering autoregressive self-priming). Deduplicate by root cause first.
7. **Coverage is a claim you must be able to defend.** Keep a ledger: read in
   full, skimmed, not read. A partial run reported as partial is usable; the
   same run presented as complete is a trap.
8. **Validate citations mechanically** before delivering (see §4). An
   unresolvable `path:line` discredits every other line of the report.
9. **Never reproduce a secret.** Record path, line and pattern name only.
10. **Stay inside the sandbox.** Inspect source freely. Execute target code
    only in an isolated, resource-limited environment with no external
    network; never probe live endpoints, shared services, production data or
    other people's systems. If the control is unavailable, do not execute.
11. **Plain English.** Short sentences, everyday words, every technical term
    explained once. The reader may not know this codebase.
12. **Tooling wins ties.** Anything a linter, type checker, formatter or CI
    gate already enforces is not a finding. Report the gate, not each line it
    would catch.

## 2. Six steps

**Scope** — resolve the exact target and comparison point. Record base ref,
worktree state, paths in scope, and the assumed load (one user on a laptop, or
many concurrent clients). Mode file has the commands.
*Exit: scope statement written down.*

**Mechanize** — run the sweep before reading anything judgmental:

- **Full repo audit (`repo`, `security`):**
  ```bash
  python <skill-dir>/scripts/audit_sweep.py --root . --temp
  ```
- **Targeted change / fast-path diff (`diff`, `spec`):**
  ```bash
  python <skill-dir>/scripts/audit_sweep.py --root . --diff <base-ref> --temp
  ```
  *(Pass `--temp` to write to an isolated temporary directory, preserving a pristine read-only worktree; or specify `--out _audit` to persist inside the project).*
  *(For trivial edits of < 3 files, skip the sweep script and go directly to Read).*

The sweep respects `.gitignore`, profiles relevant files, records size/language/tier/anomalies
and mechanical signal counts (suppressing test-assertion noise), plus git churn and test
mapping. Read `_audit/digest.md` first; query `inventory.json` rather than reading it whole.
Confirm that directories it counted as bulk output are really generated, not authored.
*Exit: coverage table and signal summary in hand.*

**Read** — spend judgement where mistakes cost most: entry points, trust
boundaries, money, auth, data writes, concurrency, persistence, migrations,
the change itself and every caller it can break. Scale by size:

| Target | Reading plan |
|---|---|
| < 20 files | read all of it, including tests and config |
| 20–200 files | full read of high-risk files, 1-hop context, skim the rest |
| 200+ files | surgical: critical paths only, delegate per module if available |

Read the diff *and* the code it touches — callers, callees, tests, docs,
deploy config. A change can break code it never edited.
*Exit: every in-scope file is classified as read, skimmed or unread.*

**Judge** — walk `references/checklists.md` axis by axis and draft candidates
broadly. Then kill: no concrete case, already shipped, tooling-enforced, taste,
unreachable, pre-existing, or unbounded ("rewrite everything") — each dies
here, and the discards are listed in the report.
*Exit: candidate list with evidence, plus the discard list.*

**Verify** — dedupe by root cause, assign a stable fingerprint, then re-check
each survivor independently in your drafting phase before outputting: does the cited line
exist and say that, does the trigger really reach it, is the impact the one claimed? Pick the
right verdict (`confirmed`, `needs_validation`, `rejected`). Run
`scripts/check_citations.py` on the drafted report (supports Markdown and JSON schema).
*Exit: report validates, and every unvalidated item is labelled.*

**Report** — follow `references/report-format.md`. Lead with the answer, keep
the verdict to one line, and state what was not checked. For `repo` and
`security` modes write the file, then summarise in chat; for the rest, answer
inline and write a file only if asked.
*Exit: artifact delivered, coverage numbers match the ledger.*

## 3. The bar

A finding survives only if all of these are true:

- It affects correctness, security, data, cost, operability, or the reader's
  ability to change the code.
- It is discrete and actionable — one root cause, one fix.
- The scenario is real in this repository at this commit, not in a generic
  application of the pattern.
- The author would fix it if they saw it.
- You can state how to verify the fix.

Priority is not severity is not confidence. Priority says what to do first,
severity says how bad it is, confidence says how sure you are. Full definitions,
the critical/high/medium/low/info anchors and the false-positive rules are in
`references/finding-standard.md`.

## 4. Validate before you deliver

```bash
python <skill-dir>/scripts/check_citations.py --report <report>.md --root .
```

It resolves every `path:line` against the tree (supporting Markdown and `audit-findings/1` JSON,
backticks, markdown links, and paths with spaces), performs semantic snippet reconciliation to
absorb line drift from active edits, rejects citations past end-of-file and ambiguous basenames,
and checks required sections and severity vocabulary. Pass `--sarif <file>.sarif` to export validated
findings to standard SARIF v2.1.0 for code scanning, or `--github-pr <file>.json` to generate ready-to-post
GitHub Pull Request Review comments with deterministic fingerprints. For active branches with uncommitted
line drift, pass `--relaxed-lines` to convert boundary mismatches into warnings. Fix what it reports; never
delete the citation to silence it. For an inline (non-file) report, pipe drafted markdown or JSON to stdin
with `--report -`.

Also confirm, before typing the verdict:

- [ ] Scope and base ref stated; assumed load stated
- [ ] Every in-scope file accounted for in the coverage ledger
- [ ] Every finding has evidence, scenario, consequence, fix, confidence
- [ ] Numbers (caller counts, timings, coverage) were measured, not estimated
- [ ] `needs_validation` items separated and unranked against confirmed ones
- [ ] Discards and "not checked" listed
- [ ] No secret value reproduced anywhere

## 5. If you are given findings instead of producing them

Read `references/reception.md`. Verify before implementing, restate the
technical requirement, push back with evidence when the reviewer is wrong, and
never weaken a test or a check to make a finding disappear.

## 6. Rationalizations to reject

| Excuse | Reality |
|---|---|
| "Small diff, quick review" | Size is not risk. Classify by what the lines touch. |
| "I know this codebase" | Familiarity is where blind spots live. State the baseline you built anyway. |
| "The tests pass" | Passing tests prove the tested paths; they say nothing about the untested risk. |
| "No tests, not my problem" | Missing coverage on risky code raises the severity; it is a finding. |
| "It's just a refactor" | Refactors break invariants. Treated as high risk until shown otherwise. |
| "The compiler/type checker caught it" | It proves the safe paths; it proves nothing about runtime state, inputs, or concurrency. |
| "Checklist item absent, so it's a vulnerability" | A missing best practice without a crossed trust boundary is advice, not a finding. |
| "This pattern is dangerous, probably exploitable" | Feels-wrong is not evidence. Give the input and the wrong result, or move it to `needs_validation`. |
| "I'll describe the findings in chat" | No artifact, no audit. Write it where the owner can act on it. |
| "The scan covered everything" | A sweep reads bytes. Only the read/skim/unread ledger says what was judged. |
| "Partial run, but the report looks fine" | Say partial, name the gap. Silent partials are the worst failure mode here. |
| "Reformatting is a finding" | Style lives in the formatter. Report what changes behaviour or comprehension. |
| "Users are fine because only we call it" | Verify the caller exists and the data can be trusted; same-principal impact is not a boundary crossing. |

## 7. Provenance

`references/sources.md` maps every rule above to the skill or standard it came
from, and lists what was deliberately left out (tool wrappers, single-language
skills, project-specific CVE advice). Read it when merging this skill with
another, or when a rule's authority is questioned.
