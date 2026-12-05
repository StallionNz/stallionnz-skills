---
name: project-xray-deep-scan-triscale-audit
description: Run a comprehensive multi-scale audit of a whole project — macro scan of the tree, micro scan of every file, pico scan of every character, symbol and number — then critique it three times (direct pass, independent persona passes, then a synthesis of the critiques) and write a conductor-ready SCAN_REPORT markdown file in the project root. Use whenever the user wants a whole-project audit, deep or comprehensive scan, end-to-end repo review, a what-to-improve/upgrade/add report, a UI-GUI-UX-GUX review, or a multi-persona critique of a codebase — including when they only say "x-ray this project", "scan everything", "audit this properly", "tell me what to fix and build next", or hand over a fresh or inherited repository with no specific question. Prefer it over a single-pass review when the request covers a whole project rather than a diff or one file.
---

# Project X-Ray — tri-scale deep scan and audit

Produce one artifact: `SCAN_REPORT_<PROJECT>_<YYYYMMDD>.md` in the scanned project's
root — a scan that honestly covers every file and every character, three critique
passes deep, and shaped so its findings can be turned into conductor tracks.

## 0. What makes this skill work

Three ideas carry the whole thing. Read them before starting, because the phases
below only make sense in their light.

**1. Coverage has two halves, and only one of them fits in a context window.**
A 700-file project is roughly 1.5M tokens of source. No agent reads that in one pass,
and an audit that *claims* to have read everything while sampling is worse than an
audit that admits it sampled, because the reader trusts it. So: the bundled
`xray_sweep.py` walks every file, reads every byte, and profiles every character
mechanically — that half is genuinely exhaustive. The semantic half (judgement,
critique, recommendations) is then spent on tiers and, when the harness allows,
delegated per module. The report states exactly which files received which treatment.

**2. A finding without evidence is an opinion.** Every item in the report names a
`file:line`, the consequence, and a command that proves it. Anything you cannot
evidence gets cut, not softened. The sweep exists largely so findings can be checked
against a mechanical fact rather than a reading impression.

**3. Three passes, run independently, then reconciled.** Pass A is a direct critique.
Pass B is 5–7 personas who are *not allowed to see each other's work*, so their
disagreements are real rather than decorative. Pass C critiques the critiques:
dedupe, resolve contradictions, sweep for what everyone missed, and rank. Then — and
only then — pick the best options. Running them in that order is what turns a list of
observations into a short list of decisions.

---

## 1. Phase 0 — instrument the project

Run the sweep first. It is read-only and takes well under a minute for a normal
project.

```bash
python <skill-dir>/scripts/xray_sweep.py --root . --out _xray_scan
```

- Pass `--temp` to write artifacts into an isolated OS temporary directory instead
  of `_xray_scan/`, preserving a pristine worktree.
- Pass `--diff <base-ref>` to scope the sweep to files changed against `<base-ref>`
  plus uncommitted edits (falls back to a full sweep outside git repos).

Outputs, all inside `_xray_scan/` (or the `--temp` directory, never inside source directories):

| File | Use |
|---|---|
| `digest.md` | bounded summary — **read this first** |
| `inventory.json` | full per-file records + aggregates — query it, do not read it whole |
| `files.tsv` | one row per file (tier, lang, bytes, lines, chars, max_line) — grep it for follow-up |

Then, before anything else, do these five checks. Each one prevents a specific way
this kind of audit goes wrong:

1. **Read `bulk_dirs` in the digest.** These trees (and git-ignored directories)
   were counted but not read (`.venv`, `node_modules`, `target`, `dist`, `build`,
   `*.git-ignored`). Confirm each one is genuinely machine output. A directory
   like `packages/` or `bin/` that holds authored code is a false negative that
   would silently gut the audit — re-run with `--force-include packages,bin` and
   say so in the report.
2. **Read `Enforced gates & active tooling` (Tooling wins ties).** Anything an
   active linter, formatter, typechecker, or CI workflow already enforces (`ruff`,
   `mypy`, `eslint`, `clippy`) is not a line-by-line finding. Report missing or
   broken gates, not individual style violations a configured tool already catches.
3. **Read the coverage table.** Tier 1 files are the ones that must be read in full.
   Note the token estimate; it decides whether Phase 2 is a solo pass or a delegated one.
4. **Check git state.** `dirty` files mean the tree is mid-change: say so in the
   report header, because findings against uncommitted work may not survive.
5. **Note the anomalies and credential hits.** These are mechanical facts the later
   passes must account for, and the credential sites must be verified by hand before
   being reported (the scanner matches *shapes*; a test fixture that deliberately
   contains an AWS key shape is not a leak, and saying it is will cost the report its
   credibility).

**Credentials rule — non-negotiable:** the sweep records only path, line and pattern
name; never echo a matched value into the report, the terminal, or a commit message.
If you need to confirm one, describe its shape, do not reproduce it.

**Read-only rule:** the scan must not modify the project. The only writes are
`_xray_scan/` and the report itself. If `_xray_scan/` is not already ignored, offer to
add it to `.gitignore` — do not do it silently.

---

## 2. Phase 1 — macro scan

Zoom out. From the digest plus targeted reads of the manifests, README, CI config and
package definitions, describe the project as one artifact: what it is, how it is
built, how it is tested and shipped, where its mass sits, and what is conspicuously
absent (no CI, no lockfile, no changelog, no license, 400 MB of binaries in version
control, two entry points that disagree).

Read `references/scan-taxonomy.md` §Macro for the questions that produce findings.
Verify every macro claim against the tree before writing it — "there is no CI" is
cheap to check (`ls .github/workflows`) and expensive to get wrong.

Deliverable: §3 of the report.

---

## 3. Phase 2 — micro scan, every file

Every file already has a mechanical record. This phase adds judgement to the files
that deserve it.

**Read every Tier 1 file in full**, and Tier 2 files where they carry claims (docs
that describe behaviour, config that changes behaviour, tests that define it). Tier 3
gets inventory-level reasoning only — you do not read a 390 MB `.pdb`, but you do ask
why it is checked in.

**How to cover Tier 1 when it exceeds the context window.** Do not quietly sample.
Pick one:

- **Delegate by module (best, when the harness supports subagents).** Give each
  subagent: the digest, one module's Tier 1 file list, the finding record shape, and
  the instruction to return findings with `file:line` evidence. One subagent per top
  directory, run in parallel. Then merge, and record in the coverage ledger which
  module each pass covered.
- **Passes over the tree.** Read module by module across several passes, keeping a
  running ledger in `_xray_scan/findings.md` so nothing is lost between passes. Group
  by directory, and finish a module's findings before moving on.
- **Focus runs (for very large trees).** `--focus <subdir>` produces a scoped digest
  per module; combine several into the same report.

Whatever you choose, the coverage ledger in §2 of the report must state it. A partial
scan that says it is partial is a usable artifact; the same scan presented as complete
is a trap for whoever acts on it.

Per-file questions live in `references/scan-taxonomy.md` §Micro. The highest-yield
ones: what calls this (grep the symbol before judging it), how does it fail, what
crosses a trust boundary here, is there a test that fails if this breaks, and which
comment now lies about the code.

Deliverable: §4 of the report.

---

## 4. Phase 3 — pico scan, characters, symbols, numbers

The sweep already profiled every character. This phase interprets those tables and
verifies anything you intend to report.

- **Characters:** invisible/bidi codepoints, homoglyphs in identifiers, smart quotes
  or NBSP *inside source*, BOM, mixed or CRLF-only line endings, mixed tab/space
  indentation, missing final newline. Each has a distinct consequence — hiding code
  from review, defeating grep, breaking a compared string, breaking a parser.
- **Symbols:** identifier naming and consistency, string literals used as control flow
  in several places instead of one constant, regex fragility (unanchored validation,
  catastrophic backtracking), exported surface that should be private.
- **Numbers:** magic constants (timeouts, ports, sizes, retries, thresholds), unit
  mismatches (ms vs s, bytes vs MiB), off-by-one on range checks and pagination,
  float equality, integer overflow, hardcoded protocol versions and binary offsets.

Distinguish informational from dangerous: accented Latin in a test fixture is normal
(a string literal); a Cyrillic letter in an identifier is not. The report has separate
rows for exactly this reason, and conflating them buries the real hit.

Verify with targeted reads/greps, not the digest. Patterns are in
`references/scan-taxonomy.md` §Pico.

Deliverable: §5 of the report.

---

## 5. Phase 4 — Pass A, the direct critique

Now critique. Group findings under four tags, and use all four deliberately:

| Tag | Means | Test |
|---|---|---|
| `[improved]` | What exists is worse than it should be | There is an observable defect, cost or friction in code that is already written |
| `[upgraded]` | Same capability, materially better tier | Rewrite, re-architecture, hardening, performance — the feature stays, its quality class changes |
| `[new feature]` | Capability that does not exist | Users (or the domain) need something the project cannot do at all |
| `[UI/GUI/UX/GUX]` | The interface layer | Visually / the desktop shell / the flow and accessibility / the generative-adaptive layer (AI-driven or assistive surfaces, and what happens when they are wrong, slow, or offline) |

Each finding uses the record shape in `references/report-template.md` §6 — evidence,
consequence, confidence with its reason, impact/effort/risk, proposed change, verify
command, proposed track. If a tag produced nothing, say so with the count that
supports it ("no `[new feature]` findings: the API surface already covers the domain"
beats silence, which reads as unexamined).

Prefer ten evidenced findings to sixty observations. Then run two mandatory checks
before writing any Pass A finding down:

1. **Taste filter:** Is any finding really a matter of taste masquerading as a defect,
   or something already enforced by a configured linter/formatter? Cut it, or demote
   it to an explicit "noted, not recommended" line.
2. **Single-Agent Refutation Protocol (Devil's Advocate Governor):** In your drafting
   or thinking space before committing Pass A text, spend one deliberate counterevidence
   step on every candidate finding:
   - *Invert the hypothesis:* Assume the code is safe and correct. Search the repo for
     upstream sanitizers, middleware, type invariants, or config defaults that neutralize
     the defect.
   - *Verify caller reachability:* Grep all callers across routes, CLIs, and tests to
     confirm untrusted or invalid data can actually reach the cited line.
   - *Check error recovery:* Confirm callers do not already catch and recover cleanly.
   - *Separate `needs_validation` from confirmed defects:* If a hypothesis depends on a
     decisive fact missing from the repository (live deployment config, external service,
     hardware state), label it `needs_validation` with an explicit exposure tag
     (`public`, `boundary`, or `internal`) and the missing fact — never guess severity or
     impact.

Deliverable: §6 of the report.

---

## 6. Phase 5 — Pass B, independent persona critiques

Read `references/personas.md`. Choose personas that fit what the project actually is —
always include at least one whose job is to *use* it and one whose job is to *break* it,
because those two produce the findings nobody else finds.

**Token Governor & Execution Strategy:**
- **Multi-agent execution (subagents available) or full-roster benchmark runs:** Dispatch
  5–7 independent personas in parallel clean contexts, giving each only its persona
  card, the sweep digest, and Pass A. Never let personas read each other's output.
- **Single-agent execution (single context window without subagents):** Running 7
  sequential personas inside one context burns ~60k–100k tokens and causes
  autoregressive self-priming (seven echoes of the same voice). If context budget is
  constrained and the user did not explicitly request 5+ personas, run a focused
  **Tri-Persona / Dual-Persona Governor**: (1) *Adversary / Breaker* (input bypasses,
  boundary failures, resource exhaustion), (2) *Principal Maintainer / Operator*
  (operational fragility, maintenance traps, blast radius), and (3) *Interface / Domain
  Operator* (end-user workflow, states, recovery). Preserve the full 5–7 persona roster
  whenever subagents are available or full Pass B depth is requested.

Rules that make this pass worth running:

1. **Independence.** Each persona writes without seeing the others. When subagents are
   unavailable, write each persona in a clean isolated stretch without rereading earlier
   persona sections. Personas that read each other just amplify the same opinion.
2. **One unique finding each** — something no other pass raised, with evidence.
3. **One named disagreement each** — a Pass A finding the persona believes is wrong,
   over-rated, or harmful. Zero disagreements across all personas means Pass A was too
   vague; go back and sharpen it.
4. **Honest ignorance.** Each persona states what its lens cannot judge, so the reader
   can weigh its opinion. A UX persona ruling on Rust lifetimes is noise, and saying
   so is more useful than an opinion.

Deliverable: §7 of the report.

---

## 7. Phase 6 — Pass C, synthesis (the critique of the critique)

This is where the report earns its keep. Six moves, in order:

1. **Deduplicate** — merge findings that share a root cause, and keep the strongest
   evidence for each. Three personas noticing the same silent-except is one finding.
2. **Find and resolve contradictions** — persona A recommends X, persona B says X is
   harmful. Resolve with evidence, the project's own constraints (its docs, style
   guides, and any conductor `product-guidelines.md` / `tech-stack.md`), and cost —
   not by compromise. Record the resolution and the reason; an unresolved
   contradiction in a report is worse than either position.
3. **Blind-spot sweep** — check the mechanical surfaces against the findings: are the
   untested-file list, the CRLF/encoding anomalies, missing CI, marker debt and the
   duplicate-content bytes all accounted for by some finding? Whatever is not is
   itself a blind spot worth reporting.
4. **Score and rank** — impact 1–5, effort 1–5, risk 1–5, confidence 1–5, and note
   dependencies. Rank by impact ÷ (effort × risk), then confidence.
5. **Record rejections** — the plausible options that were considered and dropped, and
   why. This is what stops the next scan re-proposing them.
6. **Name the one thing** — the single highest-value action, in one sentence.

Deliverable: §8 of the report.

---

## 8. Phase 7 — write the report

Copy the structure from `references/report-template.md` and write it to the project
root:

```
SCAN_REPORT_<PROJECT>_<YYYYMMDD>.md
```

`<PROJECT>` is the root directory name, sanitized for the filesystem (colons, slashes
and spaces are not welcome in filenames); `<YYYYMMDD>` is today's date, so repeat
scans coexist instead of overwriting each other. If a report for today already
exists, add a suffix rather than clobbering it — someone may be mid-review.

Fill every placeholder. "Unknown" is acceptable where you genuinely do not know;
a blank is not, because a blank reads as "fine". Cite real paths — if you are not
sure a path exists, check it before writing it, and never invent a `file:line`.

Then validate the report before delivering it. This is the last chance to catch the
failure mode that discredits an otherwise good audit — a citation that points at a
line the file does not have:

```bash
python <skill-dir>/scripts/check_report_citations.py --report SCAN_REPORT_*.md --root .
```

It resolves every `path:line` against the tree (including backticked citations,
markdown links, and unique shorthands), reconciles minor line drift via `**Evidence:**`
snippets, rejects line numbers past end-of-file and ambiguous basenames, and confirms
the required sections, all four tags, and Pass A finding fields are present. Use
`--report -` to validate drafted markdown from stdin, `--relaxed-lines` on active
branches with uncommitted edits, and `--sarif <file>.sarif` to export Pass A findings
to SARIF v2.1.0. Fix what it reports rather than deleting the citation — a finding whose
evidence cannot be resolved is a finding that has not been verified.

---

## 9. Phase 8 — conductor handoff

Read `references/conductor-bridge.md`. Detect the conductor installation, decide the
`{{CONDUCTOR_STATUS}}`, and write §9 in the portable track table either way.

Then **ask the user** which findings should become tracks, and scaffold only those.
Creating tracks is a change to the project's own registry (`conductor/tracks.md`,
`conductor/product.md`) — an unrequested track is pollution, so permission comes
first. When scaffolding, fill `spec.md` and `plan.md` from the findings as the bridge
file describes, including the manual-verification checkpoint line each phase needs.

---

## 10. Reporting back to the user

Keep the chat summary short and decision-oriented: the report path, the coverage
numbers (**files profiled**, **files read in full**), the top three ranked options,
and any limitation that changes how the report should be read. Do not paste the report
into the conversation — it is a file, and its job is to be read in a viewer or an
editor. Mention the raw artifacts (`_xray_scan/`) so the numbers can be re-derived.

If the user asked for a specific scale only ("just the character-level pass"), run
that phase and skip the rest — but say which passes you skipped, since the synthesis
is what usually produces the ranking.

## Reference files

- `references/scan-taxonomy.md` — what to look for at macro, micro and pico scale
- `references/personas.md` — the Pass B roster, how to run personas independently
- `references/report-template.md` — the exact report skeleton and finding record shape
- `references/conductor-bridge.md` — tag→track mapping, scaffold command, how to fill
  the generated spec and plan
- `scripts/xray_sweep.py` — the deterministic multi-scale sweep (read-only)
- `scripts/check_report_citations.py` — validates the finished report's citations and
  structure before delivery
