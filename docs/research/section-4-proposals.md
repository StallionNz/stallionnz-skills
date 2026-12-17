# Research: section 4 proposals

- **Date:** 2026-12-17
- **Question:** Which section 4 proposals in the scan report are worth building?
- **Scope:** web sources viewed on 2026-12-17, the repo files, and the user-level skills folder.

## Short answer

Most section 4 ideas already exist as mature tools or were tried and did not pay off.
Do not build the full flow engine, an agent-style skill, or a new skill linter.
Keep `docs/recipes.md` as the flow source.
If we add anything, add a small handoff note template and let `resume-or-advance` read it.

That first pass only asked whether the ideas exist. It did not look for methods that use what this repo already has. The new methods below do that.

| Proposal | Already exists | What practice shows | Verdict |
| --- | --- | --- | --- |
| Flow layer, `flows/*.yaml`, `run-flow` (4.1) | Spec Kit workflow engine, BMAD, OpenSpec, Superpowers, Claude Code dynamic workflows, LangGraph, CrewAI | Extra markdown, more tokens, no better output for small work. Teams use it only for some tasks. | Skip |
| Handoff file contract (4.1.3) | Old home folder `handoff` skill, `howar31/handoff`, Anthropic progress file, AGENTS.md | The simple file pattern works and is widely used. | Small template only |
| Frontmatter graph and `docs/GRAPH.md` (4.1.4) | `catalog.json` can hold the same links | Low value without a flow runner. | Defer |
| Macro skills (4.1.5) | `ask-stallionnz` routes and `docs/recipes.md` already do this in prose | More skills make selection harder, not easier. | Skip |
| `agent-styles` skill (4.2) | Native subagents, agent teams and dynamic workflows in hosts | Debate and panels cost more and often score no better. Vendors report abandoned setups. | Skip |
| `skill-lint` skill (4.4.4) | Ten or more public validators; our `validate.py` and `check_skill_files.py` | Crowded field. Our checks already cover the repo rules. | Skip |
| `release-notes` skill (4.4.5) | release-please, semantic-release, git-cliff, release-drafter, Changesets | Mature tools. This repo does not use commit types. | Skip |
| `api-design-review` skill (4.4.6) | Public API review skills, Spectral, oasdiff | Covered elsewhere. | Skip |
| `verify-claims` skill (4.4.7) | `citation-needed`, `citecheck`, `CiteGuard`, `VeriQuote`, `grounded`; three citation checkers here | Crowded and easy to get wrong. Audit skills already ask for verify commands. | Skip |
| `git-history-forensics` skill (4.4.8) | `git-archaeology`, `trail`, `git-bisect`, `hotspot-rec`, built-in git tools | Covered elsewhere. | Skip |
| Hook samples (4.3) | Hooks are native in Claude Code, Codex, Cursor and Grok Build | Each hook adds latency and a new failure point. | Skip |
| Model-eval runner (4.3) | Promptfoo, NVIDIA SkillEvaluator, skills-eval SDK, skill-eval-harness | Several 2026 eval tools went quiet, archived or shut down. | Do not build; use Promptfoo later |
| Dry-run everywhere (4.3) | Done for the four write-heavy scripts in this pass | Useful and cheap. | Done |
| Multi-harness export (4.3) | `agents/openai.yaml` now exists for all 53 skills | Done. | Done |
| Prompt budget guard (4.3) | Longest `SKILL.md` is 83 lines (2026-12-18) | Warning over 200 lines added in `tools/validate.py`. | Done |
| Tags and search (4.3) | `tools/search.py`, `catalog.json`, skills CLI search | Small gain. | Optional |

## Findings

### Flow layer, `run-flow` and macro skills

Pros: chains exist only as prose today. Gates, state files and resume can make long work repeatable.

Cons and prior attempts:

- GitHub Spec Kit already has a workflow engine with gates, loops, fan-out and resume.
  It installs as skills and works with 41 agents (AgentsCamp, 2026).
- BMAD-METHOD, OpenSpec and Superpowers cover role-based and skill-based flows.
  Users on Reddit called BMAD "far too heavy" and a cause of "massive overscoping" (Dec 2025, quoted by specroot.io).
- Claude Code dynamic workflows run many subagents from a script on paid plans (Claude docs, 2026).
- Böckeler (martinfowler.com, 2025-10-15) tried Spec Kit on a 3-5 point feature.
  She said plain coding would take the same time and give more control.
- Scott Logic (2025-11-26) found Spec Kit gave no better code or fewer bugs, and burnt agent time on markdown.
- Marmelab (2025-11-12) reported 8 files and 1,300 lines to show the current date.
  It named the pattern "markdown madness".
- Instil (2026-06-19) reported several times the tokens, similar quality and more drift.
- An InfoQ review pilot (2026-09) timed reviewers at 48 minutes with specs and 27 minutes with code only.
- A study of 21 practitioners (arXiv 2608.25202, 2026-10) found people use spec tools only for some work.
  They reported more planning and review cost, and spec decay.

Limit: these studies test spec-driven frameworks, not a light skill router.
But a manifest, state machine and gates are the same workflow engine, kept by one maintainer.
Also, skill folders must work alone after `npx skills add`.
A `run-flow` skill cannot call another skill in a portable way across hosts.

### Agent styles

Pros: shared words help. Panels and debate can find blind spots.

Cons and prior attempts:

- Anthropic (2026-01-23) names three cases where several agents win: context pollution, parallel work and specialisation.
  It says teams spent months on multi-agent designs only to find better prompting on one agent matched.
  It reports 3-10x more tokens.
- Cognition (2026-04-22) still says parallel-writer swarms do not work.
  It finds gains only when writes stay single-threaded and other agents add intelligence.
- Nature Machine Intelligence (2026) finds capable models outgrow the gain from collaboration.
  SWE-bench Verified fell by 1-13% for all multi-agent designs tested.
  The single-agent baseline predicts the result best.
- arXiv 2604.02460 finds one agent matches or beats several agents on multi-hop reasoning at equal token budgets.
- ACM "The Cost of Consensus" (2026-05) finds debate uses 2.1-3.4x the tokens for equal or worse accuracy.
- Self-consistency matched or beat debate in 93% of 980 matched settings (arXiv 2610.23246).
- The MAST study (NeurIPS 2025) found 14 failure modes in three groups. Task checks failed across models.
- Multi-agent work helped for broad research (Anthropic) and large mixed-task batches (npj Health Systems, 2026).

Our `project-xray` skill already has a persona pass and a single-context fallback.
A new `agent-styles` skill would copy host features and push weak patterns.

### New skills in 4.4

- `handoff`: the old home folder has `handoff` and `claude-handoff` skills.
  Public `howar31/handoff` does the same job.
  Anthropic (2025-11-26) finds a progress file plus git history is the key to long-running agents.
  The pattern works. Do not build a new contract around it.
- `skill-lint`: public tools already exist.
  Examples: agent-ecosystem/skill-validator, skillland-io/skill-validator, moutons/skills-validator,
  NVIDIA/SkillEvaluator, skillcheck, check-skills, skillchecker, skillscheck, agent-skills-validator, skill-check.
  Our `validate.py` and `check_skill_files.py` already check the repo rules.
- `release-notes`: release-please, semantic-release, git-cliff, release-drafter and Changesets are mature and free.
  They read commit types or pull-request labels, which this repo does not use.
- `api-design-review`: public skills exist, such as borghei/api-design-reviewer and paraskakis/design-api.
  Standard linters such as Spectral and oasdiff cover the mechanical checks.
- `verify-claims`: public tools are crowded. Examples: citation-needed, citecheck, CiteGuard, VeriQuote, grounded, facticli.
  This repo already carries three citation checkers.
- `git-history-forensics`: public skills exist, such as git-archaeology, trail, git-bisect and hotspot-rec.
  `git log -S`, `git blame` and `git bisect` are built in.

### Tooling (4.3 and 4.5)

- Hooks are native features in the main hosts (Claude Code, Codex, Cursor, Grok Build).
  One developer kept 3 hooks and removed a lint hook that added 0.8-1.2 seconds per edit and failed on partial edits (Medium, 2026-08).
- A model-eval runner would copy Promptfoo, NVIDIA SkillEvaluator, skills-eval SDK and skill-eval-harness.
  Eval tooling changed fast in 2026: Evalite was archived, HELM went to maintenance mode, Ragas paused, and OpenAI Evals shut down (evalshift.dev, 2026-11).
- Prompt-injection data already exists in AgentDojo and AgentDyn. No need for a new set yet.
- The small items are cheap: prompt budget warning, tags, templates, "not for" clauses.
  Add them only when a real failure shows the need.

## Recommendation

1. Do not build the flow engine, `agent-styles`, `skill-lint`, or the other new skills. Most exist, and evidence for gain is weak.
2. Keep `docs/recipes.md` as the flow guide.
3. Status (2026-12-18): the prompt-budget warning and the `HANDOFF.md` template are done. Model evals stay for later.
4. Optional, only on real pain:
   - Add a short `HANDOFF.md` template and one line in `resume-or-advance`.
   - Add a prompt-budget warning to `validate.py`.
   - Use Promptfoo or SkillEvaluator later to measure skill triggers.
4. Add "not for" clauses to overlapping skill descriptions only when evals show wrong picks.

## New methods: make the library measure itself

This repo has data that most skill libraries do not have: 137 typed evals, 53 skill descriptions, one router, and a strict offline checker. Four methods use that data in a new way. None copies a flow engine, a style skill, or an eval runner.

| Method | What is new | Cost | When |
| --- | --- | --- | --- |
| A. Offline trigger check | Test descriptions with the near-miss prompts, with no model. | Small | Now |
| B. One wording for shared rules | Shared rules get one ID and one sentence; a check finds drift. | Medium | Only if a rule drifts again |
| C. Skill diet by lift | Keep only skills that change the answer. | Needs a model runner | Later |
| D. Name the skill used | The answer says which skill ran. | Very small | Now |

### A. Offline trigger check

Use the 53 near-miss prompts as a test of the descriptions, with no model.

1. Each near-miss eval already names the right skill in `expected_output`. Example: "Use universal-audit-review in security mode."
2. A new `tools/check_triggers.py` scores word overlap between the prompt and the description of the wrong skill and the named skill.
3. It fails if the prompt looks more like the wrong skill.
4. It also fails if a near-miss names no real skill and gives no reason to skip, or if a skill is not named in `ask-stallionnz/SKILL.md` or `docs/choosing-a-skill.md`.

Why it is new: public skill validators check structure, and model eval tools call a model. This check runs offline in CI and turns the near-miss data into a routing test. It is a smoke test, not a verdict. Cost: about 150 lines of stdlib Python, plus tests. No network, no key.

### B. One wording for shared rules

Give shared rules one ID and one sentence.

1. Add `rules/guardrails.md` with short rules: `ask-before-commit`, `verify-before-claim`, `no-secrets-in-output`, `route-with-router`.
2. A skill cites the rule ID. A check fails if two skills word the same rule in different ways.
3. This stops defects like the old `tdd` contradiction (F05) at the source.

Why it is new: this is a consistency check on rule text across skills. I found no public skill tool that does it. Cost: pick 5 to 10 rules and tag the skills that use them.

### C. Skill diet by lift

Keep only skills that change the answer. Lift means how much a skill changes the result.

1. Run each eval prompt twice: with the skill and without it.
2. A skill with no lift on any eval goes to review or removal.
3. This answers the real question: not "does it exist?" but "does it pay?"

Why it is new: the runner is not new. The method is to cut the library by measured lift. Today no skill is removed because no one measures lift.

### D. Name the skill used

Make the answer say which skill ran.

1. When a skill runs, its final answer includes one line: `Skill: <name>` (add `; rule: <id>` when shared rules exist).
2. Users can see a wrong pick in real use, not only in tests.
3. Those reports become new near-miss evals for check A.

Why it is new: skills stay silent today. This makes every session a source of routing data.

### Which to do

1. Build A now. It is small, offline, and uses data already in the repo.
2. Add D as one line in `ask-stallionnz` and try it for a week.
3. Build B only if a shared rule drifts again.
4. Do C when a model runner is chosen. Do not build a runner.

Status (2026-12-17): A, B and D are built. `tools/check_triggers.py` and `tools/check_rules.py` are in `make check` and CI. C is not built.

## Limits

- Star and download counts come from secondary blogs. Check GitHub before relying on them.
- Multi-agent studies test reasoning benchmarks, not skill selection. They still show cost and failure patterns.
- No model evals or benchmarks were run in this pass. The "tried and did not pay off" claims rest on published reports.
- All sources were viewed on 2026-12-17.
