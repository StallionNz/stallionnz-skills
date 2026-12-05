#!/usr/bin/env python3
"""Build (or check) the per-category index pages under categories/.

The README is the single source of truth for which skill sits in which
category and what its one-line purpose is. Each skill's own SKILL.md
supplies the trigger text ("load it when ...", taken from its frontmatter
description). Run after adding, moving or renaming a skill:

    python tools/build_index.py           # write categories/*.md
    python tools/build_index.py --check   # exit 1 if they are stale
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
CATEGORIES = os.path.join(ROOT, "categories")

SECTION_RE = re.compile(r"^### (.+?) \((\d+)\)\s*$")
ROW_RE = re.compile(r"^\| `([^`]+)` \| (.*?) \|\s*$")

# One paragraph per category: what this group is for and when to start here.
INTROS = {
    "docs-specs-and-planning": (
        "Decide what to build and get it written down before any code moves: turn a "
        "conversation into a spec, break that spec into tickets, map a chunk of work too "
        "big for one session, sharpen a plan by being grilled about it, and keep the living "
        "project docs honest against the code."
    ),
    "session-continuity": (
        "Carry work across a context limit, a dropped session or a message that did not land: "
        "write a handoff, resume from verified state, or re-pitch the last thing you said."
    ),
    "conductor-tracks": (
        "Bootstrap and run the Conductor spec-driven framework: set the repo up once, "
        "scaffold a feature/refactor/bugfix track, then verify and archive it when it ships."
    ),
    "review-audit-and-debugging": (
        "Check work before it ships and work out why something is broken: two-axis reviews, "
        "whole-repo audits, prioritised improvement and architecture reports, and diagnosis "
        "before any fix is proposed."
    ),
    "design-and-ui": (
        "Set a visual direction and hold it: distinctive design choices, interface polish and "
        "motion, editorial minimalism, and a hard gate against templated UI."
    ),
    "python": (
        "Write, organise, test and speed up Python: style and docstrings, error handling, "
        "project layout and public API, pytest, profiling, and splitting an oversized module."
    ),
    "typescript-tooling-and-git": (
        "The tooling around a codebase: deep module boundaries and dependency rules in "
        "TypeScript, test type assertions, commit gates, git guardrails, merge conflicts and "
        "exercise scaffolding."
    ),
    "skill-authoring-and-writing": (
        "Write the documents agents read, and the skills themselves: skill creation and evals, "
        "frontmatter and progressive disclosure, plus the fragments -> beats -> shape writing flow."
    ),
    "research-and-platform": (
        "Go and find something out, or drive a platform: sourced research filed into the repo, "
        "human-in-the-loop wizards, the android CLI, Foundry agents, browser automation and AI "
        "features."
    ),
    "claude-flow-v3": (
        "claude-flow v3 build-out across its ADRs: core implementation, DDD, deep integration, "
        "MCP, memory, performance, security, swarm coordination and CLI modernisation."
    ),
    "github-orchestration": (
        "Run GitHub work with swarm coordination: code review, multi-repo sync, project boards, "
        "releases and Actions workflows."
    ),
    "agents-memory-and-swarms": (
        "Agent memory and multi-agent orchestration: AgentDB (advanced, learning, memory, "
        "optimization, vector search), ReasoningBank, swarms, streams, SPARC, hooks and pair "
        "programming."
    ),
}

TRIGGER_LIMIT = 190


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def clean(text):
    text = re.sub(r"\s+", " ", text).strip().strip('"').strip("'")
    return text.replace("|", "\\|")


def trigger_of(description):
    """Short 'load it when' text: the trigger clause of the description.

    Sliced from its "Use when ..." clause when there is one; otherwise the
    description itself, which is already the trigger (some are one sentence,
    some a bare phrase). Em dashes survive because they carry the detail:
    cutting at a full stop would leave "Stop." for a two-sentence trigger.
    """
    text = clean(description)
    match = re.search(r"\b(Use (?:it )?when|USE FOR:)\b", text)
    if match:
        text = text[match.start() :]
    text = text.rstrip()
    if len(text) > TRIGGER_LIMIT:
        text = text[:TRIGGER_LIMIT].rsplit(" ", 1)[0] + " …"
    return text


def frontmatter(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    if not text.startswith("---"):
        raise SystemExit("no frontmatter: " + path)
    head = text.split("---", 2)[1].splitlines()
    fields, key = {}, None
    for line in head:
        if re.match(r"^[A-Za-z_-]+:", line):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
        elif key and line.strip():
            fields[key] += " " + line.strip()
    return fields


def read_readme():
    with open(README, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    sections, current = [], None
    for line in lines:
        section = SECTION_RE.match(line)
        if section:
            current = {"title": section.group(1), "claimed": int(section.group(2)), "skills": []}
            sections.append(current)
            continue
        row = ROW_RE.match(line)
        if row and current is not None:
            current["skills"].append((row.group(1), row.group(2).strip()))
    return sections


def build():
    sections = read_readme()
    problems = []
    seen = {}
    pages = {}

    for section in sections:
        slug = slugify(section["title"])
        if slug not in INTROS:
            problems.append("no intro for category: " + section["title"])
        if len(section["skills"]) != section["claimed"]:
            problems.append(
                "%s claims %d skills, lists %d"
                % (section["title"], section["claimed"], len(section["skills"]))
            )
        rows = []
        for name, purpose in section["skills"]:
            if name in seen:
                problems.append("duplicate skill in README: " + name)
            seen[name] = slug
            skill_file = os.path.join(ROOT, "skills", name, "SKILL.md")
            if not os.path.exists(skill_file):
                problems.append("README lists a missing skill folder: " + name)
                continue
            # The folder name is the addressable id; a vendored pack's frontmatter
            # `name` is often a display name ("V3 Core Implementation"), so they
            # are allowed to differ and nothing here renames either one.
            fields = frontmatter(skill_file)
            rows.append(
                (name, purpose, trigger_of(fields.get("description", "")), len(rows) + 1)
            )
        pages[slug] = (section, rows)

    folders = sorted(
        os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md"))
    )
    for name in folders:
        if name not in seen:
            problems.append("skill folder missing from README: " + name)
    if len(folders) != len(seen):
        problems.append("README lists %d skills, repo has %d" % (len(seen), len(folders)))

    titles = [s["title"] for s in sections]
    if len(titles) != len(set(titles)):
        problems.append("duplicate category heading in README")

    return sections, pages, problems, folders


def render_page(section, rows):
    slug = slugify(section["title"])
    out = ["# " + section["title"], ""]
    out.append(INTROS.get(slug, "Skills in this group."))
    out.append("")
    out.append("%d skills. [Back to the index](README.md) · [All skills](../README.md)" % len(rows))
    out.append("")
    install = " ".join("--skill %s" % name for name, _, _, _ in rows)
    out.append("```bash")
    out.append("npx skills add StallionNz/stallionnz-skills " + install)
    out.append("```")
    out.append("")
    out.append("| # | Skill | What it's for | Load it when |")
    out.append("| --- | --- | --- | --- |")
    for name, purpose, trigger, index in rows:
        out.append(
            "| %d | [`%s`](../skills/%s/SKILL.md) | %s | %s |"
            % (index, name, name, clean(purpose), trigger or "—")
        )
    out.append("")
    out.append(
        "Each link opens that skill's `SKILL.md`: frontmatter plus the instructions themselves. "
        "Read the one you pick, not the whole folder."
    )
    out.append("")
    return "\n".join(out)


def render_index(sections, counts):
    total = sum(counts.values())
    out = ["# Categories", ""]
    out.append(
        "The %d skills in [the root index](../README.md), split into %d groups. Start with the "
        "group that matches the job, then load the one skill you need." % (total, len(sections))
    )
    out.append("")
    out.append("| Category | Skills | Use it for |")
    out.append("| --- | --- | --- |")
    for section in sections:
        slug = slugify(section["title"])
        intro = INTROS.get(slug, "Skills in this group.")
        first = re.split(r"(?<=\.)\s", intro)[0]
        out.append("| [%s](%s.md) | %d | %s |" % (section["title"], slug, counts[slug], first))
    out.append("")
    out.append("## Finding a skill in three steps")
    out.append("")
    out.append("1. **Root README** (`../README.md`) lists every skill with a one-line purpose, grouped the same way as above.")
    out.append("2. **Category page** (this folder) narrows to one group and gives each skill its trigger and a link.")
    out.append("3. **`skills/<name>/SKILL.md`** is the skill itself — frontmatter plus instructions, sometimes with `scripts/`, `references/` and `assets/` beside it.")
    out.append("")
    out.append("Regenerate these pages after changing the README or a skill's frontmatter:")
    out.append("")
    out.append("```bash")
    out.append("python tools/build_index.py")
    out.append("```")
    out.append("")
    return "\n".join(out)


def main():
    check = "--check" in sys.argv[1:]
    sections, pages, problems, folders = build()
    if problems:
        for problem in problems:
            print("error: " + problem)
        return 1

    counts = {slug: len(rows) for slug, (_, rows) in pages.items()}
    outputs = {
        os.path.join(CATEGORIES, slug + ".md"): render_page(section, rows)
        for slug, (section, rows) in pages.items()
    }
    outputs[os.path.join(CATEGORIES, "README.md")] = render_index(sections, counts)

    stale = []
    for path, content in sorted(outputs.items()):
        existing = None
        if os.path.exists(path):
            with open(path, encoding="utf-8", newline="") as handle:
                existing = handle.read().replace("\r\n", "\n")
        if existing != content:
            stale.append(path)
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(content)

    if check:
        if stale:
            for path in stale:
                print("stale: " + os.path.relpath(path, ROOT))
            print("run: python tools/build_index.py")
            return 1
        print("categories up to date: %d pages, %d skills" % (len(pages), len(folders)))
        return 0

    for path in stale:
        print("wrote " + os.path.relpath(path, ROOT))
    print("%d skills across %d categories" % (len(folders), len(pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
