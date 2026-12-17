---
name: loop-me
description: Grill the user about specs for workflows they want to build in this workspace. Use when the user wants to specify a recurring workflow.
license: MIT
disable-model-invocation: true
argument-hint: "A workflow to design, or nothing to go find one"
---

# Loop me

Run a stateful **`grilling`** session. The output is workflow specs only.

## Workflow words

- **Loop:** a repeated pattern in the user's life or work.
- **Workflow:** the spec for one loop. One file per workflow in `workflows/*.md`.
- **Trigger:** what starts a run, such as a new email or a daily time.
- **Checkpoint:** a step where a human checks or decides something.
- **Push right:** do as much work as possible before asking the human.
- **Brief:** a short, clear summary for a checkpoint. Link to the full detail.

## Notes

Keep `NOTES.md` for the user's world: tools, channels and their own words. If it is thin, ask about their world first. Use their words in the specs. Name each workflow file with kebab-case, for example `workflows/invoice-triage.md`.

## Steps

1. Pick a loop worth specifying, or ask the user to choose one.
2. Run grilling rounds. Ask the current questions with a suggested answer. Wait for answers.
3. After each round, write or update the workflow spec in `workflows/*.md`.
4. Record shared terms in `NOTES.md`.
5. Finish when an implementer could build the workflow without asking a question.
6. Ask the user to confirm the spec.

## Guardrails

- Specs only. Do not implement or schedule the workflow, and do not change code.
- Confirm before deleting a spec or overwriting big notes.
- Ask for facts about the user's world. Do not invent them.
- For a general plan in a repo, use `grill-with-docs`. Outside a repo, use `grill-me`.
