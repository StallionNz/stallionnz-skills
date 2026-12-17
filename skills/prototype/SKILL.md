---
name: prototype
description: Build a small throwaway program to answer one design question. Use when the user wants to test a state model, logic or UI direction before building it properly.
license: MIT
---

# Prototype

Build a small throwaway program to answer one question, such as "does this state model feel right?" or "what should this screen look like?".

## Steps

1. Write down the one question the prototype must answer and what you will learn.
2. Keep it small and separate from production code. Do not polish it or add tests that make it look permanent.
3. Build the shortest version that gives a real answer. Use fake data where it helps.
4. Run or view it with the user. Record what it showed and any surprises.
5. Keep it as a source you can point to, for example on a `prototype/<name>` branch, and link it from the follow-up work.
6. Hand the answer back to the main work. Write a short handoff note: the question, what you tried, what you learned and what is still unknown. The learning goes into the real code; the prototype stays throwaway.

## Rules

- One prototype answers one question.
- Do not silently merge prototype code into production.
- Tell the user where the prototype lives and what it does not prove.

## More detail

- [LOGIC.md](LOGIC.md) covers logic and state prototypes.
- [UI.md](UI.md) covers interface prototypes.
