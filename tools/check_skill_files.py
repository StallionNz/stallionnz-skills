#!/usr/bin/env python3
"""Check that every shipped skill support file is reachable from SKILL.md.

A SKILL.md is what an agent loads. A support file that SKILL.md never names is
hidden work: the agent cannot find it, and readers pay for dead files.

Rules:
- `LICENSE`, `README.md` and `SKILL.md` are core files and are skipped.
- `evals/` is test data and is skipped.
- `agents/openai.yaml` is harness metadata and is skipped.
- Every other file must be named in SKILL.md by its path or its file name.
- A helper module (such as `scripts/utils.py`) is allowed when another file in
  the same skill names it (imports count).
- `__init__.py` is always allowed.

    python tools/check_skill_files.py
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
CORE = {"LICENSE", "README.md", "SKILL.md"}
SKIP_DIRS = {"evals", "__pycache__"}


def support_files(skill_dir):
    files = []
    for base, dirs, names in os.walk(skill_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, skill_dir).replace(os.sep, "/")
            if base == skill_dir and name in CORE:
                continue
            if rel == "agents/openai.yaml":
                continue
            files.append((rel, path))
    return sorted(files)


def read(path):
    try:
        return open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def main():
    problems = []
    checked = 0
    for folder in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, folder)
        if not os.path.isdir(skill_dir):
            continue
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isfile(skill_md):
            continue
        skill_text = read(skill_md)
        files = support_files(skill_dir)
        for rel, path in files:
            checked += 1
            name = os.path.basename(rel)
            if name == "__init__.py":
                continue
            mentioned = rel in skill_text or name in skill_text
            if not mentioned:
                stem = os.path.splitext(name)[0]
                for other_rel, other_path in files:
                    if other_rel == rel:
                        continue
                    other_text = read(other_path)
                    if name in other_text or stem in other_text:
                        mentioned = True
                        break
            if not mentioned:
                problems.append(
                    "%s: SKILL.md does not mention %s" % (os.path.join("skills", folder), rel)
                )
    for problem in problems:
        print("error: " + problem)
    if problems:
        print("%d support file(s) not reachable from SKILL.md" % len(problems))
        return 1
    print("support files ok: %d files checked, 0 errors" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
