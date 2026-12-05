# Config reference

`check_docs.py --config tools/docs_check.json` reads one JSON object. Every key is
optional; a missing section simply means those checks do not run, so a repo can start
with parity only and grow.

All paths are relative to `--root` (default: the current directory, i.e. run it from the
project root).

## docs

Names the documents and their roles. `docs` is what tells the engine which lines are
"living" (checked for stale phrases) and which two files form the status pair.

```json
"docs": {
  "index": "README.md",
  "living": ["PLAN.md", "FEATURES.md", "BACKLOG.md"],
  "matrix": "FEATURES.md",
  "backlog": "BACKLOG.md",
  "plan": "PLAN.md"
}
```

- `index` — the front page. Must mention every living doc, and its claim lines are
  verified against `matrix`.
- `living` — docs that describe the current state. Stale phrases are checked here.
- `matrix` — feature table with `[x]/[~]/[ ]` rows.
- `backlog` — the doc with the §-numbered roadmap.
- `plan` — milestones and a "Next" list.

## status

```json
"status": { "docs": ["FEATURES.md", "BACKLOG.md"], "legend": ["x", "~", " "] }
```

`docs` are the files whose markers are validated: each legend marker must appear, and any
`` `[y]` `` marker outside the legend is flagged. `legend` drives every marker regex, so
custom vocabularies work (`["done", "wip", "todo"]`) as long as docs use `` `[done]` ``.

## parity

The core table: the same feature written in two documents, plus the marker both must show.
Pinning an expected marker catches "marked done here, open there" *and* both copies
regressing together.

```json
"parity": [
  ["chat search", "search and export chats", "Chat search across titles", "x"],
  ["temperature", "Temperature setting", "Temperature setting was stored", "~"]
]
```

Each row is `[label, needle in matrix, needle in backlog, expected marker]`. Needles are
case-insensitive substrings matched against the first line containing them — keep them
short and distinctive so rewording the rest of the line does not break the check.

## readme_claims

```json
"readme_claims": [
  ["offline models", "Chat with offline models", ["Offline model catalogue"], ["x"]]
]
```

`[label, claim substring that must still be in index, [matrix needles that back it],
allowed markers]`. Use it for prose bullets like "works offline" that no matrix row
literally repeats; a claim with `["x", "~"]` tolerates a documented caveat.

## plan_done / plan_next

```json
"plan_done": [
  ["chat phase", "Chat: streaming, history, persona", [
    ["FEATURES.md", "Streaming answers with a clean stop", ["x"]]
  ]]
],
"plan_next": [
  ["CI and signing", "CI (`testDebugUnitTest` + `lintDebug`)", "CI (unit tests + lint)", [
    ["CI (unit tests + lint) and a signing config", " "],
    ["Signing config from `keystore.properties`", " "]
  ]]
]
```

- `plan_done`: `[label, plan prose, [[doc, needle, allowed markers], ...]]`. The plan
  prose must still exist (flattened, whitespace-collapsed, case-insensitive, so wrapped
  lines and backtick formatting do not matter) and every backing row must be in an
  allowed state.
- `plan_next`: `[label, plan prose, roadmap step needle or null, [[backlog needle,
  expected marker], ...]]`. Backlog rows must still be open; `null` means the item is not
  a numbered roadmap step, so it only needs its backlog rows.

## roadmap

```json
"roadmap": { "doc": "BACKLOG.md", "heading": "## 11.", "stop_heading": "## " }
```

Numbered steps (`1. `[ ]` Text`) inside that section. Each open step must be covered by a
`plan_next` row, and each `plan_next` step needle must match exactly one step that is
still open.

## sections

```json
"sections": { "refs_in": "FEATURES.md", "defined_in": "BACKLOG.md" }
```

Every `§N` reference in `refs_in` must have a `## N.` heading in `defined_in`.

## build

```json
"build": {
  "app": "app/build.gradle",
  "root": "build.gradle",
  "wrapper": "gradle/wrapper/gradle-wrapper.properties",
  "catalog": ["gradle/libs.versions.toml", "libs.versions.toml"],
  "skip_line_patterns": ["phone-build", "on-phone"]
}
```

The engine parses `compileSdk`, `targetSdk`, `minSdk`, `versionCode`, `versionName`,
`VERSION_*` (JDK), the Gradle wrapper, AGP (inline version, `com.android.tools.build:gradle`,
a plugin alias, or the catalog's application plugin), and dependencies from string
coordinates plus `libs.*` accessors/bundles resolved through the version catalog.

`skip_line_patterns` are case-insensitive regexes; matching lines are exempt from version
and metadata checks. Use them for docs that intentionally describe another build (a frozen
reference tree, an archived release), not to silence real drift.

Omit `build` entirely for non-Gradle repos and the doc-to-doc checks still work.

## android

```json
"android": {
  "releases": { "26": "8.0", "35": "15" },
  "codenames": { "26": "oreo", "35": "vanillaicecream" }
}
```

API level → marketing name and codename. Needed for the four alias forms, `8`/`8.0`/`8.0.0`
normalization, and the "runtime floor is API N" check against `minSdk`.

## dependency_claims

```json
"dependency_claims": [
  ["LiteRT-LM", "litertlm-android", ["\\bLiteRT-LM (\\d+\\.\\d+\\.\\d+)"]]
]
```

`[label, artifact name as declared, [regexes whose group 1 is the documented version]]`.
Flagged when the version differs, and also when the artifact is no longer declared at all.

## tests

```json
"tests": {
  "dir": "app/src/test/java/com/example",
  "glob": "*Test.java",
  "count_docs": ["README.md", "BACKLOG.md"],
  "claim_unit": "JVM\\s+(?:unit\\s+)?tests?",
  "list_doc": "BACKLOG.md",
  "list_pattern": "JVM unit tests \\(([^)]*)\\)"
}
```

Counts `@Test` annotations. `claim_unit` is the phrase expected next to the number;
`list_doc` + `list_pattern` verify a backticked class list in parentheses (group 1 is the
list) against the files that exist.

## classes

```json
"classes": {
  "dir": "app/src/main/java/com/example",
  "suffixes": ["Store", "Screen", "Service"],
  "ignore": ["Activity", "ExecutorService"]
}
```

Backticked `Capitalized` names ending in one of `suffixes` must have a `Name.java` in
`dir`. Suffixes keep prose like `README` or platform types out of the check; `ignore`
handles names that look like project classes but are framework types.

## stale

```json
"stale": { "27 JVM": "old test count", "current build: 2.3": "old build status" }
```

Phrase → why it is stale. Checked case-insensitively in every `living` doc.

## required_phrases

```json
"required_phrases": [
  ["BACKLOG.md", "Maintenance rule", "maintenance rule is missing"]
]
```

`[doc, phrase that must remain, message]` — protects the sentences readers depend on
(how to maintain the docs, what the doc set promises).
