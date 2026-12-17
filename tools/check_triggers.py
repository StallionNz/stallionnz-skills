#!/usr/bin/env python3
"""Check that skill descriptions route near-miss prompts to the right skill.

Near-miss evals say which skill should answer instead. This script scores word
overlap between each prompt and the two skill descriptions. It needs no model
and no network.

Checks:
- A near-miss expected_output names a real skill, or gives a reason to skip.
- A named skill scores at least as well as the skill that owns the eval.
- A tie gives a warning, not an error.
- Every skill is named in ask-stallionnz/SKILL.md or docs/choosing-a-skill.md.

    python tools/check_triggers.py
"""

from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
ROUTER_FILES = [
    os.path.join(ROOT, "skills", "ask-stallionnz", "SKILL.md"),
    os.path.join(ROOT, "docs", "choosing-a-skill.md"),
]

STOP_WORDS = set(
    """a an the to of and or for this that in on with my me your you it is are be
    do not no from as at by use when want wants user skill skills should about into
    if new task work make made have has can will need needs using ask asked i we our
    they their them there here than then so but also only just very more most any
    all each per via etc such same other some what which who how why where does did
    was were been being over under after before between within without across during
    while up down out off again further once both few many much own""".split()
)
ALLOWED_NON_SKILL = {
    "normal", "plain", "simple", "regular", "existing", "another", "different",
}
NEEDS_SKILL = "This near-miss names no real skill"
WORD_RE = re.compile(r"[a-z0-9]+")
USE_RE = re.compile(r"\b(?:use|go straight to)\s+`?([a-z0-9][a-z0-9-]*)", re.I)
OR_RE = re.compile(r"\bor\s+`?([a-z0-9][a-z0-9-]*)", re.I)
NEGATION_RE = re.compile(r"\b(?:no|not|without|never)\s+([a-z0-9][a-z0-9-]*)", re.I)
SKIP_RE = re.compile(r"\b(?:no|not|never|without|only)\b", re.I)


def tokens(text, strip_neg=False):
    """Return the set of meaningful words in a piece of text."""
    lower = text.lower()
    negated = set()
    if strip_neg:
        negated = set(NEGATION_RE.findall(lower))
    words = set()
    for word in WORD_RE.findall(lower):
        if len(word) > 2 and word not in STOP_WORDS and word not in negated:
            words.add(word)
    return words


def read_description(path):
    """Read the description field from the frontmatter of a SKILL.md file."""
    text = open(path, encoding="utf-8", errors="replace").read().replace("\r\n", "\n")
    match = re.search(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return ""
    for line in match.group(1).splitlines():
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def load_skills():
    """Return a dict of skill name to its description and eval path."""
    skills = {}
    for folder in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, folder)
        if not os.path.isdir(skill_dir):
            continue
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isfile(skill_md):
            continue
        skills[folder] = {
            "description": read_description(skill_md),
            "eval_path": os.path.join(skill_dir, "evals", "evals.json"),
        }
    return skills


def named_skills(expected, skills):
    """Return the real skill names that an expected_output asks to use."""
    lower = expected.lower()
    found = []
    patterns = [USE_RE, OR_RE]
    for pattern in patterns:
        for match in pattern.finditer(lower):
            token = match.group(1)
            if token in skills and token not in found:
                found.append(token)
    return found


def unknown_names(expected, skills):
    """Return skill-like names after 'use' that are not real skills."""
    unknown = []
    for match in USE_RE.finditer(expected.lower()):
        token = match.group(1)
        if token in skills or token in STOP_WORDS or token in ALLOWED_NON_SKILL:
            continue
        if token not in unknown:
            unknown.append(token)
    return unknown


def check_router(skills):
    """Return errors for skills not named in the router or the chooser guide."""
    text = ""
    for path in ROUTER_FILES:
        if os.path.isfile(path):
            text += open(path, encoding="utf-8", errors="replace").read() + "\n"
    errors = []
    for name in sorted(skills):
        if "`" + name + "`" not in text:
            errors.append(
                "error: %s: not named in ask-stallionnz/SKILL.md or docs/choosing-a-skill.md"
                % name
            )
    return errors


def check_evals(skills):
    """Return (errors, warnings, routed, skipped, ties) for all near-miss evals."""
    errors = []
    warnings = []
    routed = 0
    skipped = 0
    ties = 0
    for folder in sorted(skills):
        eval_path = skills[folder]["eval_path"]
        if not os.path.isfile(eval_path):
            errors.append("error: %s: missing evals/evals.json" % folder)
            continue
        try:
            data = json.load(open(eval_path, encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append("error: %s: invalid evals.json: %s" % (folder, exc))
            continue
        for item in data.get("evals", []):
            kind = item.get("type", "positive")
            if kind not in ("near_miss", "negative") and item.get("should_trigger") is not False:
                continue
            expected = item.get("expected_output", "")
            prompt = item.get("prompt", "")
            named = named_skills(expected, skills)
            unknown = unknown_names(expected, skills)
            for token in unknown:
                errors.append(
                    "error: %s: expected_output names unknown skill '%s'" % (folder, token)
                )
            if not named:
                if unknown:
                    continue
                if not SKIP_RE.search(expected):
                    errors.append(
                        "error: %s: %s and gives no skip reason: %r"
                        % (folder, NEEDS_SKILL, expected)
                    )
                else:
                    skipped += 1
                continue
            routed += 1
            prompt_tokens = tokens(prompt, strip_neg=True)
            wrong_score = len(prompt_tokens & tokens(skills[folder]["description"]))
            best_name = ""
            best_score = -1
            for name in named:
                score = len(prompt_tokens & tokens(skills[name]["description"]))
                if score > best_score:
                    best_score = score
                    best_name = name
            if wrong_score > best_score:
                errors.append(
                    "error: %s: near-miss prompt looks more like %s (%d shared words) "
                    "than %s (%d shared words): %r"
                    % (folder, folder, wrong_score, best_name, best_score, prompt)
                )
            elif wrong_score == best_score:
                ties += 1
                warnings.append(
                    "warning: %s: near-miss prompt ties %s (%d shared words each): %r"
                    % (folder, best_name, best_score, prompt)
                )
    return errors, warnings, routed, skipped, ties


def main():
    skills = load_skills()
    errors, warnings, routed, skipped, ties = check_evals(skills)
    errors.extend(check_router(skills))
    for message in warnings:
        print(message)
    for message in errors:
        print(message)
    if errors:
        print("trigger check failed: %d error(s), %d warning(s)" % (len(errors), len(warnings)))
        return 1
    print(
        "trigger check passed: %d skills, %d near-miss routes checked, %d skip near-misses, %d tie warning(s)"
        % (len(skills), routed, skipped, ties)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
