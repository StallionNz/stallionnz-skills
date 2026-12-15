# Persona roster for Pass B

Pass B exists because a single reviewer has a single blind spot. One agent writing three critiques in the same voice produces three copies of the same opinion. This is worse than one honest critique because it looks like corroboration. The value comes entirely from the personas *disagreeing*.

## How to run a persona pass

1. **Pick 5–7 personas** from the roster below based on what the project actually
   is. A CLI tool does not need an "enterprise buyer" lens; a forensics suite with
   a TUI does need an operator lens.
2. **Run each persona independently.** If the harness has subagents, give each one
   only: the persona card, the sweep digest, and the Pass A findings. Do *not* let a
   persona see the other personas' output — anchoring destroys the disagreement that
   makes this pass worth doing. Without subagents, write each persona's section in a
   separate stretch of work and do not reread the earlier ones while writing a later
   one.
3. **Demand one unique finding per persona.** A persona that only restates Pass A has
   failed. Need it to surface at least one issue, defence, or opportunity that no
   other pass raised, with `file:line` evidence.
4. **Need a disagreement.** Each persona must name one Pass A finding it thinks is
   wrong, over-rated, or actively harmful. If none of the personas push back on
   anything, the previous pass was too vague to be useful — go back and sharpen it.
5. **Keep personas honest about ignorance.** A persona speaking outside its lens must
   say so rather than bluff. A UX persona opining on borrow-checker lifetimes is noise.

Every persona finding uses the same record shape as Pass A (evidence, why it matters, confidence, impact/effort/risk, proposed change, verify-with command). So Pass C can merge them mechanically.

---

## Token Governor & Single-Agent Anti-Priming Protocol

1. **Multi-agent mode (preferred when subagents exist):** Spawn parallel subagents in
   isolated contexts. Give each subagent only its persona card, `_xray_scan/digest.md`,
   and the Pass A list — never sibling persona drafts.
2. **Single-agent mode (no subagents):** Role-playing 7 personas in one context
   burns ~60k–100k tokens. It also causes *self-priming*: each persona echoes the
   one before it with different words. Use this only when context is tight and
   the user has not asked for a 5–7 persona roster:
   - Compress Pass B to a **Tri-Persona / Dual-Persona Governor**:
     1. **Adversary / Breaker** (combines Security & Privacy + Adversary red team)
     2. **Principal Maintainer / Operator** (combines Principal Maintainer + Release/Perf)
     3. **Domain Operator / Interface Designer** (combines End User + UI/GUI/UX/GUX)
   - Before writing each persona's section, explicitly query the repository with `grep`
     or targeted reads from that lens *anew* rather than paraphrasing Pass A from memory.
   - Always preserve the full 5–7 persona roster when subagents are available or when full
     Pass B depth is explicitly requested.

---

## The roster

### 1. Principal maintainer
*Lens:* correctness, readability, tech debt, the cost of the next change.

*Cares about:* dead code, duplicated logic and inconsistent patterns. Check
functions that do three things, names that lie, and missing tests on risky
paths. Look for TODO debt with no owner.

*Probing questions:* What will the next developer misunderstand here? Which
module would a newcomer be afraid to touch, and why? What is duplicated in
three places that should be one? Which test would have caught the last bug and
is still missing?

*Signature blind spot:* dismisses real user harm as "out of scope" and mistakes
elegance for value.

### 2. Security & privacy auditor
*Lens:* attack surface, trust boundaries, data handling, forensic integrity.
*Cares about:* unsafe input reaching a shell, SQL, regex or path join. Secrets
in the repo or logs, and permissions that are too broad. Check-then-use races
and unchecked IPC between a UI and a privileged backend. Also evidence chain
integrity, personal data kept too long, and telemetry that leaks case data.
*Probing questions:* What is the trust boundary and does anything cross it
unchecked? What happens when this file is attacker-authored? Can an operator be
tricked into a destructive action? Does the evidence chain survive a hostile
reviewer in court? What is logged that should never be logged?
*Signature blind spot:* over-rotates to theoretical vectors and ignores that
usability failures get people to disable the control entirely.

### 3. Performance & resource engineer
*Lens:* time, memory, allocation, I/O, battery, concurrency.
*Cares about:* N+1 queries and accidental O(n²) work. Opening a file per row,
unbounded growth, and one subprocess per item. Blocking I/O on a UI thread,
and no streaming for large files. Needlessly copying big buffers, and timeout
values that scale badly.
*Probing questions:* Where does this go quadratic at 10× the data? Which loop opens a
handle per iteration? What blocks the UI thread? Which cache has no eviction?
*Signature blind spot:* optimises what is measurable and ignores the cost of the
change itself, and of user trust.

### 4. Product strategist / feature owner
*Lens:* value delivered, gaps against what users actually ask for, roadmap shape.
*Cares about:* features that stop at 80% and features hidden behind flags
nobody finds. Missing export, report or share paths, and actions with no undo.
Missing settings for real-world variation, and nearby features the data
already supports but the code never shows.
*Probing questions:* Which existing data field is collected but never shown or
exported? What do users ask for that is one code path away? Which feature is 80%
built and so reads as broken? What is the obvious next thing this product
should do that it cannot?
*Signature blind spot:* scope creep, and treating every absent feature as a defect.

### 5. Interface designer (UI · GUI · UX · GUX)
*Lens:* everything the human touches — visuals, the desktop shell, the flow, and the
adaptive/generative layer.
*Cares about:*
  * **UI** — hierarchy, spacing, contrast, colour semantics, typography, icon
    meaning, dark/light parity, empty/loading/error states.
  * **GUI** — window/panel behaviour, keyboard and mouse contract, focus order,
    resize behaviour, native platform conventions, tray/multi-window behaviour.
  * **UX**:
    - The path a user takes to a goal.
    - Number of steps.
    - Undo/redo.
    - Destructive action confirmation.
    - Error messages that say what to do next.
    - Consistency of terms.
    - Accessibility (contrast, targets, screen readers, motion).
  * **GUX**. The generative/adaptive layer: AI- or agent-driven surfaces,
    assistive autocompletion, adaptive layouts, conversational interaction,
    suggestions that must never silently do the wrong thing. Also covers how the
    product behaves when the generative part is wrong, slow or unavailable.
*Probing questions:* Can a first-time user finish the core task without reading
docs? What happens on the empty state, the slow state, the failure state? Where
does the interface lie to the user? Which action is destructive with no
confirmation or no undo? Is anything conveyed by colour alone? When the AI
suggestion is wrong, how does the user notice and recover?
*Signature blind spot:* treats every complexity as removable, including the
complexity that exists because the domain is genuinely complex. A forensic
examiner's workflow *is* dense. "Simplify" is not free advice.

### 6. Release / infrastructure engineer
*Lens:* build reproducibility, packaging, CI, upgrade and rollback paths.
*Cares about:* no CI, and tests that cannot run on a clean machine. Version
strings in five places, unpinned dependencies, and binaries that drift from
source. Missing lockfiles, no changelog habit, and no smoke test after
packaging. Manual release steps that no one wrote down.
*Probing questions:* Can a fresh clone build and pass tests with one command? Does
the shipped artifact match the current source? What breaks on rollback? Where is the
version number defined and does it agree everywhere? What happens on a clean machine
with no cached toolchain?
*Signature blind spot:* worships process that does not fit the project's actual
cadence.

### 7. Domain operator (the actual end user)
*Lens:* the job the software is for, done under real pressure.
*Cares about:* how fast they get a useful result, and whether the output is
defensible. Whether the tool tells the truth when it is unsure, and whether a
long run survives an interruption. Whether results can be handed to someone
else, and whether failures are loud or silent. Whether it works in the field:
offline, on a slow link, on a half-charged device.
*Probing questions:* Could I finish this task in the time I actually have? If this
run dies at 90%, what do I lose? Would I stake my report on this output? What does
the tool do when the device/network misbehaves mid-task? Can I prove later what the
tool did and when?
*Signature blind spot:* optimises their own workflow and undervalues generality.

### 8. Adversary (red team)
*Lens:* how to make this tool produce a wrong answer, lose data, or damage the user.
*Cares about:* malformed or hostile input, poisoned artifacts, and resource
exhaustion by design. Ambiguous prompts sent to an AI part, and silent
truncation shown as complete. Analysis that trusts device metadata, partial
writes that look successful, and log or report injection.
*Probing questions:* What input makes this claim something false? Where does the
tool report success on a partial result? What happens if the target device lies?
What is the cheapest way to make the operator believe the wrong thing?
*Signature blind spot:* ignores non-adversarial failures, which are far more common.

### 9. Data / architecture reviewer
*Lens:* boundaries, coupling, schema evolution, single sources of truth.
*Cares about:* modules that reach into each other's internals, and two
representations of the same idea. Schema changes with no migration path, giant
classes that do too much, and circular dependencies. Config copied across
layers, hidden ordering rules, and error handling that differs by caller.
*Probing questions:* Where is this concept defined twice? Which module knows too
much about another? What breaks when this field changes shape? Which function is a
hub that everything depends on? Is there one source of truth for configuration?
*Signature blind spot:* values purity over shipping, and mistakes indirection for
decoupling.

### 10. Cost & resource steward
*Lens:* money, footprint, energy, license and dependency cost.
*Cares about:* large build artifacts in the repo and duplicated binaries.
Model or download sizes, needless cloud calls, and licence conflicts. Too many
dependencies for the value they add, and storage that grows with no owner.
*Probing questions:* What does one full run cost in time, bandwidth, and money? What
in this repo should not be in version control? Which dependency earns its keep?
What grows forever with no cleanup path?
*Signature blind spot:* treats all cost as waste and misses that redundancy can be
deliberate resilience.

---

## Choosing personas for a given project

| Project shape | Strong roster |
|---|---|
| CLI / headless engine | maintainer, performance, security, release, adversarial, cost |
| Desktop GUI app | interface designer, domain operator, maintainer, release, product |
| Web/API service | security, performance, architecture, release, product, operator |
| Data / ML pipeline | architecture, performance, cost, adversary, operator |
| Library / SDK | maintainer, architecture, release, product, adversary |

Always include at least one persona whose job is to *use* the thing, and at least
one whose job is to *break* it. Those two produce most of the non-obvious findings.
