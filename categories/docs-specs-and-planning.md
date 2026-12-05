# Docs, specs and planning

Decide what to build and get it written down before any code moves: turn a conversation into a spec, break that spec into tickets, map a chunk of work too big for one session, sharpen a plan by being grilled about it, and keep the living project docs honest against the code.

15 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill living-docs-check --skill to-spec --skill to-tickets --skill to-questionnaire --skill wayfinder --skill loop-me --skill grilling --skill grill-me --skill grill-with-docs --skill ask-matt --skill triage --skill prototype --skill domain-modeling --skill teach --skill implement
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`living-docs-check`](../skills/living-docs-check/SKILL.md) | Keeps living project docs (README, PLAN, FEATURES, BACKLOG/IMPROVEMENTS) honest — status markers, versions, test counts, roadmap coverage and cross-references verified against code and build files, with a pre-commit gate. Written for this org. | Build and maintain a checker that keeps living project docs (README, PLAN, FEATURES, BACKLOG/IMPROVEMENTS) honest — status markers, versions, test counts, roadmap coverage and … |
| 2 | [`to-spec`](../skills/to-spec/SKILL.md) | Turn the current conversation into a spec and publish it to the project issue tracker — no interview, just synthesis of what was already discussed. | Turn the current conversation into a spec and publish it to the project issue tracker — no interview, just synthesis of what you've already discussed. |
| 3 | [`to-tickets`](../skills/to-tickets/SKILL.md) | Break a plan, spec or conversation into tracer-bullet tickets, each declaring its blocking edges, published to the tracker. | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the configured tracker — edges as text in one file per … |
| 4 | [`to-questionnaire`](../skills/to-questionnaire/SKILL.md) | Turn a decision I can't fully answer into a questionnaire for someone else to fill in. | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. |
| 5 | [`wayfinder`](../skills/wayfinder/SKILL.md) | Plan a chunk of work too big for one agent session as a shared map of decision tickets, then resolve them one at a time until the path is clear. | Plan a huge chunk of work — more than one agent session can hold — as a shared map of decision tickets on your issue tracker, and resolve them one at a time until the way to the destination … |
| 6 | [`loop-me`](../skills/loop-me/SKILL.md) | Grill me about the specs for the workflows I want to build, inside this workspace. | Grill me about specs for the workflows I want to build, within this workspace. |
| 7 | [`grilling`](../skills/grilling/SKILL.md) | Stress-test a plan, decision or idea by being grilled about it relentlessly. | Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. |
| 8 | [`grill-me`](../skills/grill-me/SKILL.md) | A relentless interview to sharpen a plan or design. | A relentless interview to sharpen a plan or design. |
| 9 | [`grill-with-docs`](../skills/grill-with-docs/SKILL.md) | The same interview, but it writes ADRs and a glossary as it goes. | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. |
| 10 | [`ask-matt`](../skills/ask-matt/SKILL.md) | Router skill: asks which skill or flow fits the situation, across this repo. | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| 11 | [`triage`](../skills/triage/SKILL.md) | Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, write agent-ready briefs. | Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, and write agent-ready briefs. |
| 12 | [`prototype`](../skills/prototype/SKILL.md) | Build a throwaway prototype to answer a design question — whether a state model feels right, or what a UI should look like. | Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like. |
| 13 | [`domain-modeling`](../skills/domain-modeling/SKILL.md) | Pin down domain terminology and a ubiquitous language, record architectural decisions, keep the model current. | Use when the user wants to pin down domain terminology or a ubiquitous language, record an architectural decision, or when another skill needs to maintain the domain model. |
| 14 | [`teach`](../skills/teach/SKILL.md) | Teach a skill or concept, within this workspace, rather than doing the work for me. | Teach the user a new skill or concept, within this workspace. |
| 15 | [`implement`](../skills/implement/SKILL.md) | Implement a piece of work from a spec or a set of tickets. | Implement a piece of work based on a spec or set of tickets. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder.
