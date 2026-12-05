---
name: monolith-split
description: "Split an oversized single-file Python module into cohesive mixin modules without breaking imports, tests, or behavior. Use whenever a Python file — a Tkinter/CTk app, a service class, a long module — has grown unwieldy (thousands of lines) and the user wants it decomposed: \"app.py is too big\", \"split this file into modules\", \"extract this into a mixin\", \"break up the monolith\", or any refactor that must keep `from app import App` (or equivalent) and the existing test suite working. Reach for this even when the user only hints at the goal (\"clean this up\", \"this file is a mess\")."
---

# Splitting a Python monolith into mixins

When one file becomes a monolith — a single big class with every feature bolted on — the lowest-risk decomposition is the **mixin split**: move cohesive method blocks into small mixin classes in new modules, and have the monolith's class inherit them. The class keeps its name and module, so `from app import App` and every method call still resolve through the inheritance chain, and module-level helpers can be re-exported from the new modules. A full package re-layout is a bigger, riskier change; reach for it only when the mixin split can't carry the load.

The mixin split's only real danger is **silent divergence** — the refactor looks done and imports work, but moved code no longer matches the tests' expectations because it reads different globals, a method shadowed another, or a test pinned code to the original file. Every phase below exists to make divergence loud instead of silent.

## Phase 1 — Map the terrain

Before moving a single method, inventory the file and the constraints that pin its contents:

1. **Method inventory** — `grep -n "    def \|^def " app.py` (match the class-body indent). Note the cohesive blocks (init, UI, voice, settings, analysis...), the module-level helpers, and the constants.
2. **Source-content pins** — search for tests that *read the file*: `grep -rn 'open("app.py"' test_*.py`. Any test asserting `"def X" in content` pins method X to the original file; a test asserting on a constant's or helper's presence needs that name re-exported. Pins decide what can move.
3. **Import surface** — `grep -rn "from app import\|import app as" test_*.py *.py`. Everything imported by name from the monolith must still resolve there after the split (class name, helpers, constants).
4. **Patch surface** — `grep -rn "monkeypatch.setattr(app_module" test_*.py`. Every `setattr(app_module, "X", ...)` patches the *monolith module's namespace*. After the split, moved code that reads X reads its *own* module's namespace instead and silently misses the patch. This is the most common divergence — compile the list of patched names now; Phase 5 wires them back.

Completion: you can list (a) the blocks that can move, (b) the names tests pin to the original file, (c) the patched names moved code reads.

## Phase 2 — Agree the scope

Propose which blocks move and which stay. The core loop, `__init__`, and anything source-content tests pin usually stay. Ask the user to confirm before extracting; if moving a pinned method requires updating its test, flag that explicitly rather than doing it silently.

## Phase 3 — Extract with a script, not by hand

Hand-moving hundreds of lines invites transcription errors. Drive the extraction with a small AST script (write it to `_extract_split.py`):

- Parse the monolith with `ast`, find the class, slice each target method by `node.lineno..node.end_lineno`, expanding the start over `decorator_list` so `@staticmethod` etc. travel with the method.
- Emit one module per block: a docstring naming what moved, a shared import block (copy the monolith's imports — moved methods reference most of them), then the sliced methods verbatim.
- Rewrite the monolith: delete the moved methods, change the class line to inherit the mixins, and **re-export** moved module-level helpers the monolith or tests still reference (`from app_voice import VoiceMixin, _find_cli`).
- Syntax-check every file (`ast.parse`) after rewriting.
- Report **undefined names** — module-level names moved code uses that aren't in the new module's imports — and triage each: function-locals are noise; real references must be imported or `self.`-qualified.

Watch the line endings: on Windows files are CRLF, so string markers you match against the file must tolerate `\r` (or normalize first). A marker assert failing on `\r\n` is a script bug, not a file problem.

Completion: all target files parse; no unresolved undefined names remain.

## Phase 4 — Wire and verify the class

- `python -c "import app"` must succeed (the resulting circular imports are harmless as long as nothing touches `app.X` at import time).
- Inspect the MRO: `[c.__name__ for c in app.App.__mro__]` — all mixins present.
- **Shadowing audit**: no method name may exist in *both* the monolith's class body and any mixin — the monolith's copy silently wins and the mixin's is dead code. Build the two method lists and diff them; the overlap must be empty.

## Phase 5 — Restore the patch contract

For every patched name from Phase 1 that moved code reads, make the moved module read it through the original module: `import app as _app` at the top of the moved module, then `_app.X` at the call site. Two rules:

- **Call-time access only.** Module-level `import app` is safe precisely because nothing is *accessed* at import time (the monolith is still half-loaded when the mixin module runs). Any import-time `_app.X` deadlocks or raises.
- **Never import the mixin modules standalone.** Same reason — the cycle only resolves through the monolith.

Also check moved *static methods*: an internal `App._get_audio_backend()` call must keep resolving through the class (`_app.App._get_audio_backend()` after the move) — never rewrite it to `self.` (unbound in staticmethods) or to a bare name (misses monkeypatches).

## Phase 6 — Validate up the ladder

Run tests in order of increasing cost, stopping at the first failure:

1. The source-content tests (cheap, fast feedback on pins).
2. The full unit suite.
3. GUI/UI smoke suites — **one subprocess per file** (shared Tk roots churn and flake): shell out per file, run in parallel by track filter.

Treat a smoke file that errors once and passes on re-run as a flake, not a regression — note it and move on.

## Phase 7 — Triage failures against a HEAD worktree

For any failing test the question is *"did the split cause this, or was it already broken?"* Don't guess — measure:

```bash
git worktree add /tmp/headcheck HEAD   # or the last known-good commit
cd /tmp/headcheck && python -m pytest <failing files> -q
git worktree remove /tmp/headcheck --force
```

Failures that reproduce on the pristine commit are **pre-existing** — report them and move on; fix only what the split broke. This triage is what stops a refactor from becoming an archaeology dig: in one session it separated 5 split-caused failures from 8 pre-existing ones that would each have burned hours.

## Phase 8 — Cleanup and close

- Delete the extraction script.
- Check `git status` for unexpected modified files — a test that wrote through an unpatched constant can pollute a runtime data file; restore it.
- Re-run the full validation once more, then report: what moved, what stayed, what was pre-existing, and the remaining pre-existing failures (with the worktree evidence).

## Why this order

The phases are ordered so each failure mode is caught at its cheapest point: pins before moves (1), syntax before wiring (3), imports before behavior (4), patched constants before the suite (5), suites before smoke (6), and the worktree triage last so it only ever processes genuine new failures. Reordering — say, running the suite before restoring the patch contract — converts a five-minute fix into a fifty-failure fire drill.
