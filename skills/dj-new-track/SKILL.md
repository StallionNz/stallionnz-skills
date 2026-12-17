---
name: dj-new-track
description: Create a new DJ track for a feature, refactor, bugfix, performance or architecture change. Use when the user wants to create, start or scaffold a DJ track.
license: MIT
---

# Create a DJ track

Create a track folder with a spec, plan and metadata, then register it. For one spec and small tickets, use the issue flow (`to-spec`, `to-tickets`, `implement`) instead.

## Steps

1. Check that `dj/` exists. If not, run **`dj-setup`** first.
2. Ask for a clear track name, type and short goal if the user did not give them.
3. Run:
   ```bash
   python <skill-dir>/scripts/scaffold_track.py \
     --name "<Track name>" \
     --type <feature|refactor|bugfix|perf|architecture> \
     --description "<Short goal>" \
     --project-dir .
   ```
   Add `--dry-run` to preview the new files first.
4. Open the new files in `dj/tracks/<track_id>/`. The starting text comes from `assets/templates/spec.md.template`, `assets/templates/plan.md.template` and `assets/templates/metadata.json.template`:
   - `spec.md`: problem, requirements, measurable acceptance criteria, and non-goals.
   - `plan.md`: small phases. End every phase with the DJ manual check line:
     ```markdown
     - [ ] Task: DJ - User Manual Verification '<Phase Name>' (Protocol in workflow.md)
     ```
   - `metadata.json`: check the dates and type.
5. Check that the track appears under Active Tracks in `dj/tracks.md` and `dj/product.md`.
6. Run the track check and fix any error:
   ```bash
   python <skill-dir>/scripts/verify_track.py --track <track_id> --project-dir .
   ```
7. Run `python <dj-setup-skill-dir>/scripts/verify_dj.py --project-dir .` from the `dj-setup` skill. Fix any error.

## Guardrails

- Do not create a track without the user's goal. Ask if it is unclear.
- Do not fill `plan.md` with unknown placeholder text. Write real tasks or ask.
- Do not overwrite an existing track folder without asking.
