# Technology Stack

## Programming Language & Runtime

- Markdown with YAML frontmatter for skills and docs.
- Python 3 (standard library only) for tools, tests and some skill scripts.
- Bash for a few skill helper scripts.

## Core Frameworks & Libraries

- None. The repo uses the Agent Skills format (`SKILL.md` folders).
- No third-party Python packages in the repo.

## Testing Framework & Tooling

- `python -m unittest discover -s tests` runs the tool and script tests.
- `python tools/run_evals.py` validates eval specs and deterministic fixtures.
- `make check` runs all offline checks in one command.
- GitHub Actions runs the same checks on push and pull request.

## Storage & Persistence

- Git-tracked files only: Markdown, JSON (`catalog.json`, `provenance.json`, `evals/evals.json`) and Python scripts.
- Generated files (`categories/`, `catalog.json`, `docs/HEALTH.md`) are committed with their source changes.

## Build, Packaging & System Integration

- No build or package step. `Makefile` targets (`check`, `index`, `validate`, `plain`, `links`, `files`, `triggers`, `rules`, `evals`, `search`, `test`) wrap the Python tools.
- CI: `.github/workflows/check.yml`.
- Cross-platform: Linux CI; Windows with Git Bash (the shell check in `validate.py` warns and skips when `bash -n` is unavailable).
