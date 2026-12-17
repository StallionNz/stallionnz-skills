---
name: to-spec
description: Turn the current conversation into a project spec without a new interview. Use when the user wants the discussion written up as a spec.
license: MIT
disable-model-invocation: true
---

# To spec

Write the current conversation into a clear spec. Do not start a new interview.

## Steps

1. Read back the conversation. Pull out the goal, decisions, constraints, acceptance criteria, things ruled out, and open questions.
2. Write the spec with these parts:
   - **Problem:** what is wrong or needed, in a short paragraph.
   - **Goal:** what success looks like.
   - **Requirements:** what the build must do.
   - **Acceptance criteria:** how to test that it works.
   - **Non-goals:** what is out of scope.
   - **Open questions:** only gaps that were not settled.
3. Do not invent details. If the conversation is too thin to write a good spec, say what is missing and suggest `grill-with-docs` or `grilling` first.
4. Publish the spec to the configured issue tracker or local markdown, using the convention in `docs/agents/issue-tracker.md`. If that config is missing, write it to `.scratch/<feature>/spec.md` and tell the user.
5. Give the user the link or file path and list the open questions.

## Rules

- Only use what was actually discussed.
- Keep the wording simple and concrete.
- Put guesses under Open questions, not in Requirements.
- For multi-phase DJ work, use `dj-new-track`. A DJ track keeps its own spec and plan.
