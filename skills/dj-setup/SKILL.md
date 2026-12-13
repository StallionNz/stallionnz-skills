---
name: dj-setup
description: Initialize and bootstrap the DJ spec-driven development framework in any repository. Use whenever the user asks to "init dj", "setup dj", "bootstrap dj", "scaffold dj", "create product.md", or configure dj/ with product-guidelines.md, tech-stack.md, workflow.md, tool_use_rules.md, and tracks.md.
---

# DJ Setup & Initialization Skill

Use this skill to bootstrap the **DJ** development method for a new or existing codebase. DJ replaces unstructured prompts with persistent, version-controlled architecture specifications, phased track plans, TDD workflows, and living tool failure rules.

---

## 1. What DJ Scaffolds

When initialized, DJ establishes the following standard layout in the project root:

```
project-root/
├── dj/
│   ├── product.md              # Vision, target audience, core goals, key features, technology approach, active/archived tracks summary
│   ├── product-guidelines.md   # Communication tone, privacy/security standards, customization, architectural separation, UX guidelines
│   ├── tech-stack.md           # Definitive languages, frameworks, testing suites, persistence, packaging, and hardware/platform constraints
│   ├── workflow.md             # TDD process (red-green-refactor), commit conventions, manual verification checkpoints, changelog synchronization
│   ├── tool_use_rules.md       # Living rulebook distilled from real tool failures, root cause analysis, prevention checklist, and tool quick reference
│   ├── tracks.md               # Registry of active (`[ ]`, `[~]`, `[x]`) and archived tracks
│   ├── setup_state.json        # DJ initialization and tracking metadata
│   ├── tracks/                 # Directory holding active track folders (plan.md, spec.md, metadata.json)
│   └── archive/                # Directory holding archived completed tracks
└── AGENTS.md                   # Agent instructions auto-loaded at session start, pointing directly to dj/tool_use_rules.md
```

---

## 2. Execution Workflow

Follow this step-by-step process when the user requests DJ initialization:

### Step 1: Inspect the Project Context
1. Inspect the workspace root for existing project indicators:
   - Python: `requirements.txt`, `pyproject.toml`, `setup.py`
   - Node / Web: `package.json`, `tsconfig.json`
   - Rust: `Cargo.toml`
   - Go: `go.mod`
   - Docs: `README.md`
2. Extract or infer:
   - Project name
   - High-level purpose and one-liner description
   - Core runtime, test framework, and storage layers

### Step 2: Run the Initialization Script
You can execute the bundled helper script to non-destructively scaffold the files:

```bash
python <skill-dir>/scripts/init_dj.py --project-dir .
```

*Note: Use the resolved path to this skill's `scripts/init_dj.py`.*

Or use `--force` if the user explicitly requested regenerating or overwriting existing files:
```bash
python <skill-dir>/scripts/init_dj.py --project-dir . --force
```

### Step 3: Tailor and Enrich DJ Markdown Files
After scaffolding, review and refine the generated files to accurately reflect the project:

1. **`dj/product.md`**:
   - Ensure the Product Vision, Target Users, and Core Goals align with the actual project scope.
2. **`dj/tech-stack.md`**:
   - Verify specific versions, UI toolkits, inference engines, or database connections.
3. **`dj/product-guidelines.md`**:
   - Clarify data privacy rules (e.g. offline-first, local telemetry, zero cloud transit).
4. **`dj/workflow.md`**:
   - Verify test command (e.g. `python -m pytest`, `npm test`, `cargo test`).
5. **`dj/tool_use_rules.md`**:
   - Confirm workspace containment rules and initial failure prevention items.
6. **`AGENTS.md`**:
   - Ensure the root `AGENTS.md` exists and links to `dj/tool_use_rules.md`.

### Step 4: Validate Completion
Run the mechanical workspace verifier before reporting completion:

```bash
python <skill-dir>/scripts/verify_dj.py --project-dir .
```

It verifies:
- `dj/` contains `product.md`, `product-guidelines.md`, `tech-stack.md`, `workflow.md`, `tool_use_rules.md`, `tracks.md`, `setup_state.json` (valid JSON), `tracks/`, and `archive/`.
- `AGENTS.md` exists at the workspace root.
- Zero unfilled `{{PLACEHOLDER}}` template tokens remain across `dj/*.md` and `AGENTS.md`.
- Every active or archived track directory matches the links in `dj/tracks.md`.

Fix anything `verify_dj.py` flags, then present a concise summary to the user and ask if they are ready to scaffold their first track using the `dj-new-track` skill.
