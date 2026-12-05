# Report Format

The exact shape of the deliverable. Follow it; consistency is what makes a long report skimmable, and a reader who has to re-learn the structure on every item will stop reading.

## Where it goes

Default to **writing the report in the conversation**. Do not create a file unless the user asked for one, or the report is genuinely too long to read inline, or the project's own rules invite it.

Two reasons this matters. First, many projects explicitly forbid unsolicited documentation files — a rule like "never create documentation files unless explicitly requested" is common — and a report file left in a repo is a maintenance liability the user did not agree to. Second, the user asked for advice, not a deliverable artefact. They will act on the top item and the rest will go stale in the tree.

When a file is warranted, put it where the project keeps such things, name it after the scope, and say clearly in your reply where you wrote it.

## The template

Every bracket below is a slot to fill; the headings and their order are fixed.

```
# Improvement Report — (project or scope)

**Scope:** exactly what was examined — directories, modules, file counts
**Not examined:** what was deliberately skipped, and why
**Read:** rule files, README, changelog, and the specific source files opened

## 1. What this is, as read
Two to five sentences. What the project appears to be, how it is structured, how work
flows through it, how mature it looks. This paragraph proves you understood the code
before judging it, and it tells the user immediately whether you read the right thing.

## 2. Do these first
The shortlist. Three to five items, ordered. Score table, then one short paragraph
each — what it is, why it is first, and the cost of not doing it.

| # | Item | Track | Impact | Effort | Risk | Conf. |
|---|---|---|---|---|---|---|
| 1 | (item) | Enhance | 3 | 2 | 1 | 5 |

**1. Title** — what it is, in one sentence. Why it is first. What gets worse if
nothing is done.

## 3. Enhance — make what exists better
Recommendation blocks, ordered by priority.

## 4. Extend — what is missing
Recommendation blocks, ordered by priority. Omit the section if nothing survived.

## 5. Rework — what has outgrown its design
Recommendation blocks, ordered by priority. Omit the section if nothing survived.

## 6. Considered and rejected
What you evaluated and dropped, each with a one-line reason. Shows the user the
shape of your search and pre-empts "did you look at X?".

## 7. Worth a look, if you are in there anyway
Observations too small or too uncertain to be recommendations. Confidence 1-2 items
live here. Keep this short; it is a footnote, not a second report.

## Appendix — survey summary
Raw numbers. File counts, language mix, size distribution, test ratio, marker
counts, dependency list. Data, no interpretation.

One closing line: which item you would start with, and an offer to expand it into
an implementation plan.
```

## Rules per section

**Scope and Read.** Be literal. "Examined `KokertechCopilot/` — 137 Python modules, 121 test files; read `README.md`, `CHANGELOG.md`, `CLAUDE.md`, and 14 source files." A reader must be able to tell what you did *not* cover, because that is what they will be tempted to assume you did.

**What this is, as read.** Resist the urge to summarise the README back at the user; they wrote it. Say what the *code* shows — the architecture, the main flow, where the complexity actually sits. If the code and the README disagree, that is a finding, and it belongs here first.

**Do these first.** Lead with the answer. This section must fit on one screen: the table plus three to five short paragraphs. Anything longer and the user scrolls past the part that matters.

**Track sections.** Use the recommendation block from `assets/recommendation-template.md` for every item, unchanged. Order by priority within each section. If a track has no survivors, cut the section rather than writing "no issues found" — an empty section is noise, and the rejected section already shows you looked. A report with all three sections empty is a failed report; go back to Step 4 and read more code.

**Considered and rejected.** Include the idiomatic items you dropped — the ones a generic reviewer would have written. This is where you demonstrate the difference between "I looked and it does not apply here" and "I did not look". One line each, with the reason.

**Worth a look.** Cap it at roughly five entries. These are the observations where Confidence is 1-2 — things that looked odd but that you could not confirm without running the code. Be explicit that they are unverified. Mixing them into the recommendations is the fastest way to make the whole report feel speculative.

**Appendix.** Numbers only, no prose. The user can draw their own conclusions, and the data is there if they want to check your reasoning.

## Length

Aim for the shortest report that carries the evidence. As rough guidance: three to five shortlisted items, three to eight recommendations across the tracks, five to ten rejections, and roughly 1500-3000 words total. Long reports are not thorough — they are usually a sign that weak items were included to look industrious.

If the analysis produces twenty genuine findings, say so, present the shortlist and the top few per track, and offer the rest on request. That respects the reader's attention without discarding real work.

## Adapting to scope

The template assumes a whole project. Adjust when it does not fit:

- **One module or file** — drop "What this is, as read" and the appendix, keep the shortlist small (one to three), and put the effort into the per-item evidence including line numbers. A single-file review earns its keep through precision.
- **One feature** — lead with a short restatement of what the feature currently does, then run the three tracks against it: how it behaves poorly (Enhance), what it is missing relative to its purpose (Extend), whether its design still fits (Rework). This is the most common shape when the user says "look at my X system".
- **Before building something new** — the user may want advice on an unwritten feature. Then "What this is, as read" becomes "what exists in this area today", and Rework collapses into Extend: how does this fit the existing design, and what will have to change to accommodate it.
- **A workspace of related projects** — survey each, then report per project and add a short section on what they share, since duplicated code across sibling repos is usually the highest-value finding available and is invisible from inside any one of them.

## Tone

Write as a senior engineer who read the code and is being straight with the owner. Concretely:

- Name the symptom before the remedy: "the retry loop in `capture.py:88` sleeps without a cap, so a flapping service pins a worker forever" beats "improve retry handling".
- Quantify when you can, and say when you cannot: "roughly 2s per capture" is a finding; "may be slow" is filler.
- Attribute uncertainty to yourself, not to the code: "I could not confirm this without running the capture path", never "this is probably broken".
- Do not pad. If an item is small, say it is small and let the reader decide.

## Pre-delivery verification gate

Before presenting the report (whether inline or written to disk), validate citations, recommendation blocks, scores, and `Rework` migration fields mechanically:

```bash
python <skill-dir>/scripts/check_citations.py --report - --root <project-path>
```

Pass `--report <file>.md` when validating a saved file, `--single-file` when section 1 is omitted for single-file scopes, and `--relaxed-lines` when the branch has active uncommitted line drift. Fix every reported error rather than stripping the citation.
