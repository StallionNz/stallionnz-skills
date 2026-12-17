---
name: to-tickets
description: Break a spec, plan or conversation into small tracer-bullet tickets with blocking edges. Use when the user wants a spec split into implementable tickets.
license: MIT
disable-model-invocation: true
---

# To tickets

Split the work into small tickets that can be built one at a time.

## What a good ticket is

- A thin vertical slice that delivers visible value end to end.
- Small enough for one focused session.
- Self-contained: includes the goal, scope, acceptance criteria and context.
- Each ticket lists its **blocking edges**: which other tickets must finish first.

Do not split by file or layer across all tickets. That makes horizontal tickets that cannot ship alone.

## Steps

1. Read the spec or plan. If there is no clear spec, say so and suggest `to-spec` first.
2. Find the smallest useful end-to-end slices that ship in order.
3. Write each ticket with:
   - title and short goal;
   - scope and out of scope;
   - acceptance criteria that can be checked;
   - blocking tickets, if any.
4. Put blockers first. A ticket should only need work from its blockers. Write blockers as `Blocked by: <ticket>` on their own line.
5. Publish to the tracker configured in `docs/agents/issue-tracker.md`:
   - local markdown: one file per ticket under `.scratch/<feature>/issues/`;
   - real tracker: native blocking links where possible.
6. Tell the user the order and which tickets are ready first.

## Rules

- Do not triage these tickets. Triage is for incoming issues you did not create.
- Do not hide real work in a vague ticket.
- Keep each ticket independently clear.
- For multi-phase DJ work, use `dj-new-track`. Do not split a DJ track into issue tickets.
