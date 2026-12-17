---
name: python-project-structure
description: Organise Python projects: folder layout, module boundaries, public API and directory structure. Use when setting up a new Python project or cleaning up module layout.
license: MIT
---

# Python project structure

## A simple layout

```
project/
  pyproject.toml
  README.md
  src/
    my_package/
      __init__.py
      core.py
      cli.py
  tests/
    test_core.py
```

- Use one top-level package under `src/` for installable projects. For small scripts, a flat folder is fine.
- Keep one job per module. Group related code in packages. Avoid huge modules with many unrelated helpers.
- Keep `core` or domain code separate from infrastructure: web handlers, database code, files and external calls belong at the edge.
- Expose a small public API in `__init__.py` using `__all__`, for example `__all__ = ["App", "run"]`.
- Keep helper modules private with a leading underscore.
- Keep dependency direction one way: handlers and adapters call core code. Core code does not import the web framework or database driver.
- Put shared settings in one config module. Use env vars for secrets.
- Keep tests in `tests/` and mirror package layout. Add `conftest.py` for shared fixtures.
- Put build and tool config in `pyproject.toml`.

## Check before changing layout

- Check existing imports and public names. Keep old imports working when you can.
- Do not mix a big rename with a logic change.
- Run tests and type checks after the move.

## Rules

- Prefer a few clear modules over many tiny files.
- Keep names short and plain.
- Document the public interface.
