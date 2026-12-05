# Project X-Ray Scan Report — {{PROJECT_NAME}}

| | |
|---|---|
| **Project** | `{{PROJECT_PATH}}` |
| **Scan date** | {{DATE}} |
| **Git state** | `{{GIT_HEAD}}` on `{{GIT_BRANCH}}`{{GIT_DIRTY_NOTE}} |
| **Scanner** | project-xray-deep-scan-triscale-audit — `xray_sweep.py` v{{SCANNER_VERSION}} (schema `xray-sweep/1`) |
| **Raw artifacts** | `_xray_scan/inventory.json`, `_xray_scan/digest.md`, `_xray_scan/files.tsv` |
| **Scales run** | macro _(whole tree)_ · micro _(every file)_ · pico _(character level)_ |
| **Passes run** | A critique · B persona critiques ({{PERSONA_COUNT}}) · C synthesis |
| **Conductor** | {{CONDUCTOR_STATUS}} |

<!--
Fill every cell. "Unknown" is an acceptable value; a blank is not, because a blank
reads as "fine" and this report must not imply more certainty than it has.
-->

---

## 0. How to read this report

- **Findings** are tagged: `[improved]` existing behaviour made better · `[upgraded]`
  same capability raised to a materially better tier · `[new feature]` capability that
  does not exist · `[UI/GUI/UX/GUX]` interface layer (visuals / desktop shell / flow and
  accessibility / generative-adaptive layer).
- Every finding carries `evidence (file:line)`, `consequence`, `confidence`,
  `impact/effort/risk` and a `verify with` command. A finding without evidence was
  removed, not softened.
- **Coverage is stated, not implied.** Section 2 says exactly which files were read
  semantically and which were only profiled mechanically.
- Score meanings — **impact** 1 (marginal) to 5 (users blocked or data at risk);
  **effort** 1 (hours) to 5 (weeks); **risk** 1 (isolated, reversible) to 5 (touches
  core behaviour or user data).

---

## 1. Executive summary

<!--
At most ten items, ordered by impact then confidence. Each one sentence: what is
wrong or missing, and what it costs. Someone who reads only this section should know
what to do first and why. No adjectives, no hedging, no restating the title.
-->

| # | Finding | Tag | Impact | Effort | Confidence |
|---|---|---|---|---|---|
| 1 | {{TOP_FINDING_1}} | {{TAG}} | {{I}} | {{E}} | {{C}} |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |

**The one thing to fix first:** {{THE_ONE_THING}} — because {{REASON}}.

---

## 2. Coverage ledger

Reported straight from the sweep, never estimated.

| Tier | Meaning | Files | Bytes | Semantic reading |
|---|---|---|---|---|
| 1 | authored source | {{T1_FILES}} | {{T1_BYTES}} | {{T1_READ}} |
| 2 | docs, config, tests, generated text | {{T2_FILES}} | {{T2_BYTES}} | {{T2_READ}} |
| 3 | binary, vendored, oversized | {{T3_FILES}} | {{T3_BYTES}} | inventory only |
| — | **total walked** | **{{TOTAL_FILES}}** | **{{TOTAL_BYTES}}** | |

- Characters profiled character-by-character: **{{CHARS}}** across **{{LINES}}** lines.
- Bulk trees content-skipped: {{BULK_DIRS}}. {{BULK_JUSTIFICATION}}
- **Files read in full during this scan:** {{FILES_READ_IN_FULL}}
- **Files profiled mechanically only:** {{FILES_MECHANICAL_ONLY}}
- **Not covered at all, and why:** {{GAPS}}

<!--
If the semantic pass was split across modules or delegated to subagents, say which
module was covered by which pass, and name any module that got only the mechanical
treatment. An honest partial is useful; a silent partial is a liability.
-->

---

## 3. Macro scan

### 3.1 Shape and architecture
{{MACRO_SHAPE}}

### 3.2 Dependencies and build
{{MACRO_BUILD}}

### 3.3 Tests and CI
{{MACRO_TESTS}}

### 3.4 Documentation and repo hygiene
{{MACRO_DOCS}}

### 3.5 Security posture
{{MACRO_SECURITY}}

<!--
Each subsection: what is there, what is missing, what it costs. Cite the sweep
numbers (file counts, test-gap count, credential sites, duplicate bytes) rather than
describing them vaguely.
-->

---

## 4. Micro scan — every file

### 4.1 Per-area findings

<!-- One block per top-level area (module, package, service). Repeat the group block
     as needed; keep the order of areas by file count descending. -->

#### Area: `{{AREA}}` ({{AREA_FILES}} files)

| File | Lines | Finding | Tag | Impact |
|---|---|---|---|---|
| `{{FILE}}` | | {{FINDING}} | {{TAG}} | |

#### Area: `{{AREA_2}}`

### 4.2 Files with no findings
{{CLEAN_FILES_NOTE}}

### 4.3 Mechanical signals worth acting on
- Test-gap signal (source files named nowhere in a test path): {{UNTESTED_COUNT}}
  — highest-value first: {{UNTESTED_TOP}}
- Duplicate content: {{DUPES}}
- Marker debt: {{MARKERS}} — notable sites: {{MARKER_SITES}}

---

## 5. Pico scan — characters, symbols, numbers

### 5.1 Character-level anomalies

| Category | Files | Interpretation |
|---|---|---|
| Invisible / bidi codepoints | {{INVISIBLE}} | |
| Homoglyphs in identifiers | {{HOMOGLYPHS}} | |
| Smart quotes / NBSP / dashes in source | {{PUNCT_CODE}} | |
| Mixed or CRLF-only line endings | {{EOL}} | |
| BOM | {{BOM}} | |
| Missing final newline / trailing whitespace | {{NEWLINE_WS}} | |
| Mixed tab and space indentation | {{INDENT}} | |
| Generated / minified files | {{GENERATED}} | |

### 5.2 Symbol-level findings
{{SYMBOL_FINDINGS}}

### 5.3 Number-level findings
{{NUMBER_FINDINGS}}

<!--
Numbers deserve their own subsection: magic constants, unit mismatches, off-by-one
boundaries, overflow, float comparison. If a category is genuinely empty, write
"none found" with the count that supports it — an empty heading reads as unexamined.
-->

---

## 6. Pass A — comprehensive critique

<!--
Every finding uses this exact record shape. Deleting a field is not allowed; if a
field genuinely does not apply, write "n/a" so a reader can tell the difference
between "not applicable" and "not considered".
-->

#### {{TAG}} F-{{N}}: {{SHORT_TITLE}}
- **Evidence:** `{{FILE}}:{{LINE}}` — {{WHAT_THE_CODE_DOES}}
- **Consequence:** {{COST_OR_HARM}}
- **Confidence:** {{HIGH_MED_LOW}} ({{WHY_THIS_CONFIDENCE_LEVEL}})
- **Impact / Effort / Risk:** {{I}} / {{E}} / {{R}}
- **Proposed change:** {{CONCRETE_CHANGE}}
- **Verify with:** `{{COMMAND_OR_TEST}}`
- **Conductor track:** `{{TRACK_SLUG}}` ({{TRACK_TYPE}})

<!-- Repeat per finding, grouped by tag. Aim for the findings that matter: ten
     evidence-backed items beat sixty observations. Cover all four tags or state
     explicitly that a tag produced nothing and why. -->

#### [improved]
#### [upgraded]
#### [new feature]
#### [UI/GUI/UX/GUX]

---

## 7. Pass B — persona critiques

Personas run for this scan: {{PERSONA_LIST}}.

Each persona wrote its section without seeing the others, then had to name one Pass A
finding it believes is wrong or over-rated. The disagreements are the point.

#### Persona: {{PERSONA_NAME}} — {{PERSONA_LENS}}

**Unique finding** (raised by no other pass):
- **Evidence:** `{{FILE}}:{{LINE}}` — {{DETAIL}}
- **Consequence:** {{COST}}
- **Impact / Effort / Risk:** {{I}} / {{E}} / {{R}}

**Disagreements with Pass A:**
| Pass A finding | This persona's position | Reasoning |
|---|---|---|
| F-{{N}} | {{POSITION}} | {{WHY}} |

**What this lens explicitly cannot judge:** {{IGNORANCE_DISCLAIMER}}

<!-- Repeat per persona. -->

---

## 8. Pass C — synthesis (the critique of the critique)

### 8.1 Deduplication
{{DEDUPE_NOTES}}

### 8.2 Contradictions and resolutions

| Contradiction | Position A | Position B | Resolution and why |
|---|---|---|---|
| {{TOPIC}} | | | |

### 8.3 Blind spots — what every pass missed
{{BLIND_SPOTS}}

### 8.4 Ranked best options

Ranked by impact ÷ (effort × risk), then by confidence. This is the actionable output
of the whole scan.

| Rank | Option | Tag | Impact | Effort | Risk | Confidence | Depends on |
|---|---|---|---|---|---|---|---|
| 1 | {{OPTION}} | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

### 8.5 Rejected options, and why
{{REJECTED}}

<!--
Rejections matter: they record that a plausible idea was considered and dropped for a
stated reason, so the next scan does not re-propose it.
-->

---

## 9. Conductor handoff

{{CONDUCTOR_HANDOFF}}

<!--
For each approved track: the conductor-new-track invocation, the track name, type,
goal, scope, acceptance criteria and a phase sketch. See references/conductor-bridge.md
for the mapping rules and the exact command form.
-->

---

## 10. Verification appendix

| Claim in this report | How to reproduce |
|---|---|
| Coverage numbers | `python {{SKILL_DIR}}/scripts/xray_sweep.py --root . --out _xray_scan` |
| {{CLAIM}} | `{{COMMAND}}` |

**Scan limits and honest caveats:** {{LIMITS}}

<!--
State what this scan could not see: runtime behaviour, hardware paths, third-party
services, Tier-3 bulk trees, anything requiring credentials or a live device. A scan
that claims to have covered the project end to end while these remain unexamined is
misleading, and the reader will find out the hard way.
-->
