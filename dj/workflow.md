# Development Workflow for StallionNz Skills

## Core Principles
- >= 80% automated test coverage recommended
- Commit changes after every completed task with clear conventional commits
- Consult [`tool_use_rules.md`](tool_use_rules.md) for agent safety guidelines, failure history, and prevention rules
- The repo-root [`AGENTS.md`](../AGENTS.md) is auto-loaded by AI agents at session start and links to [`tool_use_rules.md`](tool_use_rules.md)

## Task Implementation Process (TDD)
1. **Understand the Requirement**: Read and comprehend the task description from the active track plan (`dj/tracks/<track_id>/plan.md`).
2. **Plan Implementation**: Break the task into small, isolated steps with defined boundaries.
3. **Write Tests First**: Create failing unit or integration tests that define the contract and expected behavior.
4. **Implement Solution**: Write the smallest safe code to make the tests pass.
5. **Review & Refactor**: Eliminate duplication, check edge cases, and run full test suites.
6. **Commit Changes**: Commit with descriptive message (`feat(...)`, `fix(...)`, `test(...)`, `docs(...)`).
7. **Update Track Plan**: Mark completed task checkboxes (`- [x] Task: ...`).

## DJ User Manual Verification Protocol
When reaching a DJ manual verification checkpoint task:
```markdown
- [ ] Task: DJ - User Manual Verification '<Phase/Feature Name>' (Protocol in workflow.md)
```
1. Run all automated unit and integration tests and make sure they pass with zero failures.
2. Formulate clear, step-by-step instructions for the user to visually inspect or interactively verify the feature.
3. Prompt the user for verification. Once approved by the user, mark the task `- [x]`.

## Git Workflow & Changelog Sync
- Work on clean feature branches or trunk with structured commits.
- Record every user-facing change under `## [Unreleased]` in `CHANGELOG.md` (`Added`, `Changed`, `Fixed`, `Removed`).
- When a track completes and is archived, move `[Unreleased]` changes under a semantic version release header (`## [x.y.z] - YYYY-MM-DD`) and update `dj/tracks.md`.
