# Deprecations and renames

Old skill ids are never reused for a different skill. If you installed by
`--skill <name>`, move to the replacement id.

| Old id | New id or replacement | Date | Notes |
| --- | --- | --- | --- |
| Former author-named router id | `ask-stallionnz` | 2026-12-15 | Renamed and rewritten as a router for all 53 skills. |
| Former author-named setup id | `setup-stallionnz-skills` | 2026-12-15 | Renamed skill id, folder and title. |
| Category "Review, audit and debugging" | Category "Review, testing and debugging" | 2026-12-15 | Page renamed to `categories/review-testing-and-debugging.md`; `tdd` now fits the name. |

All skills now use the StallionNz MIT licence file (`LICENSE` and `LICENCES.md`).

To deprecate or remove a skill:

1. Add a row above with the date and the replacement, or write "removed - no replacement".
2. Note it in `CHANGELOG.md`.
3. Do not reuse the old folder or id.
