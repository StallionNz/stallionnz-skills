# Checklists

Use the axis sections the mode needs. Each line is a question about *this*
code, not a box to tick. A "yes, and here is the line" is a candidate; a "no"
is not automatically a finding (see `finding-standard.md`).

---

## Correctness

- Edge values: empty, zero, one, last item, maximum, negative, null/None,
  absent field, duplicate keys, whitespace-only, unicode, very long input.
- Boundaries:
  - Off-by-one in ranges and pagination.
  - Inclusive vs exclusive.
  - Integer overflow.
  - Float equality.
  - Rounding and currency.
  - Unit mixing (ms/s, bytes/MiB, bits/bytes).
  - Timezone-naive datetimes.
  - DST.
  - Leap days.
- Control flow:
  - Early return that skips cleanup.
  - `else` on the wrong `if`.
  - Negated condition that reads as its opposite.
  - Fallthrough.
  - Swallowed errors.
  - Bare `except:`/`catch {}`/`rescue nil`.
  - Ignored exit codes and return values.
- State:
  - Anything cached that can go stale.
  - A flag set before the work succeeds.
  - Partial write without a transaction.
  - Retry that is not safe to repeat.
- Callers: a changed signature, return shape or exception contract can break a
  caller that was not updated. Look for the same rule implemented differently
  in two places. Also check fixes applied to one caller when the shared
  function is still broken.
- Failure modes:
  - What the user sees when the dependency is down.
  - The file is missing.
  - The parse fails halfway.
  - The disk is full.
  - The process is killed.

## Security

For each: can a lower-trust principal reach it, and what is the worst result?

Keep one root cause per finding. If a shared helper is broken, name it and list
every reachable place. If a claim covers "all variants", list the real
implementations: codecs, subclasses, route branches or operation types. A loud
nearby finding does not close a different control. The full discovery,
validation and attack-path steps are in `security-pipeline.md`.

- **Input and injection**. Check server-side validation and allowlists. Look for SQL built by joining strings and NoSQL operators taken from input. Look for shell calls with user data, template or header injection, XXE, log injection and regex built from input. Also check for mass assignment.
- **Output** — context-correct encoding (HTML, attribute, JS, CSS, URL); raw
  HTML sinks (`innerHTML`, `dangerouslySetInnerHTML`, `|safe`, `mark_safe`);
  unescaped error text; user content in filenames or headers.
- **Authentication and session** — Check password hashing (argon2id, bcrypt or
  scrypt, never fast hashes), salt and work factor. Check login and reset
  lockouts and rate limits, plus token strength (128 bits or more), lifetime
  and rotation. Check cookie flags (`HttpOnly`, `Secure`, `SameSite`), logout
  and password-change invalidation, re-auth for sensitive actions, and MFA
  bypass paths.
- **Authorization** — Check that each object access is limited to its caller
  (IDOR) and that access is denied by default. Check admin paths for
  function-level checks, and make sure roles cannot be set from input. Test
  both horizontal and vertical escalation. Check authorization again after
  login, and prefer one central check over copies in every route.
- **Cryptography** — Use modern tools and modes (AES-GCM or ChaCha20-Poly1305).
  Do not use ECB, MD5 or SHA1 for security, or your own crypto. Follow the
  nonce/IV rules for the mode. Compare secrets in constant time. Keep
  certificate and hostname checks on (`verify=False` is a finding), and do not
  pin expired certificates. Keep keys outside the repo and plan how to rotate
  them.
- **Secrets**. Hardcoded keys, tokens in URLs, secrets in logs, in error messages, in crash reports, in fixtures, in history, in CI config, in build artifacts. Report the location and the pattern name only.
- **Filesystem and paths**:
  - User input joined into paths without normalization.
  - `..` traversal.
  - Symlink following.
  - Archive extraction outside the target (zip-slip).
  - Temp files with predictable names.
  - Permissions too broad.
  - `chmod 777`.
  - TOCTOU between check and use.
- **Deserialization and parsing**:
  - `pickle`.
  - `yaml.load` without a safe loader.
  - `eval`/`exec`.
  - Native object deserialization from untrusted bytes.
  - XML entities.
  - Unbounded archive/JSON/CSV expansion.
  - Parser crash that escapes as a process abort.
- **Network**:
  - SSRF (user-controlled URL, redirects, DNS rebinding, internal metadata endpoints).
  - TLS verification.
  - Redirect following across origins.
  - Webhook signature verification.
  - CORS with credentials.
  - CSRF on state-changing endpoints.
- **Resource limits**:
  - Unbounded loops and recursion on input.
  - No body size cap.
  - No timeout.
  - No rate limit.
  - Memory growth from attacker-controlled length.
  - Decompression bombs.
  - Queue without a ceiling.
- **Concurrency**:
  - Check-then-act races (create-if-absent, balance, coupon).
  - Lock ordering and ABBA deadlocks.
  - State shared across processes.
  - Atomicity of read-modify-write.
  - Double-spend and double-submit.
  - Keys that make retries safe.
- **Disclosure and logging**:
  - Stack traces to users.
  - Wordy errors.
  - Debug endpoints.
  - Directory listing.
  - Version banners.
  - Secrets or PII in logs.
  - Missing audit trail for sensitive actions.
  - Log tampering.
- **Business logic**:
  - Workflow step skipped.
  - Price or quantity from the client.
  - Refund or cancellation without state validation.
  - Trial and quota bypass.
  - Privilege granted by editing a request.

## Scale and load

- Check for code that works for one user but fails for many. Look for per-process state that must be shared, work repeated by every worker, and memory or lists that only grow. Look for a query per item, O(n²) work on growing input, and locks held across I/O.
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
- **YAGNI:**
  - Abstraction with one implementation.
  - Factory with one product.
  - Wrapper that only forwards.
  - Interface with one caller.
  - Config for a decision nobody makes.
  - Generic setting never varied.
- **Merge:** near-copies that must change together.
- **Split:** one function or class doing unrelated jobs, hard to read or test.
  Split by job, never by line count, and never into helpers that exist only to
  make a function shorter.
- **Smells (judgement calls, label them as such):**
  - Mysterious Name, Duplicated Code, Feature Envy.
  - Data Clumps, Primitive Obsession, Repeated Switches.
  - Shotgun Surgery, Divergent Change, Speculative Generality.
  - Message Chains, Middle Man, Refused Bequest.
  A documented repo standard overrides any of these.
- **Complexity check:** could a reader understand this in one pass? Is the
  change more generic than the problem needs?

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
  differently? Does it forbid or need something the code violates? A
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
  - If SCA tooling is unavailable or needs network access, report manifest
    hygiene instead of unverified CVE claims. Check for unpinned version ranges,
    missing integrity hashes and unpinned GitHub Actions.
- CI:
  - Workflows pinned by commit SHA.
  - Minimal `permissions`.
  - No secret exposure to untrusted code.
  - No `pull_request_target` with a checkout of the PR head.
  - No curl-pipe-shell.
  - Build reproducibility.
  - Caches not poisoning artifacts.
- Repo hygiene: branch protection, needed review, signed releases, ignored
  generated files actually ignored, large binaries in history, delivered
  footprint budget.
- Release: version bump, migration path, rollback, artifact signing,
  checksums, SBOM if the project claims one.

## Characters and numbers

- Look for invisible and bidi codepoints, zero-width characters and homoglyphs
  in identifiers. Check for NBSP or smart quotes inside source strings, a BOM,
  mixed line endings, mixed tabs and spaces, and a missing final newline. Say
  what each one breaks: review, search, string compare or parser.
- Magic constants (timeouts, retries, ports, sizes, thresholds) with no name or reason. Duplicate constants that must agree. Protocol versions and binary offsets hardcoded in several places.
- Numbers that came from somewhere unstated: is 4096 a page size, a limit, or a
  guess? Is the timeout in the same unit as the timer it feeds?

## Language traps

- **Python:**
  - Mutable default arguments.
  - Bare `except`.
  - `except Exception: pass`.
  - Naive `datetime.now()`.
  - `os.path` string joins instead of `pathlib` with normalization.
  - `assert` for runtime validation (stripped under `-O`).
  - Late binding in closures.
  - `is` on values.
  - `shell=True`.
  - Regex without `re.escape`.
  - Blocking calls inside `async def`.
- **Rust:** Look for `unsafe` with no safety argument, and aliasing or lifetime
  assumptions across FFI. Check for `unwrap`/`expect`/`panic!` on input paths
  in a server, and for `Send`/`Sync` impls that are asserted instead of
  derived. Look for blocking work in async, a lock held across `.await`,
  `mem::forget` or `set_len`, release-mode overflow, and packed fields.
- **JavaScript/TypeScript:**
  - `any` widening an untrusted value.
  - Floating promises.
  - Unawaited `forEach(async ...)`.
  - Prototype pollution via recursive merge.
  - `==` coercion.
  - `JSON.parse` of unbounded input.
  - `eval`.
  - Dynamic `require`/`import` from input.
  - SSR/CSR mismatch leaking server data.
- **Shell/CI:** unquoted variables, `set -e` missing, `rm -rf "$VAR"` with an
  empty `VAR`, `eval` on input, world-writable temp files, secrets on the
  command line.
- **C/C++:** unchecked length arithmetic, signed/unsigned mixing, `strcpy` family
  on input, missing null termination, double free, use after free, integer
  truncation before allocation.
- **Go:** Look for goroutine leaks: a send to an unbuffered channel with no
  reader, a missing `context.WithCancel` call, or an empty `select` default.
  Check for a typed nil stored in an `error` or `interface{}` (it is not `nil`),
  and for races on map access or slice append. Look for mutexes or wait groups
  copied by value and unchecked deferred errors such as `defer f.Close()`.
  Check `time.After` in loops, loop variable capture before Go 1.22, and
  mixed pointer and value receivers on changed fields.
- **Java / Kotlin:** Look for unclosed streams, sockets or JDBC handles, such as
  missing try-with-resources or `.use()`. Check for unsafe
  `ObjectInputStream`, XXE in an unhardened `DocumentBuilderFactory`, unbounded
  thread pools, and double-checked locking without `volatile`. Look for SQL
  built by joining strings in JPA or Hibernate. In Kotlin, check `!!` on
  external payloads, `GlobalScope`, and catches that swallow
  `CancellationException`. Check for N+1 queries from lazy links read outside
  a transaction.
- **C# / .NET:** Look for `async void` methods, because an unhandled exception
  can crash the host. Check for missing `using` or `await using` on
  `IDisposable` or `IAsyncDisposable` resources. Look for `.Result` or
  `.GetAwaiter().GetResult()` on a Task, which can starve the thread pool.
  Check for repeated `IEnumerable` reads, raw SQL in Entity Framework or
  Dapper, outer loop variables captured by LINQ, and unchecked model binding.

## UI and accessibility

- Needed states: empty, loading, error, partial/failed, offline/pending,
  success. A failed operation rendered as empty success is the highest-value
  finding in this axis.
- Interaction:
  - Keyboard reachability and order.
  - Focus visibility and restoration.
  - Destructive confirmation.
  - Disabled vs read-only vs hidden.
  - Undo.
  - Copy that names the object.
  - No dead-end states.
- WCAG 2.2 AA quick pass: Check text and non-text contrast, visible labels,
  target size, keyboard traps, and motion or colour used as the only signal.
  Check clear errors with a suggested fix, heading order, alt text for
  meaningful images, and status messages that screen readers announce.
- Product flow: unnecessary steps, unclear defaults, irreversible paths without
  warning, silent scope changes, recovery impossible after an error.

## API contracts and migrations

- **Endpoint lifecycle:** Deleted endpoints, path changes, or HTTP method changes without deprecation period, documentation, or redirection. Missing `Sunset` or `Deprecation` response headers on deprecated routes.
- **Request settings:** Adding a needed query setting, path setting, or header to an existing route. Tightening validation regex or range on existing fields.
- **Payload & JSON schemas:** Removing fields from response objects; changing field data types (e.g. number to string, scalar to array); narrowing enum values in responses; adding enum values in requests without client versioning.
- **Protobuf / gRPC:** Reused, deleted, or reassigned field tag numbers. Missing `reserved` statements on deleted field numbers and names. Changing scalar types to `repeated`. Changing wire formats.
- **Database schema evolution:** Non-concurrent index creation on high-write tables. Adding non-nullable columns without default values. Table locks during long-running DDL operations. Dropping columns or tables without multi-phase deployment (Expand-and-Contract). Column renames breaking actively running application servers.
- **Migration resilience:** Irreversible DDL operations lacking down/rollback scripts; unversioned migrations; migrations assuming specific database state without idempotency checks (`IF EXISTS` / `IF NOT EXISTS`).
- **Semantic versioning:** Releasing breaking API or schema changes under a patch or minor version bump; mismatched version numbers across repository manifests.
