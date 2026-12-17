# Smoke test

Run these on a fresh clone to verify the collection end-to-end offline.

```bash
# 1. Generated index and catalog are in sync, strict contract checks pass
python tools/build_index.py --check --strict
python tools/validate.py
python tools/check_plain_english.py
python tools/check_links.py
python tools/check_skill_files.py
python tools/check_triggers.py
python tools/check_rules.py
python tools/check_docs.py

# 2. Eval specs validate, deterministic script checks pass, and tests pass
python tools/run_evals.py
python tools/run_evals.py --list
python -m unittest discover -s tests -v

# 3. Spot-check a deterministic skill fixture (must exit 1 with 2 problems)
python skills/living-docs-check/scripts/check_docs.py \
  --root skills/living-docs-check/evals/fixtures/drift \
  --config skills/living-docs-check/evals/fixtures/drift/docs_check.json

# 4. DJ setup in a throwaway directory writes dj/ + CHANGELOG.md and verifies
TMP="$(mktemp -d)"
python skills/dj-setup/scripts/init_dj.py --project-dir "$TMP"
python skills/dj-setup/scripts/verify_dj.py --project-dir "$TMP"
rm -rf "$TMP"

# 5. Skill validator accepts all 53 folders
for d in skills/*/; do python skills/skill-creator/scripts/quick_validate.py "$d" >/dev/null || echo "FAIL $d"; done

# 6. Discovery (requires npm/network; not checked offline)
npx skills add StallionNz/stallionnz-skills --list
```

Expected: steps 1–5 exit cleanly (the fixture command in step 3 exits 1 by design
because it has two planted problems). Step 6 is the only network-dependent check.

## What is not covered

Agent-in-the-loop evals (whether models actually follow each skill and trigger
it correctly) need a harness/model and are not run by `run_evals.py`. The 53
`evals/evals.json` files (136 eval items: 83 positive and 53 near-miss, all curated)
are the inputs for those runs (see `docs/EVALS.md`).
