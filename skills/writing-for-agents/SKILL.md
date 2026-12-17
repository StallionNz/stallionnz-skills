---
name: writing-for-agents
description: Write clear docs for agents to read, such as skills, AGENTS.md and CLAUDE.md. Use when creating or editing docs that guide coding agents.
license: MIT
---

# Writing for agents

Agents read docs to act. Write for that.

## Rules

1. **Be short and direct.** Use short sentences and clear commands.
2. **Say what to do.** Prefer "Run `pytest -q`" over "testing is important".
3. **Use real facts only.** Check commands, paths and file names in the repo before writing them. Never invent them.
4. **Put the important part first.** Start with the rules or steps the agent needs most.
5. **One place per rule.** Do not repeat the same rule in five files. Point to one source instead.
6. **Use progressive disclosure.** Keep the main file short. Move long detail to a linked `references/` file.
7. **State boundaries.** Say what is out of scope and what needs user approval.
8. **Remove stale text.** Delete rules that no longer match the repo.

## For a skill

- Frontmatter needs a short `name`, and a one-line `description` with "Use when / whenever / for".
- Body: goal, inputs, steps, output, and guardrails.
- Put examples only where they teach a rule.

## For AGENTS.md or CLAUDE.md

- Include common commands, code rules that are easy to miss, and links to deeper docs.
- Keep it small enough to read at the start of every task.
- Check the repo before editing. Remove duplicates and old advice.

## More detail

[SKILL-MECHANICS.md](SKILL-MECHANICS.md) explains how skill files are found and loaded by agents.

Example: write "Run `pytest -q`" instead of "testing matters".
