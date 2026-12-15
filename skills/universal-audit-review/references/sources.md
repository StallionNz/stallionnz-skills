# Provenance and merge map

What this skill is made of, so a future merge or a challenge to a rule can be
traced. Local paths are relative to this machine; online sources are the
authoritative pages consulted.

## Merged in, and what each contributed

| Source | Contribution |
|---|---|
| `.agents/skills/ponytail-review/`, `ponytail-audit/` (including `ponytail-review/references/method.md`) | The shared six-axis method (correct, safe, holds under load, tested, fast, lean). The finding bar ("concrete case or delete"). Must/Should/Nice grouping. Plain-English output with a one-line verdict and `Not checked`. Grep-before-calling-unused. `shortcut:` comments are decisions. Smallest fix, prefer deleting. |
| `.agents/skills/differential-review/` | Risk classification by what the lines touch, not by size. SMALL/MEDIUM/LARGE reading strategies. Git blame on removed/weakened checks. Quantitative blast radius. Test-coverage-of-the-change. Mandatory report artifact. "rationalizations to skip" table. Honest coverage and confidence. |
| `.agents/skills/security-audit/` | Trust-boundary requirement (principal, input, control, boundary, resource, result). `confirmed` / `needs_validation` / `rejected` verdict table. Severity anchors calibrated to showed impact. Coverage ledger and prior-run handling. Independent verifier per candidate. Fingerprinting. Execution sandbox and write-isolation discipline. Anti-pattern list. No live probing. Secrets never reproduced. |
| `.agents/skills/rust-review/` | Deterministic capability probes before assigning work. Per-worker coverage gates that record `cleared` vs `skipped` with a reason. Dedupe-then-false-positive judges run sequentially. Findings indexed from disk rather than from claims. Unjudged findings must never be silently filtered out. SARIF as a machine artifact. Partial runs surfaced, never hidden behind a clean report. |
| `.agents/skills/project-xray-deep-scan-triscale-audit/` | Mechanical whole-tree sweep before judgement, with bulk directories confirmed as generated. Macro/micro/pico scale taxonomy. Three critique passes (direct, independent personas, synthesis). Needed disagreements. Citation validator before delivery. Report file in the project root with a coverage ledger. The `[improved]`/`[upgraded]`/`[new feature]`/`[UI]` tags. |
| `~/.agents/skills/code-review/SKILL.md` | Two unreconciled axes (Standards vs Spec) and the rule against declaring a single cross-axis winner. Repo standards override a generic smell baseline. Baseline smells are always labelled judgement calls. Tooling-enforced rules are out of scope. Scope-creep detection. |
| `~/.codex/skills/.system/review-agent/SKILL.md` | Defect-first, read-only reviewer stance. Only findings introduced by the reviewed change. Merge-base resolution (and upstream preference). P0–P3 priority vocabulary. "No findings." as an acceptable complete answer. |
| `~/.codex/.tmp/plugins/plugins/superpowers/skills/requesting-code-review/`, `receiving-code-review/` | Review cadence (after each unit, before merge). Hand the reviewer crafted context, never session history. Reception protocol (verify first, restate, no performative agreement, YAGNI check, fix order, test each). Pushback rules. |
| `~/.claude/skills/improvement-advisor/` | Enhance/Extend/Rework tracks. Survey-then-read discipline. The kill list for weak candidates. Impact × confidence ÷ (effort × risk) scoring. Shortlist with one cheap win. Keep and publish discards. Never cite an unread path. |
| `~/.codex/.tmp/plugins/plugins/product-design/skills/audit/SKILL.md`, `build-ios-apps/skills/swiftui-performance-audit/SKILL.md`, `anti-ui-slop` | Evidence-first UI audit (capture, then judge). Needed states. Interaction checks. Accessibility risks tied to evidence. Separate code suspicion from trace-backed evidence. State what static evidence cannot decide. |
| `~/.codex/.tmp/plugins/plugins/coderabbit/skills/coderabbit-review/SKILL.md` | External-reviewer etiquette: never present a tool's output as your own, never invent findings when the tool returns none, report the tool's failure rather than silently substituting a manual pass. |
| `~/.codex/.tmp/plugins/plugins/cloudflare/skills/web-perf/SKILL.md` | Web performance audit: Core Web Vitals (LCP, INP/TBT, CLS, FCP, Speed Index), render-blocking and dependency-chain analysis, layout shift, caching, lab vs field data. "retrieve current thresholds instead of quoting from memory". |
| `~/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-md-management/skills/claude-md-improver/SKILL.md` | Auditing project instruction files: are the commands real, do the conventions match the code, is it stale or bloated, does it duplicate tooling. Merged into `checklists.md` §Docs. |
| `~/.codex/.tmp/plugins/plugins/codex-security/skills/`. `threat-model`, `finding-discovery`, `validation`, `attack-path-analysis`, `deep-security-scan`, `security-diff-scan`, `assess-patch-risk`, `triage-finding`, `vulnerability-writeup` | The security pipeline in `security-pipeline.md`: repository threat model with recorded scope. Candidate ledger with `entrypoint`/`root_control`/`sink`/`concrete_implementation` labels. Instance preservation (enumerate concrete variants, never assert "all"). Validation ladder by strongest feasible method. Confidence from method not bug class. Counterevidence pass over scope/exposure/preconditions/impact. Separate severity calibration and policy adjustment. Explicit dispositions for every candidate. Repeated independent passes to reduce variance. Vulnerability writeups tied to traced release history. |
| `~/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-security/` | The patch-panel idea: a finding turned into a targeted patch is verified by an independent panel before it is offered. Applied only on the owner's explicit choice. In `reception.md` this becomes "verify the fix before presenting it", not an auto-fix. |

## Standards consulted

- Google, *What to look for in a code review* — design, functionality,
  complexity, tests, naming, comments, style, consistency, documentation, every
  line, context, and the "nit:" convention for non-blocking preferences.
  <https://google.github.io/eng-practices/review/reviewer/looking-for.html>
- OWASP, *Secure Code Review Cheat Sheet* — baseline vs diff review, data-flow
  tracing (source → processing → sink → boundary), abuse cases, and the
  input/authn/authz/crypto/business-logic/config checklists.
  <https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html>
- OWASP, *Secure Coding Practices Quick Reference* — allowlist validation,
  encoding, parameterized queries.
- OpenSSF Scorecard checks — pinned dependencies, branch protection, token
  permissions, dangerous workflow, code review, fuzzing, dependency update
  tooling. <https://github.com/ossf/scorecard/blob/main/docs/checks.md>
- OASIS, *Static Analysis Results Interchange Format (SARIF) v2.1.0* — the machine-readable
  interchange format for static analysis findings, natively generated by `check_citations.py`.
  <https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html>
- WCAG 2.2 AA — the accessibility quick pass in `checklists.md` §UI.
- Anthropic, *Skill authoring best practices* — name/description constraints,
  progressive disclosure, keeping `SKILL.md` under 500 lines, high freedom for
  context-dependent work.
  <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>

## Deliberately not merged

- `rust-review` beyond its mechanics: its 37 bug-class cluster manifest is
  Rust-specific. The portable parts (probe → plan → coverage gate → dedupe →
  FP judge) are in `modes.md` and `SKILL.md`; the Rust traps themselves are one
  section of `checklists.md`.
- `coderabbit-review` as a dependency: it needs an account and a CLI. Its
  etiquette is merged; the tool is not.
- The Codex Security and Claude Security *tool surfaces* — `scanId`, MCP calls,
  workbench menus, `scan-manifest.json`/`findings.json`/`coverage.json`
  contracts, deep-scan coordinators, patch panels, `request_user_input` flows.
  Only reachable mechanics were merged; the tools themselves are host-specific
  and would be dead instructions elsewhere.
- Domain-specific review skills: `model-audit-tieout` and `earnings-preview`
  (finance models), `shopify-app-store-review` (one marketplace's policy),
  `twilio-security-*` (one vendor's API), `gcs-security-assessment` (one cloud),
  `agent-browser-verify` (browser-driving harness), and the data-visualisation
  critique skill. Their subject matter belongs in a domain skill; the shared
  review bar is already here.
- `claude-security`'s front-desk menu: choosing between scan-repo, scan-diff and
  patch is exactly the mode routing in `SKILL.md` §0.
- Other swarm/CLI orchestration wrappers: their commands
  (`swarm`, PR-comment posting, session flags) are host-specific. The portable parts —
  needed checks, rollback, continuous review cadence — are in
  `modes.md` §release and `reception.md`.
- `uml-and-software-architecture-visualization` (diagram critique) and
  `playground` (interactive HTML builders): different jobs that would add
  length without improving review judgement.
- `receiving-code-review`'s tone absolutism (never say thanks) was softened to
  "no performative agreement", because the underlying point is substance over
  performance, not a ban on courtesy.
- Machine-specific paths, agent names, model names, and CLI flags from every
  source. This skill is agent-neutral: "subagent" means whatever delegation the
  host supports, and everything degrades to a deliberate second pass.
