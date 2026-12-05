# The finding standard

One definition governs every mode.

> A finding is a claim that this code, at this commit, produces a specific
> wrong outcome for a specific input or situation, and that the owner would fix
> it if they knew.

Anything that cannot be written in that form is advice, a question, or nothing.
Advice belongs in a clearly-labelled "worth considering" line, never numbered
alongside findings.

---

## The four questions

Every finding answers all four, or it is not ready:

1. **Where** — `path:line` (smallest range that contains the defect).
2. **When** — the concrete input, state, sequence or load that triggers it.
3. **Then what** — the wrong result and who feels it: crash, wrong number,
   data loss, unauthorized read, leak, 2 s of blocked UI, a support ticket.
4. **Fix and verify** — the smallest change that removes the cause, and the
   command or test that proves it.

"Could", "may", "potentially" and "consider" are not evidence. If a real
precondition is missing, either find it or downgrade to `needs_validation` with
the exact missing fact named.

---

## Verdicts

| Verdict | Means | Carries severity? | Appears in |
|---|---|---|---|
| `confirmed` | The path and the wrong result are established from source, and reproduced locally where reproduction is possible. | Yes | main findings |
| `needs_validation` | A source-grounded hypothesis is blocked by a decisive fact that is not in the repository (deployment config, proxy, runtime, provider, hardware, external service). | **No** | separate section |
| `rejected` | Considered and refuted by source, a visible control, impossible prerequisites or absent impact. | No | discard list, kept so the next run does not re-litigate it |

`needs_validation` is not a parking place for a guess. It must name: the blocked
step, the exact fact that would resolve it, an **exposure tag** (`public` = internet/client reachable, `boundary` = inter-service/tenant boundary, `internal` = local/admin/internal only) to allow teams to prioritize triage, and a safe way to get it (source
search, owner question, sandboxed fixture) — never a live probe.

---

## Severity

Severity describes **demonstrated impact only**. It is not plausibility,
novelty, or how bad the pattern sounds.

| Severity | Anchor |
|---|---|
| **critical** | Unauthenticated code execution, full data-store compromise, takeover of arbitrary accounts, or irreversible loss of the system's data. |
| **high** | An explicit security control is fully defeated with real consequences (auth bypass, cross-tenant read/write, stored script execution, authenticated code execution, unauthenticated remote stop of a shared service); or the product corrupts or loses user data on a normal path; or it fails at the load it is expected to serve. |
| **medium** | A real boundary violation or defect with limited blast radius, uncommon preconditions, or narrow consequences; a wrong result that a user notices but can work around; meaningful slowdown on a real path. |
| **low** | Disclosure of non-secret internals; a defect needing sustained effort for minimal gain; a real but small cost. |
| **info** | Confirmed and minimal impact; useful mainly as a prerequisite inside a larger finding. |

The high/medium discriminator: does the demonstrated result *fully defeat* an
explicit control for an action with real consequences, or only weaken it? If the
concrete damage cannot be stated, it is lower than it feels.

**Raise severity when** the risky path has no test that would fail, the defect
is reachable from an untrusted entry point, or the code is on a path the project
expects to serve at scale.
**Do not raise severity** because the fix is annoying, because the code is ugly,
or because a similar pattern was exploited somewhere else.

---

## Priority, separate from severity

Priority is the order to act in. It folds in severity, reach, fix cost and
blast radius.

| Priority | Use |
|---|---|
| `P0` | Block the release. Active vulnerability, data loss, or the product cannot run. |
| `P1` | Fix next. Defect that will bite in normal use, or a boundary weakness one step from exploitation. |
| `P2` | Ordinary defect; schedule it. |
| `P3` | Real but low-impact; worth fixing when nearby. |

A `P1` medium is normal (cheap fix, real impact); a `P2` high is normal (real
impact, large blast radius to change).

---

## Confidence

State it with a reason — "high: traced every caller", "medium: the production
config that would confirm this is not in the repo".

- **high** — read the whole path, verified callers and inputs, reproduced or
  mechanically confirmed.
- **medium** — source path clear, one link (deployment fact, data shape, call
  frequency) inferred.
- **low** — insight from patterns rather than the path. Such items normally
  belong in `needs_validation`, not in the findings list.

For security findings, confidence follows the **validation method**, not the
bug class: a crashing proof or sanitizer report is stronger than a focused
test, which is stronger than an interface reproduction, which is stronger than
a static trace. Say which one produced the finding. A memory-corruption class
validated only by reading is still `medium` confidence.

For multi-location security findings, label the locations rather than listing
them flat: `entrypoint` (where lower-trust input enters), `root_control` (the
check that should have stopped it), `sink` (the dangerous operation), and
`concrete_implementation` (the subclass, codec, route branch or handler that
actually runs). The root control is the line a fix must change; a fix at the
wrapper alone usually leaves the sibling paths open.

---

## Deduplicate by root cause, then fingerprint

Before reporting, group candidates that share a **root cause**, not merely a
title. One shared helper with the bug produces ten symptoms and one finding;
list the other call sites as affected locations rather than ten entries.

Give each surviving finding a stable fingerprint: a short hash of
`normalised path + root cause + sink`, so a later run can tell "same finding"
from "new finding". Re-running the same audit on unchanged source must produce
the same fingerprints; if it does not, the fingerprints are encoding symptoms.

---

## False positives to kill on sight

- **Pre-existing** — in `diff` mode, real but not this change's fault. Move it
  to the separate pre-existing list; it does not affect the diff verdict.
- **Tooling-enforced** — lint, format, type, and CI rules. Report the missing
  gate, not each violation it would catch.
- **Documented decision** — a `shortcut:`/`ponytail:`/`TODO(reason)` comment
  naming its limit is a decision until the assumed load crosses it.
- **Intentional behaviour** — the change deliberately alters behaviour and the
  spec or PR description says so.
- **Unreachable** — no callers, feature-flagged off, dead branch. Verify by
  grepping source, tests, fixtures, config, string and dynamic references
  before claiming it is unused.
- **Self-impact only** — the same principal harming itself is not a boundary
  violation.
- **Missing best practice with no boundary** — "should use a constant", "should
  add logging", "should add a docstring" is advice unless it changes a result.
- **Parser or runtime effect stated stronger than observed** — a crash is not
  code execution; a stack trace is not disclosure of secrets.
- **Taste** — naming, layout, structure preferences with no consequence. Cut,
  or fold into a larger finding as a footnote.

---

## Run the counterevidence pass

Before writing a finding down, spend one deliberate step arguing the other way,
field by field: in scope? exposed? lower-trust actor? crosses a boundary?
realistic preconditions? impact surface? Name the strongest repository evidence
against the finding and say why it is or is not dispositive.

- Missing ingress or deployment evidence is **not** proof of safety. Neither is
  the absence of a known exploit.
- A safe sibling path is a negative control for that sibling only.
- Suppression needs exact containment evidence: caller-side recovery,
  equivalent prevalidation, or a genuinely non-security boundary.

What survives this pass is a finding. What does not is a `rejected` record with
the reason, kept so the next run does not repeat the work.

### Single-agent refutation protocol (when subagents are unavailable)

When running in a single conversational context without independent subagents,
passive self-review suffers from autoregressive confirmation bias. Execute an explicit
Devil's Advocate pass **in scratchpad/thought space before committing to the final report text**:
1. **Invert the hypothesis:** Assume the code is correct and safe. Search the
   repository for the mechanism that protects it (middleware, framework normalization,
   type constraints, upstream sanitizers).
2. **Trace the caller pyramid:** Can untrusted data actually reach this line?
   Verify with exact symbol grep across all routes and entrypoints.
3. **Check error recovery:** Does the caller catch and neutralize the failure
   mode before it escapes to an attacker or user?
4. If refutation succeeds, move the candidate to `rejected`. If refutation fails
   and impact is demonstrated, mark `confirmed`. If a decisive fact is missing
   from the tree, assign an exposure tag and mark `needs_validation`.

## When you are unsure

1. Go back to the code and try to *refute* the finding. Most disappear. If you
   cannot refute it but cannot prove impact either, keep the location and the
   evidence, drop the severity, and mark it `needs_validation`.
2. If it survives but needs a fact you cannot get: `needs_validation`, exact
   blocker, safe plan, no severity.
3. If it is real but small: keep it, label it `low`/`info`, and do not pad the
   list with more of the same.
4. If it is a question rather than a defect: ask it as a question in the report,
   outside the numbered findings.
5. Never invent a finding to fill a report, and never drop a real one because
   the report already has enough.
