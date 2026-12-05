# StallionNz Skills

A working collection of [Agent Skills](https://skills.sh) — the `SKILL.md` folders I actually use day to day for planning, reviewing, debugging, designing, writing and tooling. 89 skills, collected from a handful of packs plus one written in-house for this org (`living-docs-check`).

Nothing here is vendor-locked: a skill is just a folder with a `SKILL.md` (frontmatter + instructions), sometimes with `scripts/`, `references/` and `assets/` beside it.

## Install

```bash
# preview what's in here
npx skills add StallionNz/stallionnz-skills --list

# install everything into .agents/skills/ and symlink for each agent
npx skills add StallionNz/stallionnz-skills

# install a chosen few, globally
npx skills add StallionNz/stallionnz-skills --skill tdd --skill research -g

# install a single skill straight from its folder
npx skills add StallionNz/stallionnz-skills/skills/tdd
```

This repo is private. The CLI uses your existing Git credentials, then `gh`, then SSH — so `gh auth login` first if a clone fails.

## Layout

```
skills/<skill-name>/SKILL.md   # frontmatter (name, description) + instructions
```

The CLI finds skills at the repo root, under `skills/` (three levels deep at most), and in the usual agent folders — so `skills/<name>/SKILL.md` keeps every skill addressable by name.

## Finding your way

- [`categories/`](categories/README.md) — one index page per category: what the group is for, an install line for just those skills, and each skill's trigger.
- [`AGENTS.md`](AGENTS.md) — the rules for working here: the folder contract, adding, moving and refreshing a skill, and the checks that keep these pages true to `skills/`.

The category pages are generated from the tables below plus each `SKILL.md` frontmatter: change this README, then run `python tools/build_index.py`.

## What's inside

### Docs, specs and planning (15)

| Skill | Purpose |
| --- | --- |
| `living-docs-check` | Keeps living project docs (README, PLAN, FEATURES, BACKLOG/IMPROVEMENTS) honest — status markers, versions, test counts, roadmap coverage and cross-references verified against code and build files, with a pre-commit gate. Written for this org. |
| `to-spec` | Turn the current conversation into a spec and publish it to the project issue tracker — no interview, just synthesis of what was already discussed. |
| `to-tickets` | Break a plan, spec or conversation into tracer-bullet tickets, each declaring its blocking edges, published to the tracker. |
| `to-questionnaire` | Turn a decision I can't fully answer into a questionnaire for someone else to fill in. |
| `wayfinder` | Plan a chunk of work too big for one agent session as a shared map of decision tickets, then resolve them one at a time until the path is clear. |
| `loop-me` | Grill me about the specs for the workflows I want to build, inside this workspace. |
| `grilling` | Stress-test a plan, decision or idea by being grilled about it relentlessly. |
| `grill-me` | A relentless interview to sharpen a plan or design. |
| `grill-with-docs` | The same interview, but it writes ADRs and a glossary as it goes. |
| `ask-matt` | Router skill: asks which skill or flow fits the situation, across this repo. |
| `triage` | Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, write agent-ready briefs. |
| `prototype` | Build a throwaway prototype to answer a design question — whether a state model feels right, or what a UI should look like. |
| `domain-modeling` | Pin down domain terminology and a ubiquitous language, record architectural decisions, keep the model current. |
| `teach` | Teach a skill or concept, within this workspace, rather than doing the work for me. |
| `implement` | Implement a piece of work from a spec or a set of tickets. |

### Session continuity (4)

| Skill | Purpose |
| --- | --- |
| `handoff` | Compact the current conversation into a handoff document for another agent. |
| `claude-handoff` | Hand the conversation to a fresh background agent that picks the work up immediately. |
| `resume-or-advance` | Resume the previous prompt from verified state after a drop, cutoff or failed tool call — or continue with the next job when the last one finished healthy. |
| `wait-what` | "Stop — that last message didn't land, re-pitch it." |

### Conductor tracks (3)

| Skill | Purpose |
| --- | --- |
| `conductor-setup` | Bootstrap the Conductor spec-driven framework in a repo: `product.md`, tech-stack, workflow, tool rules, `tracks.md`. |
| `conductor-new-track` | Scaffold a new feature, refactor, bugfix or architecture track with `spec.md` and `plan.md`. |
| `conductor-archive-track` | Verify, finish and archive a completed track. |

### Review, audit and debugging (11)

| Skill | Purpose |
| --- | --- |
| `code-review` | Review changes since a fixed point on two axes — Standards (repo conventions) and Spec (matches the originating issue) — in parallel sub-agents, reported side by side. |
| `universal-audit-review` | Evidence-backed, severity-ranked findings with an explicit coverage statement for a diff, branch, repo, security boundary, spec, API, migration, performance path or UI. Merges OWASP secure-code review, Google eng-practices and OpenSSF Scorecard practice. |
| `project-xray-deep-scan-triscale-audit` | Whole-project audit at three scales — macro tree, micro file, pico character — then critiqued three times into a Conductor-ready `SCAN_REPORT.md`. |
| `improvement-advisor` | Prioritized, evidence-backed recommendations: fixes to existing code, features worth building, features that have outgrown their design. |
| `improve-codebase-architecture` | Scan for deepening opportunities, present them as a visual HTML report, then grill through the one I pick. |
| `codebase-design` | Vocabulary for designing deep modules: interfaces, seams, testability, AI-navigability. |
| `diagnosing-bugs` | Diagnosis loop for hard bugs and performance regressions. |
| `systematic-debugging` | Discipline to follow before proposing any fix for a bug, test failure or unexpected behaviour. |
| `tdd` | Test-driven development — build features and fix bugs test-first, red-green-refactor, integration tests. |
| `web-design-guidelines` | Review UI code against the Web Interface Guidelines: accessibility, UX, best practice. |
| `verification-quality` | Truth scoring, code-quality verification and automatic rollback at a 0.95 accuracy threshold (claude-flow). |

### Design and UI (4)

| Skill | Purpose |
| --- | --- |
| `frontend-design` | Distinctive, intentional visual design direction — typography and choices that don't read as templated defaults. |
| `emil-design-eng` | Emil Kowalski's philosophy on UI polish, component design, animation decisions and the invisible details that make software feel good. |
| `minimalist-ui` | Clean editorial interfaces: warm monochrome palette, typographic contrast, flat bento grids, muted pastels — no gradients, no heavy shadows. |
| `anti-ui-slop` | Stop agents shipping generic UI: UIZZE's library of real web/iOS screens, a design contract, required states and a hard finish gate. |

### Python (6)

| Skill | Purpose |
| --- | --- |
| `python-code-style` | Style, linting, formatting, naming conventions and docstring/documentation standards. |
| `python-error-handling` | Input validation, exception hierarchies, partial-failure and batch-failure handling. |
| `python-performance-optimization` | Profile and optimize with cProfile and memory profilers; find real bottlenecks. |
| `python-project-structure` | Project organization, module architecture, public API design with `__all__`, directory layout. |
| `python-testing-patterns` | pytest, fixtures, mocking, TDD. |
| `monolith-split` | Split an oversized single-file Python module into cohesive mixin modules without breaking imports, tests or behaviour. |

### TypeScript, tooling and git (7)

| Skill | Purpose |
| --- | --- |
| `setup-ts-deep-modules` | Wire dependency-cruiser so each TS package is a deep module — implementation hidden in subfolders, reachable only through entry points. |
| `migrate-to-shoehorn` | Replace `as` type assertions in tests with `@total-typescript/shoehorn` and partial test data. |
| `setup-pre-commit` | Husky plus lint-staged (Prettier), type checking and tests on every commit. |
| `git-guardrails-claude-code` | Claude Code hooks that block dangerous git commands (push, reset --hard, clean, branch -D) before they run. |
| `resolving-merge-conflicts` | Work through an in-progress merge or rebase conflict. |
| `scaffold-exercises` | Exercise directory structures — sections, problems, solutions, explainers — that pass linting. |
| `setup-matt-pocock-skills` | One-time setup for the engineering skills: issue tracker, triage label vocabulary, domain doc layout. |

### Skill authoring and writing (6)

| Skill | Purpose |
| --- | --- |
| `skill-creator` | Create new skills, improve existing ones, and measure them with evals and variance analysis. |
| `skill-builder` | Scaffold Claude Code skills with correct frontmatter, progressive disclosure and directory organization. |
| `writing-for-agents` | Writing documents for agents — skills, `AGENTS.md`, `CLAUDE.md`. |
| `writing-beats` | Assemble raw material into a journey of beats, grounding each term before a beat leans on it. |
| `writing-fragments` | Mine raw fragments with no structure yet — the explore phase. |
| `writing-shape` | Shape raw material into an article, paragraph by paragraph — the exploit phase. |

### Research and platform (6)

| Skill | Purpose |
| --- | --- |
| `research` | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. |
| `wizard` | Generate an interactive bash wizard that walks a human through steps only they can perform — credentials, dashboards, one-off migrations. |
| `android-cli` | Install and drive the `android` CLI: create projects, install and launch APKs, manage AVDs, screenshots, UI inspection, SDK components. |
| `microsoft-foundry` | Deploy, evaluate, fine-tune and manage Foundry agents end-to-end with `azd` — hosted agents, evals, prompt optimizer, model tuning. |
| `browser` | Web browser automation with AI-optimized snapshots. |
| `ai` | Build AI-powered features — chatbots, assistants, text generation, image generation. |

### claude-flow v3 (9)

| Skill | Purpose |
| --- | --- |
| `v3-core-implementation` | Core module build-out: DDD domains, clean architecture, dependency injection, modular TypeScript. |
| `v3-ddd-architecture` | Bounded contexts, clean separation of concerns, microkernel pattern. |
| `v3-integration-deep` | Deep `agentic-flow@alpha` integration per ADR-001 — remove duplicated lines by extending rather than forking. |
| `v3-mcp-optimization` | MCP server optimization: connection pooling, transport layer, tool registry, sub-100 ms responses. |
| `v3-memory-unification` | Unify six-plus memory systems into AgentDB with HNSW indexing (ADR-006, ADR-009). |
| `v3-performance-optimization` | Flash Attention speedups, search improvements, memory reduction, benchmarking. |
| `v3-security-overhaul` | Secure-by-default patterns and remediation of the tracked critical CVEs. |
| `v3-swarm-coordination` | 15-agent hierarchical mesh coordination across the ten ADRs and the 14-week plan. |
| `v3-cli-modernization` | CLI and hooks modernization: interactive prompts, command decomposition, workflow automation. |

### GitHub orchestration (5)

| Skill | Purpose |
| --- | --- |
| `github-code-review` | Comprehensive code review with swarm coordination. |
| `github-multi-repo` | Multi-repository coordination, synchronization and architecture management. |
| `github-project-management` | Issue tracking, project board automation and sprint planning. |
| `github-release-management` | Release orchestration: automated versioning, testing, deployment and rollback. |
| `github-workflow-automation` | GitHub Actions workflow automation and CI/CD pipelines. |

### Agents, memory and swarms (13)

| Skill | Purpose |
| --- | --- |
| `agentdb-advanced` | Advanced AgentDB: QUIC synchronization, multi-database management, custom distance metrics, hybrid search, distributed integration. |
| `agentdb-learning` | Build and train learning plugins with AgentDB's reinforcement-learning algorithms — Decision Transformer, Q-learning, SARSA, actor-critic. |
| `agentdb-memory-patterns` | Persistent agent memory: session memory, long-term storage, pattern learning, context management. |
| `agentdb-optimization` | Quantization for large memory reductions, HNSW indexing for fast search, caching and batch operations. |
| `agentdb-vector-search` | Semantic vector search for RAG systems, semantic engines and knowledge bases. |
| `reasoningbank-agentdb` | ReasoningBank on AgentDB: trajectory tracking, verdict judgment, memory distillation, pattern recognition. |
| `reasoningbank-intelligence` | Adaptive learning, pattern recognition, strategy optimization and continuous improvement. |
| `swarm-advanced` | Advanced swarm orchestration patterns for research, development, testing and distributed workflows. |
| `swarm-orchestration` | Multi-agent swarms with agentic-flow: parallel execution, dynamic topology, complex workflows. |
| `stream-chain` | Stream-JSON chaining for multi-agent pipelines, data transformation and sequential workflows. |
| `sparc-methodology` | SPARC — Specification, Pseudocode, Architecture, Refinement, Completion — as a multi-agent development methodology. |
| `hooks-automation` | Automated agent hooks: pre/post-task, session management, git integration, memory coordination, pattern training. |
| `pair-programming` | AI pair programming with driver/navigator/switch modes, real-time verification and quality monitoring. |

## Provenance and maintenance

- Skills are stored exactly as installed; each folder keeps its own `LICENSE.txt` and attribution where the pack shipped one. Nothing has been relicensed here.
- Several skills existed in two places on my machine (`~/.agents/skills` and `~/.claude/skills`). True duplicates are stored once; `skill-creator` keeps the `~/.agents` copy (the `~/.claude` copy differed only in line endings).
- `living-docs-check` is the one skill in this repo written for this org; everything else comes from public packs including Vercel Labs, Anthropic, matt-pocock, claude-flow, UIZZE and rUv's agentic skills.

To refresh a skill: copy the updated folder over `skills/<name>/`, commit, push.
