---
name: python-testing-patterns
description: Write and organise Python tests with pytest, fixtures, mocks and TDD. Use when writing Python tests, setting up a test suite or improving test quality.
license: MIT
---

# Python testing

## Good tests

- Test behaviour through public interfaces. Do not test private helpers or internal calls.
- Keep each test independent. No shared state between tests.
- Use exact expected values from an independent source, not values computed the same way as the code.
- Use one clear behaviour per test. Name it `test_<thing>_<case>_<result>`.
- Arrange, act, assert in that order.

## pytest patterns

- Use fixtures in `conftest.py` for shared setup. Keep fixtures small and independent.
- Use `tmp_path` for temporary files.
- Use `monkeypatch` for environment variables and simple patches.
- Mock only outside services you cannot run. Do not mock the thing you are testing.
- Use `@pytest.mark.parametrize` for repeated cases.
- Use markers for slow or integration tests, for example:
  ```python
  import os
  import pytest

  @pytest.mark.skipif(os.name == "nt", reason="Unix only test")
  def test_unix_specific():
      pass
  ```
  Register custom markers under `[tool.pytest.ini_options]` in `pyproject.toml` to avoid warnings.
- Use `pytest.raises` with a clear message check for errors.
- For retries, test success after temporary failures, giving up after the retry limit, and no retry on permanent errors.

## Coverage

Run `pytest --cov=myapp --cov-report=term-missing`. Focus on risky and important paths, not just a high number.

## TDD

Write one failing test first, then the smallest code to pass it. See the `tdd` skill. For deeper patterns, read `references/details.md` and `references/advanced-patterns.md`.
