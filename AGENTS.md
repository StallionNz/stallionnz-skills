# AGENTS.md

How to work in this repository. Read this before you add, move, rename, refresh or remove a
skill — the index is what keeps 53 skills navigable instead of a wall of folders.

## What this is

A curated collection of [Agent Skills](https://skills.sh): one folder per skill, each a
`SKILL.md` holding YAML frontmatter (`name`, `description`) and then the instructions,
sometimes with `scripts/`, `references/` and `assets/` beside it. 53 skills in 9 categories.

There is no build, no runtime and no test suite here. The artifacts are Markdown files, and
the checks below are all there is to run. Most skills come from public packs and keep their
attribution and a licence only where the pack shipped one — `LICENCES.md` records which is
which. `living-docs-check` and the `dj-*` track skills are written in-house.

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
  load it.
- The folder name is the addressable id: kebab-case. A vendored pack may set frontmatter
  `name` to a display name (`"Python Code Style"` in a folder named `python-code-style`),
  which does not have to match the folder. That is expected — leave it alone, and never
  rename the folder to match it, because that breaks `--skill` ids and every link here.
- Extra files belong inside the skill's own folder, never beside it.
- `skills/<name>/README.md` — a plain-English summary for humans: what the skill does,
  when to load it, the install line, and what else is in the folder. It is orientation
  only and never replaces `SKILL.md`; keep it in step when a skill's purpose or files change.
- Do not edit a vendored skill's prose or frontmatter to fit local style, and do not
  relicense it. Skills are stored exactly as installed, licence included.
- `LICENCES.md` at the root records, folder by folder, which skills ship a licence document,
  which declare one in frontmatter, and which have none. Update its table whenever a skill
  arrives or leaves; never write licence text a pack did not ship.

## Add a skill

1. Copy the folder in as `skills/<name>/`, licence and attribution intact.
2. Add one row to the right `###` table in `README.md` —
   `` | `<name>` | <one-line purpose> | `` — and bump that category's count in the
   heading above the table.
3. Update the total in the README intro ("53 skills") and in `categories/README.md`.
4. Write `skills/<name>/README.md`: what it does, when to load it, the install line, and
   the folder contents.
5. If it starts a new category, add its intro to `INTROS` in `tools/build_index.py`.
6. Regenerate and check: `python tools/build_index.py`.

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
python tools/build_index.py --check   # categories are in sync (exit 0)
python tools/build_index.py           # regenerate, prints "N skills across M categories"
npx skills add StallionNz/stallionnz-skills --list   # discovery still finds every skill
```

`--check` exits 1 and names the stale page; regenerate instead of editing around it. The
build also fails loudly on a README row with no folder, a folder with no README row, a
duplicate row, or a category whose heading count disagrees with its rows.

## House style

- British spellings: `organise`, `prioritised`, `optimisation`, `licences`.
- Table rows: one line, sentence case, ending in a full stop.
- Category intros say what the group is for and when to start there — not what each skill
  does; the table below already does that.
- Prose about the repo stays true to what is committed: if something was not verified on a
  device or a machine, say so rather than implying it was.
