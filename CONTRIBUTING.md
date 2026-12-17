# Contributing

Thanks for improving the collection. The rules in [`AGENTS.md`](AGENTS.md) are
the contract; this page is the quick version for contributors.

## Before you open a PR

```bash
python tools/build_index.py --check --strict
python tools/validate.py
python tools/check_plain_english.py
python tools/check_links.py
python tools/check_skill_files.py
python tools/check_triggers.py
python tools/check_rules.py
python tools/check_docs.py
python tools/run_evals.py
python -m unittest discover -s tests
```

Or `make check`, which runs all of these checks (and regenerates the index first).

## Adding a skill

1. Scaffold the folder and README row:
   ```bash
   python tools/new_skill.py my-skill --category python \
     --purpose "One-line purpose." \
     --trigger "Use when the user wants ..."
   ```
2. Replace the template `SKILL.md` with the real procedure, and add
   `evals/evals.json` cases with realistic prompts.
3. Add the StallionNz MIT `LICENSE` file, update `LICENCES.md`, and add an entry to
   `provenance.json` (source: in-house, licence: MIT).
4. Fill in `skills/<name>/README.md` using
   [`templates/SKILL_README_TEMPLATE.md`](templates/SKILL_README_TEMPLATE.md).
5. Write skill prose in plain English and update `CHANGELOG.md` for notable changes.

## Pull request checklist

- [ ] `make check` passes
- [ ] Frontmatter has `name`, a single-line `description` ≤ 1024 chars, and an explicit "Use when/whenever/for" trigger
- [ ] Every skill has `README.md`, `evals/evals.json`, and a licence file matching `LICENCES.md`
- [ ] New or changed relative links resolve
- [ ] Every skill has the StallionNz MIT licence file
- [ ] Commits use clear messages; generated files (`categories/`, `catalog.json`) are committed alongside source changes
