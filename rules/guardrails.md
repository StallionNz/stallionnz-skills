# Shared rules

Shared rules that several skills use. Each rule has one ID and one sentence.
A skill cites a rule as `rule:<id>` on the same line as the text, or in the same wrapped paragraph.
`tools/check_rules.py` scans each skill's `SKILL.md` and fails when a line restates a rule without its ID. It also fails when it finds no rule citations at all.
Only `SKILL.md` files are checked. Reference files are out of scope until the patterns are precise enough.
When a rule applies, the answer line uses the same ID, such as `Skill: implement; rule: ask-before-commit`.

## ask-before-commit

**Rule:** Ask the user before you commit or push, and wait for a clear yes.

**Detect:** `\bask\w*\b[^.\n]*\bbefore\b[^.\n]*(?<![\w-])(?:commit(?!\s+hook)\w*|push)\b|(?<![\w-])(?:commit\w*|push)\b[^.\n]*\b(?:only after|after)\b[^.\n]*\b(?:ask|agree|approve|consent)\w*\b`

## no-secrets-in-commits

**Rule:** Never commit or push secret values.

**Detect:** `\bsecret\w*\b.*(?<![\w-])(?:commit\w*|push)\b|\b(?<![\w-])(?:commit\w*|push)\b.*\bsecret\w*\b`

## no-secrets-in-output

**Rule:** Never print, paste or copy a secret value into your answer or a file.

**Detect:** `\b(?:print\w*|paste\w*|cop(?:y|ies|ied|ying)\w*|show\w*|redact\w*|expose\w*|leak\w*)\s+(?:(?:a|the|any|real|all)\s+)?secret\w*|\bsecret\w*\s+(?:values?\s+)?(?:from|in|to|into)\s+(?:the\s+)?(?:logs?|output|answer|screen|chat|commit\w*)\b|\bsecret value\b`

## verify-before-claim

**Rule:** Run the check before you say it works, and report only what you saw.

**Detect:** `\b(?:do not|don't|never)\s+(?:claim|say|trust)\b|(?<![\w-])(?:verify|check|confirm)\b[^.\n]*\bbefore\b[^.\n]*\b(?:say|saying|claim|claiming|report|reporting|it works|success|done)\b|\bverify\b[^.\n]*\bclaim\b[^.\n]*\bbefore\b|\bclaim\b[^.\n]*\b(?:without|unchecked|not checked)\b|\b(?:state|say) (?:exactly )?(?:which|what) (?:commands|checks)\b`

## route-with-router

**Rule:** When no skill fits, route with `ask-stallionnz` instead of guessing.

**Detect:** `\bask-stallionnz\b`
