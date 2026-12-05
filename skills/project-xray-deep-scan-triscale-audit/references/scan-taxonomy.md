# Scan taxonomy — what to look for at each scale

The sweep script answers *what exists and what it literally contains*. This file
answers *what that means*. Read the scale you are working on, not the whole file.

---

## Macro — the project as one artifact

Read `_xray_scan/digest.md` first, then verify anything you intend to report.

| Surface | Questions that produce findings |
|---|---|
| Shape | Does the directory layout match how the code actually decomposes? Is there a `src/` beside a `lib/` doing the same job? Are there two entry points with different behaviour? |
| Manifests | Do `pyproject.toml`, `Cargo.toml`, `package.json` agree on the version? Are dependencies pinned? Is there a lockfile, and is it committed? Do declared extras match what the code imports? |
| Build | One command to build, or five documented nowhere? Does the shipped artifact (`dist/`, `build/`, frozen exe) match source, or has it drifted? |
| Tests | Test count versus source count. Are the important modules tested, or only the easy ones? Can the suite run on a clean machine? Is there a smoke test for the packaged artifact? |
| CI | None at all is a finding. If present: does it run tests, lint, build, and package? Does it gate merges? |
| Docs | README that matches reality; install instructions that work; a changelog with an `[Unreleased]` discipline; architecture notes; license file present and consistent with dependencies. |
| Repo hygiene | Binaries or backups in version control, multi-hundred-MB artifacts, duplicate vendored copies, generated files checked in, missing `.gitignore` entries. |
| Security posture | Secret scanning results, network calls, telemetry, credential storage location, update path, dangerous defaults. |
| Releases | Version defined in N places, release notes, rollback story, platform coverage. |
| Growth | Directories that only ever get bigger (logs, cases, caches) with no retention or cleanup path. |

**Verify before reporting.** A macro claim like "there is no CI" must be checked
against the actual tree (`ls .github/workflows .gitlab-ci.yml`), because the sweep
only sees files it walked and bulk dirs it skipped.

---

## Micro — every file

Every file gets *at least* the mechanical record (tier, size, hash, lines, chars,
markers, symbols). Tier 1 files additionally get read in full.

Per file class, the questions that pay:

**Source code**
- Public surface: what else in the project calls this? (Grep the symbol before
  judging it. An unused public function and a load-bearing one look identical.)
- Error handling: can it fail silently? Does it swallow an exception, return a
  sentinel, or `unwrap()` on user input?
- Input trust: what crosses a trust boundary in this file?
- Resource lifetime: is every opened handle closed on every path, including the
  error path?
- Test proximity: is there a test that fails if this breaks? (The sweep's
  `untested_source` list is the mechanical starting point.)
- Constants: magic numbers, duplicated literals, timeouts that assume a fast link.
- Comments that lie: a docstring describing behaviour the code no longer has is a
  bug report written backwards.

**Tests**
- Do they assert behaviour or just exercise lines? A test with no assertion is
  coverage theatre.
- Are failures actually possible, or is everything mocked into agreement?
- Do they depend on wall-clock time, network, ports, order, or the developer's
  machine state?
- Are they testing the risky paths, or the convenient ones?

**Config / build files**
- Ports, paths, timeouts, credentials handling, environment assumptions.
- Declared versus used dependencies; test tooling leaking into runtime deps.
- Anything that differs between dev and shipped (flags, debug defaults, log levels).

**Docs**
- Claims contradicted by code — the single highest-value doc finding.
- Documented commands that do not exist, or exist under a different name.
- Missing: install, first run, troubleshooting, data format, limitations.

**Data / schemas / templates**
- Format assumptions, encoding, escaping, injection through template substitution,
  schema versioning and migration.

**Binary / vendored (Tier 3)**
- Why is it here, who owns updating it, is it reproducible, is it pinned to a
  version with known issues, is the same binary duplicated at different versions?

---

## Pico — characters, symbols, numbers

This is the layer humans skip and bugs come from. The sweep already produced the
mechanical tables; your job is interpretation, and then targeted verification of any
hit you intend to report.

**Characters**
- Zero-width and bidi codepoints: can hide code from review, or make two visually
  identical strings unequal. Always a finding.
- Homoglyphs in identifiers (Cyrillic `с` in `cache`): defeats grep and review.
- Smart quotes / NBSP / em dash *inside source*: usually a paste artifact; dangerous
  when it lands inside a compared string, a regex, or a shell command.
- Mixed line endings and CRLF-only files: parser and diff pain, and on a
  cross-platform repo, a real contributor-experience bug.
- BOM: breaks some parsers and shell shebangs.
- Missing final newline, trailing whitespace, mixed tab/space indentation: cosmetic
  alone, but they are the signature of unformatted files — check whether a formatter
  is configured and simply not run.
- Non-ASCII letters in source: informational; check whether they are in a string
  literal (fine) or an identifier (not fine).

**Symbols**
- Identifier quality: does the name say what it does? Are there abbreviations only
  the author knows? Mixed conventions (`getFoo`, `get_foo`, `GetFoo`) in one module.
- Shadowing and reuse: the same short name for three different things.
- Public/private intent: is anything exported that should not be?
- String literals used as control flow (comparing against raw literals in five
  places instead of one constant) — the classic place a typo becomes a bug.
- Regexes: catastrophically backtracking patterns, unanchored validation, `.`
  matching newlines by accident, `$` versus `\Z`.

**Numbers**
- Magic numbers: timeouts, retries, buffer sizes, page sizes, limits, ports,
  thresholds — each should be named and justified.
- Units: milliseconds versus seconds, bytes versus mebibytes, one place that
  converts wrongly.
- Off-by-one and boundary conditions: `<` versus `<=` on every range check, array
  bounds, slice ends, pagination.
- Integer overflow / truncation, float equality, money in floats, precision loss.
- Concurrency numbers: worker counts, queue depths, lock timeouts, retry backoff.
- Version and index numbers: hardcoded protocol versions, magic offsets into binary
  formats.

**Verification pattern.** A pico finding is only reportable if you can show the
exact place. Use targeted reads, not the sweep tables:

```bash
grep -rnP '[\x{200b}-\x{200f}\x{202a}-\x{202e}]' --include='*.py' .   # invisible chars
grep -rnP '[^\x00-\x7F]' --include='*.rs' src | grep -v '//'          # non-ASCII in code
grep -rnE '\b(1[0-9]{3}|[0-9]{4,})\b' --include='*.py' module | head  # magic numbers
```

---

## Turning observations into findings

An observation is not a finding until it has a consequence. The same line of code
can be a finding for one project and correct for another — what makes it a finding
is the *cost* it imposes here.

| Observation | Not yet a finding | Finding |
|---|---|---|
| `except Exception: pass` | "broad except" | "Silently swallows `PermissionError` from the vault write; the case save reports success and the evidence file is missing (`dfs/core/vault.py:214`)." |
| `port = 5037` | "magic number" | "Hardcoded 5037 collides with a running adb server; the CLI fails with a protocol error instead of a clear message (`cli/adb.py:31`)." |
| Function is 200 lines | "too long" | "Mixes argument parsing, device I/O and report formatting, so the formatting path is untestable without a device (`report.py:80-280`)." |

Write the consequence, name the file and line, and give the reader the command that
proves it. That is what makes the report usable rather than a style opinion.
