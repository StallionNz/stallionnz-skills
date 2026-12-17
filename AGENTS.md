# AGENTS.md

How to work in this repository. Read this before you add, move, rename, refresh or remove a
skill — the index is what keeps 53 skills navigable instead of a wall of folders.

## What this is

A curated collection of [Agent Skills](https://skills.sh): one folder per skill, each a
`SKILL.md` holding YAML frontmatter (`name`, `description`) and then the instructions,
sometimes with `scripts/`, `references/` and `assets/` beside it. 53 skills in 9 categories.

There is no build and no runtime here. The artifacts are Markdown files plus
standard-library Python helper scripts, and the checks below are all there is to run
(`make check` runs them all). All skills are maintained in-house by StallionNz under the MIT licence (© 2026
StallionNz). `LICENCES.md` records the licence and `PROVENANCE.md`/`provenance.json`
record the in-house source. Root tooling and docs use the same MIT licence.

## Navigate it in three steps

1. **`README.md`** — every skill with a one-line purpose, grouped by category. Start here
   when you know the job but not the skill name.
2. **`categories/<category>.md`** — one domain: what the group is for, an install line
   scoped to those skills, and each skill's trigger. `categories/README.md` is the map of
   all 9 groups.
3. **`skills/<name>/SKILL.md`** — the skill itself. Read the one you picked.

Rules of thumb:

- Know the name? Go straight to `skills/<name>/SKILL.md`. The folder name is the id, and
  it is what `--skill <name>` and every link here use.
- Know the job but not the name? `README.md`, then the closest category page, then the
  trigger column.
- Never bulk-load `skills/`. A skill is instructions for one specific situation; reading
  unrelated ones spends the context the matched one needs.
- Prefer the most specific skill. Several overlap on purpose (`grilling`, `grill-me`,
  `grill-with-docs` are the same interview with different side effects) — pick by the
  difference, not by the shared name.

## Contract for a skill folder

- `skills/<name>/SKILL.md` — required, and the only place a skill may live. The CLI
  discovers at most three levels under `skills/`, and a folder without a `SKILL.md` is not a
  skill: it will not be listed.
- Frontmatter starts on line 1 with `---`, then `name:` and `description:`, then `---`.
  The description is the trigger: one line, no newlines, written so an agent knows when to
  load it, and must include an explicit `Use when` / `Use whenever` / `Use for` clause
  (max 1024 characters).
- The folder name and frontmatter `name` are the same kebab-case id. Never rename a
  folder without updating the README, links, evals and licence records.
- Extra files belong inside the skill's own folder, never beside it.
- `skills/<name>/README.md` — a plain-English summary for humans: what the skill does,
  when to load it, the install line, and what else is in the folder. It is orientation
  only and never replaces `SKILL.md`; keep it in step when a skill's purpose or files change.
- Write all skill prose in plain English: short sentences, clear steps and no jargon.
  Keep commands, file names, flags and safety rules exact. Every skill folder ships the
  same StallionNz MIT `LICENSE`.
- `LICENCES.md` at the root records the MIT licence for every skill. Update its table
  whenever a skill arrives or leaves; use the same StallionNz MIT licence file.
- Every skill also has `evals/evals.json` (curated or baseline; see `docs/EVALS.md`),
  with at least one positive and one near-miss eval, a `README.md` with
  licence/source/backlinks, and an entry in `provenance.json`.
- Local modification record: `provenance.json` (machine-readable) and `PROVENANCE.md`. Keep
  the per-skill README's "Local changes" line in step.

## Add a skill

1. Create the folder as `skills/<name>/` with the StallionNz MIT `LICENSE`.
2. Add one row to the right `###` table in `README.md` —
   `` | `<name>` | <one-line purpose> | `` — and bump that category's count in the
   heading above the table.
3. Update the total in the README intro ("53 skills") and in `categories/README.md`.
4. Write `skills/<name>/README.md`: what it does, when to load it, the install line, and
   the folder contents.
5. If it starts a new category, add its intro to `INTROS` in `tools/build_index.py`.
6. Add the MIT licence file, `LICENCES.md` row, `provenance.json` entry and `evals/evals.json`.
7. Regenerate and check: `python tools/build_index.py` then `make check`.

Or scaffold steps 1–4 and 7 with `python tools/new_skill.py <name> --category <Category> --purpose "..." --trigger "Use when ..."`, then fill in the real procedure.

## Move, rename or remove a skill

- Renaming a folder is a breaking change for anyone who installed it by name. Leave the
  folder name alone unless the rename is the point.
- Move or rename: update the README row (same table, counts unchanged), regenerate, and say
  what moved in the commit message.
- Remove: delete the folder, drop the README row, decrement the section heading and the
  intro total, regenerate.

## Keep the index true

`categories/` is generated from `README.md` plus each skill's frontmatter — never hand-edit
it. Before committing anything that touches `skills/`, `README.md` or `categories/`:

```bash
python tools/build_index.py --check --strict   # categories + catalog in sync, strict contract
python tools/build_index.py                    # regenerate categories/ and catalog.json
python tools/validate.py                       # structure, READMEs, licences, evals, links, syntax
python tools/check_plain_english.py            # plain-English wording and sentence length
python tools/check_links.py                    # relative Markdown links resolve
python tools/check_skill_files.py              # support files are named in SKILL.md
python tools/check_triggers.py                 # near-miss prompts route to the named skill
python tools/check_rules.py                    # shared rules keep one wording and cite IDs
python tools/check_docs.py                     # living docs: stale phrases, links, required phrases
python tools/run_evals.py                      # eval specs + deterministic fixture/script checks
python -m unittest discover -s tests           # tool and script tests
npx skills add StallionNz/stallionnz-skills --list   # discovery (needs npm/network)
make check                                     # all offline checks in one command
```

`--check` exits 1 and names the stale page or catalog; regenerate instead of editing around
it. The build also fails loudly on a README row with no folder, a folder with no README row,
a duplicate row, a stale category page, a missing per-skill README or licence file, a
description without a trigger clause in `--strict`, or a category whose heading count
disagrees with its rows. `--strict` does not truncate triggers; the full trigger appears on
the category page.

## DJ workspace

Track plans and DJ workspace docs live in `dj/`. Read [`dj/tool_use_rules.md`](dj/tool_use_rules.md) for tool safety rules, and [`dj/tracks.md`](dj/tracks.md) for the active and archived track list.

## House style

- British spellings: `organise`, `prioritised`, `optimisation`, `licences`.
- Plain English in skills: keep sentences under 25 words in instructions, references and script comments/docstrings, and avoid jargon. Run `python tools/check_plain_english.py`. Long sentences fail in `SKILL.md` and warn in supporting files.
- Shared rules live in `rules/guardrails.md`: one ID, one sentence, one `rule:<id>` citation per use. A skill that states a rule cites its ID on the same line. Run `python tools/check_rules.py` after changing rule text.
- Living-doc claims live in `tools/docs_check.json`: stale phrases and required sentences checked by `python tools/check_docs.py`.
- Table rows: one line, sentence case, ending in a full stop.
- Category intros say what the group is for and when to start there — not what each skill
  does; the table below already does that.
- Prose about the repo stays true to what is committed: if something was not verified on a
  device or a machine, say so rather than implying it was.
