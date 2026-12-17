#!/usr/bin/env python3
"""Validate the whole skills collection against its contract.

Checks structure, frontmatter, READMEs, licences, evals, links, scripts and
generated files. Stdlib only. Exits 1 if any error is found.

    python tools/validate.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_index as bi  # noqa: E402

ROOT = bi.ROOT
SKILLS = bi.SKILLS_DIR
ERRORS = []
WARNINGS = []


def error(message):
    ERRORS.append(message)


def warn(message):
    WARNINGS.append(message)


def check_frontmatter_and_readmes():
    licences = bi.read_licences()
    readme_text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    for folder in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, folder)
        if not os.path.isdir(skill_dir):
            error("non-directory entry under skills/: " + folder)
            continue
        if not bi.KEBAB_RE.match(folder):
            error("skill folder name is not kebab-case: " + folder)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isfile(skill_md):
            error("missing SKILL.md: " + folder)
            continue
        raw = open(skill_md, encoding="utf-8", newline="").read().replace("\r\n", "\n")
        if not raw.startswith("---\n"):
            error("frontmatter must start on line 1: " + folder)
        try:
            fields = bi.frontmatter(skill_md)
        except SystemExit as exc:
            error("%s: %s" % (folder, exc))
            continue
        if not fields.get("name"):
            error("missing name in frontmatter: " + folder)
        description = fields.get("description", "")
        if not isinstance(description, str) or not description.strip():
            error("missing description in frontmatter: " + folder)
            description = ""
        else:
            if len(description) > 1024:
                error("description over 1024 chars: " + folder)
            if "<" in description or ">" in description:
                error("description contains angle brackets: " + folder)
            if not bi.has_trigger_clause(description):
                error("description lacks an explicit trigger clause: " + folder)

        readme_path = os.path.join(skill_dir, "README.md")
        if not os.path.isfile(readme_path):
            error("missing per-skill README.md: " + folder)
        else:
            text = open(readme_path, encoding="utf-8").read()
            licence = licences.get(folder)
            if licence:
                if licence["file"] not in text:
                    error("README does not mention licence file %s: %s" % (licence["file"], folder))
                if "Licence:" not in text:
                    error("README has no Licence line: " + folder)
            if "../../README.md" not in text:
                error("README lacks backlink to root index: " + folder)
            if "../../categories/" not in text:
                error("README lacks backlink to category page: " + folder)
            if "`SKILL.md`" not in text:
                error("README does not mention SKILL.md: " + folder)
            for marker in ("**What it does:**", "**When to load it:**", "**Category:**", "**Invocation:**", "**In the folder:**", "**Licence:**", "**Local changes:**", "**Related skills:**"):
                if marker not in text:
                    error("README missing %s: %s" % (marker, folder))

        licence = licences.get(folder)
        if not licence:
            error("missing LICENCES.md row: " + folder)
        else:
            if not os.path.isfile(os.path.join(skill_dir, licence["file"])):
                error("licence file %s missing: %s" % (licence["file"], folder))

        # openai.yaml consistency
        yaml_path = os.path.join(skill_dir, "agents", "openai.yaml")
        disable = str(fields.get("disable-model-invocation", "")).lower() == "true"
        if os.path.isfile(yaml_path):
            yaml_text = open(yaml_path, encoding="utf-8").read()
            match = re.search(r"allow_implicit_invocation:\s*(true|false)", yaml_text)
            if not match:
                error("agents/openai.yaml has no allow_implicit_invocation: " + folder)
            elif match.group(1) == "true" and disable:
                error("openai.yaml allows implicit invocation but SKILL.md disables it: " + folder)
            elif match.group(1) == "false" and not disable:
                warn("openai.yaml disables implicit invocation but SKILL.md does not set disable-model-invocation: " + folder)
        if "`" + folder + "`" not in readme_text:
            error("root README does not list skill: " + folder)

        # stray artifacts
        for base, dirs, files in os.walk(skill_dir):
            if "__pycache__" in dirs:
                error("__pycache__ present under: " + os.path.relpath(base, ROOT))
            for filename in files:
                if filename.endswith((".pyc", ".pyo")) or filename in (".DS_Store", "Thumbs.db"):
                    error("stray artifact: " + os.path.relpath(os.path.join(base, filename), ROOT))


def check_evals():
    for folder in sorted(os.listdir(SKILLS)):
        eval_path = os.path.join(SKILLS, folder, "evals", "evals.json")
        if not os.path.isfile(eval_path):
            error("missing evals/evals.json: " + folder)
            continue
        try:
            data = json.load(open(eval_path, encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            error("invalid JSON in %s: %s" % (os.path.relpath(eval_path, ROOT), exc))
            continue
        if data.get("skill_name") != folder:
            error("evals.json skill_name mismatch: " + folder)
        evals = data.get("evals")
        if not isinstance(evals, list) or not evals:
            error("evals.json has no evals: " + folder)
            continue
        seen_ids = set()
        for item in evals:
            if not isinstance(item, dict):
                error("eval entry is not an object: " + folder)
                continue
            for key in ("id", "prompt", "expected_output"):
                if key not in item:
                    error("eval missing %s in %s" % (key, folder))
            if "id" in item:
                marker = json.dumps(item["id"], sort_keys=True)
                if marker in seen_ids:
                    error("duplicate eval id in " + folder)
                seen_ids.add(marker)
            if "type" in item and item["type"] not in ("positive", "near_miss", "negative"):
                error("eval type must be positive, near_miss or negative in " + folder)
            if "should_trigger" in item and not isinstance(item["should_trigger"], bool):
                error("eval should_trigger must be a boolean in " + folder)
            for key in ("files", "expectations"):
                if key in item and not isinstance(item[key], list):
                    error("eval %s must be a list in %s" % (key, folder))
            if isinstance(item.get("files"), list):
                for rel in item["files"]:
                    target = os.path.normpath(os.path.join(SKILLS, folder, rel))
                    if not os.path.exists(target):
                        error("eval references missing file %s in %s" % (rel, folder))


def _strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def check_links():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        if os.path.relpath(base, ROOT).replace(os.sep, "/").startswith("templates"):
            continue
        for filename in files:
            if not filename.endswith(".md"):
                continue
            path = os.path.join(base, filename)
            text = _strip_code(open(path, encoding="utf-8", errors="replace").read())
            for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
                target = match.group(1).split("#")[0].strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1]
                resolved = os.path.normpath(os.path.join(base, target))
                if not os.path.exists(resolved):
                    error("broken link in %s -> %s" % (os.path.relpath(path, ROOT), match.group(1)))


def check_python_and_shell():
    for folder in sorted(os.listdir(SKILLS)):
        for base, dirs, files in os.walk(os.path.join(SKILLS, folder)):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for filename in files:
                path = os.path.join(base, filename)
                rel = os.path.relpath(path, ROOT)
                if filename.endswith(".py"):
                    try:
                        compile(open(path, encoding="utf-8").read(), path, "exec")
                    except SyntaxError as exc:
                        error("Python syntax error in %s: %s" % (rel, exc))
                elif filename.endswith(".sh") or filename == "pre-commit":
                    if os.name == "nt" and os.environ.get("STALLIONNZ_BASH_CHECK") != "1":
                        warn("shell syntax check skipped on Windows; use Git Bash or CI, or set STALLIONNZ_BASH_CHECK=1: " + rel)
                        continue
                    try:
                        result = subprocess.run(
                            ["bash", "-n", path], capture_output=True, text=True
                        )
                        if result.returncode != 0:
                            error("shell syntax error in %s: %s" % (rel, result.stderr.strip()))
                    except FileNotFoundError:
                        warn("bash not available; skipped shell syntax check for " + rel)
                elif filename.endswith(".json"):
                    try:
                        json.load(open(path, encoding="utf-8"))
                    except Exception as exc:  # noqa: BLE001
                        error("invalid JSON in %s: %s" % (rel, exc))


def check_provenance():
    path = os.path.join(ROOT, "provenance.json")
    if not os.path.isfile(path):
        error("missing provenance.json")
        return
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        error("invalid provenance.json: %s" % exc)
        return
    entries = data.get("skills", {})
    for folder in sorted(os.listdir(SKILLS)):
        if folder not in entries:
            error("provenance.json missing entry: " + folder)
            continue
        entry = entries[folder]
        for key in ("source", "licence_file", "local_modifications"):
            if key not in entry:
                error("provenance.json entry for %s missing %s" % (folder, key))
        if not isinstance(entry.get("local_modifications"), list):
            error("provenance.json local_modifications must be a list: " + folder)
        readme_path = os.path.join(SKILLS, folder, "README.md")
        if os.path.isfile(readme_path):
            readme_text = open(readme_path, encoding="utf-8").read()
            match = re.search(r"\*\*Local changes:\*\*\s*(.+)", readme_text)
            line = match.group(1).strip().rstrip(".") if match else ""
            expected = "; ".join(entry.get("local_modifications", [])) if entry.get("local_modifications") else "none"
            if line != expected:
                error("README Local changes line is out of sync with provenance.json: " + folder)
    known = set(os.listdir(SKILLS))
    for name in sorted(entries):
        if name not in known:
            error("provenance.json lists a skill folder that does not exist: " + name)


def check_docs_and_root():
    required = [
        "LICENSE",
        ".gitattributes",
        ".editorconfig",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "CODE_OF_CONDUCT.md",
        "PROVENANCE.md",
        "catalog.json",
        "schemas/skill-frontmatter.schema.json",
        "docs/choosing-a-skill.md",
        "docs/glossary.md",
        "docs/recipes.md",
        "docs/compatibility.md",
        "docs/EVALS.md",
        "docs/HEALTH.md",
        "docs/REFRESHING.md",
        "docs/MAINTENANCE.md",
        "docs/DEPRECATIONS.md",
        "TESTED.md",
        "schemas/eval.schema.json",
        "docs/decisions/0002-naming-evals-and-docs.md",
        "docs/smoke-test.md",
        "rules/guardrails.md",
        "docs/decisions/0001-repository-structure.md",
        "templates/SKILL_README_TEMPLATE.md",
        ".github/workflows/check.yml",
        "Makefile",
        ".github/PULL_REQUEST_TEMPLATE.md",
        ".github/ISSUE_TEMPLATE/bug_report.md",
        ".github/ISSUE_TEMPLATE/new_skill.md",
    ]
    for rel in required:
        if not os.path.isfile(os.path.join(ROOT, rel)):
            error("missing repository file: " + rel)
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    count = len([d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))])
    if str(count) + " skills" not in readme:
        error("root README does not state the current skill count (%d skills)" % count)
    # .gitignore hygiene
    ignore = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read()
    for pattern in ("__pycache__/", "*.py[cod]", ".venv/", "node_modules/"):
        if pattern not in ignore:
            warn(".gitignore missing expected pattern: " + pattern)


def check_generated():
    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "build_index.py"), "--check", "--strict"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        for line in (result.stdout + result.stderr).strip().splitlines():
            error("generated files: " + line)


HUGE_SKILL_EXCEPTIONS = set()
PROMPT_BUDGET_LINES = 200
AMERICAN_SPELLINGS = [
    "organize", "organized", "organization", "prioritize", "prioritized",
    "optimize", "optimized", "optimization", "behavior", "behaviors",
    "color", "colors", "center", "centered", "analyze", "analyzed",
    "customize", "customized", "favorite", "favorites", "canceled",
]


def check_hygiene_and_style():
    # Oversized SKILL.md exception list + shebangs + fixture hygiene + house style
    for folder in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, folder)
        if not os.path.isdir(skill_dir):
            continue
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if os.path.isfile(skill_md):
            lines = len(open(skill_md, encoding="utf-8").read().splitlines())
            if lines > 400 and folder not in HUGE_SKILL_EXCEPTIONS:
                error("SKILL.md over 400 lines without documented exception: %s (%d)" % (folder, lines))
            elif lines > PROMPT_BUDGET_LINES:
                warn("SKILL.md over %d lines may waste prompt budget: %s (%d)" % (PROMPT_BUDGET_LINES, folder, lines))
        scripts_dir = os.path.join(skill_dir, "scripts")
        if os.path.isdir(scripts_dir):
            for base, dirs, files in os.walk(scripts_dir):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for fn in files:
                    if fn == "__init__.py":
                        continue
                    if fn.endswith((".py", ".sh")) or fn == "pre-commit":
                        path = os.path.join(base, fn)
                        first = open(path, encoding="utf-8", errors="replace").readline()
                        if not first.startswith("#!"):
                            error("missing shebang: " + os.path.relpath(path, ROOT))
        for fixture_name in ("fixtures", "files"):
            fixture_dir = os.path.join(skill_dir, "evals", fixture_name)
            if os.path.isdir(fixture_dir):
                has_readme = False
                for _b, _d, _f in os.walk(fixture_dir):
                    if "README.md" in _f:
                        has_readme = True
                        break
                if not has_readme:
                    error("fixture directory has no README.md: " + os.path.relpath(fixture_dir, ROOT))
                for base, dirs, files in os.walk(fixture_dir):
                    for fn in files:
                        path = os.path.join(base, fn)
                        rel = os.path.relpath(path, ROOT)
                        if os.path.islink(path):
                            target = os.path.realpath(path)
                            if not target.startswith(os.path.realpath(ROOT) + os.sep):
                                error("symlink escapes repository: " + rel)
                        if fn == ".env" or fn.startswith(".env."):
                            error("env file inside fixture: " + rel)
                        if fn.endswith((".pem", ".key")):
                            error("key-like file inside fixture: " + rel)
    # Repo-wide stray symlinks / env files / large unexpected files
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        for fn in files:
            path = os.path.join(base, fn)
            rel = os.path.relpath(path, ROOT)
            if os.path.islink(path):
                target = os.path.realpath(path)
                if not target.startswith(os.path.realpath(ROOT) + os.sep):
                    error("symlink escapes repository: " + rel)
            if fn == ".env" or fn.startswith(".env."):
                error("env file tracked in repository: " + rel)
    # House style: README skill purpose rows end with a full stop (quotes allowed)
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    for line in readme.splitlines():
        if line.startswith("| `"):
            cells = line.split("|")
            if len(cells) >= 3:
                purpose = cells[2].strip()
                stripped = purpose.strip('"').strip("'").strip()
                if stripped and not stripped.endswith("."):
                    error("README skill purpose does not end with a full stop: " + cells[1].strip())
    # British spelling warning on repo-owned docs/tools/templates
    owned = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "skills", "categories")]
        for fn in files:
            if fn.endswith((".md", ".py", ".sh", ".json", ".yaml", ".yml")) and os.path.dirname(os.path.relpath(os.path.join(base, fn), ROOT)) in ("", ".", "docs", "tools", "templates", "schemas") or os.path.relpath(os.path.join(base, fn), ROOT).startswith(("docs/", "tools/", "templates/", "schemas/")):
                owned.append(os.path.join(base, fn))
    skip = {"LICENSES.md", "PROVENANCE.md", "catalog.json", "provenance.json", "validate.py"}
    for path in sorted(set(owned)):
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        if os.path.basename(path) in skip or rel in ("docs/EVALS.md", "docs/HEALTH.md", "schemas/skill-frontmatter.schema.json", "schemas/eval.schema.json"):
            continue
        text = open(path, encoding="utf-8", errors="ignore").read()
        text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", " ", text)
        text = re.sub(r"\]\([^)]*\)", "]", text).lower()
        for word in AMERICAN_SPELLINGS:
            if re.search(r"\b" + re.escape(word) + r"\b", text):
                warn("possible US spelling '%s' in %s" % (word, rel))


def main():
    check_frontmatter_and_readmes()
    check_evals()
    check_links()
    check_python_and_shell()
    check_provenance()
    check_docs_and_root()
    check_hygiene_and_style()
    check_generated()
    for message in WARNINGS:
        print("warning: " + message)
    for message in ERRORS:
        print("error: " + message)
    skills = len([d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))])
    if ERRORS:
        print("\nvalidation failed: %d error(s), %d warning(s)" % (len(ERRORS), len(WARNINGS)))
        return 1
    print("validation passed: %d skills, 0 errors, %d warning(s)" % (skills, len(WARNINGS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
