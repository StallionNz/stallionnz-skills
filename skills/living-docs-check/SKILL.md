---
name: living-docs-check
description: Build and maintain a checker that keeps living project docs (README, PLAN, FEATURES, BACKLOG/IMPROVEMENTS) honest — status markers, versions, test counts, roadmap coverage and cross-references verified against code and build files, with a pre-commit gate. Use whenever a repo has PLAN/FEATURES-style trackers that go stale, when docs claim what the code no longer does, after shipping a feature the docs describe, or when asked to add a doc check, doc linter, or "make the docs stop lying".
---

# Living docs check

Docs that describe a moving codebase drift silently. Someone marks a feature done in the
feature matrix and forgets the backlog. A dependency is bumped and three files still quote
the old version. A roadmap step ships and the plan still advertises it as next. Readers
stop trusting the docs, then stop reading them.

The fix is not discipline, it is a check: encode the connections *between* documents and
*between* docs and build files as assertions, run them on every commit, and let the
failure message say exactly which line disagrees with what. This skill ships the engine
(`scripts/check_docs.py`), the config format, the pre-commit hook, and the gotchas that
took several rounds to get right.

## The shape of the thing

Two parts, kept separate on purpose:

- **A dependency-free Python script** — stdlib only, no pip install, exits 1 on drift,
  prints `path:line: message`. It can run in CI, in a hook, or by hand.
- **A JSON config** — every doc name, mapping table and claim pattern. Nothing about a
  specific project lives in the engine, so the same script serves any repo.

Curated tables carry the semantics a machine cannot infer ("this README bullet is backed
by *these* feature rows"), while parsing handles what the build files already know
(versions, dependencies, test counts, class names). Pure inference produces false
positives and gets switched off; tables plus a few parsed facts stay trustworthy.

## Workflow

1. **Read the docs and inventory the claims.** Split them into: status markers
   (`[x]`, `[~]`, `[ ]`), version and app-metadata claims, counts (tests, files), and
   cross-references (links, `§` sections, class names). Notice which claims appear in
   two documents — those are the ones that drift apart.
2. **Write the config first**, engine second. For each claim, ask: what in the repo can
   contradict this line? If the answer is "nothing", drop the claim instead of checking it.
3. **Copy `scripts/check_docs.py`** into the project (`tools/` or `scripts/`) and write
   `tools/docs_check.json`. Start with the tables that matter — parity, versions, tests —
   and add checks as drift appears. A checker nobody can read is a checker nobody fixes.
4. **Prove every rule by breaking it.** For each check, inject the drift it is meant to
   catch, confirm exit 1 and a message naming the file and line, then restore. This is not
   ceremony: a rule with an off-by-one in a needle silently passes forever, and a checker
   that never fails is worse than none because it looks like coverage. `evals/fixtures/`
   contains a two-drift fixture to run this against.
5. **Gate the commit.** Install the hook (below) so drift cannot land unnoticed, and wire
   the same command into CI when one exists.
6. **Keep the config honest.** When a check fires on purpose (a frozen reference copy, a
   doc quoting an old build), teach the config to skip it by path or line pattern rather
   than weakening the rule for everything.

## What to check

| Check | Catches |
|---|---|
| Feature matrix ↔ backlog parity | "done here, open there" in either direction |
| README claims vs matrix rows | README advertising what the matrix says is unshipped |
| Plan milestones vs backing rows | a milestone marked complete while its rows are open |
| Plan "Next" vs backlog status | next steps that already shipped; open roadmap steps missing from Next |
| Versions and app metadata | Gradle/AGP/JDK/SDK/versionCode/versionName/minSdk claims vs build files and version catalog |
| Dependency claims | "LiteRT-LM 0.19.0" style prose vs declared coordinates |
| Test counts and class lists | stale suites after adding or splitting tests |
| Markers, links, `§` refs, class names | vocabulary drift and references to things that no longer exist |
| Stale phrases | claims that were true in an earlier build and crept back |

## Run it

```sh
python tools/check_docs.py                 # uses tools/docs_check.json
python tools/check_docs.py --config path/to/config.json --root .
```

Green output is one summary line, e.g.
`doc check OK - 628 checks; 4 docs; 40 tests in 9 classes; 9 status pairs; 5+8 plan items; 11 roadmap steps`.

## Install the gate

```sh
sh scripts/install_git_hooks.sh            # sets core.hooksPath (default tools/git-hooks)
sh scripts/install_git_hooks.sh my/hooks   # or your own hooks directory
```

The hook finds `tools/check_docs.py` or `scripts/check_docs.py`, picks up
`tools/docs_check.json`, and is skipped cleanly when Python is absent. Bypass a false
positive once with `git commit --no-verify`.

## Gotchas worth knowing up front

- **Skip frozen copies by line or path.** A doc that documents a previous release is
  history, not a claim; `build.skip_line_patterns` excludes those lines from version
  checks. Without this the checker flags accurate text and gets disabled.
- **Version catalogs.** Read `gradle/libs.versions.toml` (or `libs.versions.toml`),
  resolve `libs.*` accessors, bundles and plugins, and count only dependencies actually
  referenced — every catalog entry is not a dependency.
- **Android release aliases.** Docs write API levels four ways: `minSdk 26 (Android 8.0)`,
  `Android Oreo (API 26)`, `Android 8.0 (API 26, Oreo)`, `minSdk 26 (Android 8.0, Oreo)`.
  Normalize `8`/`8.0`/`8.0.0`, strip punctuation from codenames, and compare every
  comma-separated alias. Also tie "runtime floor API N" wording to the real `minSdk`.
- **Status lookup by needle.** Find the first line containing a needle, then read its
  marker. It survives rewording of the rest of the line; a full-line match does not.
- **Multi-line TOML.** Inline tables and bundles can span lines — buffer a fragment until
  its braces balance instead of parsing line by line.
- **Windows/CRLF.** Read with `encoding="utf-8"` and reconfigure stdout; CRLF and `→`
  in docs otherwise raise or mangle output on Windows consoles.

## Files

- `scripts/check_docs.py` — the engine (config-driven, stdlib only).
- `references/config.md` — full config schema, with every key and its check.
- `references/checks.md` — check-by-check intent, and how to test a new rule.
- `scripts/git-hooks/pre-commit`, `scripts/install_git_hooks.sh` — the commit gate.
- `evals/fixtures/drift/` — tiny fixture that must fail with exactly two problems:
  `python scripts/check_docs.py --root evals/fixtures/drift --config evals/fixtures/drift/docs_check.json`.
- The largest worked example is the installed config from this skill's home repo:
  `tools/docs_check.json` (9 parity pairs, 27 README claims, 15 plan items, catalog and
  release tables). Copy it and rewrite the tables for a new project.
