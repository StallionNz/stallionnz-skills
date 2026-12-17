# StallionNz Skills

A working collection of [Agent Skills](https://skills.sh) — the `SKILL.md` folders I actually use day to day for planning, reviewing, debugging, designing, writing and tooling. 53 skills, maintained in-house by StallionNz.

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

The CLI uses your existing Git credentials, then `gh`, then SSH — so `gh auth login` first if a clone fails.

## Layout

```
skills/<skill-name>/SKILL.md   # frontmatter (name, description) + instructions
```

The CLI finds skills at the repo root, under `skills/` (three levels deep at most), and in the usual agent folders — so `skills/<name>/SKILL.md` keeps every skill addressable by name.

## Finding your way

- [`docs/choosing-a-skill.md`](docs/choosing-a-skill.md) — situation-to-skill routing and disambiguation for overlapping skills.
- [`categories/`](categories/README.md) — one index page per category: what the group is for, an install line for just those skills, and each skill's trigger.
- `skills/<name>/README.md` — a plain-English summary beside every skill: what it does, when to load it, the install line, licence/source, related skills and what else is in the folder.
- [`docs/recipes.md`](docs/recipes.md) — worked chains of skills (idea → ship, bug → fix, inherited repo, writing pipeline).
- [`rules/guardrails.md`](rules/guardrails.md) — shared rule IDs and one sentence per rule; a skill cites `rule:<id>` where it states a rule. `ask-stallionnz` lists each ID and sentence for installed copies.
- [`docs/glossary.md`](docs/glossary.md) · [`docs/compatibility.md`](docs/compatibility.md) · [`docs/EVALS.md`](docs/EVALS.md) · [`docs/HEALTH.md`](docs/HEALTH.md) · [`docs/smoke-test.md`](docs/smoke-test.md) — terms, harness notes, eval coverage, skill health table and the offline smoke test.
- [`catalog.json`](catalog.json) — machine-readable catalogue generated from this README plus frontmatter.
- [`LICENCES.md`](LICENCES.md) · [`PROVENANCE.md`](PROVENANCE.md) — licence sources and recorded local modifications; root tooling/docs are MIT ([`LICENSE`](LICENSE)), skill folders keep their own licences.
- [`AGENTS.md`](AGENTS.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) — rules for working here, adding/moving/refreshing a skill, and the checks that keep these pages true to `skills/`.
- [`docs/REFRESHING.md`](docs/REFRESHING.md) · [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md) · [`docs/DEPRECATIONS.md`](docs/DEPRECATIONS.md) · [`TESTED.md`](TESTED.md) — refresh/retire policy, quarterly checklist, rename history and what has actually been verified.
- [`CHANGELOG.md`](CHANGELOG.md) · [`SECURITY.md`](SECURITY.md) · [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

The category pages and `catalog.json` are generated from the tables below plus each `SKILL.md` frontmatter: change this README, then run `python tools/build_index.py`. Run `make check` (or CI) before committing: it validates structure, links, scripts, evals, living-docs claims and generated files.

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
| `ask-stallionnz` | Routes a request to the best-fitting skill or flow in this collection. |
| `triage` | Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, write agent-ready briefs. |
| `prototype` | Build a throwaway prototype to answer a design question — whether a state model feels right, or what a UI should look like. |
| `domain-modeling` | Pin down domain terminology and a ubiquitous language, record architectural decisions, keep the model current. |
| `teach` | Teach a skill or concept, within this workspace, rather than doing the work for me. |
| `implement` | Implement a piece of work from a spec or a set of tickets. |

### Session continuity (2)

| Skill | Purpose |
| --- | --- |
| `resume-or-advance` | Resume the previous prompt from verified state after a drop, cutoff or failed tool call — or continue with the next job when the last one finished healthy. |
| `wait-what` | "Stop — that last message didn't land, re-pitch it." |

### DJ tracks (3)

| Skill | Purpose |
| --- | --- |
| `dj-setup` | Bootstrap the DJ spec-driven framework in a repo: `product.md`, tech-stack, workflow, tool rules, `tracks.md`. |
| `dj-new-track` | Scaffold a new feature, refactor, bugfix or architecture track with `spec.md` and `plan.md`. |
| `dj-archive-track` | Verify, finish and archive a completed track. |

### Review, testing and debugging (9)

| Skill | Purpose |
| --- | --- |
| `code-review` | Review changes since a fixed point on two axes — Standards (repo conventions) and Spec (matches the originating issue) — in parallel sub-agents, reported side by side. |
| `universal-audit-review` | Evidence-backed, severity-ranked findings with an explicit coverage statement for a diff, branch, repo, security boundary, spec, API, migration, performance path or UI. Merges OWASP secure-code review, Google eng-practices and OpenSSF Scorecard practice. |
| `project-xray-deep-scan-triscale-audit` | Whole-project audit at three scales — macro tree, micro file, pico character — then critiqued three times into a DJ-ready `SCAN_REPORT_<PROJECT>_<YYYYMMDD>.md`. |
| `improvement-advisor` | Prioritised, evidence-backed recommendations: fixes to existing code, features worth building, features that have outgrown their design. |
| `improve-codebase-architecture` | Scan for deepening opportunities, present them as a visual HTML report, then grill through the one I pick. |
| `codebase-design` | Vocabulary for designing deep modules: interfaces, seams, testability, AI-navigability. |
| `diagnosing-bugs` | Diagnosis loop for hard bugs and performance regressions. |
| `systematic-debugging` | Discipline to follow before proposing any fix for a bug, test failure or unexpected behaviour. |
| `tdd` | Test-driven development — build features and fix bugs test-first, red-green-refactor, integration tests. |

### Design and UI (3)

| Skill | Purpose |
| --- | --- |
| `frontend-design` | Distinctive, intentional visual design direction — typography and choices that don't read as templated defaults. |
| `emil-design-eng` | Emil Kowalski's philosophy on UI polish, component design, animation decisions and the invisible details that make software feel good. |
| `anti-ui-slop` | Stop agents shipping generic UI: UIZZE's library of real web/iOS screens, a design contract, required states and a hard finish gate. |

### Python (6)

| Skill | Purpose |
| --- | --- |
| `python-code-style` | Style, linting, formatting, naming conventions and docstring/documentation standards. |
| `python-error-handling` | Input validation, exception hierarchies, partial-failure and batch-failure handling. |
| `python-performance-optimization` | Profile and optimise with cProfile and memory profilers; find real bottlenecks. |
| `python-project-structure` | Project organisation, module architecture, public API design with `__all__`, directory layout. |
| `python-testing-patterns` | pytest, fixtures, mocking, TDD. |
| `monolith-split` | Split an oversized single-file Python module into cohesive mixin modules without breaking imports, tests or behaviour. |

### TypeScript, tooling and git (6)

| Skill | Purpose |
| --- | --- |
| `setup-ts-deep-modules` | Wire dependency-cruiser so each TS package is a deep module — implementation hidden in subfolders, reachable only through entry points. |
| `migrate-to-shoehorn` | Replace `as` type assertions in tests with `@total-typescript/shoehorn` and partial test data. |
| `setup-pre-commit` | Husky plus lint-staged (Prettier), type checking and tests on every commit. |
| `resolving-merge-conflicts` | Work through an in-progress merge or rebase conflict. |
| `scaffold-exercises` | Exercise directory structures — sections, problems, solutions, explainers — that pass linting. |
| `setup-stallionnz-skills` | One-time setup for the engineering skills: issue tracker, triage label vocabulary, domain doc layout. |

### Skill authoring and writing (5)

| Skill | Purpose |
| --- | --- |
| `skill-creator` | Create new skills, improve existing ones, and measure them with evals and variance analysis. |
| `writing-for-agents` | Writing documents for agents — skills, `AGENTS.md`, `CLAUDE.md`. |
| `writing-beats` | Assemble raw material into a journey of beats, grounding each term before a beat leans on it. |
| `writing-fragments` | Mine raw fragments with no structure yet — the explore phase. |
| `writing-shape` | Shape raw material into an article, paragraph by paragraph — the exploit phase. |

### Research and platform (4)

| Skill | Purpose |
| --- | --- |
| `research` | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. |
| `wizard` | Generate an interactive bash wizard that walks a human through steps only they can perform — credentials, dashboards, one-off migrations. |
| `android-cli` | Install and drive the `android` CLI: create projects, install and launch APKs, manage AVDs, screenshots, UI inspection, SDK components. |
| `ai` | Build AI-powered features — chatbots, assistants, text generation, image generation — against whichever provider the project already uses or the user names. |

## Provenance and maintenance

- All 53 skills use the StallionNz MIT licence. Every folder has the same `LICENSE` file, and [`LICENCES.md`](LICENCES.md) records it.
- Several skills existed in two places on my machine (`~/.agents/skills` and `~/.claude/skills`). True duplicates are stored once; `skill-creator` keeps the `~/.agents` copy (the `~/.claude` copy differed only in line endings).
- All 53 skills are maintained in-house by StallionNz under the MIT licence and written in plain English.

To refresh a skill: copy the updated folder over `skills/<name>/`, record the source revision and any local edits in `provenance.json`/`PROVENANCE.md`, run `make check`, commit, push.

## Cheat sheet

```bash
python tools/build_index.py            # regenerate categories/ and catalog.json
python tools/build_index.py --check --strict
python tools/validate.py               # contract, READMEs, licences, evals, links, syntax
python tools/check_plain_english.py    # plain-English wording and sentence length
python tools/check_links.py
python tools/check_skill_files.py      # support files are named in SKILL.md
python tools/check_triggers.py         # near-miss prompts route to the named skill
python tools/check_rules.py            # shared rules have one wording and one ID
python tools/check_docs.py             # living-docs claims, links and required phrases
python tools/run_evals.py              # validate evals + deterministic fixtures
python -m unittest discover -s tests   # tool and script tests
python tools/new_skill.py <name> --category <Category> --purpose "..." --trigger "Use when ..."
python tools/search.py <query>         # search catalog.json by name/purpose/trigger
make check                             # everything above
```
