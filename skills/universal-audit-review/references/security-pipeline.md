# Security pipeline (detail for `security` mode)

The phases below are separate on purpose. Discovery finds plausible candidates;
validation decides whether they are real; attack-path analysis decides whether
they matter and how much; only then is a severity written. Collapsing them is
how a pattern match becomes a "critical vulnerability".

---

## 0. Threat model (before hunting)

Write a short repository-scoped model and reuse it only while it matches:

- **Architecture** — components, entry points, data stores, background jobs,
  external calls, deployment shape.
- **Attacker capabilities** — remote unauthenticated, authenticated user,
  other tenant, local user, malicious file/archive, compromised dependency.
- **Trust boundaries** — where identity, privilege or trust level changes, and
  which control is supposed to enforce it.
- **Security-relevant failure modes** — what goes wrong here that matters, and
  what the owner has said about it (`SECURITY.md`, `AGENTS.md`, policy docs).
- **Scope** — what this audit covers. Record it; do not silently narrow the
  model to the changed files.

A supplied model is preserved unless the user asks to revise it. A model is not
a finding: hypotheses it suggests still need evidence.

## 1. Candidate discovery

Keep a ledger. Every candidate gets an id and labelled locations:

| Label | Means |
|---|---|
| `entrypoint` | where the lower-trust input enters |
| `root_control` | the check that should have stopped it, or the line where it is missing |
| `sink` | the dangerous operation reached |
| `concrete_implementation` | the subclass, codec, route branch or handler that actually runs |

Rules that keep the ledger honest:

- **One root cause per candidate; one candidate per independently reachable
  instance.** If a shared helper is broken and ten routes reach it, keep the
  helper as `root_control` and list the routes as affected instances. If the
  routes have different controls or sinks, they are separate candidates.
- Do not claim "all variants" without enumerating them. If a finding says every
  parser, codec, subclass or route branch is affected, name them, or narrow the
  claim.
- Candidate discovery is about **plausibility**, not severity. Do not calibrate
  severity here, and do not suppress in discovery.
- Trust the code path over the commit message, the PR description, or the
  ticket. Narratives are commonly incomplete.
- Stay anchored: in a diff scan, follow the change into the files it needs, but
  do not drift into an unrelated repository sweep.
- Carry forward any advisory/CVE seed row until local code evidence closes it.
  A louder neighbouring finding does not close a different root control.
- Every candidate that enters the pipeline leaves a disposition, including the
  boring ones. Silent coverage gaps are the defect this ledger exists to stop.

## 2. Validation ladder

Use the strongest method that is feasible and proportionate, in this order:

1. **Crash / memory-safety proof** — build a debug variant, minimize a crashing
   input. Bounded effort only.
2. **Sanitizer or debugger** — ASan/valgrind or a non-interactive `gdb`/`lldb`
   trace that shows the source-to-sink path (`-batch -ex run -ex bt -ex quit`).
3. **Focused test** — adapt the existing harness to exercise the vulnerable path
   and assert the vulnerable behaviour.
4. **Real interface** — HTTP, CLI, RPC, parser, package API, queue message; the
   smallest crafted input that reaches the sink.
5. **Static trace** — source, control, sink, reachability, boundary evidence,
   counterevidence, proof gap. This is a legitimate final answer, not a failure,
   when runtime setup is unavailable or disproportionate.

Rules:

- Confidence comes from the method and the evidence, **not** from how dangerous
  the bug class sounds.
- Missing services, credentials, internal infrastructure or production config
  are **not** counterevidence. Record the proof gap, assign an exposure tag
  (`public`, `boundary`, `internal`), and mark `needs_validation`.
- Prefer reproducing the original target over a reimplementation. If it does
  not build, diagnose enough to know whether a focused harness or disposable
  copy can still exercise the original code.
- Short, bounded, non-interactive commands; disposable build copies belong in
  the scratch directory, never in the audited tree.
- A long-running command with output, artefacts or resource use is not
  "inconclusive" — check status, logs and timestamps before abandoning it.
- Do not imply a check happened when it did not. "Not reproduced; static trace
  only" is a valid, honest validation result.

Each candidate ends in exactly one disposition: `reportable`, `suppressed`,
`not_applicable`, or `deferred`, with `survives: yes | no | uncertain` and the
evidence or exact proof gap that produced it.

## 3. Counterevidence pass

Before finalising scope or reportability, ask what the repository says **against**
your own finding, field by field:

- Is it in scope for the threat model, and does it belong to a product surface
  or production workflow?
- What identity is required, and is that identity actually lower-trust?
- Is it exposed, or internal-only / admin-only / test-only?
- Does it cross a boundary, or is the "attacker" the same principal as the
  victim?
- What preconditions must hold, and are they realistic for this deployment?
- What is the impact surface if the path works — and what is the strongest
  evidence the path is not reachable?

Record the counterevidence and why it is or is not dispositive. Rules:

- Missing ingress evidence is not by itself proof of safety.
- A safe sibling route is a negative control for that sibling, not for a
  different default factory, wrapper or codec.
- Deprecated, opt-in or "documented as dangerous" APIs still count when the
  shipped code contains a bypassable control and a plausible cross-boundary
  source. State the precondition; do not suppress.
- Suppression requires exact containment evidence, not absence of a known
  exploit: caller-side recovery, equivalent prevalidation, or a genuinely
  non-security boundary.

## 4. Severity and policy

Calibrate from the attack path, mechanically, once the facts are set:

1. **Impact** — what the attacker gains or destroys, at the demonstrated
   privilege.
2. **Likelihood** — exposure, preconditions, and whether the capability is
   common in this deployment.
3. **Severity** — apply the anchors in `finding-standard.md`; never exceed
   demonstrated impact.
4. **Policy** — the project or the user may cap severity or exclude a class
   (accepted risk, out-of-scope component, test-only code). Apply that
   separately and record the decision; do not re-argue severity afterwards.

## 5. Variance reduction (deep scan)

For a high-stakes audit, one pass is one sample. If the host supports it, run
**two to three independent passes** over the same scope with fresh context, then:

- merge by root cause and fingerprint;
- keep a finding only if a pass produced evidence for it, not because most
  passes missed it;
- list findings unique to one pass with their evidence, since those are where a
  single pass's blind spot would have hidden;
- report the pass count and the disagreement. Do not present a repeat scan as a
  fresh audit headline.

Repeat passes cost real time and money. Say what they cost and skip them for a
small diff.

## 6. Writeup

A vulnerability writeup is a different document from the audit report. When one
is requested:

- Affected releases and the exact revision, traced from history — do not guess
  a version range.
- The vulnerable source path, the control that should exist, and the fix commit
  if one already exists.
- The reproduction, with the minimum input and the observed result.
- Impact in the owner's terms, and a remediation with a regression test.
- No exploit chain beyond what the evidence supports, and no live-target
  instructions.
