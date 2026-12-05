---
name: conductor-archive-track
description: Verify, finish, and archive a completed Conductor track. Use whenever the user asks to "archive track", "complete track", "finish track", "close track", "move track to archive", or finalize a completed feature milestone in conductor/tracks/.
---

# Conductor Track Archiving & Completion Skill

Use this skill to close out a finished development track. When all phases, acceptance criteria, and manual verification checkpoints in a track's `plan.md` are fulfilled, this skill verifies test results, updates metadata, moves the track to `conductor/archive/`, synchronizes registries, and updates the project changelog.

---

## 1. Archiving Workflow

### Step 1: Pre-Flight Verification
Before archiving a track, perform strict deterministic verification:
1. **Run the Automated Completion Gate**:
   ```bash
   python <skill-dir>/scripts/archive_track.py <track_id_or_name> --check --project-dir .
   ```
   Confirm exit code `0`: all `plan.md` tasks (`- [x] Task: ...`), `Conductor - User Manual Verification` checkpoints, and `spec.md` acceptance criteria checkboxes are checked off, no `{{PLACEHOLDER}}` tokens remain, and existing `path:line` citations resolve cleanly.
2. **Run Test Suites**: Execute the project's automated test suite (e.g. `python -m pytest`, `npm test`, `cargo test`) after final edits to ensure zero test regressions.
3. **Verify Manual Checkpoints & Evidence**: Confirm any interactive UI, hardware, or user-acceptance checkpoints recorded in `plan.md` were genuinely exercised rather than rubber-stamped.

### Step 2: Run the Archiving Script
Run the helper script to move the track to `conductor/archive/` and update registries (`tracks.md` and `product.md`):

```bash
python <skill-dir>/scripts/archive_track.py <track_id_or_name> --notes "Summary of completed phases and features" --project-dir .
```

*Note: Replace `<skill-dir>` with the directory containing this `SKILL.md` file (or invoke via its absolute path). Without `--force`, `archive_track.py` refuses to archive an incomplete track (exit code `1`). Use `--force` only when explicitly overriding an incomplete gate with user approval.*

### Step 3: Synchronize Changelog & Versioning
1. Open `CHANGELOG.md`.
2. Move unreleased changes implemented in this track from `## [Unreleased]` under a new semantic version release heading:
   ```markdown
   ## [x.y.z] - YYYY-MM-DD

   ### Added
   - ...

   ### Fixed
   - ...
   ```
3. Update version numbers in `constants.py` / `package.json` / `Cargo.toml` if applicable.

### Step 4: Registry Integrity Check & Final Git Commit
1. Run `verify_conductor.py --project-dir .` (from `conductor-setup`) to confirm `conductor/tracks.md`, `conductor/product.md`, and remaining active track cross-links are clean and valid (exit code `0`).
2. Create a clean git commit commemorating the completed track:
   ```bash
   git add conductor/ CHANGELOG.md
   git commit -m "docs(conductor): mark <Track Name> track complete"
   ```
Present the completion report to the user.
