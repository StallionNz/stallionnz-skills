---
name: resume-or-advance
description: Session continuity. Resume the previous prompt from verified state when a connection drop, stream cutoff, agent run error, or failed tool call interrupts a task mid-turn — and continue with the next prompt or job in the project when the previous task finished healthy. Use when a system note says the output may be cut off mid-thought, when tool calls error mid-task, or when a prior task is complete and the next job should be picked up.
---

# Resume-or-Advance: Session Continuity

Every turn starts in exactly one of two states, and each state has a mandated
next action:

| Turn state | Mandated next action |
|---|---|
| **Interrupted run** — connection drop, stream cut off, agent run error, failed or mangled tool calls mid-task | **Resume the previous prompt** from verified state |
| **Healthy run** — the previous task is fully complete with validation green | **Advance to the next prompt or job** in the project |

The agent keeps working in both states: never idle, never restart completed
work from scratch, never ask the user to re-state a request that is already
underway.

## Step 1 — Classify the turn state

Read the entry signals before any other work:

**Interrupted run** — any one signal is sufficient:
- A system note such as *"The connection dropped while the response was
  streaming… Continue from where it left off (or start the step over if nothing
  useful arrived)."*
- Tool calls in the prior turn that errored, returned mangled parameters, or
  cut off mid-output.
- A todo list with items still incomplete from a task the user asked for.
- A file edit whose success was never confirmed (replace errored, no
  confirmation, output truncated).

**Healthy run** — all of these hold:
- The previous task's todos are all complete.
- Validation passed (tests, lint, typecheck) and the work is committed when the
  task called for it.
- No error, truncation, or drop signals in the prior turn.

**Ambiguous?** Classify by verification, not by asking the user: `git status`,
`git log --oneline -3`, read the section of the last edited file, re-run the
focused test command. Cheap reads settle it.

Completion criterion: the state is classified with evidence (a signal from the
prior turn or a verification read), never by assumption.

## Step 2a — Interrupted: resume the previous prompt

1. **Reconstruct state.** Use the todo list, progress notes, recent tool
   outputs, and git status to identify the last action that verifiably
   succeeded.
2. **Verify the last write landed.** Read the file section the last edit
   targeted. If the change did not apply, redo it cleanly; if it did apply,
   keep it. Redo only what is verifiably missing.
3. **Resume at the first incomplete todo** and continue the original turn as
   if uninterrupted — same task, same tracker updates, same commit the
   original plan included.
4. **Re-run validation from current state** (focused tests, lint) before
   committing, because edits made before the drop may be partial.

Completion criterion: the original task's full todo list is complete and
validated — producing a response is not the bar, finishing the task is.

## Step 2b — Healthy: advance to the next job

1. **Find the next job** in order of authority:
   1. The user's next prompt, if one is queued.
   2. The next open item in the project's tracked plan — whatever document
      holds it (`TODO.md`, a plan or roadmap file, an issue export).
   3. Open todos or followup suggestions left from the previous turn.
2. **Announce the job** in one line — which item was picked up and why — then
   execute the full loop: implement, test, lint, update the tracker, commit.
3. **Advance one job per turn.** Advancing means picking up the next single
   job and completing it fully; draining the entire backlog in one turn is
   outside this skill. The user steers between jobs.

Completion criterion: the advanced job is complete, validated, committed, and
the tracker reflects it.

## Hard rules

- Completed work is never redone; partially applied edits are verified first,
  then kept or redone cleanly.
- State is established by reading the repo — never by guessing, never by
  asking the user what was already underway.
- Before re-attempting an interrupted commit, check `git log` first so a commit
  that already landed is not created twice.

## Worked example — connection drop mid-commit

The prior turn ended with a drop note ("…connection dropped while the response
was streaming… Continue from where it left off"), the todo list showing only
"Commit the change" incomplete, and a `git add …` whose output never arrived.

**1. Classify.** Interrupted run: drop note + incomplete todo + unconfirmed
tool output. No user questions.

**2. Check commit fate before anything else.** `git status` +
`git log --oneline -3`:

- *Commit already in the log* (e.g. `7c25b32` with the intended message) →
  it landed despite the drop. Do **not** commit again. Verify nothing is left
  staged or modified (`git status` clean), then jump to step 4.
- *No commit, changes staged/modified* → the commit never ran. Verify the
  last write (step 3), then re-attempt the commit with the original planned
  message.

**3. Verify the last write landed.** Read the exact section the final edit
targeted (e.g. grep the tracker for the updated count — `11 → 12`). Applied →
keep; missing → redo the edit cleanly before committing.

**4. Re-run validation from current state** — the focused test command and
lint — because edits made before the drop may be partial. Green only.

**5. Close out the original turn**: todos all marked complete, tracker and
commit consistent, then report what landed and that no duplicate commit was
created. The bar is the finished task, not a reply.

The mirror case: the same trace with a green log, clean tree, and all todos
done classifies as a *healthy run* — the correct move is step 2b (advance to
the next job), not re-reporting the finished task.
