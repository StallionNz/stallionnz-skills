---
name: python-error-handling
description: Handle Python errors well: validate input, use clear exception types, and handle partial batch failures. Use when designing validation, exception rules or APIs that handle errors well.
license: MIT
---

# Python error handling

## Rules

1. **Validate early.** Check inputs at the edge before doing work. Check needed values, types and ranges. Report all input errors together when you can.
2. **Use the right exception.** Use built-in types such as `ValueError`, `TypeError`, `KeyError`, `TimeoutError` and `FileNotFoundError`. Create a small custom error class only when callers need to catch it specially.
3. **Give context.** Error messages should say what failed, the bad value, and how to fix it. Do not raise a bare `Exception`.
4. **Keep the cause.** Use `raise NewError("...") from err` so the full stack remains.
5. **Parse at the boundary.** Turn strings and external data into typed values or enums early, then pass the typed value on.
6. **Handle batches in parts.** In a loop over many items, collect successes and failures. Do not stop the whole batch for one bad row. Return or log a clear report of failed items.
7. **Do not hide errors.** Do not catch and ignore. If you must translate an error, log useful ids and counts.
8. **Test error paths.** Write tests for bad input, missing files and partial failures.

## Patterns

- For structured API input, use a model library if the project already has one (for example Pydantic). Import its `ValidationError` when catching errors.
- For retries, retry only temporary failures. Stop on permanent errors. Limit retries and add backoff.
- For cleanup, use `try/finally` or context managers.
- For a batch, return a clear shape such as `{"ok": [...], "failed": [{"item": item, "error": message}]}`.

## Detailed examples

More worked examples are in `references/details.md`.
