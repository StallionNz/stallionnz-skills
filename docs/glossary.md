# Glossary

Terms used across this repository.

- **Skill** — a folder `skills/<name>/` with a `SKILL.md` (YAML frontmatter plus instructions) and optional `scripts/`, `references/`, `assets/`, `evals/`.
- **Trigger** — the "Use when / whenever / for" clause in a skill's `description` that tells an agent when to load it.
- **In-house** — written and maintained for StallionNz, licensed MIT © StallionNz.
- **Plain English** — short sentences and simple words, kept in every skill.
- **Category** — one of the 9 groups in the root README / `categories/`.
- **Index** — generated `categories/*.md` pages and `catalog.json`; never hand-edit.
- **Eval** — a prompt + expected output + expectations in `skills/<name>/evals/evals.json`.
- **Disable-model-invocation** — frontmatter flag meaning the skill is invoked explicitly, not auto-selected; `agents/openai.yaml` mirrors it with `allow_implicit_invocation: false`.
- **DJ** — the spec-driven development framework in `dj-*` skills (`dj/` directory, tracks, spec, plan, metadata, archive).
- **Track** — a DJ unit of work under `dj/tracks/<name>_<YYYYMMDD>/` with `spec.md`, `plan.md`, `metadata.json`.
- **ADR** — Architecture Decision Record; written by `grill-with-docs` and `domain-modeling`.
- **CONTEXT.md** — a repo's domain glossary maintained by `grill-with-docs`/`domain-modeling`.
- **Tracer-bullet ticket** — a thin end-to-end ticket with explicit blocking edges (from `to-tickets`).
- **Coverage ledger** — audit term for what was read in full, skimmed or unread.
- **Baseline eval** — an auto-generated starter eval (one prompt/expected output) for a skill that lacked curated evals; see `docs/EVALS.md`.
- **Curated eval** — a hand-written eval with project-specific expectations.
