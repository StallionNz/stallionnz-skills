---
name: conductor-new-track
description: Create and scaffold a new feature, refactor, bugfix, or architectural development track in a Conductor project. Use whenever the user asks to "create a new track", "start a track", "scaffold a track", "add a track", "plan a new feature with conductor", or generate spec.md and plan.md in conductor/tracks/.
---

# Conductor Track Scaffolding Skill

Use this skill to plan and scaffold a new development track in an existing Conductor project. Tracks are self-contained milestones featuring a feature specification (`spec.md`), a phased implementation plan with TDD checkpoints (`plan.md`), and machine-readable metadata (`metadata.json`).

---

## 1. Track Structure

Every track resides in its own isolated directory under `conductor/tracks/<track_id>/`:

```
conductor/tracks/<track_name>_<YYYYMMDD>/
├── metadata.json       # Track ID, type (feature/refactor/bugfix/perf), status, timestamps, summary
├── spec.md             # Specification: overview, user goals, features, non-functional requirements, acceptance criteria
└── plan.md             # Phased tasks: checkboxes (- [ ] Task: ...), TDD cycles, manual verification checkpoints
```

The track is automatically registered in:
- `conductor/tracks.md` under `## Active Tracks`
- `conductor/product.md` under `## Active Tracks`

---

## 2. Execution Workflow

### Step 1: Capture Track Scope & Intent
Clarify or extract:
1. **Track Name**: e.g., "Dark Mode Theme", "Webhook Integration", "Async Inference Engine"
2. **Track Type**: `feature` (default), `refactor`, `bugfix`, `perf`, or `architecture`
3. **Core Goal & Phases**: The user problem solved and 3-5 logical implementation phases

### Step 2: Run the Track Scaffolding Script
Execute the helper script to create the directory and template files:

```bash
python <skill-dir>/scripts/scaffold_track.py --name "Track Name" --type feature --desc "Brief summary of the track"
```

*Note: Replace `<skill-dir>` with the directory containing this `SKILL.md` file (or invoke via its absolute path).*

### Step 3: Fleshing Out `spec.md` & `plan.md`
Edit the newly generated files to specify exact technical requirements:

1. **`spec.md`**:
   - Detail the architecture and component boundaries
   - Enumerate all public functions, classes, and exported contracts
   - Set measurable acceptance criteria and non-functional bounds (latency, memory, offline behavior)
   - Cite existing files and symbols accurately as `path/to/file:line`; mark any not-yet-created files with `(new)` or `[NEW]` so citation checks treat them as planned targets rather than missing references
2. **`plan.md`**:
   - Group tasks into clear sequential phases (e.g. Phase 1: Models & Foundation, Phase 2: Engine Logic, Phase 3: UI / Interface Wiring, Phase 4: Safety & Polish)
   - Every phase must end with an explicit Conductor manual verification checkpoint task:
     ```markdown
     - [ ] Task: Conductor - User Manual Verification '<Phase Name>' (Protocol in workflow.md)
     ```
   - Prepend scoping notes or architectural decisions above each phase

### Step 3.5: Dual-Persona Spec & Plan Governor
Before declaring the specification ready for implementation, subject `spec.md` and `plan.md` to two independent critical lenses (never rely on a single optimistic pass):
1. **Architect / Blast-Radius Governor**: Challenge hidden couplings, breaking contract changes, schema/data migrations, missing callers (verify with `grep` before assuming an interface is unused), and cross-track conflicts in `conductor/tracks.md`. Ensure every modified existing file cited in the plan was actually inspected.
2. **QA / Adversary Governor**: Challenge ambiguous acceptance criteria, untested failure modes, rollback gaps, race conditions, and unfalsifiable tasks. Reject hand-wavy tasks ("improve error handling") in favor of verifiable outcomes and concrete TDD red/green checks.

### Step 4: Deterministic Verification & Hand-off
- Run the deterministic track verification script and confirm exit code `0`:
  ```bash
  python <skill-dir>/scripts/verify_track.py --track <track_id> --project-dir .
  ```
- Optionally run `verify_conductor.py --project-dir .` (from `conductor-setup`) to confirm overall `conductor/` registry integrity (`tracks.md`, `product.md`, and active track cross-links).
- Fix any unreplaced `{{PLACEHOLDER}}` tokens, missing checkpoint tasks, broken file citations, or unregistered links before finishing.
- Present the verified initial plan to the user and begin Phase 1 with TDD (writing tests first)
