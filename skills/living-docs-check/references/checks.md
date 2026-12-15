# Checks and how to test them

Each check answers one question. If you cannot state the question, the check is noise.

| Check | Question it answers | Config |
|---|---|---|
| Status vocabulary | Are markers inside the agreed vocabulary? | `status` |
| Index claims | Does the README advertise something the matrix says is not shipped? | `readme_claims` |
| Parity | Do two documents agree on a feature's state? | `parity` |
| Milestones | Is a milestone marked done while its rows are open? | `plan_done` |
| Next list | Is a "next step" already shipped, or an open roadmap step missing from Next? | `plan_next`, `roadmap` |
| Versions | Do version/AGP/JDK/SDK claims match the build files and catalog? | `build` |
| App metadata | Do versionCode/versionName/minSdk claims match? | `build` |
| Release aliases | Is "Android 8.0" really API 26, in every phrasing? | `android` |
| Dependencies | Does documented prose match declared coordinates? | `dependency_claims` |
| Tests | Does the documented count and class list match `src/test`? | `tests` |
| Links | Do relative Markdown links resolve? | always |
| Sections | Do `§N` references point at real headings? | `sections` |
| Class names | Do documented classes still exist? | `classes` |
| Stale phrases | Has an retired claim crept back? | `stale` |
| Needed phrases | Are the promise/maintenance sentences still there? | `required_phrases` |

## Test a rule by breaking it

A rule that has never failed is unverified. For each new table row or pattern:

1. Note the green baseline (`python tools/check_docs.py`).
2. Introduce exactly the drift the rule targets — change one number, flip one marker,
   rename one class in the docs.
3. Run again. Confirm exit status 1 **and** a message naming the file, the line, and the
   conflicting truth ("says Gradle 8.9, build files have 8.10"). A bare "failed" is not
   enough; the message is the product.
4. Restore the doc. Confirm green again.

`evals/fixtures/drift/` is a self-contained fixture with exactly two planted drifts:

```sh
python .agents/skills/living-docs-check/scripts/check_docs.py \
  --config .agents/skills/living-docs-check/evals/fixtures/drift/docs_check.json \
  --root   .agents/skills/living-docs-check/evals/fixtures/drift
```

Expected: exit 1, two problems — `README.md` claims Gradle 8.9 while the wrapper is 8.10,
and `BACKLOG.md` calls API 26 "Pie". Copy it to a scratch directory when experimenting so
the checked-in fixture keeps its two known failures.

## Keeping the checker usable

- **One message per problem, with the truth in it.** `says minSdk Android Pie for API 26,
  but API 26 is Android 8.0 (oreo)` tells you the fix. `release check failed` does not.
- **Prefer tables over inference** for anything semantic. Guessing from patterns in "this
  sentence claims this feature" produces false positives, and a config with false
  positives gets bypassed with `--no-verify` forever.
- **Exempt frozen material explicitly.** Historic docs, archived release notes and
  reference trees are not claims about the current tree; skip them by line pattern.
- **Assert counts, not vibes.** "no test count to verify" and "no versionCode claim to
  verify" are intentional: they fail when docs stop stating something worth checking, so
  the checker cannot silently degrade into checking nothing.
- **Grow the config with the repo.** When a drift sneaks through, add the table row that
  would have caught it, then break it once to prove the row works.
