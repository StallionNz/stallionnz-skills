---
name: grill-with-docs
description: Interview the user to sharpen a plan or design and write ADRs and glossary terms as you go. Use when you want a plan stress-tested in a repo and want the decisions written down.
license: MIT
disable-model-invocation: true
---

# Grill with docs

Run a **`grilling`** session. Also use **`domain-modeling`** as you go.

## Steps

- Work in rounds. Ask current questions, give a recommended answer, and wait.
- When a term becomes clear, add or update it in `CONTEXT.md`.
- When a hard-to-reverse decision is made, offer to write an ADR. Write it in `docs/adr/` if the user agrees. The formats live in the `domain-modeling` skill (`CONTEXT-FORMAT.md` and `ADR-FORMAT.md`).
- Keep existing ADRs and glossary terms in mind. Do not reopen them without new facts.
- Stop when no open questions remain and the user confirms.

## Rules

- Do not edit product code during this session.
- Only write the promised docs: `CONTEXT.md` and ADRs.
- Ask before writing outside those files.

## When not to use

- Outside a repo, or when no docs should be written: use `grill-me`.
- For workflow specs: use `loop-me`.
- If the user wants implementation: route with `ask-stallionnz` (`rule:route-with-router`).
