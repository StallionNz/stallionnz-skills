#!/usr/bin/env python3
"""Check that skill text stays in plain English.

Checks:
- Jargon and wordy phrases in skill Markdown, templates, eval text, and
  script comments and docstrings.
- Long sentences (over 24 words): errors in SKILL.md; warnings in supporting
  references, templates and script comments/docstrings.

Code blocks, inline code, link targets and frontmatter are ignored. Stdlib only.
    python tools/check_plain_english.py
"""

from __future__ import annotations

import ast
import io
import json
import os
import re
import sys
import tokenize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
TOOLS = os.path.join(ROOT, "tools")
MAX_WORDS = 24

JARGON = [
    "utilise", "utilize", "commence", "terminate", "facilitate", "leverage",
    "ascertain", "endeavour", "endeavor", "furthermore", "moreover",
    "subsequently", "previously", "additionally", "therefore", "thus", "hence",
    "whilst", "amongst", "regarding", "concerning", "predominantly",
    "comprehensive", "substantive", "discrepancy", "proliferation", "pervasive",
    "ubiquitous", "notwithstanding", "thereby", "whereby", "heuristic",
    "empirical", "orthogonal", "canonical", "ephemeral", "non-trivial",
    "idempotent", "paradigm", "robust", "seamless", "holistic", "synergy",
    "granular", "actionable", "caveat",
]

WORDY_PHRASES = [
    "in order to", "prior to", "subsequent to", "due to the fact that",
    "in the event that", "at this point in time", "for the purpose of",
    "with regard to", "with respect to", "a large number of",
    "a small number of", "on a regular basis", "in a timely manner",
    "whether or not", "has the ability to", "is able to", "are able to",
    "make a decision", "take into account", "keep in mind", "as a result",
]

ERRORS = []
WARNINGS = []


def strip_code(text):
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", " ", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\{\{[^}]+\}\}", " ", text)
    return text


def check_jargon(rel, text, start_line=1):
    lower = text.lower()
    for word in JARGON:
        for match in re.finditer(r"\b" + re.escape(word) + r"\b", lower):
            line = start_line + text.count("\n", 0, match.start())
            ERRORS.append("%s:%d: jargon '%s'" % (rel, line, word))
    for phrase in WORDY_PHRASES:
        for match in re.finditer(r"\b" + re.escape(phrase) + r"\b", lower):
            line = start_line + text.count("\n", 0, match.start())
            ERRORS.append("%s:%d: wordy phrase '%s'" % (rel, line, phrase))


def check_long_sentences(rel, text, is_skill_file=False):
    sink = ERRORS if is_skill_file else WARNINGS
    for lineno, line in enumerate(text.splitlines(), 1):
        line = re.sub(r"^\s*(?:#+\s+|[-*+]\s+|\d+\.\s+|>\s*|\|\s*)", "", line)
        for part in re.split(r"(?<=[.!?])\s+", line):
            words = [w for w in part.split() if any(ch.isalpha() for ch in w)]
            if len(words) > MAX_WORDS:
                sink.append(
                    "%s:%d: long sentence (%d words, max %d): %s"
                    % (rel, lineno, len(words), MAX_WORDS, part.strip()[:120])
                )


def script_blocks(path, raw):
    if path.endswith(".py"):
        try:
            tree = ast.parse(raw)
        except SyntaxError:
            return
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                body = getattr(node, "body", [])
                if (
                    body
                    and isinstance(body[0], ast.Expr)
                    and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)
                ):
                    yield body[0].lineno, body[0].value.value
        try:
            for token in tokenize.generate_tokens(io.StringIO(raw).readline):
                if token.type == tokenize.COMMENT:
                    yield token.start[0], token.string
        except (tokenize.TokenError, IndentationError):
            return
    else:
        for lineno, line in enumerate(raw.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("#") or (path.endswith(".ts") and stripped.startswith("//")):
                yield lineno, stripped


def check_script_text(rel, start_line, text):
    check_jargon(rel, text, start_line)
    flat = re.sub(r"\s+", " ", text).strip()
    for part in re.split(r"(?<=[.!?])\s+", flat):
        words = [w for w in part.split() if any(ch.isalpha() for ch in w)]
        if len(words) > MAX_WORDS:
            WARNINGS.append(
                "%s:%d: long sentence (%d words, max %d): %s"
                % (rel, start_line, len(words), MAX_WORDS, part.strip()[:120])
            )


def script_paths():
    for root_dir in (SKILLS, TOOLS):
        for base, dirs, files in os.walk(root_dir):
            dirs[:] = [
                d for d in dirs
                if d not in ("evals", "fixtures", "files", "__pycache__")
            ]
            for filename in sorted(files):
                if filename.endswith((".py", ".sh", ".ts")):
                    yield os.path.join(base, filename)


def check_scripts():
    count = 0
    for path in script_paths():
        count += 1
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        raw = open(path, encoding="utf-8", errors="replace").read()
        for start_line, text in script_blocks(path, raw):
            check_script_text(rel, start_line, text)
    return count


def check_eval_text(rel, data):
    def collect(value, key=None):
        if isinstance(value, str):
            if key in ("prompt", "expected_output", "expectations", "rubric", "notes", "description", "reason"):
                check_jargon(rel, value)
        elif isinstance(value, list):
            for item in value:
                collect(item, key)
        elif isinstance(value, dict):
            for k, v in value.items():
                collect(v, k)

    collect(data)


def main():
    markdown_count = 0
    eval_count = 0
    for folder in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, folder)
        if not os.path.isdir(skill_dir):
            continue
        for base, dirs, files in os.walk(skill_dir):
            dirs[:] = [
                d for d in dirs
                if d not in ("scripts", "fixtures", "files", "__pycache__")
            ]
            for filename in files:
                path = os.path.join(base, filename)
                rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
                if filename in ("LICENSE", "README.md"):
                    continue
                if filename.endswith((".md", ".template")):
                    markdown_count += 1
                    raw = open(path, encoding="utf-8", errors="replace").read()
                    clean = strip_code(raw)
                    check_jargon(rel, clean)
                    check_long_sentences(rel, clean, filename == "SKILL.md")
                elif filename == "evals.json":
                    eval_count += 1
                    try:
                        data = json.load(open(path, encoding="utf-8"))
                    except Exception:  # validated elsewhere
                        continue
                    check_eval_text(rel, data)
        # Check per-skill README summary lines for jargon too.
        readme = os.path.join(skill_dir, "README.md")
        if os.path.isfile(readme):
            rel = os.path.relpath(readme, ROOT).replace(os.sep, "/")
            raw = open(readme, encoding="utf-8").read()
            for pattern in (r"\*\*What it does:\*\*.*", r"\*\*When to load it:\*\*.*"):
                match = re.search(pattern, raw)
                if match:
                    check_jargon(rel, strip_code(match.group(0)))
    script_count = check_scripts()
    for warning in WARNINGS:
        print("warning: " + warning)
    if ERRORS:
        for error in ERRORS:
            print("error: " + error)
        print("%d error(s), %d warning(s)" % (len(ERRORS), len(WARNINGS)))
        return 1
    print(
        "plain English check passed: %d skills, %d Markdown files, %d script files, %d eval files, 0 errors, %d warning(s)"
        % (len([d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))]), markdown_count, script_count, eval_count, len(WARNINGS))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
