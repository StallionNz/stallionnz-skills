# Session continuity

Carry work across a context limit, a dropped session or a message that did not land: write a handoff, resume from verified state, or re-pitch the last thing you said.

4 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill handoff --skill claude-handoff --skill resume-or-advance --skill wait-what
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`handoff`](../skills/handoff/SKILL.md) | Compact the current conversation into a handoff document for another agent. | Compact the current conversation into a handoff document for another agent to pick up. |
| 2 | [`claude-handoff`](../skills/claude-handoff/SKILL.md) | Hand the conversation to a fresh background agent that picks the work up immediately. | Hand the current conversation off to a fresh background agent that picks up the work immediately. |
| 3 | [`resume-or-advance`](../skills/resume-or-advance/SKILL.md) | Resume the previous prompt from verified state after a drop, cutoff or failed tool call — or continue with the next job when the last one finished healthy. | Use when a system note says the output may be cut off mid-thought, when tool calls error mid-task, or when a prior task is complete and the next job should be picked up. |
| 4 | [`wait-what`](../skills/wait-what/SKILL.md) | Stop — that last message didn't land, re-pitch it. | Stop. That last message did not land — re-pitch it. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder.
