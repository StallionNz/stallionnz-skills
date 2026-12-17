"""Stdlib tests for shipped skill scripts and repository tools."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


def run(*args, cwd=None):
    return subprocess.run(
        [sys.executable, *[str(a) for a in args]],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
    )


class DjFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="skill-test-"))
        (self.tmp / "README.md").write_text("# Demo\n\nA demo project.\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_setup_track_and_checks(self):
        result = run(SKILLS / "dj-setup" / "scripts" / "init_dj.py", "--project-dir", self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.tmp / "dj" / "tracks.md").is_file())
        self.assertTrue((self.tmp / "CHANGELOG.md").is_file())
        verify = run(SKILLS / "dj-setup" / "scripts" / "verify_dj.py", "--project-dir", self.tmp)
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)

        scaffold = run(
            SKILLS / "dj-new-track" / "scripts" / "scaffold_track.py",
            "--name",
            "Login Flow",
            "--type",
            "feature",
            "--description",
            "Add login",
            "--project-dir",
            self.tmp,
        )
        self.assertEqual(scaffold.returncode, 0, scaffold.stderr)
        tracks = list((self.tmp / "dj" / "tracks").iterdir())
        self.assertEqual(len(tracks), 1)
        track_id = tracks[0].name
        check = run(
            SKILLS / "dj-new-track" / "scripts" / "verify_track.py",
            "--track",
            track_id,
            "--project-dir",
            self.tmp,
        )
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

        archive = run(
            SKILLS / "dj-archive-track" / "scripts" / "archive_track.py",
            track_id,
            "--check",
            "--project-dir",
            self.tmp,
        )
        self.assertNotEqual(archive.returncode, 0)
        dry = run(
            SKILLS / "dj-archive-track" / "scripts" / "archive_track.py",
            track_id,
            "--dry-run",
            "--project-dir",
            self.tmp,
        )
        self.assertEqual(dry.returncode, 1)
        self.assertTrue(tracks[0].is_dir())

        missing = run(
            SKILLS / "dj-new-track" / "scripts" / "verify_track.py",
            "--track",
            "no-such-track",
            "--project-dir",
            self.tmp,
        )
        self.assertNotEqual(missing.returncode, 0)

    def test_dry_runs_write_nothing(self):
        result = run(
            SKILLS / "dj-setup" / "scripts" / "init_dj.py",
            "--dry-run",
            "--project-dir",
            self.tmp,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["README.md"])

        run(SKILLS / "dj-setup" / "scripts" / "init_dj.py", "--project-dir", self.tmp)
        result = run(
            SKILLS / "dj-new-track" / "scripts" / "scaffold_track.py",
            "--name",
            "Dry Run",
            "--dry-run",
            "--project-dir",
            self.tmp,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list((self.tmp / "dj" / "tracks").iterdir()), [])


class SweepAndCitationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sweep-test-"))
        (self.tmp / "app.py").write_text("def hello():\n    return 'hi'\n", encoding="utf-8")
        (self.tmp / "README.md").write_text("# Demo\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_sweeps_write_artifacts(self):
        xray_out = self.tmp / "_xray"
        result = run(
            SKILLS / "project-xray-deep-scan-triscale-audit" / "scripts" / "xray_sweep.py",
            "--root",
            self.tmp,
            "--out",
            xray_out,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((xray_out / "digest.md").is_file())
        self.assertTrue((xray_out / "inventory.json").is_file())

        audit_out = self.tmp / "_audit"
        result = run(
            SKILLS / "universal-audit-review" / "scripts" / "audit_sweep.py",
            "--root",
            self.tmp,
            "--out",
            audit_out,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((audit_out / "digest.md").is_file())
        self.assertTrue((audit_out / "inventory.json").is_file())

        survey = run(
            SKILLS / "improvement-advisor" / "scripts" / "repo_survey.py",
            self.tmp,
            "--no-git",
            "--quiet",
        )
        self.assertEqual(survey.returncode, 0, survey.stderr)

    def test_citation_checkers_reject_empty_report(self):
        report = self.tmp / "empty.md"
        report.write_text("", encoding="utf-8")
        scripts = [
            SKILLS / "improvement-advisor" / "scripts" / "check_citations.py",
            SKILLS / "universal-audit-review" / "scripts" / "check_citations.py",
            SKILLS / "project-xray-deep-scan-triscale-audit" / "scripts" / "check_report_citations.py",
        ]
        for script in scripts:
            result = run(script, "--report", report, "--root", self.tmp)
            self.assertNotEqual(result.returncode, 0, "empty report passed: " + script.name)


class ToolTests(unittest.TestCase):
    def test_check_skill_files_passes(self):
        result = run(ROOT / "tools" / "check_skill_files.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_triggers_passes(self):
        result = run(ROOT / "tools" / "check_triggers.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_rules_passes(self):
        result = run(ROOT / "tools" / "check_rules.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rule_registry_and_drift(self):
        spec = importlib.util.spec_from_file_location(
            "check_rules", ROOT / "tools" / "check_rules.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        text = (
            "# Rules\n\n## demo-rule\n\n"
            "**Rule:** Do the demo thing.\n\n"
            "**Detect:** `do the demo thing`\n"
        )
        rules, errors = module.parse_registry(text)
        self.assertEqual(errors, [])
        self.assertIn("demo-rule", rules)
        self.assertEqual(
            module.drift_on_line("You must do the demo thing.", rules), ["demo-rule"]
        )
        self.assertEqual(
            module.drift_on_line("Do the demo thing (`rule:demo-rule`).", rules), []
        )
        bad, bad_errors = module.parse_registry("## broken\n\n**Rule:** No pattern.\n")
        self.assertEqual(bad, {})
        self.assertTrue(bad_errors)

    def test_trigger_names_are_parsed(self):
        spec = importlib.util.spec_from_file_location(
            "check_triggers", ROOT / "tools" / "check_triggers.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        skills = {"tdd": {}, "implement": {}, "frontend-design": {}}
        names = module.named_skills("Go straight to tdd; the router is not needed.", skills)
        self.assertEqual(names, ["tdd"])
        names = module.named_skills("Use implement or frontend-design.", skills)
        self.assertEqual(names, ["implement", "frontend-design"])
        self.assertNotIn("write", module.tokens("Do not write any files.", strip_neg=True))

    def test_eval_update_rules_are_present(self):
        result = run(ROOT / "tools" / "run_evals.py", "--validate-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_plain_english_check_passes(self):
        result = run(ROOT / "tools" / "check_plain_english.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class SharedToolTests(unittest.TestCase):
    def test_check_docs_copies_match(self):
        repo_copy = (ROOT / "tools" / "check_docs.py").read_text(encoding="utf-8").replace("\r\n", "\n")
        skill_copy = (
            ROOT / "skills" / "living-docs-check" / "scripts" / "check_docs.py"
        ).read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertEqual(repo_copy, skill_copy)


class CommandListTests(unittest.TestCase):
    def test_make_check_lists_match_ci_and_smoke(self):
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        check_block = makefile.split("check: index", 1)[1]
        commands = []
        for line in check_block.splitlines():
            line = line.strip()
            if line.startswith("$(PYTHON)"):
                commands.append(line.replace("$(PYTHON)", "python", 1))
        commands.append("python -m unittest discover -s tests")
        self.assertTrue(commands)
        ci = (ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8")
        smoke = (ROOT / "docs" / "smoke-test.md").read_text(encoding="utf-8")
        for command in commands:
            self.assertIn(command, ci, "CI workflow is missing: " + command)
            self.assertIn(command, smoke, "smoke test is missing: " + command)


class ModelEvalExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="model-evals-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_builds_promptfoo_config(self):
        result = run(ROOT / "tools" / "model_evals.py", "--out", self.tmp, "--max-tests", "5")
        self.assertEqual(result.returncode, 0, result.stderr)
        config = (self.tmp / "promptfooconfig.yaml").read_text(encoding="utf-8")
        self.assertEqual(config.count("\n  - description:"), 5)
        self.assertIn("file://assert_route.js", config)
        self.assertIn('expected: "none"', config)
        prompt = (self.tmp / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn("{{prompt}}", prompt)
        self.assertIn("resume-or-advance:", prompt)
        script = (self.tmp / "assert_route.js").read_text(encoding="utf-8")
        self.assertIn("module.exports", script)


class RuleCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rule-check-test-"))
        (self.tmp / "tools").mkdir()
        shutil.copy(
            ROOT / "tools" / "check_rules.py", self.tmp / "tools" / "check_rules.py"
        )
        (self.tmp / "rules").mkdir()
        (self.tmp / "rules" / "guardrails.md").write_text(
            "# Rules\n\n## demo-rule\n\n"
            "**Rule:** Do the demo thing.\n\n"
            "**Detect:** `do the demo thing`\n",
            encoding="utf-8",
        )
        (self.tmp / "skills" / "demo").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_check(self):
        return run(self.tmp / "tools" / "check_rules.py")

    def test_drift_and_unknown_rule_fail(self):
        (self.tmp / "skills" / "demo" / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Demo. Use when testing.\n---\n\n"
            "Do the demo thing.\nCite rule:nope here.\n",
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("states rule 'demo-rule' without citing rule:demo-rule", result.stdout)
        self.assertIn("cites unknown rule 'rule:nope'", result.stdout)

    def test_zero_citations_fail(self):
        (self.tmp / "skills" / "demo" / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Demo. Use when testing.\n---\n\n"
            "No rule is mentioned here.\n",
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("no rule:<id> citations found", result.stdout)

    def test_split_line_rule_fails(self):
        (self.tmp / "skills" / "demo" / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Demo. Use when testing.\n---\n\n"
            "Unrelated note cites rule:demo-rule.\n\n"
            "- Do the demo\n  thing.\n",
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(
            "states rule 'demo-rule' without citing rule:demo-rule", result.stdout
        )

    def test_router_explains_every_rule(self):
        spec = importlib.util.spec_from_file_location(
            "check_rules", ROOT / "tools" / "check_rules.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        rules, errors = module.parse_registry(
            (ROOT / "rules" / "guardrails.md").read_text(encoding="utf-8")
        )
        self.assertEqual(errors, [])
        router = (ROOT / "skills" / "ask-stallionnz" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        for rule_id, rule in rules.items():
            self.assertIn("rule:" + rule_id, router)
            self.assertIn(rule["sentence"], router)


class TriggerCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="trigger-check-test-"))
        (self.tmp / "tools").mkdir()
        shutil.copy(
            ROOT / "tools" / "check_triggers.py",
            self.tmp / "tools" / "check_triggers.py",
        )
        (self.tmp / "skills" / "demo" / "evals").mkdir(parents=True)
        (self.tmp / "skills" / "demo" / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Demo skill. Use when testing.\n---\n\n"
            "Say hello.\n",
            encoding="utf-8",
        )
        (self.tmp / "docs").mkdir()
        (self.tmp / "docs" / "choosing-a-skill.md").write_text(
            "Use `demo` for tests.\n", encoding="utf-8"
        )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_unknown_skill_in_near_miss_fails(self):
        evals = {
            "skill_name": "demo",
            "evals": [
                {
                    "id": 1,
                    "prompt": "Format a file",
                    "expected_output": "Use no-such-skill for this.",
                    "type": "near_miss",
                    "should_trigger": False,
                }
            ],
        }
        (self.tmp / "skills" / "demo" / "evals" / "evals.json").write_text(
            json.dumps(evals), encoding="utf-8"
        )
        result = run(self.tmp / "tools" / "check_triggers.py")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(
            "expected_output names unknown skill 'no-such-skill'", result.stdout
        )


class DocsCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="docs-check-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_check_docs_passes(self):
        result = run(ROOT / "tools" / "check_docs.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_docs_catches_drift(self):
        (self.tmp / "README.md").write_text(
            "# Demo\n\nSee [the guide](guide.md) and [gone](missing.md).\n\n"
            "Also [note](sub/note.md).\n",
            encoding="utf-8",
        )
        (self.tmp / "guide.md").write_text(
            "# Guide\n\nOld claim: 83 eval items.\n", encoding="utf-8"
        )
        (self.tmp / "sub").mkdir()
        (self.tmp / "sub" / "note.md").write_text(
            "# Note\n\nSee [the guide](../guide.md).\n", encoding="utf-8"
        )
        config = {
            "docs": {"index": "README.md", "living": ["guide.md", "sub/note.md"]},
            "stale": {"83 eval items": "old eval count"},
            "required_phrases": [
                ["guide.md", "python tools/check_rules.py", "rule check is missing"]
            ],
        }
        (self.tmp / "config.json").write_text(json.dumps(config), encoding="utf-8")
        result = run(
            ROOT / "tools" / "check_docs.py",
            "--config",
            self.tmp / "config.json",
            "--root",
            self.tmp,
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("README.md:3: link target is missing: missing.md", result.stdout)
        self.assertIn("guide.md:3: stale phrase '83 eval items'", result.stdout)
        self.assertIn("rule check is missing", result.stdout)
        self.assertNotIn("sub/note.md", result.stdout)


if __name__ == "__main__":
    unittest.main()
