---
name: dj-archive-track
description: Finish and archive a completed DJ track. Use when the user asks to archive, complete, finish or close a DJ track.
license: MIT
---

# Archive a DJ track

Use this when all work in a DJ track is done and the user wants to close it. For one spec split into tickets, use the issue flow (`to-spec`, `to-tickets`, `implement`) instead.

## Steps

1. Run the completion check:
   ```bash
   python <skill-dir>/scripts/archive_track.py <track_id_or_name> --check --project-dir .
   ```
   It must exit 0. All tasks, manual checks and acceptance criteria in `plan.md` and `spec.md` must be checked. No `{{PLACEHOLDER}}` may remain. Every `path:line` citation must resolve. Add `--dry-run` to see what would change without moving files.
2. Run the project's tests. They must pass.
3. Confirm any manual or UI checks in `plan.md` were really done.
4. Archive the track and update the registry files:
   ```bash
   python <skill-dir>/scripts/archive_track.py <track_id_or_name> --notes "Short summary" --project-dir .
   ```
   This moves the track to `dj/archive/` and updates `dj/tracks.md` and `dj/product.md`.
5. Update `CHANGELOG.md`. Move this track's changes from `## [Unreleased]` under a new version heading like:
   ```markdown
   ## [x.y.z] - YYYY-MM-DD
   ```
   If `CHANGELOG.md` is missing, create it with `## [Unreleased]` first.
6. Update version numbers if the project has them.
7. Run `python <dj-setup-skill-dir>/scripts/verify_dj.py --project-dir .` from the `dj-setup` skill. It must exit 0.
8. Ask the user before you commit (`rule:ask-before-commit`). If they agree, commit the result:
   ```bash
   git add dj/ CHANGELOG.md
   git commit -m "docs(dj): mark <Track Name> track complete"
   ```

## Guardrails

- Never use `--force` unless the user approves it. Show the failed check first.
- Do not delete track files or edit unrelated registry entries by hand.
- Do not commit if the check, tests or `verify_dj.py` failed.
