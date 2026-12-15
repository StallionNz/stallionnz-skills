---
name: diagnosing-bugs
description: Diagnose hard bugs and slow code with a tight reproduction loop. Use when the user reports something broken, failing, flaky or slow.
---

# Diagnose bugs

Use this for hard bugs, flaky failures and performance regressions. Do not guess a fix. First get a fast, reliable way to see the failure.

## Steps

1. **Build a tight feedback loop.** Find one command, test or script that fails because of this bug. It should be fast and repeatable. Try unit tests, a small script, saved input replay, an HTTP harness or stress loops. If you cannot build one, stop and ask for access or details.
2. **Reproduce and record.** Run the loop. Capture the exact error, input and output. Redact secrets with `<REDACTED>` before showing anything.
3. **Narrow the cause.** Use git history, `git bisect`, logging or small experiments. Test one idea at a time. Check how the faulty data reaches the bad line and whether callers already handle it.
4. **Fix the cause, not the symptom.** Use **`tdd`** to write a failing regression test at the right seam. Make one small fix. Run the targeted test, related tests and the original loop.
5. **Clean up.** Remove debug logs and temporary scripts. Remove secrets from output.
6. **Explain.** Say what caused the bug, why the fix works, and what you ran. If a design problem caused it, suggest **`improve-codebase-architecture`** after the fix.

## Guardrails

- No fix before a reliable reproduction and evidence.
- If three fixes fail, stop and question the design instead of trying a fourth.
- Never paste secrets, tokens or private data.
- Use **`systematic-debugging`** when you want a strict step-by-step checklist.
