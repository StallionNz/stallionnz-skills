#!/usr/bin/env python3
"""Validate eval specifications and run fixed smoke checks.

Full agent-in-the-loop evals require a model harness and are not executed
here. This runner validates every eval file and runs the script and fixture
checks that work offline with the Python standard library.

    python tools/run_evals.py            # validate + smoke checks
    python tools/run_evals.py --list     # list eval coverage
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
FAILURES = []


def run(cmd, cwd=None, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)


def check_evals_present():
    missing = []
    total = 0
    for folder in sorted(os.listdir(SKILLS)):
        path = os.path.join(SKILLS, folder, "evals", "evals.json")
        if not os.path.isfile(path):
            missing.append(folder)
            continue
        try:
            data = json.load(open(path, encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            FAILURES.append("%s: invalid evals.json: %s" % (folder, exc))
            continue
        if data.get("skill_name") != folder:
            FAILURES.append("%s: eval skill_name mismatch" % folder)
        positives = 0
        near_misses = 0
        for item in data.get("evals", []):
            total += 1
            for key in ("id", "prompt", "expected_output"):
                if key not in item:
                    FAILURES.append("%s: eval missing %s" % (folder, key))
            kind = item.get("type", "positive")
            trigger = item.get("should_trigger")
            if kind not in ("positive", "near_miss", "negative"):
                FAILURES.append("%s: eval type must be positive, near_miss or negative" % folder)
            if not isinstance(trigger, bool):
                FAILURES.append("%s: eval should_trigger must be true or false" % folder)
            elif trigger != (kind == "positive"):
                FAILURES.append("%s: eval should_trigger does not match type %s" % (folder, kind))
            if trigger is True:
                positives += 1
            elif kind in ("near_miss", "negative"):
                near_misses += 1
        if positives == 0:
            FAILURES.append("%s: needs at least one positive eval" % folder)
        if near_misses == 0:
            FAILURES.append("%s: needs at least one near-miss or negative eval" % folder)
    if missing:
        FAILURES.append("skills without evals/evals.json: " + ", ".join(missing))
    return total, missing


def check_living_docs_fixture():
    skill = os.path.join(SKILLS, "living-docs-check")
    script = os.path.join(skill, "scripts", "check_docs.py")
    fixture = os.path.join(skill, "evals", "fixtures", "drift")
    config = os.path.join(fixture, "docs_check.json")
    result = run([sys.executable, script, "--root", fixture, "--config", config])
    if result.returncode != 1:
        FAILURES.append(
            "living-docs-check fixture should exit 1, got %d: %s"
            % (result.returncode, result.stdout.strip())
        )
        return
    problems = [line for line in result.stdout.splitlines() if re.search(r"\S+:\d+:", line)]
    if len(problems) != 2:
        FAILURES.append(
            "living-docs-check fixture should report exactly 2 problems, got %d"
            % len(problems)
        )


def check_dj_setup():
    script = os.path.join(SKILLS, "dj-setup", "scripts", "init_dj.py")
    verify = os.path.join(SKILLS, "dj-setup", "scripts", "verify_dj.py")
    tmp = tempfile.mkdtemp(prefix="dj-eval-")
    try:
        open(os.path.join(tmp, "README.md"), "w", encoding="utf-8").write("# Demo\n\nA demo project.\n")
        result = run([sys.executable, script, "--project-dir", tmp])
        if result.returncode != 0:
            FAILURES.append("dj-setup init_dj.py failed: " + result.stderr.strip())
            return
        if not os.path.isfile(os.path.join(tmp, "CHANGELOG.md")):
            FAILURES.append("dj-setup did not scaffold CHANGELOG.md")
        result = run([sys.executable, verify, "--project-dir", tmp])
        if result.returncode != 0:
            FAILURES.append("dj-setup verify_dj.py failed: " + (result.stdout + result.stderr).strip())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_skill_validator():
    validator = os.path.join(SKILLS, "skill-creator", "scripts", "quick_validate.py")
    for folder in sorted(os.listdir(SKILLS)):
        if not os.path.isdir(os.path.join(SKILLS, folder)):
            continue
        result = run([sys.executable, validator, os.path.join(SKILLS, folder)])
        if result.returncode != 0:
            FAILURES.append(
                "quick_validate rejected %s: %s" % (folder, (result.stdout + result.stderr).strip())
            )


def check_scripts_help():
    # These scripts take a path argument and have no --help flag.
    # quick_validate.py is checked for every skill by check_skill_validator().
    no_help = {
        "improve_description.py",
        "package_skill.py",
        "quick_validate.py",
        "run_eval.py",
        "run_loop.py",
    }
    for folder in sorted(os.listdir(SKILLS)):
        scripts_dir = os.path.join(SKILLS, folder, "scripts")
        if not os.path.isdir(scripts_dir):
            continue
        for filename in sorted(os.listdir(scripts_dir)):
            if not filename.endswith(".py"):
                continue
            path = os.path.join(scripts_dir, filename)
            if filename == "__init__.py" or filename in no_help:
                continue
            result = run([sys.executable, path, "--help"])
            if result.returncode != 0:
                FAILURES.append("--help failed for %s" % os.path.relpath(path, ROOT))


def main():
    total, missing = check_evals_present()
    if "--list" in sys.argv[1:]:
        print("%d eval items across %d skills (%d missing)" % (total, len(os.listdir(SKILLS)) - len(missing), len(missing)))
        for folder in sorted(os.listdir(SKILLS)):
            present = os.path.isfile(os.path.join(SKILLS, folder, "evals", "evals.json"))
            print(("yes " if present else "no  ") + folder)
        return 0 if not missing else 1

    if "--validate-only" in sys.argv[1:]:
        for failure in FAILURES:
            print("error: " + failure)
        if FAILURES:
            return 1
        print("eval specs valid: %d eval items" % total)
        return 0

    check_living_docs_fixture()
    check_dj_setup()
    check_skill_validator()
    check_scripts_help()
    for failure in FAILURES:
        print("error: " + failure)
    if FAILURES:
        return 1
    print("evals valid and deterministic checks passed (%d eval items)" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
