# Analysis Playbook

Read this when you have the repo survey in hand and need to decide what is actually worth reading, and what to look for once you are in there. It is a checklist of suspicions, not a checklist of findings — every item still has to be confirmed against real code before it becomes a recommendation.

## Contents

1. [Reading order for an unfamiliar codebase](#1-reading-order-for-an-unfamiliar-codebase)
2. [Universal checks](#2-universal-checks)
3. [Python](#3-python)
4. [JavaScript and TypeScript](#4-javascript-and-typescript)
5. [Web frontend](#5-web-frontend)
6. [Other stacks, briefly](#6-other-stacks-briefly)
7. [Subsystem playbooks](#7-subsystem-playbooks)
8. [Diagnosing a feature that has outgrown its design](#8-diagnosing-a-feature-that-has-outgrown-its-design)
9. [Things almost never worth recommending](#9-things-almost-never-worth-recommending)

## 1. Reading order for an unfamiliar codebase

Work in this order. Each step makes the next one cheaper, and stopping early is what produces generic advice.

1. **Intent** — `README`, `CHANGELOG`, rule files, docs. What is this supposed to be, and what has it already promised?
2. **Shape** — entry points, main flow, the largest files. How does work get from a user action to a result?
3. **Trust boundaries** — everywhere data crosses into the system: files, network, subprocess, user input, config, third-party output. Defects here are the most expensive and the most likely to be real.
4. **State** — anything persisted or cached. What is the write pattern, what happens if it is interrupted, and is there a version/migration story?
5. **Lifecycle** — startup, shutdown, threads, workers, resources. What is never released, and what happens on the error path?
6. **The hot spot** — the biggest file that also has the most churn. This is where the bugs and the design debt both live.

Budget roughly one third of the available effort on steps 1–2 and the rest on 3–6. A report built from step 1–2 alone reads like a directory listing.

## 2. Universal checks

Language-independent. Most real findings live here.

**Silent failure.** Anything that swallows an error: bare `except`/`catch {}`, `pass` on exception, `|| true`, ignored exit codes, discarded return values, `_ =` on something that can fail, a callback whose error branch does nothing. The symptom is not the crash the user sees — it is the crash they *don't* see, followed by corrupted state or a mystery later. The fix is rarely "log it everywhere"; it is to decide, at each site, whether the failure is fatal, retryable, or ignorable, and to say so in code.

**Boundaries.** Input validation belongs at the edge, once. Look for: validation duplicated in three callers (drifts apart); no validation at all on data that arrives from a file, a socket, or a subprocess; parsing that assumes a shape (`.split(":")[1]`, `json["a"]["b"]`) where the producer is not under your control; encoding assumed rather than declared; paths built by string concatenation rather than a path API.

**Repeated logic that drifted.** The same function copied into two or three modules, now slightly different. This is the single highest-value Enhance category, because the copies have already diverged and the divergence is a latent bug. Find them by comparing function bodies across files, by grepping for a distinctive constant or error string, and by looking for `_v2`/`_old`/`_new`/`_backup` suffixes. The recommendation is usually a shared module plus a decision about which copy was correct.

**Resource lifetime.** Files, sockets, cursors, threads, timers, temp dirs, locks. Opened without a `with`/`defer`/`finally`; closed on the happy path only; a lock acquired before an early `return`; a timer that is never cancelled; a temp directory that is never removed. Long-running desktop apps and servers accumulate these until they fall over hours in.

**Wrong-time work.** Expensive work on a UI thread; work repeated on every call that could be done once at startup; a full re-read where an incremental update would do; a synchronous network call inside a render; `sleep` used as synchronisation. Confirm the timing before claiming it — a profiler or a log timestamp, not a guess.

**Complexity that grows.** A loop containing a linear scan of the same collection; a string built by repeated concatenation in a hot loop; a nested loop over the same list; an O(n) lookup where a set or dict is free. Only worth raising if the collection actually grows — for a list of five items, it is not a finding.

**Determinism.** Time, locale, timezone, randomness, dict/set iteration order, floating point, filesystem case-sensitivity. Code that passes locally and fails on another machine usually has one of these in it.

**Secrets and credentials.** Hard-coded keys, tokens in URLs, secrets in logs or error messages, `.env` files tracked in git. Report these first if you find them, and never quote the secret value — cite the location and let the user rotate it.

**Dependency surface.** Unpinned versions; a heavyweight dependency used for one small function; two libraries that do the same thing; a dependency that is imported but not declared, or declared but never imported; abandoned packages. Compare the manifest against what the code actually imports.

## 3. Python

**Failure modes.** `except Exception: pass` and `except: pass` (also catches `KeyboardInterrupt`); `except Exception as e:` then never using `e`; catching and re-raising a different error without chaining (`raise X` where `raise X from e` was needed); `try` blocks so wide they hide which line failed.

**Mutable default arguments** (`def f(items=[])`) — the classic shared-state bug. **Late binding in closures** inside loops. **Comparing to `None` with `==`**. **Bare `assert` for validation** that the user can disable with `-O`.

**Import-time side effects** — connecting to a service, reading config, starting a thread, or creating a file at module import. These make testing and packaging painful and produce import-order bugs. Look for module-level work that should live in a `main()` or an explicit `init()`.

**Threading and the GIL.** Work that blocks a UI thread; `time.sleep` in a worker used as a handshake; shared mutable state touched from two threads without a lock; a `threading.Event` never set, so a worker never exits; daemon threads holding resources at interpreter shutdown. For `tkinter`/Qt apps, look for widget updates from a non-UI thread — that is a crash waiting for a slow machine.

**Packaging.** PyInstaller/PyOxidizer specs with hard-coded absolute paths, missing `hiddenimports`, data files referenced by relative path that only exists in a dev tree, `sys._MEIPASS` handling missing or wrong, and a build that has drifted from the source layout. For frozen apps, `__file__` behaviour and working-directory assumptions are a reliable source of "works on my machine" bugs.

**Configuration.** `config.json`/`.ini`/env read in several places with different defaults; a key that nothing reads (dead feature); no schema or validation on load, so a typo silently yields a default; writes that are not atomic (a crash mid-write truncates the file). Atomic writes — write to a temp file, `os.replace` — are a small, cheap, high-confidence Enhance whenever a config or state file matters.

**Resource and I/O.** `open()` without `encoding=` (locale-dependent on Windows); text read and written without newline handling; `subprocess` with `shell=True`; `subprocess` output parsed as text when bytes were returned; `os.path` string juggling where `pathlib` would be safer.

## 4. JavaScript and TypeScript

**Failure modes.** `catch {}` with an empty body; `.then()` without a `.catch()`; `await` missing on a call whose rejection then becomes an unhandled rejection; `JSON.parse` on a response that may be an HTML error page; `any` used to silence a real type error (which usually marks a genuine uncertainty about the data's shape — worth surfacing, not hiding).

**Async.** Sequential `await`s inside a loop where the calls are independent (a `Promise.all` is both faster and a clearer statement of intent); a missing `await` on a side effect, so it races the next line; unhandled rejection in a background task; a timeout that is set but never cleared, keeping a process alive.

**State and mutation.** Shared objects mutated through several call paths; array/object spread forgotten where mutation leaks into a caller's data; `==` instead of `===`; date handling with the built-in `Date` and no timezone discipline; floating-point money arithmetic.

**Module boundaries.** Deep relative imports that anchor the code to the current directory layout; circular imports; a barrel file that re-exports the world and makes every import evaluate everything; code that imports a module for its side effect only.

**Node-specific.** Blocking synchronous `fs` work in a request path; unbounded concurrency when fanning out; a missing listener cap or leak warning ignored; environment variables read in scattered places with different defaults; process exit handled nowhere, so in-flight work is dropped.

**TypeScript-specific.** `as` casts that assert what the runtime does not guarantee; `strict` disabled; non-null `!` on values that can be absent; enums where unions would not have a runtime footprint. Type errors are cheap findings ("this shape is a lie") — treat them as evidence about data, not as chores.

## 5. Web frontend

**Rendering and data.** Loading and error states that exist in the type but are never rendered, so a slow request paints an empty page; a fetch in a render path that re-fires on every keystroke without debounce; stale closures over state in callbacks; effect dependencies that are wrong in either direction (over-firing or capturing a stale value); a list keyed by index, which corrupts DOM state when the list reorders.

**Layout and overflow.** Text clipped or spilling out of a fixed-width container; buttons with no minimum touch target; horizontal overflow at mobile widths; contrast below readable; a state that is only reachable at a specific viewport. These are objectively checkable — measure them rather than describing them.

**Accessibility.** Interactive elements that are `div`s with click handlers (no keyboard, no focus, no role); missing labels on inputs; modals that do not trap or restore focus; images with no alt text; colour as the only carrier of meaning.

**Performance.** Bundle size from one heavy import (a date library, a chart library, an icon set imported wholesale); work repeated per render that should be memoised or lifted; a large list rendered without virtualisation; images served at full resolution into a thumbnail. Confirm with a measurement — a bundle report or a profile — not with intuition.

**State ownership.** The same fact stored in two places that can disagree; server data cached in client state without an invalidation story; a global store holding things only one screen needs.

## 6. Other stacks, briefly

**Go.** Ignored `error` returns (`_ =`), a goroutine with no exit condition, `defer` inside a loop (runs at function exit, not iteration), `context` not propagated so cancellations are lost, a `sync.WaitGroup` used without `Add` before the goroutine starts.

**Rust.** `unwrap()`/`expect()` on inputs the program does not control, `clone()` used to escape the borrow checker in a hot path, blocking work inside an async runtime, a lock held across an `await`.

**C# / Java.** `catch (Exception e) {}`; `async void` outside event handlers; disposable resources not disposed; `Task.Result` or `.Wait()` on an async path (deadlock under a synchronisation context); connection pools left unbounded.

**C / C++.** Missing bounds checks on buffers filled from outside, unchecked allocation, ownership that is unclear between caller and callee, `strcpy`/`sprintf` families, integer overflow in size arithmetic.

**Shell.** Unquoted expansions (`rm -rf $DIR` with an empty or space-containing variable), missing `set -euo pipefail`, a `cd` that can fail and leave the script in the wrong directory, `rm` without an explicit guard, temp files with predictable names.

## 7. Subsystem playbooks

**Persistence and state.** Is every write atomic (temp + rename, transaction, or WAL)? What happens if the process dies mid-write? Is there a schema/version field, and a migration path when the shape changes? Is the file read in more than one place with different assumptions? Is a corrupt file detected or silently parsed into defaults? Is there a backup/export path the user controls?

**Networking and third-party APIs.** Timeouts on every call (connect and read) — a missing timeout is a hang, not a slow path. Retry with backoff and jitter, but only for idempotent operations, and with a cap. Rate limiting respected. Response shape validated before use. Credential rotation possible without redeploying. A clear story for what the user sees when the service is down.

**UI and threading.** Any widget/component update from a background thread is a defect. Long work must be off the UI thread with progress reported back. Cancellation must actually stop the work, not just hide the result. Shutdown must join or signal workers rather than relying on daemon threads dying.

**Background jobs and schedulers.** Overlapping runs (a slow job still going when the next tick fires — needs a lock or a skip rule). Missed runs after sleep/hibernate. State that assumes a clean shutdown. Logs that identify which run is which. A job that has never been observed to fail — meaning its error path is untested, not that it is safe.

**Plugin / extension systems.** Definition of what a plugin is (module, class, function, manifest?). How a plugin declares capabilities and config. Isolation — can one plugin crash or hang the host? Version/compat story when the plugin interface changes. Discovery order and whether it is deterministic. Whether a plugin can be disabled without deleting it. A plugin system is a classic Rework target the moment the host starts special-casing individual plugins.

**Config and settings.** One loader, one schema, one set of defaults, validated on load with an actionable error. Unknown keys either rejected or reported, never silently ignored. Writes atomic. Secrets separated from preferences and never logged. A key with no reader is either a dead feature to remove or a half-built one to finish — either way, decide.

**Logging and observability.** Logs that identify the run/session and carry enough context to reproduce. Levels used consistently. Errors logged where they are handled, not where they are raised and again where they are caught. Nothing sensitive in the log. For a shipped desktop tool, a "copy diagnostics" button is often a small, high-impact Extend.

**Packaging and distribution.** A build reproducible from a clean checkout. Data files colocated with what reads them. Version emitted in one place and surfaced in the app and the artifact name. Build artefacts not committed. For frozen apps, explicitly test a packaged build, not just a source run.

**Auth and access control.** Permission checks at the boundary, not in the UI only. A single place that decides authorisation rather than a check per handler that can be forgotten. Deny by default. Session/token expiry and revocation. Never recommend rolling your own cryptography.

**Tests.** Are they testing behaviour or implementation detail (will they break on a safe refactor)? Do they cover the error paths or only the happy path? Any test that has been skipped/disabled — read the reason, it usually marks a known bug. Tests that depend on ordering, wall-clock time, network, or a shared temp directory. A suite that no one runs (no CI, no script) is documentation, not a safety net — worth saying plainly.

## 8. Diagnosing a feature that has outgrown its design

Rework is the highest-value and highest-risk track, so it needs the most discipline. A Rework proposal is not "this code is ugly"; it is "this code was designed for a world that no longer exists". Work through this in order.

1. **Name the original assumption** in one sentence. "A plugin is a function called once at boot." "There is one config file, written by one process." "The user has one session." If you cannot state it, you have a feeling, not a proposal.
2. **Show the code that violates it.** Grep for the workarounds: special cases keyed by name, flags that only exist for one caller, `if plugin_name == ...`, a lock added to serialise writes that were assumed to be single-writer. Violations are the evidence; count them.
3. **Check the archaeology.** `git log --follow` on the file, the number of recent commits, the phase-suffixed tests, the changelog entries for that feature. A feature with five patch-points and a phase-6 test file is telling you it has been extended past its design repeatedly — that is a much stronger case than any code-cleanliness argument.
4. **State the new design in two or three load-bearing decisions**, not a full specification. "Plugins register hooks; each plugin has its own config namespace; the host never names a plugin." Naming the decisions is what makes the proposal debatable — the user can disagree with a decision, but not with a vibe.
5. **Define the migration path.** Options, roughly in order of risk: a compatibility shim that adapts old plugins to the new interface (usually right); dual-run with the old path still active behind a flag; a conversion script for persisted data; a big-bang swap with the existing tests as the net. Say what happens to data already written by users, and whether the old format must still be readable.
6. **Find the smallest version worth shipping.** Which single part of the new design removes the most pain on its own? Propose that as the first step, with the rest as follow-ups. A rework that must land whole is a rework that never lands.

Report the result with the current assumption, the violated evidence, the new decisions, the migration path, and the phased cut. If any of these five are missing, the item belongs in the discards section, not the shortlist.

## 9. Things almost never worth recommending

These appear in nearly every generated "improvement" list and are almost never right. If you are about to write one, either delete it or find the concrete consequence in *this* codebase that justifies it — and if you cannot, that is the answer.

- **Lint/format/style-only changes** with no behavioural consequence. Say nothing unless the project already wants them.
- **"Add more tests"** as a standalone item. If there is a specific untested path with a specific failure mode, name that instead — that is a real recommendation.
- **Coverage-percentage targets.** Optimising a number is not the same as reducing risk.
- **"Add types" / "convert to TypeScript"** as a goal in itself.
- **Framework or language migrations** driven by taste rather than a named limit being hit.
- **"Add a database"** when files work, or **"microservices"** when one process works.
- **Swapping a working library for a currently fashionable one.**
- **Rewrite-from-scratch proposals** with no migration path and no concrete design decisions — this is usually the recommender avoiding the work of understanding the existing code.
- **New abstractions with no second caller.** One implementation does not need a factory.
- **Configuration options for hypothetical users.** Every option is a permanent support surface.
- **New documentation** when the project's rules say not to create it, or when the user has not asked.
- **Anything whose justification is that it would look better to a reviewer** rather than change what the software does.

The test that catches nearly all of these: *what does the user of this software experience differently if this ships?* If the honest answer is "nothing", it is not a recommendation.
