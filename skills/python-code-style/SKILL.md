---
name: python-code-style
description: Follow Python style, naming, typing, linting, formatting and docstring standards. Use when writing or reviewing Python code, configuring linters or setting docstring rules.
license: MIT
---

# Python code style

Use the project's existing rules first. When there are none, use the simple defaults below.

## Defaults

- Follow PEP 8. Use 4 spaces, clear names, and lines of reasonable length. Target Python 3.10 or newer unless the project says otherwise.
- Name things by role: `snake_case` for functions and variables, `PascalCase` for classes, `UPPER_CASE` for constants.
- Add type hints on public functions and data models.
- Write short docstrings for public modules, classes and functions. Say what it does, its inputs and outputs, and any errors it raises. Do not repeat the signature in prose.
- Keep functions small and focused. Prefer early returns over deep nesting.
- Use pathlib for paths, f-strings for formatting, and context managers for files and locks.
- Avoid mutable default arguments, wildcard imports and bare `except`.
- Put imports at the top in groups: standard library, third-party, local.

## Tooling

- Use a formatter and linter the repo already has. If none, suggest `ruff` (lint and format) and `mypy` or `pyright` for types.
- Add the config to `pyproject.toml` and keep rules in one place. A starting point:
  ```toml
  [tool.ruff]
  line-length = 100
  ```
- Do not hand-fix many style issues a formatter can fix. Run the tool.
- Mention commands in the report, for example `ruff check .`, `ruff format --check .`, `mypy .`.

## Reviews

- Point to the exact file and line.
- Separate real defects from taste.
- Respect existing code style in older files unless the user asks for a full cleanup.
