---
name: migrate-to-shoehorn
description: Replace `as` type casts in tests with `@total-typescript/shoehorn` partial test data. Use when the user mentions shoehorn or wants to remove `as` casts from tests.
license: MIT
---

# Migrate tests to shoehorn

Replace unsafe `as` casts in test data with `@total-typescript/shoehorn` helpers.

## Steps

1. Find `as` casts in test files. Check whether the package is installed. If not, install `@total-typescript/shoehorn` as a dev dependency.
2. Replace full typed objects with `partial(...)` for only the fields the test needs. Use `overrides(...)` when you need to merge changes into a base object. Check the package docs for the exact helper names in the installed version.
3. Keep the test's intent and assertions the same.
4. Do not change production types just to please tests.
5. Run type checks and tests. Report the result.

## Rules

- Only change test code unless the user asks for more.
- Do not hide real type errors with casts or `any`.
- Show a before and after for one example so the user can review the pattern.
