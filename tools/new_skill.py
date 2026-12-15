#!/usr/bin/env python3
"""Create a new skill folder and add it to README.md.

    python tools/new_skill.py my-skill --category python \
        --purpose "One-line purpose." \
        --trigger "Use when ..."

It creates skills/<name>/{SKILL.md,README.md,evals/evals.json}. It adds the
README table row under the matching category, updates the category and total
counts, and regenerates the index. It does NOT invent a licence or source.
Add a real licence file and a LICENCES.md row yourself. Or use an in-house
MIT licence if you own the work.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_index as bi  # noqa: E402


README_TEMPLATE = """# {name}

**What it does:** {purpose}

**When to load it:** {trigger}

**Category:** {category} · **Install:** `npx skills add StallionNz/stallionnz-skills --skill {name}`

**In the folder:** `SKILL.md`, `evals/` (1 file).

**Licence:** TODO — add a licence file and a row in `LICENCES.md`.

Part of [the root index](../../README.md) · [{category} category page](../../categories/{slug}.md).

See also: [`docs/choosing-a-skill.md`](../../docs/choosing-a-skill.md).

The instructions are in [SKILL.md](SKILL.md) — read that when you want the skill to run. This page is only a plain-English summary.
"""


SKILL_TEMPLATE = """---
name: {name}
description: {purpose} {trigger}
---

# {title}

<!-- Write the procedure: prerequisites, numbered steps, output contract,
stop conditions, and when not to use this skill. Keep it concise and move
long reference material into references/. -->
"""


def main():
    parser = argparse.ArgumentParser(description="Scaffold a new skill.")
    parser.add_argument("name")
    parser.add_argument("--category", required=True)
    parser.add_argument("--purpose", required=True)
    parser.add_argument("--trigger", required=True)
    args = parser.parse_args()

    name = args.name
    if not bi.KEBAB_RE.match(name):
        print("error: skill name must be kebab-case")
        return 1
    skill_dir = os.path.join(bi.SKILLS_DIR, name)
    if os.path.exists(skill_dir):
        print("error: skill already exists: " + name)
        return 1

    readme_path = os.path.join(ROOT, "README.md")
    lines = open(readme_path, encoding="utf-8").read().splitlines()
    section_index = None
    for index, line in enumerate(lines):
        match = bi.SECTION_RE.match(line)
        if match and match.group(1) == args.category:
            section_index = index
            break
    if section_index is None:
        print("error: category heading not found in README.md: " + args.category)
        return 1

    os.makedirs(os.path.join(skill_dir, "evals"), exist_ok=True)
    with open(os.path.join(skill_dir, "SKILL.md"), "w", encoding="utf-8") as handle:
        handle.write(
            SKILL_TEMPLATE.format(
                name=name,
                purpose=args.purpose.rstrip(".") + ".",
                trigger=args.trigger,
                title=name.replace("-", " ").title(),
            )
        )
    slug = bi.slugify(args.category)
    with open(os.path.join(skill_dir, "README.md"), "w", encoding="utf-8") as handle:
        handle.write(
            README_TEMPLATE.format(
                name=name,
                purpose=args.purpose.rstrip(".") + ".",
                trigger=args.trigger,
                category=args.category,
                slug=slug,
            )
        )
    eval_data = {
        "skill_name": name,
        "evals": [
            {
                "id": 1,
                "prompt": args.trigger.replace("Use when ", "I need to: ").replace("Use whenever ", "I need to: ").strip(),
                "expected_output": "Applies the workflow in SKILL.md for: " + args.purpose.rstrip("."),
                "expectations": [
                    "Follows the steps in SKILL.md",
                    "Produces the outputs the skill defines",
                    "States assumptions and limitations",
                ],
            }
        ],
    }
    with open(os.path.join(skill_dir, "evals", "evals.json"), "w", encoding="utf-8") as handle:
        handle.write(__import__("json").dumps(eval_data, indent=2) + "\n")

    # Insert README row before the blank line after the table.
    insert_at = section_index + 1
    while insert_at < len(lines) and (lines[insert_at].strip() == "" or lines[insert_at].startswith("|")):
        insert_at += 1
    # Back up to after the last table row in this section.
    row_at = insert_at
    while row_at > section_index + 1 and not lines[row_at - 1].startswith("| "):
        row_at -= 1
    lines.insert(row_at, "| `%s` | %s |" % (name, args.purpose.strip()))

    # Bump the category count in its heading and the intro total.
    heading = bi.SECTION_RE.match(lines[section_index])
    count = int(heading.group(2)) + 1
    lines[section_index] = "### %s (%d)" % (args.category, count)
    for index, line in enumerate(lines):
        if re.search(r"\b\d+ skills\b", line) and index != section_index:
            lines[index] = re.sub(r"\b(\d+) skills\b", lambda m: "%d skills" % (int(m.group(1)) + 1), line, count=1)
            break
    open(readme_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")

    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "build_index.py")], text=True
    )
    print("\nCreated skills/%s/." % name)
    print("Next: add a real licence file, add/update its LICENCES.md row and provenance.json entry, then run python tools/validate.py.")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
