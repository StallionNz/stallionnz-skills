# Prioritization

The report is only useful if the user can tell what to do first. That is what scoring is for. Read this before you write the shortlist.

## The four scores

Each survivor gets four numbers from 1 to 5. The numbers are a communication device, not a measurement — their job is to force you to say *why* one item is more urgent than another. Every score needs a one-clause justification, because a bare number invites the reader to substitute their own assumptions.

### Impact

How different is the software for the person using it once this ships?

| Score | Anchor |
| --- | --- |
| 1 | Nobody would notice; it is internal tidiness |
| 2 | Removes a real annoyance, or prevents a rare failure |
| 3 | Measurably better in a routine, repeated activity — faster startup, fewer steps, fewer support questions |
| 4 | Changes whether a whole workflow is reliable or pleasant |
| 5 | Changes what the product is capable of, or removes a class of failure the user has been living with |

Judge impact from the *user's* side, not the developer's. "This refactor would be satisfying" is not impact. "This makes the app recover instead of losing the user's work" is.

### Effort

Realistic focused work for one developer, including tests and the boring parts.

| Score | Anchor |
| --- | --- |
| 1 | Under an hour; one file, no design decisions |
| 2 | Half a day; a few files, maybe one test to update |
| 3 | One to two days; touches a subsystem, needs new tests |
| 4 | A week; design decisions, migration, several integration points |
| 5 | Multiple weeks; needs a phased plan of its own |

Effort is where proposals most often lie to themselves. Estimate the version that is actually shippable — including the tests, the migration, and the documentation change the project expects — not the first commit that appears to work. If reality is unknowable, say the range and score the upper end, then explain the uncertainty in the Confidence justification rather than hiding it in Effort.

### Risk

What is the chance this breaks something the user depends on, multiplied by how bad that is?

| Score | Anchor |
| --- | --- |
| 1 | Purely additive; nothing that exists today changes behaviour |
| 2 | Touches one path with tests around it |
| 3 | Touches a shared path used in several places |
| 4 | Touches shipped behaviour with data migration or compatibility requirements |
| 5 | Replaces a core mechanism; a mistake is user-visible data loss or a broken build |

Risk is *not* the same as Effort. A one-hour change to an authentication check can be Risk 5; a week of work on an isolated new screen can be Risk 1. They are separate axes precisely because the combination is what decides what to do first.

### Confidence

How sure are you that this is real, and that the fix produces the claimed result — *given what you have actually read*?

| Score | Anchor |
| --- | --- |
| 1 | Plausible pattern match; you have not read the code path |
| 2 | You read the code, but the runtime behaviour or frequency is unverified |
| 3 | You read the code and the defect is clear; the outcome of the change is likely but untested |
| 4 | You read the code, traced the call path, and can point at the specific line where it goes wrong |
| 5 | You reproduced or measured it |

Confidence is the honesty axis, and the one that collapses into optimism if you are not careful. A proposal built from a survey metric alone cannot be above 2 — the metric told you where to look, not that anything is wrong there. If an item's Confidence is 1 or 2, either go read the code until it rises, or demote the item to the "worth a look" note at the end of the report rather than presenting it as a recommendation.

## Ranking and tie-breakers

Rank by:

```
priority = Impact × Confidence / (Effort × Risk)
```

Range is 0.04 to 25. Do not show the raw number to the user as though it were meaningful to two decimals — it is a sort key. Show the four scores and the reasoning, and present the shortlist in rank order.

When two items are close, in order of preference:

1. **The one with lower Risk wins** — a cheap safe win creates the budget and the trust for a bolder one.
2. **The one the user can verify themselves wins** — an item with an obvious "try it and see" check beats one that needs a test harness they do not have.
3. **The one that unblocks others wins** — fixing a shared helper before three callers touch it is worth more than the raw score suggests.
4. **The one that reduces future work wins** — if the fix makes an already-planned change cheaper, say so; that is a strong argument the formula cannot capture.

## Building the shortlist

The shortlist is the first screen of the report. Constraints:

- **3 to 5 items.** Fewer looks thin; more is a list, not advice.
- **At least one with Effort ≤ 2.** Not a suggestion — a rule. The user must be able to start something today, and the cheap win is the evidence that the recommendations are practically grounded. If nothing cheap survived, look again; there is almost always a small, real fix hiding in the files you read.
- **Mixed tracks where possible.** A shortlist of four Reworks reads as "throw it away and start over", which is the fastest way to have the whole report dismissed. Pair the ambitious item with something small and safe.
- **Ordered by priority, but described in terms of sequence.** "Do this first because it is an hour and removes the main source of noise; then this, which is where the real time goes."
- **One clause on cost of inaction each.** What gets worse, or stays broken, if the user does nothing. For Rework items this is essential — the case for a rewrite is almost always "the next feature in this area costs three times what it should".

## Failure modes in scoring

- **Everything is a 3 or a 4.** That is a refusal to prioritise. Force a spread by comparing items against each other rather than against an absolute scale: which is the biggest impact in this list? That one is a 5 relative to the others.
- **Confidence inflated to match Impact** because you like the idea. Read the anchors again; if you did not read the code path, it is 2.
- **Effort scored from the happy-path commit.** Add the tests and the integration.
- **Risk scored as a gut feeling.** Ask the concrete question: if this ships broken, what does the user lose, and how would they find out?
- **Score theatre.** Four numbers with identical justifications across items are decoration. If two items score identically and for the same reasons, they are probably the same item — merge them.

## Presenting the numbers

Show them as a compact table in the report's shortlist section, then let the recommendation blocks carry the justification:

| # | Item | Track | Impact | Effort | Risk | Conf. |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Shared retry helper for the capture path | Enhance | 3 | 2 | 1 | 5 |
| 2 | Remove the dead `telemetry` config key | Extend | 2 | 1 | 1 | 5 |
| 3 | Plugin registry with hook subscription | Rework | 5 | 4 | 4 | 4 |

The user will not argue with the formula. They will argue with a number whose reasoning they cannot see, which is why the justification matters more than the score.
