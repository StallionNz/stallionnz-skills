---
name: domain-modeling
description: Keep the project's domain language clear and record important decisions. Use when terms are vague or overloaded, an architecture decision needs recording, or the domain docs have drifted.
license: MIT
---

# Domain modeling

Keep one shared vocabulary and a record of important design decisions.

## Steps

1. Read existing docs: `CONTEXT.md`, `CONTEXT-MAP.md`, ADRs in `docs/adr/` or module folders, and relevant code.
2. Find vague or overloaded words. For example, one word may mean three different things in the code.
3. Ask the user about real differences in meaning. Propose simple names and short definitions.
4. Update the glossary in `CONTEXT.md` (or the right module `CONTEXT.md`). Use [CONTEXT-FORMAT.md](CONTEXT-FORMAT.md) as the shape.
5. When a decision is hard to reverse, record an ADR using [ADR-FORMAT.md](ADR-FORMAT.md). Include the context, choice, and trade-offs.
6. Update code comments and docs where the old word caused confusion. Ask before large renames.
7. Keep the model current when the code changes later.

## Rules

- Do not invent meanings. Ask the user or check code, issues and history.
- Do not re-open a recorded ADR without new facts.
- Keep definitions short and concrete.
- Search code usages before a rename.
- Example: `order` means a customer request in checkout and a database row in billing. Give each meaning its own name.
