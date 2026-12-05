# Categories

The 89 skills in [the root index](../README.md), split into 12 groups. Start with the group that matches the job, then load the one skill you need.

| Category | Skills | Use it for |
| --- | --- | --- |
| [Docs, specs and planning](docs-specs-and-planning.md) | 15 | Decide what to build and get it written down before any code moves: turn a conversation into a spec, break that spec into tickets, map a chunk of work too big for one session, sharpen a plan by being grilled about it, and keep the living project docs honest against the code. |
| [Session continuity](session-continuity.md) | 4 | Carry work across a context limit, a dropped session or a message that did not land: write a handoff, resume from verified state, or re-pitch the last thing you said. |
| [Conductor tracks](conductor-tracks.md) | 3 | Bootstrap and run the Conductor spec-driven framework: set the repo up once, scaffold a feature/refactor/bugfix track, then verify and archive it when it ships. |
| [Review, audit and debugging](review-audit-and-debugging.md) | 11 | Check work before it ships and work out why something is broken: two-axis reviews, whole-repo audits, prioritised improvement and architecture reports, and diagnosis before any fix is proposed. |
| [Design and UI](design-and-ui.md) | 4 | Set a visual direction and hold it: distinctive design choices, interface polish and motion, editorial minimalism, and a hard gate against templated UI. |
| [Python](python.md) | 6 | Write, organise, test and speed up Python: style and docstrings, error handling, project layout and public API, pytest, profiling, and splitting an oversized module. |
| [TypeScript, tooling and git](typescript-tooling-and-git.md) | 7 | The tooling around a codebase: deep module boundaries and dependency rules in TypeScript, test type assertions, commit gates, git guardrails, merge conflicts and exercise scaffolding. |
| [Skill authoring and writing](skill-authoring-and-writing.md) | 6 | Write the documents agents read, and the skills themselves: skill creation and evals, frontmatter and progressive disclosure, plus the fragments -> beats -> shape writing flow. |
| [Research and platform](research-and-platform.md) | 6 | Go and find something out, or drive a platform: sourced research filed into the repo, human-in-the-loop wizards, the android CLI, Foundry agents, browser automation and AI features. |
| [claude-flow v3](claude-flow-v3.md) | 9 | claude-flow v3 build-out across its ADRs: core implementation, DDD, deep integration, MCP, memory, performance, security, swarm coordination and CLI modernisation. |
| [GitHub orchestration](github-orchestration.md) | 5 | Run GitHub work with swarm coordination: code review, multi-repo sync, project boards, releases and Actions workflows. |
| [Agents, memory and swarms](agents-memory-and-swarms.md) | 13 | Agent memory and multi-agent orchestration: AgentDB (advanced, learning, memory, optimization, vector search), ReasoningBank, swarms, streams, SPARC, hooks and pair programming. |

## Finding a skill in three steps

1. **Root README** (`../README.md`) lists every skill with a one-line purpose, grouped the same way as above.
2. **Category page** (this folder) narrows to one group and gives each skill its trigger and a link.
3. **`skills/<name>/SKILL.md`** is the skill itself — frontmatter plus instructions, sometimes with `scripts/`, `references/` and `assets/` beside it.

Regenerate these pages after changing the README or a skill's frontmatter:

```bash
python tools/build_index.py
```
