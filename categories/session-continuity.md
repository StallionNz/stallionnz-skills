# Session continuity

Carry work across a context limit, a dropped session or a message that did not land: resume from verified state, or re-pitch the last thing you said.

2 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill resume-or-advance --skill wait-what
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`resume-or-advance`](../skills/resume-or-advance/SKILL.md) | Resume the previous prompt from verified state after a drop, cutoff or failed tool call — or continue with the next job when the last one finished healthy. | Use when a session was cut off and the user says continue or resume. |
| 2 | [`wait-what`](../skills/wait-what/SKILL.md) | Stop — that last message didn't land, re-pitch it. | Use when the user says they do not understand or asks you to say it again. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder. See [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md) for related-skill disambiguation.
