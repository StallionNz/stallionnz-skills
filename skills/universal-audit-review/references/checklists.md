# Checklists

Use the axis sections the mode requires. Each line is a question about *this*
code, not a box to tick. A "yes, and here is the line" is a candidate; a "no"
is not automatically a finding (see `finding-standard.md`).

---

## Correctness

- Edge values: empty, zero, one, last item, maximum, negative, null/None,
  absent field, duplicate keys, whitespace-only, unicode, very long input.
- Boundaries: off-by-one in ranges and pagination, inclusive vs exclusive,
  integer overflow, float equality, rounding and currency, unit mixing
  (ms/s, bytes/MiB, bits/bytes), timezone-naive datetimes, DST, leap days.
- Control flow: early return that skips cleanup, `else` on the wrong `if`,
  negated condition that reads as its opposite, fallthrough, swallowed errors,
  bare `except:`/`catch {}`/`rescue nil`, ignored exit codes and return values.
- State: anything cached that can go stale, a flag set before the work succeeds,
  partial write without a transaction, retry that is not idempotent.
- Callers: a changed signature, return shape or exception contract breaks a
  caller that was not updated; the same rule implemented differently in two
  places; a fix applied in one caller while the shared function stays broken.
- Failure modes: what the user sees when the dependency is down, the file is
  missing, the parse fails halfway, the disk is full, the process is killed.

## Security

For each: can a lower-trust principal reach it, and what is the worst result?

One root cause, one finding. When a shared helper is broken, name it and list
the reachable instances; when a claim covers "all variants", enumerate the
concrete implementations (codecs, subclasses, route branches, operation types)
instead of asserting a family. A louder neighbouring finding never closes a
different root control. The full discovery → validation → attack-path contract
is in `security-pipeline.md`.

- **Input and injection** — server-side validation with allowlists; SQL built by
  concatenation; NoSQL operators from input; shell invocation with user data;
  template injection; header injection; XXE; log injection; regex built from
  input (unbounded backtracking); mass assignment.
- **Output** — context-correct encoding (HTML, attribute, JS, CSS, URL); raw
  HTML sinks (`innerHTML`, `dangerouslySetInnerHTML`, `|safe`, `mark_safe`);
  unescaped error text; user content in filenames or headers.
- **Authentication and session** — password hashing (argon2id/bcrypt/scrypt,
  never fast hashes), salt and work factor, lockout and rate limiting on login
  and reset, token entropy ≥ 128 bits, token lifetime and rotation, cookie
  `HttpOnly`/`Secure`/`SameSite`, invalidation on logout and password change,
  re-auth for sensitive actions, MFA bypass paths.
- **Authorization** — every object access scoped to the caller (IDOR), default
  deny, function-level checks on admin paths, roles not settable from input,
  horizontal and vertical escalation, authorization re-checked after
  authentication, one central decision point rather than per-route copies.
- **Cryptography** — modern primitives and modes (AES-GCM, ChaCha20-Poly1305;
  no ECB, no MD5/SHA1 for security, no home-rolled crypto), nonce/IV rules per
  mode, constant-time comparison for secrets, certificate and hostname
  verification enabled, no `verify=False`, no pinned-but-expired certificate,
  key storage outside the repo, rotation story.
- **Secrets** — hardcoded keys, tokens in URLs, secrets in logs, in error
  messages, in crash reports, in fixtures, in history, in CI config, in build
  artifacts. Report the location and the pattern name only.
- **Filesystem and paths** — user input joined into paths without normalization,
  `..` traversal, symlink following, archive extraction outside the target
  (zip-slip), temp files with predictable names, permissions too broad,
  `chmod 777`, TOCTOU between check and use.
- **Deserialization and parsing** — `pickle`, `yaml.load` without a safe loader,
  `eval`/`exec`, native object deserialization from untrusted bytes, XML
  entities, unbounded archive/JSON/CSV expansion, parser crash that escapes as a
  process abort.
- **Network** — SSRF (user-controlled URL, redirects, DNS rebinding, internal
  metadata endpoints), TLS verification, redirect following across origins,
  webhook signature verification, CORS with credentials, CSRF on state-changing
  endpoints.
- **Resource limits** — unbounded loops and recursion on input, no body size cap,
  no timeout, no rate limit, memory growth from attacker-controlled length,
  decompression bombs, queue without a ceiling.
- **Concurrency** — check-then-act races (create-if-absent, balance, coupon),
  lock ordering and ABBA deadlocks, state shared across processes, atomicity of
  read-modify-write, double-spend and double-submit, idempotency keys.
- **Disclosure and logging** — stack traces to users, verbose errors, debug
  endpoints, directory listing, version banners, secrets or PII in logs,
  missing audit trail for sensitive actions, log tampering.
- **Business logic** — workflow step skipped, price or quantity from the client,
  refund or cancellation without state validation, trial and quota bypass,
  privilege granted by editing a request.

## Scale and load

- Fine for one user, wrong for many: per-process state that must be shared,
  the same work repeated by every worker, memory or lists that only grow,
  a query per item, O(n²) on input that grows, locks held across I/O.
- Startup and shutdown: work done on every start that should be once, resources
  acquired without release, shutdown order that drops in-flight work.
- Backpressure: what happens at 10× and 1,000× the assumed load; unbounded
  queues; retry storms; missing jitter.

## Tests

- Does a test fail if this behaviour breaks? Temporarily break it mentally (or
  locally) and name the test.
- Assertions: real ones, not "no exception"; one behaviour per test; no
  assertion on an implementation detail that will churn.
- Fakes: does the fake reproduce the real contract, or does it encode the bug?
- Flakiness: time, ordering, network, sleeps, shared fixtures, global state.
- Risky logic with no test: parsers, money, auth, migrations, data writes, bug
  fixes. Coverage percentage is not the measure; the risky branch is.
- Tests that were weakened, skipped or deleted in the change — read the diff for
  `skip`, `xfail`, `pytest.mark`, `assert True`, `--no-verify`, comment-outs.

## Performance

- Algorithmic cost against real input size; hidden quadratic work in a loop.
- Repeated work that could be hoisted, batched or cached; cache invalidation and
  memory ceiling for that cache.
- I/O: chatty calls, missing index, `SELECT *` on a wide table, N+1 queries,
  synchronous network on a render path, per-item subprocess.
- Memory: loading whole files, growing lists, leaks via listeners or global
  registries, copies in a hot path.
- Blocking the wrong thread: UI thread, event loop, signal handler.
- Claim only what was measured; name the metric and the input.

## Lean and design

Delete or shrink before adding. Each item is a delete / reuse / stdlib / yagni /
merge / split decision with a named target.

- **Delete:** dead code, unused options, flags, config keys and env vars nobody
  sets, unreachable branches, speculative features, commented-out code.
- **Reuse:** the repo already has this helper (name the path); two helpers doing
  the same thing (keep one); two call sites drifting apart.
- **Standard library / platform:** a dependency doing what the stdlib or the
  platform does; a custom implementation of a solved problem.
- **YAGNI:** abstraction with one implementation, factory with one product,
  wrapper that only forwards, interface with one caller, config for a decision
  nobody makes, generic parameter never varied.
- **Merge:** near-copies that must change together.
- **Split:** one function or class doing unrelated jobs, hard to read or test.
  Split by job, never by line count, and never into helpers that exist only to
  make a function shorter.
- **Smells (judgement calls, label them as such):** Mysterious Name, Duplicated
  Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches,
  Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains,
  Middle Man, Refused Bequest. A documented repo standard overrides any of
  these.
- **Complexity check:** could a reader understand this in one pass? Is the
  change more generic than the problem requires?

## Docs and claims

- Comments that explain *what* rather than *why*; comments that now lie;
  TODOs whose condition is already met; docstrings that describe a signature
  that changed.
- README, docs and help text promising behaviour the code does not have;
  documented defaults that differ from real defaults; examples that no longer
  run.
- **Instruction files** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`): are the
  build/test/lint commands real and runnable from a clean checkout? Do the
  stated conventions match what the code and config actually do? Does the file
  duplicate what tooling already enforces? Are paths, package names and
  structure stale? Is anything ambiguous enough that two readers would act
  differently? Does it forbid or require something the code violates? A
  bloated instruction file costs every future agent and reader context, so
  length is a finding when it carries no decisions.
- Changelog and version: does the release note match what actually changed?
- Removed or renamed behaviour still documented as current.

## Supply chain and CI

- Dependencies: exact pins, lockfile present and used, transitive risk,
  abandoned packages, duplicate functionality, install scripts, typosquat-shaped
  names.
- **Vulnerability databases (CVEs) vs manifest hygiene:**
  - Differentiate static dependency hygiene (lockfiles committed, SHA-pinned actions,
    minimal token permissions) from dynamic vulnerability tracking (CVEs).
  - An auditor must never guess or fabricate CVE identifiers or advisory numbers
    from parametric model memory.
  - If local SCA tooling is available in the environment (`npm audit`, `pip-audit`,
    `cargo audit`, `govulncheck`, `trivy`), execute it and report its exact verified
    findings.
  - If SCA tooling is unavailable or cannot run without network access, report
    manifest hygiene (unpinned version ranges, missing integrity hashes, unpinned
    GitHub Actions) rather than unverified CVE claims.
- CI: workflows pinned by commit SHA, minimal `permissions`, no secret exposure
  to untrusted code, no `pull_request_target` with a checkout of the PR head,
  no curl-pipe-shell, build reproducibility, caches not poisoning artifacts.
- Repo hygiene: branch protection, required review, signed releases, ignored
  generated files actually ignored, large binaries in history, delivered
  footprint budget.
- Release: version bump, migration path, rollback, artifact signing,
  checksums, SBOM if the project claims one.

## Characters and numbers

- Invisible and bidi codepoints, zero-width characters, homoglyphs inside
  identifiers, NBSP or smart quotes inside source strings, BOM, mixed line
  endings, mixed tabs and spaces, missing final newline — each with its
  consequence (hides code from review, defeats grep, breaks a compared string,
  breaks a parser).
- Magic constants (timeouts, retries, ports, sizes, thresholds) with no name or
  reason; duplicate constants that must agree; protocol versions and binary
  offsets hardcoded in several places.
- Numbers that came from somewhere unstated: is 4096 a page size, a limit, or a
  guess? Is the timeout in the same unit as the timer it feeds?

## Language traps

- **Python:** mutable default arguments, bare `except`, `except Exception: pass`,
  naive `datetime.now()`, `os.path` string joins instead of `pathlib` with
  normalization, `assert` for runtime validation (stripped under `-O`), late
  binding in closures, `is` on values, `shell=True`, regex without `re.escape`,
  blocking calls inside `async def`.
- **Rust:** `unsafe` without a safety argument, aliasing and lifetime assumptions
  across FFI, `unwrap`/`expect`/`panic!` on input-reachable paths in a server,
  `Send`/`Sync` impls asserted rather than derived, blocking work inside async,
  lock held across `.await`, `mem::forget` and `set_len`, arithmetic overflow in
  release, packed `repr` field references.
- **JavaScript/TypeScript:** `any` widening an untrusted value, floating
  promises, unawaited `forEach(async ...)`, prototype pollution via recursive
  merge, `==` coercion, `JSON.parse` of unbounded input, `eval`, dynamic
  `require`/`import` from input, SSR/CSR mismatch leaking server data.
- **Shell/CI:** unquoted variables, `set -e` missing, `rm -rf "$VAR"` with an
  empty `VAR`, `eval` on input, world-writable temp files, secrets on the
  command line.
- **C/C++:** unchecked length arithmetic, signed/unsigned mixing, `strcpy` family
  on input, missing null termination, double free, use after free, integer
  truncation before allocation.
- **Go:** goroutine leaks (sending to unbuffered channel with no reader, missing
  `context.WithCancel` cancellation, unhandled `select` default), nil interface
  trap (typed nil stored in an `error` or `interface{}` is not `nil`, e.g.
  `var p *Err = nil; var err error = p; err != nil`), data races on concurrent
  map access or slice append, `sync.Mutex` or `sync.WaitGroup` copied by value,
  unchecked errors on deferred cleanup (`defer f.Close()`), `time.After` inside
  loops leaking uncollected timers, loop variable capture across goroutines
  in Go < 1.22, pointer vs value receiver inconsistency on mutated fields.
- **Java / Kotlin:** resource leaks from unclosed streams, sockets, or JDBC handles
  (omitted try-with-resources or `.use()`), unsafe native object deserialization
  (`ObjectInputStream`), XML External Entity (XXE) in unhardened `DocumentBuilderFactory`,
  unbounded thread pools (`Executors.newCachedThreadPool`), double-checked locking
  lacking `volatile`, SQL injection via string concatenation in JPA/Hibernate;
  Kotlin `!!` operator panic paths on external payloads, `GlobalScope` breaking
  structured concurrency, catching `Exception` and swallowing `CancellationException`
  (breaking coroutine cancellation hierarchies), N+1 queries from lazy associations
  accessed outside transaction scope.
- **C# / .NET:** `async void` methods (unhandled exceptions crash the host process),
  missing `using` / `await using` on `IDisposable` / `IAsyncDisposable` resources,
  sync-over-async thread pool starvation (`.Result` or `.GetAwaiter().GetResult()`
  on Task), multiple enumeration of deferred `IEnumerable` queries, raw SQL
  interpolation in Entity Framework (`FromSqlRaw`) or Dapper, capturing outer
  loop variables in deferred LINQ closures, unvalidated object state in model
  binding.

## UI and accessibility

- Required states: empty, loading, error, partial/failed, offline/pending,
  success. A failed operation rendered as empty success is the highest-value
  finding in this axis.
- Interaction: keyboard reachability and order, focus visibility and restoration,
  destructive confirmation, disabled vs read-only vs hidden, undo, copy that
  names the object, no dead-end states.
- WCAG 2.2 AA quick pass: contrast (text and non-text), visible labels, error
  identification and suggestion, target size, no keyboard trap, no motion-only
  meaning, heading structure, meaningful alt text, status messages announced,
  no reliance on colour alone.
- Product flow: unnecessary steps, unclear defaults, irreversible paths without
  warning, silent scope changes, recovery impossible after an error.

## API contracts and migrations

- **Endpoint lifecycle:** Deleted endpoints, path changes, or HTTP method changes without deprecation period, documentation, or redirection; missing `Sunset` or `Deprecation` response headers on deprecated routes.
- **Request parameters:** Adding a required query parameter, path parameter, or header to an existing route; tightening validation regex or range on existing fields.
- **Payload & JSON schemas:** Removing fields from response objects; changing field data types (e.g. number to string, scalar to array); narrowing enum values in responses; adding enum values in requests without client versioning.
- **Protobuf / gRPC:** Reused, deleted, or reassigned field tag numbers; missing `reserved` statements on deleted field numbers and names; changing scalar types to `repeated`; changing wire formats.
- **Database schema evolution:** Non-concurrent index creation on high-write tables; adding non-nullable columns without default values; table locks during long-running DDL operations; dropping columns or tables without multi-phase deployment (Expand-and-Contract); column renames breaking actively running application servers.
- **Migration resilience:** Irreversible DDL operations lacking down/rollback scripts; unversioned migrations; migrations assuming specific database state without idempotency checks (`IF EXISTS` / `IF NOT EXISTS`).
- **Semantic versioning:** Releasing breaking API or schema changes under a patch or minor version bump; mismatched version numbers across repository manifests.
