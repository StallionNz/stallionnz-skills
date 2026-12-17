---
name: python-performance-optimization
description: Profile and speed up Python code with cProfile and memory tools. Use when the user says Python code is slow or wants performance improvements.
license: MIT
---

# Python performance

Measure first. Do not guess where time goes.

## Steps

1. Write down the current speed or resource use. Run a repeatable benchmark or the slow command. Run each timing at least three times and report the median or the best run.
2. Profile:
   - CPU: `python -m cProfile -s cumtime script.py` or `cProfile` in code.
   - Memory: `tracemalloc` or a memory profiler. Call `tracemalloc.start()` before the work and compare two snapshots.
   - For web code, time the real request path and check database queries.
3. Find the real bottleneck: one function, query, loop, copy or repeated call.
4. Change one thing. Keep the code clear.
5. Run tests to check behaviour. Run the benchmark again and compare numbers.
6. Keep the change only if it helps in a real case. Report before and after numbers.

## Common fixes

- Load or compute once instead of in a loop. Cache with clear limits.
- Use set or dict lookups instead of repeated list scans.
- Move repeated work out of inner loops. Batch database calls.
- Use generators for large data when you do not need the full list.
- Use the right data types and built-ins before reaching for external libraries.
- For async code, do not block the event loop. Run blocking work in a thread or process pool.
- Parallelise only when work is CPU-heavy and independent. Beware process start-up cost.

## Rules

- No optimisation without a measurement.
- Do not add complexity for a tiny gain.
- Check memory as well as speed.
- Read `references/details.md` and `references/advanced-patterns.md` for more patterns.
