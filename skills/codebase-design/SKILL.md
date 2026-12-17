---
name: codebase-design
description: Think and talk about deep module design: small interfaces, hidden internals, clear seams and easy tests. Use when designing or reshaping module boundaries and interfaces.
license: MIT
---

# Codebase design

Use these words when designing a module:

- **Module:** a unit with an interface and hidden internals.
- **Interface:** everything a caller must know to use the module.
- **Depth:** how much useful behaviour hides behind a small interface.
- **Seam:** a place where you can swap an adapter or test the module.
- **Adapter:** code that connects the module to an outside tool or service.
- **Use:** how much callers get from a small interface.
- **Locality:** keeping related knowledge and decisions in one place.

## How to design

1. State the job of the module in one sentence.
2. List what callers need. Keep the interface small. Hide data shapes, storage details and helper steps.
3. Apply the deletion test. If deleting the module makes callers simpler, it was not deep enough.
4. Pick a clean seam. Test at the interface, not through private details.
5. Count real adapters. One adapter is a guess; two or more show a real seam.
6. Share these words in the design discussion so everyone means the same things.

## Rules

- Prefer a simple interface over many small public helpers.
- Do not leak implementation details just to make a test easier.
- Do not add an interface layer for its own sake.

## More detail

- [DEEPENING.md](DEEPENING.md) gives questions for finding deeper modules.
- [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md) shows a second design pass for the same interface.

## Example

One module can hide file parsing and return a list of records. Callers do not see the file format or the parser.
