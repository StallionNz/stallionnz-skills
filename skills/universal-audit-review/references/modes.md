# Modes

Each mode fixes scope, the minimum axes, and the artifact. The law in
`SKILL.md` still applies in full.

---

## `diff` — a change under review

**Scope.** Whatever the user named: uncommitted work, a branch, a commit, a PR,
a file list. Unnamed: uncommitted changes, else the last commit.

**Non-git fallback:**
  - If the audited codebase is not a git repository (tarball, unpacked zip, exported release).
  - Resolve comparison points via directory diff tools or use `--paths <dir1,dir2>` to manually scope the mechanical sweep.

```bash
git status --short
git rev-parse <base>                       # fail loudly on a bad ref
BASE=$(git merge-base HEAD <base>)         # three-dot semantics
git log --oneline "$BASE"..HEAD
git diff --stat "$BASE"
git diff "$BASE"
```

For a base-branch review, compare what would merge: prefer the branch's
upstream when it exists and is ahead, else the local branch. If the ref cannot
be resolved, try its configured upstream before reporting the target as
unavailable.

**Tiered execution (Fast-Path vs Swept):**
- **Trivial change (< 3 files):** Skip the sweep script entirely; inspect the diff directly and run citation validation on delivery.
- **Targeted change (3–20 files):** Run `python <skill-dir>/scripts/audit_sweep.py --root . --diff "$BASE" --out _audit` to scope profiling, churn, and test mapping strictly to the change set.
- **Large diff (> 20 files):** Full sweep recommended to capture broader system-wide impact.

**Steps.**

1. Classify each changed hunk. HIGH covers auth, crypto, secrets, value, input validation, external calls, permissions, data deletion and concurrency. MEDIUM covers business logic, state and new public API. LOW covers comments, tests and logs. HIGH gets the full method. LOW gets a read.
2. For every removed or weakened check, run `git log -L` / `git blame` on that
   range. Removed code from a commit mentioning a CVE, "security" or "fix" is
   an escalation trigger, not a nit.
3. Count callers of every changed function, signature, return shape or exported
   type before judging it. `grep` the symbol across source, tests, fixtures,
   config and string references. This is blast radius, and it decides priority.
4. Find the test that fails when this behaviour breaks. No such test on risky
   logic is a finding, and raises the surrounding findings' severity.
5. Trace the real flow end to end: where the data enters, what transforms it,
   what it reaches.
6. Ask what the change leaves undone: docs claim, migration, rollback,
   changelog, feature flag removal, telemetry.
7. Non-destructive type & compiler verification: When the environment provides build
   tooling, run non-destructive compiler checks to verify macro expansions, generic
   constraints, and type integrity:
   - Rust: `cargo check --tests`
   - TypeScript: `npx tsc --noEmit`
   - Python: `mypy --no-error-summary <files>`
   - Go: `go vet ./...`
   - C# / .NET: `dotnet build --no-incremental /p:GenerateDocumentationFile=false`
   Report broken type contracts, compiler errors, or unexpanded macro bugs introduced by the change.

**Minimum axes:** correctness, security, tests, compatibility, lean. Load,
performance and docs only when the diff touches them.

**Output:** inline. Header = what the change does (2–3 sentences), scope and
base ref, load assumed. Findings, verdict line, "Not checked".

---

## `repo` — whole-project audit

**Scope.** The named directory, else the current project root. Say what you
excluded and why.

**Steps.**

1. Sweep (`audit_sweep.py`), then read the digest's coverage table, bulk
   directories, anomaly and credential sections. Verify each bulk directory is
   really machine output; an authored `packages/` or `bin/` silently excluded
   guts the audit — include it and say so.
2. Macro pass: read manifests, README, build and deploy config, CI, entry
   points, tests, license, lockfile and changelog. Also note what is clearly
   missing. No CI, no lockfile, 400 MB of binaries in git, or two entry points
   that disagree are findings of their own.
3. Micro pass: read every Tier 1 file in full. Read Tier 2 files where they
   carry claims. Judge Tier 3 by inventory only ("why is a 390 MB `.pdb`
   checked in?"). If Tier 1 exceeds one context window, delegate per top-level
   module with the digest and finding shape. Or run labelled passes and keep a
   findings file. Never quietly sample.
4. Pico pass: read the sweep's character and number tables. Look for invisible and bidi codepoints, homoglyphs in identifiers, and NBSP or smart quotes in source. Check for mixed line endings, magic constants and unit mismatches (ms vs s, bytes vs MiB). Check for off-by-one errors, float equality, and hardcoded ports and versions. Separate harmless hits (accented text in a fixture) from dangerous ones (a Cyrillic letter in an identifier).
5. Look for improvements, not just defects. Each track needs evidence:
   - **Enhance:** a real defect or cost in code that exists.
   - **Extend:**
     - Something in the repo points at a gap.
     - Such as a TODO.
     - An unread config key.
     - A half-built module.
     - A README promise or a sibling feature.
   - **Rework:** a named design assumption is now violated, with a migration
     path. No migration path means a rewrite the owner cannot afford, so cut it.
6. Score survivors: impact, effort, risk, confidence, each 1–5 with a reason.
   Rank by impact × confidence ÷ (effort × risk). Shortlist the top 3–5, force
   at least one item with effort ≤ 2, and vary the tracks.
7. Optional third pass when the request is "critique this properly":
   **Token Governor & Execution Strategy:**
   - **Single-agent execution (single session/turn):** Do NOT simulate 5–7 personas
     sequentially in the same context (it burns 60k–100k tokens and causes prompt
     self-priming / superficial caricatures). Instead, execute a focused
     **Dual-Persona critique**:
     1. **The Attacker / Adversary:** hunts for input bypasses, unvalidated assumptions,
        DOS/resource exhaustion, and boundary violations.
     2. **The Maintainer / Operator:** hunts for operational fragility, upgrade blockers,
        missing error observability, and maintenance traps.
   - **Multi-agent execution (subagents available):** Dispatch 3–5 independent subagents
     with distinct specialized roles (e.g. Security, Architecture, API consumer, SRE)
     in clean contexts, each producing one unique finding and challenging one Pass A claim.
   Then synthesise: dedupe, resolve contradictions with evidence rather than compromise,
   sweep for blind spots, rank, record rejections, and name the single highest-value action.

**Minimum axes:** all of `checklists.md`. Security depth scales with exposure;
a local-only CLI does not need a full threat model, an internet-facing daemon
does.

**Output:** `AUDIT_<PROJECT>_REPO_<YYYYMMDD>.md` in the project root. Add a suffix instead of overwriting a same-day file. Then post a short chat summary: the path, files profiled, files read in full, the top three findings. Any limit that changes how to read the report. Do not paste the report into chat.

---

## `security` — trust boundaries and vulnerabilities

**Scope.** Repository root, or a subsystem the user names. Record the reviewed
commit and whether the worktree is dirty; unreviewed local edits are not a
second revision.

**Mindset.** A security finding is a boundary violation, not a missing best practice. For each candidate, name the lower-trust principal, the accepted input or action, and the intended control. Also name the boundary crossed, the affected principal or resource, and the observed or owner-visible result. If any of those is missing, it is not a confirmed finding.

**Pipeline.** `references/security-pipeline.md` has the full steps. It covers the threat model and a candidate list with labelled locations. It also covers the validation ladder (crash -> sanitizer/debugger -> focused test -> real interface -> static trace), a counterevidence pass, severity and policy calibration, and variance reduction. Read it before hunting anything larger than a focused review.

**Steps.**

1. Map surfaces and trust zones from source. List entry points (network, files, CLI, IPC, deserialization, FFI, env), the controls each one passes. The sinks they reach (queries, writes, renders, logs, subprocesses). Note deployment controls the repo does not contain.
2. Build a coverage plan before hunting: units of *surface × boundary × attack
   class*. Assign them, and update the ledger after each result. A single pass
   never exhausts a target; say so.
3. Hunt per unit against `checklists.md` §Security, plus the language section
   for the stack. Prefer a few evidenced paths to a checklist
   dump.
4. Trace each candidate from entrypoint to sink with exact lines. Reconstruct the strongest controls already on the path (validation, identity, authorization, normalization, framework, containment). A control you cannot see is not a control you may assume away. Mark it `needs_validation` with the exact missing fact and a safe plan to get it.
5. Reproduce locally when the boundary result can be shown with a fixture,
   harness, existing test or isolated loopback call. Stop at the minimum effect
   (wrong return, unauthorized dummy record, sanitizer hit). Never continue to
   persistence, post-fault or concealment material.
6. Independent verification: every proposed `confirmed` goes to a verifier that
   did not hunt it and that must try to *refute* it from source. Merge
   corrections, keep one final record per fingerprint, and record rejections so
   a later run does not re-litigate them.

If you run anything, run it only in a sandbox enforced by the OS. Give it no
external network and an empty allowlisted environment. Mount the target and
toolchain read-only, and allow writes to one scratch directory only. Set limits
for CPU, memory, processes, file size and time. Do not install dependencies.
If you cannot enforce all of these, do not run the code. Report the missing
control as a `needs_validation` blocker with a safe validation plan. Use dummy
users and fixtures. Never use deployed endpoints, shared services, production
identities or other people's data.

**Severity anchors** are in `finding-standard.md`. Only `confirmed` records
carry one.

**Output:** `AUDIT_<PROJECT>_SECURITY_<YYYYMMDD>.md`. Include an executive
summary with severity counts, recommendation and coverage. List confirmed
findings, then the `needs_validation` list with its exposure tags (`public`,
`boundary` or `internal`) and exact blockers. Add the rejected list, the
coverage ledger, and the method and its limits. Do not include live-probe
instructions.

---

## `spec` — two axes, deliberately unreconciled

**Scope.** `git diff <fixed-point>...HEAD`, with the fixed point confirmed to
resolve and the diff confirmed non-empty before any analysis starts.

**Axis 1 — Standards.** Find what the repo itself documents: `AGENTS.md`,
`CLAUDE.md`, `CONTRIBUTING.md`, lint and format config, architecture docs,
`dj/product-guidelines.md`. A documented standard always beats a generic
smell. Then apply the code-smell baseline in `checklists.md` §Lean as labelled
heuristics ("possible Feature Envy"), never as violations. Skip anything tooling
enforces.

**Axis 2. Spec.** Locate the originating spec. Check issue references in commit messages. Also check a path the user gave, a spec or plan file matching the branch, or the dj track for this work. If none exists and the user says there is none, skip this axis and say so. Do not invent a spec from the diff. Report missing or partial requirements, and behaviour nobody asked for (scope creep). Also report requirements that look implemented but are implemented wrongly. Quote the spec line for each.

**Output:** `## Standards` and `## Spec` sections side by side, not merged and
not reranked, then one line per axis: count and the worst item *within* that
axis. A single cross-axis winner is exactly the reranking this mode exists to
prevent.

---

## `perf` — measure before claiming

**Scope.** The named path, endpoint, screen or operation, plus the data volume
and concurrency it runs at.

**Steps.**

1. Intake: symptom (latency, memory growth, CPU, jank, throughput), reproduction,
   environment, data scale, build type (debug builds lie about performance).
2. Code-first: look for work repeated for each item, such as N+1 queries, per-item syscalls or parsing on every call. Look for O(n²) work over growing input, caches or lists with no limit. Work on the wrong thread (blocking a UI or event loop). Check serial I/O that could run at the same time, allocation in hot loops, missing indexes. Payloads that grow with history.
3. For web surfaces, check Core Web Vitals: LCP, INP (TBT is its lab proxy),
   CLS, FCP and Speed Index. Also check render-blocking resources, network
   dependency chains, oversized or unbundled payloads, layout shifts from late
   content, cache headers and hydration cost. Keep lab data (Lighthouse or a
   trace) separate from field data (CrUX or RUM), and say which one you have.
   Thresholds and metric definitions change, so confirm current numbers from
   current docs rather than memory.
4. Separate suspicion from measurement. Cite the loop and count its iterations;
   do not say "this may be slow". If runtime evidence is needed and
   unavailable, say exactly which measurement would settle it.
5. Fix with the smallest change that removes the cost. State how to verify: the command, the input size, the metric. The before/after you expect.

**Output:** inline: symptoms observed, root cause with `path:line`, measured or
clearly-labelled-unmeasured effect, fix, verification plan. Never claim a
speed-up you have not measured.

---

## `ui` — flows, screens, accessibility

**Scope.** The flow or screen named, at the states it actually has.

**Steps.**

1. Capture evidence first: screenshots or a running surface for the flow's
   steps, in order. Describe the step list. If only code is available, review
   the states the code can render and say that visual judgement is limited.
2. Walk needed states. Every data surface needs empty, loading, error,
   partial/failed, and offline/pending. Missing or indistinguishable states are
   findings — and a failure rendered as an empty success is the most common one.
3. Check interaction:
   - Keyboard reachability and order.
   - Focus visibility and restoration.
   - Destructive-action confirmation.
   - Disabled vs read-only vs hidden.
   - Undo for anything irreversible.
   - Copy that names the object acted on.
4. Accessibility quick pass (WCAG 2.2 AA): Check text and non-text contrast,
   target size, keyboard traps, and visible labels instead of placeholder-only
   fields. Check errors with a suggested fix, and make sure motion or colour is
   not the only signal. Check page language, heading order, alt text for
   meaningful images, and status messages read out by screen readers.
5. Judge the flow, not the paint: extra steps, unclear defaults, silent scope
   changes, irreversible paths without warning, states the user cannot recover
   from.
6. Tie each finding to a step or screenshot, and separate what could not be
   judged from static evidence (timing, screen-reader output, real input
   latency).

**Output:** numbered steps, findings tied to evidence, accessibility risks tied
to evidence, and an explicit limits section.

---

## `api` — contract and migration breaking changes

**Scope.** The API definitions, schema files, database migrations, and version manifests:
- REST/OpenAPI: `openapi.yaml`, `openapi.json`, `swagger.json`, route definitions.
- GraphQL: `.graphql`, `.gql`, schema definition files.
- Protobuf / gRPC: `.proto` files, generated stubs, service definitions.
- Database migrations: `migrations/`, `alembic/`, `flyway/`, `db/migrate/`, `prisma/migrations/`.
- Versioning: `package.json`, `pyproject.toml`, `Cargo.toml`, git tags.

**Steps.**

1. **Classify API changes:**
   - Additive / non-breaking: new optional settings, new endpoints, new fields in response payloads.
   - Breaking changes: removed endpoints, renamed settings/fields, new needed query/header/body fields, widened input types, narrowed response types, changed default values, changed HTTP status codes.
2. **REST / OpenAPI contract verification:**
   - Detect route deletions or path template changes without deprecation headers (`Sunset`, `Deprecation`).
   - Check request setting requirements: adding a needed query or header setting breaks existing API consumers.
   - Response envelope stability: removing keys from JSON responses or converting single values to arrays breaks deserializers.
   - Enum changes: adding enum values to responses can break strict clients; removing enum values from requests breaks callers.
   - Error schema stability: changing error response payload structure breaks client SDK error handlers.
3. **Protobuf & gRPC wire-compatibility:**
   - Verify tag numbers: changing, reusing, or reordering protobuf field numbers corrupts binary wire data.
   - Reserved fields: verify that deleted fields and tag numbers are explicitly marked `reserved` to prevent reuse.
   - Field name stability: verify field renames do not break JSON PB mapping or text format serialization.
   - Type conversions: flag dangerous conversions (e.g. `int32` to `int64` is wire-compatible in varint, but breaks generated code and language types; scalar to `repeated` breaks wire format).
4. **Database migration safety & zero-downtime deployment:**
   - Table-locking DDL: flag `ALTER TABLE ADD COLUMN` with non-null constraints lacking server-side defaults, or full table locks without `LOCK=NONE` / `CONCURRENTLY` (e.g. Postgres `CREATE INDEX CONCURRENTLY`).
   - Destructive operations: flag `DROP COLUMN`, `DROP TABLE`, or column renames executed in a single release. Enforce the Expand and Contract pattern (Phase 1: add new column, duplicate writes. Phase 2: backfill. Phase 3: switch reads. Phase 4: deprecate and drop).
   - Reversibility: verify every migration file defines an operable `down` / rollback step that does not result in irreversible data loss.
5. **Semver verification:**
   - Compare proposed version bump against contract diff: breaking changes need a MAJOR version increment (`X.0.0`). Non-breaking additions need MINOR (`0.X.0`). Bug fixes without schema changes need PATCH (`0.0.X`).

**Minimum axes:** compatibility, correctness, security, tests.

**Output:** inline report: contract diff summary, breaking changes table (with consumer impact and deprecation window), database migration safety matrix, and semver recommendation.

---

## `release` — pre-ship gate

**Scope.** The artifact about to ship and the machinery that produces it.

**Checklist.**

- Build reproducible from a clean checkout; lockfile committed and honoured.
- Dependencies pinned (exact versions in manifests, actions pinned by commit
  SHA), no known-vulnerable versions, no dependency added for a few lines.
- CI actually gates: needed checks, branch protection, workflow `permissions`
  minimal, no `pull_request_target` with untrusted checkout, no secrets exposed
  to fork builds, no curl-pipe-shell installs.
- Secrets absent from history and config; environment separation real; secure
  defaults.
- Tests the release depends on pass from a clean environment, not only locally.
- Docs, changelog, version and migration notes match what ships; removed
  features are removed from the docs too.
- Delivered footprint and packaging are intentional (size budget, excluded
  fixtures, no debug symbols or caches shipped).
- Rollback exists and was exercised.

**Output:** inline gate result: ship / ship with conditions / block, each
condition with its evidence. Anything you could not check is listed, not
assumed passing.
