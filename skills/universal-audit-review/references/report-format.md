# Report format

One rule above all: **lead with the answer**. The reader should know what to do
in the first screen and be able to check it in the rest.

Deliver a file when the mode says so (`repo`, `security`), when the user asks
for one, or when the report is too long to read inline. Otherwise answer inline
and skip the file — an unrequested report in a repository is a cost.

---

## Inline report

```markdown
## Review: <what this is>

**Scope:** <files/paths reviewed>
**Base:** `<ref>` (merge-base `<sha>`), <N> commits, worktree clean/dirty
**Load assumed:** <one local user | N concurrent clients | CI batch> — from <where you learned it>

### [P1] <imperative title> — `path/to/file.py:123`

- **Axis:** security
- **Verdict:** confirmed
- **Evidence:** <what the code does, quoting the relevant condition or call>
- **Scenario:** <input/state/sequence> → <wrong result>
- **Consequence:** <who is hurt and how, or "if we skip it: ...">
- **Fix:** <smallest change; one sentence plus a line of code if needed>
- **Verify:** `<command or test that would fail before and pass after>`
- **Confidence:** high — <why>

### [P2] ...

**Pre-existing (not introduced here):** <one line each, or "none found">

**Needs validation:**

| # | Hypothesis | Exposure | Missing fact | Safe way to resolve |
|---|---|---|---|---|
| 1 | ... | public \| boundary \| internal | ... | ... |

**Coverage:** <N> files read in full, <M> skimmed, <K> not read (<which>)

Verdict: fix 1 and 3 before merge.
Not checked: <the one thing that mattered and you could not check>
```

If nothing qualifies:

```markdown
## Review: <what this is>

**Scope:** ...
Looks good. <One line on what you checked.>
Verdict: ship.
```

Never invent a finding to make the report look thorough.

---

## File report (`repo` and `security`)

Filename: `AUDIT_<PROJECT>_<MODE>_<YYYYMMDD>.md` in the project root, where
`<PROJECT>` is the root directory name sanitised for a filesystem, `<MODE>` is
`REPO`, `SECURITY`, or the mode name in caps. If today's file exists, add `-2`
rather than overwriting it — someone may be mid-review.

```markdown
# Audit: <project> — <mode> — <YYYY-MM-DD>

**Scope:** <paths, exclusions and why>
**Source ref:** `<commit>` on `<branch>`; worktree clean/dirty
**Load assumed:** <...>
**Method:** <sweep + reading plan + verification passes actually run>

## Executive summary

| Severity | Count |
|---|---|
| critical | 0 |
| high | 2 |
| medium | 5 |
| low | 3 |

**Recommendation:** fix before next release / fix in this sprint / acceptable as is
**Coverage:** 118/143 files read in full (82%), 25 skimmed, 0 unread in scope
**Confidence:** high for the read scope, medium overall

## What this project does

<Two or three sentences, plain English, plus the load it is built for.>

## Findings

### [P1] <imperative title> — `path/to/file.py:123`

- **Axis:** security | correctness | scale | tests | perf | lean | standards | spec | docs
- **Verdict:** confirmed
- **Evidence:** ...
- **Scenario:** ...
- **Consequence:** ...
- **Fix:** ...
- **Verify:** `...`
- **Confidence:** high — ...

## Needs validation

| # | Hypothesis | Exposure | Blocked at | Missing fact | Safe plan | Linked evidence |
|---|---|---|---|---|---|---|

## Rejected / considered and dropped

| Item | Why it was dropped |
|---|---|
| "Add a linter" | No consequence named; CI already runs `ruff`. |

## Coverage

| Area | Files | Treatment |
|---|---|---|
| `dfs/modules/` | 40 | full read |
| `packaging/` | 6 | skimmed |

Not read: <list, or "none in scope">

## Method and limits

- Sweep: `audit_sweep.py`, <N> files profiled, <bytes>
- Reading: <strategy>, <N> passes
- Verification: <independent pass / dedupe / citation check>
- Limits: <no live device, no production config, timing not measured, ...>

## The one thing

<The single highest-value action, one sentence.>

Verdict: <fix the two P1s, then ship | healthy | ...>
Not checked: <...>
```

"Unknown" is acceptable where you genuinely do not know. A blank is not — a
blank reads as "fine".

---

## Coverage ledger

Track it while working, not afterwards. Minimum columns: path or area, tier,
treatment (`full` / `skim` / `not read`), and the pass that covered it.

Rules:
- A file counted as profiled by the sweep is not a file that was judged. Report
  the two numbers separately (profiled, read in full).
- Delegated work is coverage too: record which module each subagent covered.
- If the run was scoped, say so; a scoped ledger never implies the rest is fine.
- If a budget or a crash cut the run short, the report says so in the first
  section and lists the gap.

---

## Machine-readable output

When the caller is a tool, a pipeline, or an agent, emit JSON instead of prose
(still keep the human summary). One record per finding, stable fingerprints:

```json
{
  "schema": "audit-findings/1",
  "scope": {"root": ".", "mode": "diff", "base": "abc123", "head": "def456"},
  "coverage": {"profiled": 214, "full": 96, "skimmed": 80, "unread": 38},
  "findings": [
    {
      "id": "A1",
      "fingerprint": "9f2c1c7a",
      "title": "Backup extraction writes outside the target directory",
      "axis": "security",
      "verdict": "confirmed",
      "severity": "high",
      "priority": "P1",
      "confidence": "high",
      "locations": ["dfs/modules/x/y.py:88-104"],
      "evidence": "member name from the archive is joined without validation",
      "scenario": "tar member named ../../etc/cron.d/x is written outside the output dir",
      "consequence": "a hostile backup overwrites files the user can write",
      "fix": "validate every member with the shared path helper before writing",
      "verify": "pytest tests/unit/test_archive_paths.py::test_rejects_traversal"
    }
  ],
  "needs_validation": [
    {
      "id": "NV1",
      "hypothesis": "...",
      "exposure": "public",
      "blocked_at": "...",
      "missing_fact": "...",
      "safe_plan": "..."
    }
  ],
  "rejected": [],
  "verdict": "fix A1 before merge",
  "not_checked": ["live device behaviour"]
}
```

Field rules: `schema` must be `"audit-findings/1"`; `verdict` ∈ {confirmed, needs_validation, rejected}; `severity` ∈
{critical, high, medium, low, info} and absent for anything not `confirmed`;
`priority` ∈ {P0..P3}; every location resolvable; `verify` never empty for a
confirmed finding; `exposure` ∈ {public, boundary, internal} on `needs_validation`.
Validate JSON reports with `python <skill-dir>/scripts/check_citations.py --report <report>.json --root .`.

---

## Tone

- Simple English: short sentences, everyday words, each technical term
  explained once.
- Imperative titles ("Reject archive members that escape the output directory"),
  not topics ("Path traversal issue").
- Numbers over adjectives: "23 callers", "2.4 s for 10k rows", "0 of 7 branches
  tested".
- One fix per finding. If the fix needs a plan, that is a separate
  recommendation.
- Say what is good when it is genuinely good. One line, specific, not flattery.
