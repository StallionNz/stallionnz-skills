#!/usr/bin/env python3
"""Check that shared rules have one wording and one ID across skills.

The registry is `rules/guardrails.md`. Each rule has an ID, one sentence and
a case-insensitive regular expression that finds the rule in prose. A skill
cites a rule as `rule:<id>` on the same line as the text.

Checks:
- The registry parses and every rule has an ID, a sentence and a valid pattern.
- A line in a skill's SKILL.md that matches a rule pattern cites that rule ID.
- A rule citation names a rule that exists in the registry.
- A rule with no citation gives a warning.
- A scan that finds no citations fails.

    python tools/check_rules.py
"""

from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
REGISTRY = os.path.join(ROOT, "rules", "guardrails.md")
HEADING_RE = re.compile(r"^##\s+([a-z0-9][a-z0-9-]*)\s*$", re.M)
RULE_RE = re.compile(r"^\*\*Rule:\*\*\s*(.+?)\s*$", re.M)
DETECT_RE = re.compile(r"^\*\*Detect:\*\*\s*`(.+?)`\s*$", re.M)
CITE_RE = re.compile(r"\brule:([a-z0-9][a-z0-9-]*)")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
FENCE_RE = re.compile(r"^\s*(?:```|~~~)")
SINGLE_LINE_RE = re.compile(r"^\s*(?:#{1,6}\s|\||>)")
LIST_START_RE = re.compile(r"^\s*(?:[-*+]\s|\d+[.)]\s)")


def parse_registry(text):
    """Return (rules, errors) for the text of rules/guardrails.md.

    Each rule maps its ID to its sentence and compiled pattern.
    """
    rules = {}
    errors = []
    matches = list(HEADING_RE.finditer(text))
    for index, match in enumerate(matches):
        rule_id = match.group(1)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end():end]
        rule_match = RULE_RE.search(body)
        detect_match = DETECT_RE.search(body)
        if rule_id in rules:
            errors.append("error: duplicate rule id '%s' in rules/guardrails.md" % rule_id)
            continue
        if not rule_match:
            errors.append("error: rule '%s' has no **Rule:** line" % rule_id)
            continue
        if not detect_match:
            errors.append("error: rule '%s' has no **Detect:** pattern" % rule_id)
            continue
        try:
            pattern = re.compile(detect_match.group(1), re.I)
        except re.error as exc:
            errors.append("error: rule '%s' has an invalid Detect pattern: %s" % (rule_id, exc))
            continue
        rules[rule_id] = {"sentence": rule_match.group(1), "pattern": pattern}
    if not matches:
        errors.append("error: rules/guardrails.md has no rule sections")
    return rules, errors


def sentences_of(line):
    """Split one Markdown line into sentences for rule matching."""
    return [part for part in SENTENCE_SPLIT_RE.split(line.strip()) if part]


def drift_on_line(line, rules):
    """Return rule IDs that the line restates without a citation on that line."""
    cited = set(CITE_RE.findall(line))
    drift = []
    for rule_id, rule in rules.items():
        if rule_id in cited:
            continue
        if any(rule["pattern"].search(sentence) for sentence in sentences_of(line)):
            drift.append(rule_id)
    return drift


def logical_lines(text):
    """Yield (start_line, joined_text) for wrapped lines in a paragraph."""
    block = ""
    start = 0
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if FENCE_RE.match(line):
            if block:
                yield start, block
                block = ""
            in_fence = not in_fence
            yield lineno, stripped
            continue
        if in_fence:
            yield lineno, stripped
            continue
        if not stripped:
            if block:
                yield start, block
                block = ""
            continue
        if SINGLE_LINE_RE.match(line):
            if block:
                yield start, block
                block = ""
            yield lineno, stripped
            continue
        if LIST_START_RE.match(line):
            if block:
                yield start, block
            block = stripped
            start = lineno
            continue
        if block:
            block = block + " " + stripped
        else:
            block = stripped
            start = lineno
    if block:
        yield start, block


def skill_files():
    """Yield each skill's SKILL.md path."""
    for folder in sorted(os.listdir(SKILLS)):
        skill_md = os.path.join(SKILLS, folder, "SKILL.md")
        if os.path.isfile(skill_md):
            yield folder, skill_md


def strip_frontmatter(text):
    """Remove the YAML frontmatter so only instructions are scanned."""
    text = text.replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:]
    return text


def check_skills(rules):
    """Return (errors, warnings, citations, files) for all SKILL.md text."""
    errors = []
    warnings = []
    citations = 0
    files = 0
    cited_ids = set()
    for _folder, path in skill_files():
        files += 1
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        raw = open(path, encoding="utf-8", errors="replace").read()
        text = strip_frontmatter(raw)
        for lineno, line in enumerate(text.splitlines(), 1):
            found = CITE_RE.findall(line)
            for rule_id in found:
                citations += 1
                cited_ids.add(rule_id)
                if rule_id not in rules:
                    errors.append(
                        "error: %s:%d: cites unknown rule 'rule:%s'" % (rel, lineno, rule_id)
                    )
        for lineno, block in logical_lines(text):
            for rule_id in drift_on_line(block, rules):
                errors.append(
                    "error: %s:%d: states rule '%s' without citing rule:%s: %s"
                    % (rel, lineno, rule_id, rule_id, block[:160])
                )
    if citations == 0:
        errors.append(
            "error: no rule:<id> citations found in %d SKILL.md file(s)" % files
        )
    for rule_id in sorted(rules):
        if rule_id not in cited_ids:
            warnings.append("warning: rule '%s' is not cited by any skill" % rule_id)
    return errors, warnings, citations, files


def main():
    if not os.path.isfile(REGISTRY):
        print("error: missing rules/guardrails.md")
        return 1
    text = open(REGISTRY, encoding="utf-8", errors="replace").read()
    rules, errors = parse_registry(text)
    if errors:
        for message in errors:
            print(message)
        print("rule check failed: %d error(s)" % len(errors))
        return 1
    skill_errors, warnings, citations, files = check_skills(rules)
    errors.extend(skill_errors)
    for message in warnings:
        print(message)
    for message in errors:
        print(message)
    if errors:
        print("rule check failed: %d error(s), %d warning(s)" % (len(errors), len(warnings)))
        return 1
    print(
        "rule check passed: %d rules, %d citations in %d SKILL.md files, %d warning(s)"
        % (len(rules), citations, files, len(warnings))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
