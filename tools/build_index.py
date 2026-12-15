#!/usr/bin/env python3
"""Build (or check) the per-category index pages under categories/ and the catalog.

The README is the single source of truth for which skill sits in which
category and what its one-line purpose is. Each skill's own SKILL.md
supplies the description and trigger text ("Use when ...", "Use whenever ...",
"Use for ...", taken from its frontmatter description). Run after adding,
moving or renaming a skill:

    python tools/build_index.py           # write categories/*.md and catalog.json
    python tools/build_index.py --check   # exit 1 if any generated file is stale
    python tools/build_index.py --strict  # also fail on contract problems
"""

from __future__ import annotations

import glob
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
CATEGORIES = os.path.join(ROOT, "categories")
LICENCES = os.path.join(ROOT, "LICENCES.md")
CATALOG = os.path.join(ROOT, "catalog.json")
SKILLS_DIR = os.path.join(ROOT, "skills")

SECTION_RE = re.compile(r"^### (.+?) \((\d+)\)\s*$")
ROW_RE = re.compile(r"^\| `([^`]+)` \| (.*?) \|\s*$")
TRIGGER_RE = re.compile(r"\b(?:Use (?:this skill |it )?(?:when|whenever|for)|USE FOR:)\b")
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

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
        "resume from verified state, or re-pitch the last thing you said."
    ),
    "dj-tracks": (
        "Bootstrap and run the DJ spec-driven framework: set the repo up once, "
        "scaffold a feature/refactor/bugfix track, then verify and archive it when it ships."
    ),
    "review-testing-and-debugging": (
        "Check work before it ships and work out why something is broken: two-axis reviews, "
        "whole-repo audits, prioritised improvement and architecture reports, and diagnosis "
        "and testing discipline before any fix is proposed."
    ),
    "design-and-ui": (
        "Set a visual direction and hold it: distinctive design choices, interface polish and "
        "motion, and a hard gate against templated UI."
    ),
    "python": (
        "Write, organise, test and speed up Python: style and docstrings, error handling, "
        "project layout and public API, pytest, profiling, and splitting an oversized module."
    ),
    "typescript-tooling-and-git": (
        "The tooling around a codebase: deep module boundaries and dependency rules in "
        "TypeScript, test type assertions, commit gates, merge conflicts and "
        "exercise scaffolding."
    ),
    "skill-authoring-and-writing": (
        "Write the documents agents read, and the skills themselves: skill creation and evals, "
        "frontmatter and progressive disclosure, plus the fragments -> beats -> shape writing flow."
    ),
    "research-and-platform": (
        "Go and find something out, or drive a platform: sourced research filed into the repo, "
        "human-in-the-loop wizards, the android CLI and AI features."
    ),
}


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def clean(text):
    text = re.sub(r"\s+", " ", text).strip().strip('"').strip("'")
    return text.replace("|", "\\|")


def _unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    return value


def frontmatter(path):
    """Parse the top-level frontmatter fields without requiring PyYAML.

    Handles plain and quoted scalars, CRLF, values containing colons, and
    nested mappings (kept as nested dicts, e.g. metadata).
    """
    with open(path, encoding="utf-8", newline="") as handle:
        text = handle.read().replace("\r\n", "\n")
    if not text.startswith("---\n") and text != "---":
        raise SystemExit("no frontmatter: " + path)
    end = text.find("\n---", 3)
    if end == -1:
        raise SystemExit("unterminated frontmatter: " + path)
    fields, key = {}, None
    for line in text[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in (" ", "\t"):
            if key is None:
                continue
            stripped = line.strip()
            if ":" in stripped:
                subkey, _, subvalue = stripped.partition(":")
                if isinstance(fields.get(key), dict):
                    fields[key][subkey.strip()] = _unquote(subvalue)
                else:
                    fields[key] = (fields[key] + " " + stripped).strip()
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            raise SystemExit("bad frontmatter line in %s: %s" % (path, line))
        key = match.group(1).strip()
        raw = match.group(2).strip()
        if raw in ("", "|", ">", "|-", ">-"):
            fields[key] = {}
        else:
            fields[key] = _unquote(raw)
    return fields


def trigger_of(description):
    """Return the trigger clause of a description, untruncated.

    Slices from "Use when/whenever/for" or "USE FOR:"; if no clause exists,
    returns the cleaned description as the trigger.
    """
    text = clean(description)
    match = TRIGGER_RE.search(text)
    if match:
        text = text[match.start():]
    return text.rstrip()


def has_trigger_clause(description):
    return bool(TRIGGER_RE.search(description or ""))


def read_licences():
    """Map skill name -> licence fields from LICENCES.md."""
    rows = {}
    if not os.path.exists(LICENCES):
        return rows
    with open(LICENCES, encoding="utf-8") as handle:
        for line in handle.read().splitlines():
            match = re.match(
                r"^\|\s*`([^`]+)`\s*\|\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$",
                line,
            )
            if match:
                rows[match.group(1)] = {
                    "name": match.group(2).strip(),
                    "file": match.group(3).strip(),
                    "source": match.group(4).strip(),
                    "copyright": match.group(5).strip(),
                }
    return rows


def read_readme():
    with open(README, encoding="utf-8") as handle:
        lines = handle.read().replace("\r\n", "\n").splitlines()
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


def skill_folder_details(name):
    folder = os.path.join(SKILLS_DIR, name)
    files = []
    for base, dirs, filenames in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for filename in sorted(filenames):
            if filename.endswith((".pyc", ".pyo")):
                continue
            rel = os.path.relpath(os.path.join(base, filename), folder).replace(os.sep, "/")
            files.append(rel)
    return sorted(files)


def build(strict=False):
    sections = read_readme()
    licences = read_licences()
    problems = []
    warnings = []
    seen = {}
    pages = {}
    catalog_skills = []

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
            if not KEBAB_RE.match(name):
                problems.append("skill name is not kebab-case: " + name)
            skill_file = os.path.join(SKILLS_DIR, name, "SKILL.md")
            if not os.path.exists(skill_file):
                problems.append("README lists a missing skill folder: " + name)
                continue
            try:
                fields = frontmatter(skill_file)
            except SystemExit as exc:
                problems.append(str(exc))
                continue
            description = fields.get("description", "")
            if isinstance(description, dict):
                description = ""
            if not description:
                problems.append("missing description in frontmatter: " + name)
                description = ""
            if not has_trigger_clause(description):
                message = "no explicit trigger clause (Use when/whenever/for) in: " + name
                if strict:
                    problems.append(message)
                else:
                    warnings.append(message)
            if "\n" in description:
                problems.append("description is not a single line: " + name)
            if len(description) > 1024:
                problems.append("description exceeds 1024 characters: " + name)
            trigger = trigger_of(description)
            rows.append((name, purpose, trigger, len(rows) + 1))
            files = skill_folder_details(name)
            licence = licences.get(name)
            if licence is None:
                message = "missing LICENCES.md row: " + name
                if strict:
                    problems.append(message)
                else:
                    warnings.append(message)
            elif licence["file"] not in files:
                problems.append(
                    "LICENCES.md lists %s for %s but the file is missing" % (licence["file"], name)
                )
            readme_path = os.path.join(SKILLS_DIR, name, "README.md")
            if not os.path.exists(readme_path):
                problems.append("missing per-skill README.md: " + name)
            catalog_skills.append(
                {
                    "name": name,
                    "category": section["title"],
                    "category_slug": slug,
                    "purpose": purpose,
                    "description": description,
                    "trigger": trigger,
                    "path": "skills/" + name,
                    "files": files,
                    "licence": licence,
                    "has_eval": "evals/evals.json" in files,
                    "has_openai_yaml": "agents/openai.yaml" in files,
                    "disable_model_invocation": str(
                        fields.get("disable-model-invocation", "")
                    ).lower() == "true",
                }
            )
        pages[slug] = (section, rows)

    folder_names = sorted(
        os.path.basename(os.path.dirname(p))
        for p in glob.glob(os.path.join(SKILLS_DIR, "*", "SKILL.md"))
    )
    for name in folder_names:
        if name not in seen:
            problems.append("skill folder missing from README: " + name)

    total_claimed = sum(section["claimed"] for section in sections)
    if total_claimed != len(folder_names):
        problems.append("README category totals (%d) do not match skill folders (%d)" % (total_claimed, len(folder_names)))

    titles = [s["title"] for s in sections]
    if len(titles) != len(set(titles)):
        problems.append("duplicate category heading in README")

    # Stale pages left behind by a renamed category.
    expected_pages = {slug + ".md" for slug in pages} | {"README.md"}
    if os.path.isdir(CATEGORIES):
        for filename in sorted(os.listdir(CATEGORIES)):
            if filename.endswith(".md") and filename not in expected_pages:
                problems.append("stale category page not generated by README: " + filename)

    catalog = {
        "schema": "stallionnz-skills/catalog/1",
        "generated_by": "tools/build_index.py",
        "skill_count": len(folder_names),
        "category_count": len(sections),
        "skills": sorted(catalog_skills, key=lambda item: item["name"]),
    }

    return sections, pages, problems, warnings, folder_names, catalog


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
        "Read the one you pick, not the whole folder. See [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md) "
        "for related-skill disambiguation."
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
    out.append("For picking between overlapping skills, see [`docs/choosing-a-skill.md`](../docs/choosing-a-skill.md).")
    out.append("")
    out.append("Regenerate these pages after changing the README or a skill's frontmatter:")
    out.append("")
    out.append("```bash")
    out.append("python tools/build_index.py")
    out.append("```")
    out.append("")
    return "\n".join(out)


def render_health(catalog, provenance_path):
    import json as _json
    provenance = {}
    if os.path.exists(provenance_path):
        try:
            provenance = _json.load(open(provenance_path, encoding="utf-8")).get("skills", {})
        except Exception:
            provenance = {}
    skills = catalog["skills"]
    out = ["# Skill health", "", "Generated by `tools/build_index.py` from README.md, frontmatter, licences and provenance. Do not hand-edit.", "", "| Skill | Category | Trigger | Eval | openai.yaml | Licence | Local changes |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for item in skills:
        name = item["name"]
        lic = item.get("licence") or {}
        mods = provenance.get(name, {}).get("local_modifications", [])
        out.append(
            "| [`%s`](../skills/%s/SKILL.md) | %s | %s | %s | %s | %s | %s |"
            % (
                name,
                name,
                item["category"],
                "yes" if item.get("trigger") else "no",
                "curated" if item.get("has_eval") and not _is_baseline(SKILLS_DIR, name) else ("baseline" if item.get("has_eval") else "missing"),
                "yes" if item.get("has_openai_yaml") else "no",
                ("%s (`%s`)" % (lic.get("name", "?"), lic.get("file", "?"))) if lic else "missing",
                ("yes (%d)" % len(mods)) if mods else "none",
            )
        )
    out.append("")
    return "\n".join(out)


def _is_baseline(skills_dir, name):
    import json as _json
    path = os.path.join(skills_dir, name, "evals", "evals.json")
    if not os.path.isfile(path):
        return False
    try:
        items = _json.load(open(path, encoding="utf-8")).get("evals", [])
    except Exception:
        return False
    return bool(items) and all(item.get("baseline") for item in items)


def main():
    args = sys.argv[1:]
    check = "--check" in args
    strict = "--strict" in args
    sections, pages, problems, warnings, folders, catalog = build(strict=strict)
    for warning in warnings:
        print("warning: " + warning)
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
    outputs[CATALOG] = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    outputs[os.path.join(ROOT, "docs", "HEALTH.md")] = render_health(
        catalog, os.path.join(ROOT, "provenance.json")
    )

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
        print("index up to date: %d pages, %d skills, catalog.json" % (len(pages), len(folders)))
        return 0

    for path in stale:
        print("wrote " + os.path.relpath(path, ROOT))
    print("%d skills across %d categories" % (len(folders), len(pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
