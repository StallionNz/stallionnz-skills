# Docs, specs and planning

Decide what to build and get it written down before any code moves: turn a conversation into a spec, break that spec into tickets, map a chunk of work too big for one session, sharpen a plan by being grilled about it, and keep the living project docs honest against the code.

15 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill living-docs-check --skill to-spec --skill to-tickets --skill to-questionnaire --skill wayfinder --skill loop-me --skill grilling --skill grill-me --skill grill-with-docs --skill ask-stallionnz --skill triage --skill prototype --skill domain-modeling --skill teach --skill implement
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`living-docs-check`](../skills/living-docs-check/SKILL.md) | Keeps living project docs (README, PLAN, FEATURES, BACKLOG/IMPROVEMENTS) honest — status markers, versions, test counts, roadmap coverage and cross-references verified against code and build files, with a pre-commit gate. Written for this org. | Use when docs, plans or feature lists go stale, or when asked for a doc check or linter. |
| 2 | [`to-spec`](../skills/to-spec/SKILL.md) | Turn the current conversation into a spec and publish it to the project issue tracker — no interview, just synthesis of what was already discussed. | Use when the user wants the discussion written up as a spec. |
| 3 | [`to-tickets`](../skills/to-tickets/SKILL.md) | Break a plan, spec or conversation into tracer-bullet tickets, each declaring its blocking edges, published to the tracker. | Use when the user wants a spec split into implementable tickets. |
| 4 | [`to-questionnaire`](../skills/to-questionnaire/SKILL.md) | Turn a decision I can't fully answer into a questionnaire for someone else to fill in. | Use when the needed answers live with another person or team. |
| 5 | [`wayfinder`](../skills/wayfinder/SKILL.md) | Plan a chunk of work too big for one agent session as a shared map of decision tickets, then resolve them one at a time until the path is clear. | Use when a project or large feature is too big and the path is not clear yet. |
| 6 | [`loop-me`](../skills/loop-me/SKILL.md) | Grill me about the specs for the workflows I want to build, inside this workspace. | Use when the user wants to specify a recurring workflow. |
| 7 | [`grilling`](../skills/grilling/SKILL.md) | Stress-test a plan, decision or idea by being grilled about it relentlessly. | Use when the user wants to be grilled about their thinking. |
| 8 | [`grill-me`](../skills/grill-me/SKILL.md) | A relentless interview to sharpen a plan or design. | Use when you want your plan stress-tested and you are not working in a repo. |
| 9 | [`grill-with-docs`](../skills/grill-with-docs/SKILL.md) | The same interview, but it writes ADRs and a glossary as it goes. | Use when you want a plan stress-tested in a repo and want the decisions written down. |
| 10 | [`ask-stallionnz`](../skills/ask-stallionnz/SKILL.md) | Router skill: asks which skill or flow fits the situation, across this repo. | Use when you know the job but not which skill or flow should handle it. |
| 11 | [`triage`](../skills/triage/SKILL.md) | Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, write agent-ready briefs. | Use when issues or PRs arrive and need checking, labelling and scoping. |
| 12 | [`prototype`](../skills/prototype/SKILL.md) | Build a throwaway prototype to answer a design question — whether a state model feels right, or what a UI should look like. | Use when the user wants to test a state model, logic or UI direction before building it properly. |
| 13 | [`domain-modeling`](../skills/domain-modeling/SKILL.md) | Pin down domain terminology and a ubiquitous language, record architectural decisions, keep the model current. | Use when terms are vague or overloaded, an architecture decision needs recording, or the domain docs have drifted. |
| 14 | [`teach`](../skills/teach/SKILL.md) | Teach a skill or concept, within this workspace, rather than doing the work for me. | Use when the user says they want to learn something. |
| 15 | [`implement`](../skills/implement/SKILL.md) | Implement a piece of work from a spec or a set of tickets. | Use when you have a spec or tickets to implement. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder. See [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md) for related-skill disambiguation.
