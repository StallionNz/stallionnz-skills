---
name: improvement-advisor
description: Turn a codebase, module, or feature into prioritized, evidence-backed recommendations — improvements to existing code, new features worth building, and proposals to reimplement an existing feature that has outgrown its design. Use this skill whenever the user asks what to improve or what to add next, asks how to make something faster, cleaner, safer, or more robust, asks for feature ideas or a roadmap rather than a diff, asks to rewrite or reimplement a feature properly, or asks for a review of a project they intend to act on — even if they never say the words suggestion or improvement.
---

# Improvement Advisor

Read a codebase, then tell the user what to change and why — in three tracks:

| Track | Question it answers | Evidence it needs |
| --- | --- | --- |
| **Enhance** | What already exists is worse than it should be — how do we make it better? | An observable defect, cost, or friction in code that is already written |
| **Extend** | What is missing that this project should obviously have? | Something in the repo that points at the gap — a TODO, an unused config key, a half-built module, a doc promise, a sibling feature that stops one step short |
| **Rework** | This feature has outgrown its design — what does a proper reimplementation look like? | A named design assumption that is now being violated, plus a migration path |

The output is advice, not a diff. Do not start editing code — the user asked what to do, not for it to be done. Almost everyone wants to act on the best idea afterwards, so finish by offering the handoff (Step 9) rather than by asking an open question.

## Why grounding is the entire job

The failure mode of this task is a listicle. "Add tests. Improve error handling. Consider a linter. Extract magic numbers." Every one of those lines is true of every repository on earth, which makes them worthless — the user cannot tell which parts apply to them, so they apply none of them.

What makes a recommendation worth reading is that it is *about this code*. It cites a file and a line, names the concrete symptom, and says what changes for the user if it ships. If you cannot point at the code a suggestion is about, you do not have a suggestion, you have a horoscope. Read first, advise second — and prefer four grounded recommendations over twenty plausible ones.

## Step 1 — Fix the scope before reading anything

Establish, from the user's message and the repo:

- **Scope.** Whole project, one module, one feature, or one file? "Suggest improvements" with no path means the project you are standing in. If the request is broad and the repo is large, do not silently narrow it — say what you are covering and, if you leave something out, why.
- **The user's situation.** Solo dev polishing a product, someone about to ship, someone inheriting code, someone deciding what to build next. This changes what "impact" means; for a pre-launch tool, correctness beats elegance, and for a shipped tool with users, risk climbs for everything.
- **Constraints already on the project.** Read the project's own rules before proposing anything — see Step 3. A recommendation that violates a documented convention is noise, not insight.

If genuinely ambiguous in a way that changes the answer, ask one focused question. Otherwise pick the most reasonable reading, state it in the report's Scope section, and proceed.

## Step 2 — Survey the repo with the bundled script

Run the survey script instead of hand-counting files. It is dependency-free Python and gives you a deterministic inventory in one shot.

```bash
python <skill-dir>/scripts/repo_survey.py <project-path> --temp
```

Useful flags — `--temp` to write `survey.json` and `digest.md` into an isolated OS temp directory (preserving a clean worktree), `--json out.json` to write machine-readable data, `--markdown` for a pasted summary, `--force-include <dirs>` to scan directories skipped in `bulk_dirs`, `--max-lines 500` to change the oversized-file threshold, `--top 25` for how many large files to list, `--no-git` to skip git-derived churn.

Check two sanity items in the survey output before reading code:
1. **`bulk_dirs`**: Confirm skipped directories (including `.gitignore`d outputs) are really machine output; if an authored `bin/` or `packages/` folder was skipped, re-run with `--force-include <dir>`.
2. **`enforced_gates` (Tooling wins ties)**: Never recommend adding a linter, formatter, or typechecker that is already active, and do not report individual style violations enforced by those gates.

What to actually take from the output, and the first hypothesis each implies:

| Signal | What it usually means |
| --- | --- |
| Files above the line threshold | Modules doing more than one job; splitting candidates, and each one hides change-risk |
| Highest-churn files that are also the largest | Where bugs live. Prioritise reading these |
| Test-to-source ratio, and which modules have no test file | Untested surface; also tells you whether the project's culture is test-first |
| `TODO` / `FIXME` / `HACK` / `XXX` markers | The author's own bug list — free, high-confidence Extend candidates |
| Phase-suffixed tests (`*_phase2`, `*_phase3`, `*_phaseN`) | A feature accreted by patching. Strong Rework signal |
| Manifests and declared dependencies | Stale or duplicated dependencies, missing pinning, unused imports of heavy libs |
| Presence of CI config, lockfiles, docs | Delivery hygiene gaps — but weight these low unless the user is shipping |
| Language mix and entry points | Where the real product is versus scaffolding |

Treat the survey as a map, not as findings. It tells you where to look; nothing in it is a recommendation yet.

## Step 3 — Read the project's own rules, history, and promises

Before judging code, learn what the project intends. Read these if present:

- **Rule files** — `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.editorconfig`, lint configs. These encode constraints like "keep files under 500 lines" or "never create docs unless asked". Match those constraints in your recommendations and reuse their vocabulary.
- **`README.md`** — what the project claims to be. Claims that the code does not honor are Extend candidates; claims it does honor tell you what not to touch.
- **`CHANGELOG.md` / release notes / git log** — what already shipped. This is your dedupe substrate: recommending something already implemented destroys trust in every other line of the report.
- **`docs/`, plan files, issue lists** — what is already planned. Do not re-propose the user's own backlog as your insight; either skip it or reference it as confirmation.
- **Config and settings files** — keys that nothing reads are features someone started and never finished.

## Step 4 — Read the code that the survey pointed at

Open the actual files. Survey metrics plus project docs give you candidates; only reading gives you findings. Budget your reading toward:

1. The largest and highest-churn files.
2. Entry points and the main flow — how a request/action travels through the system.
3. Error paths and boundary code — I/O, config parsing, network, subprocess, user input, anything with a bare `except`.
4. State that persists — files, databases, caches, settings. Look for non-atomic writes, no migration path, no schema version, silent corruption on interrupted writes.
5. Concurrency and lifecycle — threads, workers, event loops, shutdown order, resources that are acquired but not released.

Read enough to be specific. **Before proposing a change to any function, class, signature, or config key, grep its callers across source, tests, fixtures, and config to measure blast radius.** Two well-read files beat ten skimmed ones, because the deliverable is a claim about a line of code, not a vibe about a directory.

## Step 5 — Draft candidates in all three tracks

Generate broadly first; you will kill most of them in Step 6. Aim for breadth here, including ideas you are not yet sure about.

**Enhance.** Look for: repeated logic that drifted apart across copies; functions longer than a reader can hold in their head; silent failure (bare `except`, swallowed return values, ignoring exit codes); work done on the wrong thread or at the wrong time (blocking the UI, re-reading on every call); O(n²) behaviour in a loop that grows; inconsistent validation at boundaries; brittle parsing of untrusted or third-party output; performance that is measured but unoptimised, or optimised but unmeasured.

**Extend.** Look for: a feature that half-exists (config key with no reader, function with no caller, branch that is never true); a pattern applied in one place and not the obvious others; a capability the README implies and the code lacks; capabilities the project's siblings have (a workspace of related apps usually shares a feature gap); error reporting, observability, undo, migration, or export/import that a shipped tool needs and this one has not grown yet.

**Rework.** Look for: a feature whose test files are numbered by phase; one whose name no longer describes what it does; one whose original assumption is now false (single user → many, one file → many, synchronous → concurrent, local → remote); parallel implementations of the same concept, only one of which is maintained. A Rework proposal must name the current assumption, show the code that breaks it, describe the design that replaces it, and carry a migration path — a reimplementation with no migration story is a rewrite the user cannot afford.

## Step 6 — Kill weak candidates

Apply these tests to every candidate and delete anything that fails. This step is what separates a real report from filler.

- **Not grounded** — you cannot cite `file:line` because you did not read the code. Delete it, or go read it.
- **Already done** — it appears in the changelog, the code, or the plan docs. Delete it. Check, do not assume.
- **Violates a project rule** — the fix contradicts a documented convention, including the user's own "don't create documentation files unless asked" type rules.
- **Generic** — it would be equally true of any repo, which means you have no reason to believe it matters here.
- **Stylistic preference with no consequence** — no user-visible or maintainability effect worth its cost. Drop it or fold it into a larger item as a footnote.
- **Unbounded** — "rewrite the app", "adopt a new architecture", "add comprehensive tests". No user can act on these. Either sharpen it into one concrete step or remove it.
- **Speculative** — it depends on a future requirement nobody stated. Note it once in the report's discards section, not as a recommendation.
- **Missing a verification story** — you cannot say how the user would know it worked. If it is worth proposing, it is worth measuring.

Keep the discards. Step 8's report includes a "considered and rejected" section listing what you dropped and why — it shows the user what you actually examined and pre-empts "did you even look at X". A report with an empty discard section usually means the analysis was shallow.

## Step 6.5 — Dual-Persona & Counterevidence Governor (Stress-Testing Survivors)

Before scoring in Step 7, run an adversarial counterevidence pass on every surviving candidate using two opposing governors (execute in scratchpad/thought space for single-agent runs, or via isolated subagents when available):

1. **The Sceptical Maintainer (Blast-Radius & Cost Governor):** Assumes the current code is an intentional trade-off. Checks `git blame` / changelog history, caller count, and migration risk, and challenges whether the proposed change introduces more complexity or coupling than it removes.
2. **The Pragmatic Operator / End User (Value Governor):** Asks *"What does the user or operator experience differently the day this ships?"* Kills internal-tidiness refactors with no observable reliability, speed, safety, or workflow payoff.

Anything refuted moves to the "considered and rejected" section with its counterevidence reason; anything blocked on a missing runtime or deployment fact moves to "Worth a look" rather than being presented as high-confidence advice.

## Step 7 — Score, then build a shortlist that fits on one screen

Score each survivor 1–5. Justify the numbers in one clause each; a score with no reason is decoration.

| Field | 1 means | 5 means |
| --- | --- | --- |
| **Impact** | users barely notice | changes what the product is like to use |
| **Effort** | under an hour | days of focused work |
| **Risk** | additive, nothing existing moves | touches shipped behaviour with real blast radius |
| **Confidence** | plausible guess | you read the code and can point at the problem |

Rank by `Impact × Confidence / (Effort × Risk)`. Then build the shortlist:

- Top 3–5 by score, ordered, with a one-line "do this first because…" on each.
- **Guarantee a cheap win.** At least one shortlisted item must be Effort ≤ 2. A shortlist the user cannot start today is a wish list, and the cheap item is what earns permission to consider the expensive ones.
- **Vary the tracks.** A shortlist of four Rework items is terrifying and gets ignored; mixing a small Enhance with a bigger Extend keeps it actionable.
- **Say what happens if nothing is done.** One clause per item on the cost of inaction. This is frequently the thing that moves a user from reading to doing.

## Step 8 — Write the report

Follow the template in `references/report-format.md`. Key behaviours:

- **Deliver it in the conversation** by default. Do not create files unless the user asked for one or the report is too long to read inline — a written report is a real cost to a project's repo hygiene, and many projects explicitly forbid it.
- **Lead with the shortlist.** The user should get the answer in the first screen and the evidence underneath.
- **Every recommendation uses the block in `assets/recommendation-template.md`** — id, track, title, evidence with real paths, symptom, change, why it matters, scope, scores, and a verification step. Consistent blocks are what make a long report skimmable.
- **Cite only paths you have actually read.** A hallucinated file path poisons the whole report; the user's first check is whether the paths exist.
- **State the scope and limits** of what you examined, and what you did not.
- **Under a heading per track**, group survivors; include the rejected list; put raw survey numbers in an appendix.
- **Validate citations and structure mechanically before delivering.** Run:
  ```bash
  python <skill-dir>/scripts/check_citations.py --report - --root <project-path>
  ```
  (Or pass `--report <report>.md` if writing a file, plus `--relaxed-lines` on active branches or `--single-file` for single-module scopes.) Fix any unresolvable `path:line`, invalid 1–5 scores, missing cheap win (`Effort <= 2`), or missing `Rework` migration path before presenting the report.

Keep claims proportional to evidence. "This blocks the UI for ~2s per capture, on the code path at `app.py:412`" is a finding. "This may affect performance" is filler.

## Step 9 — Hand off

Close by offering to take the top shortlisted item further — expand it into an implementable plan with acceptance criteria, or implement it. One sentence, concrete, naming the item. That converts the report into the next action without assuming permission to edit code.

## Worked example — a Python desktop app

A solo-built desktop assistant: ~120 Python modules at the repo root, one test file per module plus a long tail of `test_*_phase2/3/6.py`, no CI, `README` promising a plugin system, `config.json` with a `"telemetry"` key.

- **Survey** found 14 modules over 800 lines, two of them also in the top churn, and 31 `TODO`/`HACK` markers concentrated in four files.
- **Step 3** read `README.md` (promises plugins), `CHANGELOG.md` (plugins shipped in 2.1, extended in 2.3, patched in 2.6) and `config.json` (the `telemetry` key is read nowhere).
- **Enhance** — the four high-marker files all sit behind the capture path; the markers cluster around the same retry logic copied three times with drift. → one shared retry helper. Impact 3, Effort 2, Risk 1, Confidence 5.
- **Extend** — `telemetry` is dead config. Either wire a minimal opt-in or remove it; leaving it implies data collection that does not happen. → remove the key and document it in the changelog. Impact 2, Effort 1, Risk 1, Confidence 5.
- **Rework** — plugins exist but their test files are `phase2/3/6`, and every new capability needs edits in three call sites. The original assumption ("a plugin is a function called at boot") is now false: plugins register hooks, want config, and need isolation. → a registry with hook subscription and per-plugin config, migrating the three shipped plugins behind a compatibility shim. Impact 5, Effort 4, Risk 4, Confidence 4, with a migration path and the existing tests as the regression net.
- **Killed** — "add tests" (ratio is already healthy; nothing specific), "use a linter" (no consequence named), "restructure the repo into `src/`" (the project's own `CLAUDE.md` convention does not apply here and the move would break frozen PyInstaller specs).

The first two ship today; the third gets scoped next. That is the shape of a good report — small, grounded, and one genuinely ambitious item the user can plan around.

## Reference files

- `references/analysis-playbook.md` — the full checklist of what to look for, by stack and by subsystem, plus the Rework diagnosis procedure.
- `references/prioritization.md` — scoring definitions, tie-breakers, and how to build the shortlist.
- `references/report-format.md` — the exact output template.
- `assets/recommendation-template.md` — the per-recommendation block.
- `scripts/repo_survey.py` — deterministic repo inventory (stdlib only).
- `scripts/check_citations.py` — pre-delivery validator for file/line citations, scores, cheap win, and Rework migration fields.

## Hard rules

- Never cite a file path or line you have not read.
- Never propose something the project already has, already shipped, or already planned — check the changelog and plan docs first.
- Never recommend a change that contradicts the project's own documented rules without explicitly flagging the conflict.
- A Rework proposal without a migration path is not a proposal.
- The report is advice; do not modify the code unless the user accepts the handoff.
