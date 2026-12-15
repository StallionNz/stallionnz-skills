# Receiving findings

The audit is only half the loop. This is what happens when findings land — yours
or someone else's.

## The loop

1. **Read all of it before acting.** No partial implementation while items are
   still unread; findings are often related, and half-understanding produces the
   wrong fix.
2. **Restate the requirement** in your own words, or ask. If any item is
   unclear, stop and ask about all unclear items at once — implement the clear
   ones later, not now.
3. **Verify against the codebase.** Does this hold for *this* code, at this
   commit, with this config? A finding that was right for another stack, version
   or deployment is not right here.
4. **Decide:** fix, push back with evidence, or ask for a decision.
5. **Implement in order:** blocking (breaks, security, data loss), then simple,
   then complex. One at a time.
6. **Verify each fix** with the finding's own `verify` step, plus the suite that
   covers it. A fix with no failing-before test is an unfinished fix.

## Never

- Performative agreement ("You're absolutely right!", "Great catch!") — restate
  the technical requirement or just fix it.
- Implement before verifying a claim that is questionable.
- Batch several fixes and run the tests once.
- Weaken, skip, mark xfail, or delete an assertion to make a finding go away.
- Add a type-ignore, lint suppression or blanket except to silence the symptom.
- Claim a check passed when it failed or could not run.

## Pushing back

Push back when the suggestion breaks existing behaviour or lacks context. Also push back when it violates YAGNI (the feature is unused. Grep first), is wrong for this stack, breaks a compatibility promise, or conflicts with a recorded architecture decision.

How: technical reasoning, the failing/passing command, the line that proves it,
and a specific question. If the disagreement is architectural, take it to the
owner rather than resolving it inside the patch. When you turn out to be wrong,
say what you checked and move on — no apology essay.

## YAGNI check

When a finding says "implement this properly", first ask whether the thing is
used at all. If nothing calls it, the cheaper fix is removal, and that is a
legitimate answer to the finding.

## Self-review before handing work back

- Does each finding's `verify` command pass now?
- Did any changed behaviour break a caller the finding did not mention?
- Were tests added for the fix, on the risky branch, not just the happy path?
- Does the changelog or doc claim match the new behaviour?
- Is the diff limited to the findings, with no drive-by reformatting?

## If you were asked to fix, not just report

The default is still read-only: an audit reports. If the owner asks for fixes,
verify each patch before offering it. Do an independent read of the diff, or a
second pass with the finding hidden. Apply only the patches the owner accepted.
A patch that passes the finding's `verify` step but breaks an untested caller
is not a fix.

## Reviewing someone else's fix

Use the same bar with a narrower scope. Did it fix the cause or the symptom?
Does it add a new path with no test? Does it hold at the assumed load? Did it
quietly change an interface someone else depends on? Answer in the same
finding format, with the same evidence requirements.
