# Review, audit and debugging

Check work before it ships and work out why something is broken: two-axis reviews, whole-repo audits, prioritised improvement and architecture reports, and diagnosis before any fix is proposed.

11 skills. [Back to the index](README.md) · [All skills](../README.md)

```bash
npx skills add StallionNz/stallionnz-skills --skill code-review --skill universal-audit-review --skill project-xray-deep-scan-triscale-audit --skill improvement-advisor --skill improve-codebase-architecture --skill codebase-design --skill diagnosing-bugs --skill systematic-debugging --skill tdd --skill web-design-guidelines --skill verification-quality
```

| # | Skill | What it's for | Load it when |
| --- | --- | --- | --- |
| 1 | [`code-review`](../skills/code-review/SKILL.md) | Review changes since a fixed point on two axes — Standards (repo conventions) and Spec (matches the originating issue) — in parallel sub-agents, reported side by side. | Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to "review since X". |
| 2 | [`universal-audit-review`](../skills/universal-audit-review/SKILL.md) | Evidence-backed, severity-ranked findings with an explicit coverage statement for a diff, branch, repo, security boundary, spec, API, migration, performance path or UI. Merges OWASP secure-code review, Google eng-practices and OpenSSF Scorecard practice. | Use when asked to review a PR, commit or WIP change, audit a codebase, check security or trust boundaries, verify a spec, review performance or UI, run a pre-ship gate, or produce an audit … |
| 3 | [`project-xray-deep-scan-triscale-audit`](../skills/project-xray-deep-scan-triscale-audit/SKILL.md) | Whole-project audit at three scales — macro tree, micro file, pico character — then critiqued three times into a Conductor-ready `SCAN_REPORT.md`. | Run a comprehensive multi-scale audit of a whole project — macro scan of the tree, micro scan of every file, pico scan of every character, symbol and number — then critique it three times … |
| 4 | [`improvement-advisor`](../skills/improvement-advisor/SKILL.md) | Prioritized, evidence-backed recommendations: fixes to existing code, features worth building, features that have outgrown their design. | Turn a codebase, module, or feature into prioritized, evidence-backed recommendations — improvements to existing code, new features worth building, and proposals to reimplement an existing … |
| 5 | [`improve-codebase-architecture`](../skills/improve-codebase-architecture/SKILL.md) | Scan for deepening opportunities, present them as a visual HTML report, then grill through the one I pick. | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick. |
| 6 | [`codebase-design`](../skills/codebase-design/SKILL.md) | Vocabulary for designing deep modules: interfaces, seams, testability, AI-navigability. | Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill … |
| 7 | [`diagnosing-bugs`](../skills/diagnosing-bugs/SKILL.md) | Diagnosis loop for hard bugs and performance regressions. | Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow. |
| 8 | [`systematic-debugging`](../skills/systematic-debugging/SKILL.md) | Discipline to follow before proposing any fix for a bug, test failure or unexpected behaviour. | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| 9 | [`tdd`](../skills/tdd/SKILL.md) | Test-driven development — build features and fix bugs test-first, red-green-refactor, integration tests. | Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests. |
| 10 | [`web-design-guidelines`](../skills/web-design-guidelines/SKILL.md) | Review UI code against the Web Interface Guidelines: accessibility, UX, best practice. | Use when asked to "review my UI", "check accessibility", "audit design", "review UX", or "check my site against best practices". |
| 11 | [`verification-quality`](../skills/verification-quality/SKILL.md) | Truth scoring, code-quality verification and automatic rollback at a 0.95 accuracy threshold (claude-flow). | \| Comprehensive truth scoring, code quality verification, and automatic rollback system with 0.95 accuracy threshold for ensuring high-quality agent outputs and codebase reliability. |

Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. Read the one you pick, not the whole folder.
