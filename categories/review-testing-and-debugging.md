# Review, testing and debugging

Check work before it ships and work out why something is broken: two-axis reviews, whole-repo audits, prioritised improvement and architecture reports, and diagnosis and testing discipline before any fix is proposed.

9 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill code-review --skill universal-audit-review --skill project-xray-deep-scan-triscale-audit --skill improvement-advisor --skill improve-codebase-architecture --skill codebase-design --skill diagnosing-bugs --skill systematic-debugging --skill tdd
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`code-review`](../skills/code-review/SKILL.md) | Review changes since a fixed point on two axes — Standards (repo conventions) and Spec (matches the originating issue) — in parallel sub-agents, reported side by side. | Use when the user wants a branch, PR or working change reviewed. |
| 2 | [`universal-audit-review`](../skills/universal-audit-review/SKILL.md) | Evidence-backed, severity-ranked findings with an explicit coverage statement for a diff, branch, repo, security boundary, spec, API, migration, performance path or UI. Merges OWASP secure-code review, Google eng-practices and OpenSSF Scorecard practice. | Use when asked to review, audit, check or run a pre-ship gate. |
| 3 | [`project-xray-deep-scan-triscale-audit`](../skills/project-xray-deep-scan-triscale-audit/SKILL.md) | Whole-project audit at three scales — macro tree, micro file, pico character — then critiqued three times into a DJ-ready `SCAN_REPORT_<PROJECT>_<YYYYMMDD>.md`. | Use when the user wants a whole-project scan, deep review or list of what to fix and build next. |
| 4 | [`improvement-advisor`](../skills/improvement-advisor/SKILL.md) | Prioritised, evidence-backed recommendations: fixes to existing code, features worth building, features that have outgrown their design. | Use when the user asks what to improve, add, rewrite or make better, even without using those words. |
| 5 | [`improve-codebase-architecture`](../skills/improve-codebase-architecture/SKILL.md) | Scan for deepening opportunities, present them as a visual HTML report, then grill through the one I pick. | Use when you want to find architecture improvements in a codebase. |
| 6 | [`codebase-design`](../skills/codebase-design/SKILL.md) | Vocabulary for designing deep modules: interfaces, seams, testability, AI-navigability. | Use when designing or reshaping module boundaries and interfaces. |
| 7 | [`diagnosing-bugs`](../skills/diagnosing-bugs/SKILL.md) | Diagnosis loop for hard bugs and performance regressions. | Use when the user reports something broken, failing, flaky or slow. |
| 8 | [`systematic-debugging`](../skills/systematic-debugging/SKILL.md) | Discipline to follow before proposing any fix for a bug, test failure or unexpected behaviour. | Use whenever something is broken and you are about to suggest a fix. |
| 9 | [`tdd`](../skills/tdd/SKILL.md) | Test-driven development — build features and fix bugs test-first, red-green-refactor, integration tests. | Use when the user asks for TDD, a failing test first, or integration tests. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder. See [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md) for related-skill disambiguation.
