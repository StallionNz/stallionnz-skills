---
name: wizard
description: Generate an interactive bash wizard for steps only a human can do, such as accounts, API keys, dashboards and one-off migrations. Use when a task needs human-only steps.
---

# Wizard

Use this for steps a human must do: create accounts, copy API keys, click through dashboards, set CI secrets or run a one-off migration.

## Steps

1. List the exact human steps in order. Note which URLs they need and which values they must collect.
2. Generate one bash script that:
   - explains each step in plain words before asking for input;
   - opens or prints the right URL;
   - asks for each value with `read -r` (use hidden input for secrets where possible);
   - writes values to `.env` and, if needed, runs `gh secret set` for GitHub secrets;
   - never prints secret values back to the screen or logs;
   - checks that the value is not empty and confirms when done.
3. Make the script safe to rerun. Do not overwrite existing secrets without asking.
4. Show the user how to run the script and what it will change.
5. After they run it, check that the values exist (not their contents) and confirm the next step.

## Rules

- Use this only for steps a human must do. If the agent can do a step itself, do it.
- Use `set -euo pipefail`. Quote values. Handle spaces.
- Do not put real secrets in the script, in commit messages or in chat.
- Do not run destructive commands without confirmation.
