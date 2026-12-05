# Recommendation Block

Every recommendation in the report uses this block, unchanged. The fixed shape is what lets a user skim twenty items; a block that changes shape per item forces them to re-read everything.

Copy the template, fill every field, delete nothing. If a field has no content, that is a signal the item is not ready — not a licence to drop the field.

## Template

```markdown
### <TRACK>-# — <Verb-led title>

**Evidence:** `path/to/file.py:120-134`, `path/to/other.py:88`
**Symptom:** What the code does today, and the consequence the user can observe.
**Change:** What would be different after the work.
**Why it matters:** The user-visible or maintenance consequence, in one or two sentences.
**Scope:** Files touched; rough size (lines, modules, new tests).
**Scores:** Impact 3 · Effort 2 · Risk 1 · Confidence 5 — <one clause each>
**Verification:** How the user would know it worked.
```

## Field guidance

**Title.** Start with a verb and name the thing: "Extract the retry loop into one shared helper", not "Retry logic". A title that needs the body to be understood is a bad title.

**Evidence.** Real `file:line` references, and only paths you have actually opened. Two references are better than one when the finding is about drift between files — the pair *is* the evidence. If you cannot fill this field, the item does not belong in the report.

**Symptom.** Describe what happens now, from outside. Include the frequency and severity if you know them: "on every capture, adding roughly 2s". If you do not know, say what you do know and let the uncertainty show. Do not open with the fix; the user needs to agree with the problem before they will care about the solution.

**Change.** One or two sentences. Enough that the user can picture the result and disagree with the approach. Not a full design — the shortlisted items get expanded into plans later.

**Why it matters.** The bridge from symptom to decision. If the user reads only this line, they should understand why the item is on the list.

**Scope.** Be honest about size, including the tests and the call sites that must be updated. A change described as "one helper" that silently requires editing nine callers is how estimates lose credibility.

**Scores.** All four, each with a one-clause reason. See `references/prioritization.md` for the anchors.

**Verification.** How would the user confirm this worked? Prefer something they can actually run: a test that exists, a command, a measurable number, or a specific manual check. "It would be better" is not verification, and an item you cannot verify is an item you should not be confident about.

## Rework variant

Rework items replace the last three fields with the diagnosis, because a reimplementation proposal has to carry more than a change description. This is the field set from the Rework procedure in `references/analysis-playbook.md`.

```markdown
### REWORK-# — <Title>

**Evidence:** `path/to/file.py:120`, `path/to/host.py:44, 201`, `tests/test_thing_phase6.py`
**Current assumption:** The world the design was built for, in one sentence.
**Where it breaks:** The workarounds and special cases that exist because that
  assumption is no longer true, with references. Count them.
**Archaeology:** How many times this area has been patched — commits, changelog
  entries, phase-numbered tests.
**New decisions:** Two or three load-bearing decisions, not a design document.
**Migration:** What happens to existing code, plugins, or persisted data. Which
  compatibility shim, flag, or conversion is needed, and what stays readable.
**First slice:** The smallest part that is worth shipping alone, and why that one.
**Scores:** Impact 5 · Effort 4 · Risk 4 · Confidence 4 — <one clause each>
**Verification:** The existing tests that act as the regression net, plus what a
  user would do to confirm the old behaviour still works.
```

A Rework item missing the migration field is not a proposal — it is a rewrite the user cannot safely start, and it will (correctly) be read as one. Demote it to the discards section instead.

## Two filled examples

```markdown
### ENHANCE-1 — Extract the capture retry loop into one shared helper

**Evidence:** `capture.py:88-104`, `video_pipeline.py:212-231`, `screen.py:57-63`
**Symptom:** The same retry loop is copied into three modules and has drifted: only
  `capture.py` has a delay cap, so a flapping device can spin `video_pipeline.py`
  at full speed for as long as the app is open.
**Change:** One `retry.with_backoff()` helper used by all three call sites, with
  capped exponential backoff and a jittered delay.
**Why it matters:** Removes three copies that will keep diverging, and fixes the
  unbounded-spin case that currently burns a core on a bad camera.
**Scope:** New `retry.py` (~40 lines), edits to 3 call sites, 4 unit tests.
**Scores:** Impact 3 (fixes a real spin, removes drift) · Effort 2 (half a day with
  tests) · Risk 1 (additive; call sites keep their signatures) · Confidence 5 (the
  three bodies were compared line by line).
**Verification:** `test_capture_delay.py` still passes; a new test asserts the delay
  is capped after 10 attempts.
```

```markdown
### EXTEND-1 — Remove the dead `telemetry` config key

**Evidence:** `config.json:31`, `settings.py:1-80` (no reader), `app_settings.py` (no reader)
**Symptom:** `config.json` ships a `"telemetry": false` key that nothing in the
  codebase reads. The key is grepped across the repo and has zero consumers.
**Change:** Delete the key, and record the removal in `CHANGELOG.md`.
**Why it matters:** A config key is a promise. This one implies the app has a
  telemetry path that a privacy-conscious user would want to audit; it does not
  exist, so the promise is worse than useless.
**Scope:** One line in `config.json`, one changelog entry.
**Scores:** Impact 2 (removes a misleading claim) · Effort 1 (minutes) · Risk 1
  (nothing reads it) · Confidence 5 (verified by grep, not by assumption).
**Verification:** App starts and settings screen renders unchanged; grep returns zero
  hits for `telemetry`.
```

Note what both examples have in common: the symptom is stated before the fix, the evidence is a real location, and the confidence score is justified by *what was done to establish it* — comparing bodies, grepping for consumers — rather than by how good the idea sounds.
