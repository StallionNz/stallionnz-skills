---
name: dj-setup
description: Set up the DJ spec-driven framework in a repository. Use when the user wants to init, bootstrap or set up DJ, or wants `dj/` files created.
license: MIT
---

# Set up DJ

Create the DJ folders and starter docs in a project. Use DJ for a long multi-phase plan with manual checks. For one spec and tickets, use the issue flow (`to-spec`, `to-tickets`, `implement`).

## Steps

1. Run:
   ```bash
   python <skill-dir>/scripts/init_dj.py --project-dir .
   ```
   Add `--name "<Project name>"` or `--description "<One line>"` if needed. Add `--dry-run` to see the files it would write.
   The starter text comes from `assets/templates/`.
2. Check what was made:
   - `dj/product.md`
   - `dj/product-guidelines.md`
   - `dj/tech-stack.md`
   - `dj/workflow.md`
   - `dj/tool_use_rules.md`
   - `dj/tracks.md`
   - `dj/setup_state.json`
   - `dj/tracks/`
   - `dj/archive/`
   - root `AGENTS.md` if one did not exist
   - root `CHANGELOG.md` if one did not exist
3. Read `dj/product.md` and `dj/tech-stack.md`. Replace any `{{PLACEHOLDER}}` text with real facts about the project. Ask the user when a fact is unknown.
4. Run:
   ```bash
   python <skill-dir>/scripts/verify_dj.py --project-dir .
   ```
   Fix any error it reports.

## Guardrails

- `init_dj.py` skips existing files by default. Do not pass `--force` unless the user agrees to overwrite.
- Do not invent a tech stack if the script detected none. Ask the user.
- Report which files were created and which were skipped.
