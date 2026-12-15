#!/usr/bin/env python3
"""Repository overview for the improvement-advisor skill. It gives the same
result every time.

One pass answers these questions:
- How big is the repo, and where is the bulk of the code?
- Where is the churn?
- What is tested?
- What is declared as a dependency?
- What markers have the authors already added?
- Which features look patched past their design?

It produces a map, not findings. Treat nothing here as a recommendation until
you confirm it by reading the code.

Stdlib only. Python 3.8+. Works on Windows, macOS and Linux.

Usage:
    python repo_survey.py /path/to/project
    python repo_survey.py . --json survey.json --markdown
    python repo_survey.py . --temp
    python repo_survey.py . --max-lines 400 --top 30 --no-git
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

VCS_DIRS = {".git", ".hg", ".svn"}

SKIP_DIRS = {
    ".idea", ".vscode", ".vs",
    "node_modules", "vendor", "bower_components", "jspm_packages",
    "venv", ".venv", "env", ".env", "virtualenv", "site-packages",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox",
    "dist", "build", "out", "target", "coverage", "htmlcov",
    ".next", ".nuxt", ".parcel-cache", ".cache", ".turbo", ".svelte-kit",
    ".fsc", ".claude-flow", ".swarm", ".agents", "tmp", ".tmp", "temp",
    "eggs", ".eggs", "*.egg-info", ".terraform", ".gradle",
    "_audit", "_xray_scan",
}

LANGUAGES = {
    ".py": "Python", ".pyi": "Python",
    ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".cts": "TypeScript",
    ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".cs": "C#", ".vb": "VB.NET", ".fs": "F#",
    ".c": "C", ".h": "C", ".cc": "C++", ".cpp": "C++", ".cxx": "C++", ".hpp": "C++",
    ".rb": "Ruby", ".php": "PHP", ".swift": "Swift", ".m": "Objective-C", ".mm": "Objective-C",
    ".scala": "Scala", ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".ps1": "PowerShell",
    ".psm1": "PowerShell", ".bat": "Batch", ".cmd": "Batch",
    ".sql": "SQL", ".lua": "Lua", ".pl": "Perl", ".r": "R", ".dart": "Dart",
    ".vue": "Vue", ".svelte": "Svelte", ".elm": "Elm", ".ex": "Elixir", ".exs": "Elixir",
    ".clj": "Clojure", ".hs": "Haskell", ".groovy": "Groovy", ".zig": "Zig",
}

MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX|BUG|OPTIMIZE|DEPRECATED)\b")
PHASE_RE = re.compile(r"(?P<base>.+?)[._\- ]?phase[._\- ]?(?P<num>\d+)", re.IGNORECASE)

MANIFESTS = {
    "package.json": "json-npm",
    "pyproject.toml": "pyproject",
    "requirements.txt": "requirements",
    "requirements-dev.txt": "requirements",
    "Pipfile": "pipfile",
    "setup.py": "setup.py",
    "setup.cfg": "setup.cfg",
    "go.mod": "go.mod",
    "Cargo.toml": "cargo",
    "pom.xml": "maven",
    "build.gradle": "gradle",
    "build.gradle.kts": "gradle",
    "Gemfile": "gemfile",
    "composer.json": "composer",
    "*.csproj": "dotnet",
    "*.fsproj": "dotnet",
    "Packages/manifest.json": "unity",
}

CI_MARKERS = [
    ".github/workflows", ".gitlab-ci.yml", ".circleci", "azure-pipelines.yml",
    "Jenkinsfile", ".travis.yml", "bitbucket-pipelines.yml", ".drone.yml",
    "buildkite", "appveyor.yml", "cloudbuild.yaml",
]

DOC_MARKERS = ("README", "CHANGELOG", "CONTRIBUTING", "ARCHITECTURE", "AGENTS", "CLAUDE")

RULE_FILES = ("CLAUDE.md", "AGENTS.md", "CONTRIBUTING.md", ".editorconfig",
              "ruff.toml", ".ruff.toml", ".flake8", "tox.ini", ".pylintrc",
              "Makefile", "justfile", "Taskfile.yml")

MAX_BYTES_FOR_COUNT = 8 * 1024 * 1024


def is_noise_dir(name: str, force_include: frozenset[str] = frozenset()) -> bool:
    if name in VCS_DIRS:
        return True
    if name in force_include:
        return False
    if name in SKIP_DIRS:
        return True
    if name.startswith(".") and name not in (".github", ".gitlab"):
        return True
    if name.endswith((".egg-info", ".dist-info")):
        return True
    return False


def get_git_ignored(root: str) -> set[str]:
    """Return set of git-ignored paths (relative to root) using git ls-files."""
    try:
        res = subprocess.run(
            ["git", "ls-files", "--others", "-i", "--exclude-standard", "--directory"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if res.returncode == 0:
            ignored = set()
            for line in res.stdout.splitlines():
                p = line.strip().rstrip("/\\").replace("\\", "/")
                if p:
                    ignored.add(p)
            return ignored
    except (OSError, subprocess.SubprocessError):
        pass
    return set()


def detect_enforced_gates(root: Path) -> dict[str, list[str]]:
    """Detect active linters, formatters, typecheckers and CI gates configured in the repo."""
    gates: dict[str, list[str]] = defaultdict(list)

    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        try:
            content = pyproject.read_text(encoding="utf-8", errors="ignore").lower()
            if "[tool.ruff]" in content or "tool.ruff" in content:
                gates["linter"].append("ruff (pyproject.toml)")
            if "[tool.mypy]" in content:
                gates["typechecker"].append("mypy (pyproject.toml)")
            if "[tool.black]" in content:
                gates["formatter"].append("black (pyproject.toml)")
            if "[tool.pytest" in content:
                gates["test-framework"].append("pytest (pyproject.toml)")
        except OSError:
            pass

    for name in ("ruff.toml", ".ruff.toml"):
        if (root / name).is_file():
            gates["linter"].append(f"ruff ({name})")
    if (root / "mypy.ini").is_file():
        gates["typechecker"].append("mypy (mypy.ini)")
    if (root / ".flake8").is_file():
        gates["linter"].append("flake8 (.flake8)")

    for name in (
        ".eslintrc", ".eslintrc.json", ".eslintrc.js", ".eslintrc.cjs",
        ".eslintrc.yaml", ".eslintrc.yml", "eslint.config.js", "eslint.config.mjs",
        "eslint.config.ts",
    ):
        if (root / name).is_file():
            gates["linter"].append(f"eslint ({name})")
            break
    if (root / "biome.json").is_file():
        gates["linter"].append("biome (biome.json)")
    if (root / "tsconfig.json").is_file():
        try:
            ts_text = (root / "tsconfig.json").read_text(encoding="utf-8", errors="ignore").lower()
            if '"strict": true' in ts_text or '"strict":true' in ts_text:
                gates["typechecker"].append("typescript strict (tsconfig.json)")
            else:
                gates["typechecker"].append("typescript (tsconfig.json)")
        except OSError:
            gates["typechecker"].append("typescript (tsconfig.json)")

    cargo = root / "Cargo.toml"
    if cargo.is_file():
        try:
            c_text = cargo.read_text(encoding="utf-8", errors="ignore").lower()
            if "clippy" in c_text:
                gates["linter"].append("clippy (Cargo.toml)")
        except OSError:
            pass
    if (root / "clippy.toml").is_file():
        gates["linter"].append("clippy (clippy.toml)")

    for name in (".golangci.yml", ".golangci.yaml", ".golangci.toml"):
        if (root / name).is_file():
            gates["linter"].append(f"golangci-lint ({name})")
            break

    workflows_dir = root / ".github" / "workflows"
    if workflows_dir.is_dir():
        try:
            workflow_files = [f.name for f in workflows_dir.glob("*.y*ml") if f.is_file()]
            if workflow_files:
                gates["ci"].append(f"GitHub Actions ({len(workflow_files)} workflow(s))")
        except OSError:
            pass

    return dict(gates)


def is_manifest(base: str) -> bool:
    """Manifest detection, including the suffix entries such as *.csproj."""
    if base in MANIFESTS:
        return True
    return any(key.startswith("*.") and base.endswith(key[1:]) for key in MANIFESTS)


def walk(root: str, force_include: frozenset[str] = frozenset(),
         git_ignored: frozenset[str] = frozenset()):
    """Walk root, returning (files, bulk_dirs) where bulk_dirs lists skipped dirs with counts."""
    files = []
    bulk_dirs = []
    abs_root = os.path.abspath(root)

    def is_force_included(relpath: str, name: str) -> bool:
        if not force_include:
            return False
        if name in force_include or relpath in force_include:
            return True
        if any(part in force_include for part in relpath.split("/")):
            return True
        return any(relpath.startswith(fi.rstrip("/") + "/") for fi in force_include)

    def is_ignored(relpath: str, name: str) -> bool:
        if not git_ignored or is_force_included(relpath, name):
            return False
        return relpath in git_ignored or any(relpath.startswith(ign + "/") for ign in git_ignored)

    for dirpath, dirnames, filenames in os.walk(abs_root, followlinks=False):
        keep = []
        for d in sorted(dirnames):
            if d in VCS_DIRS:
                continue
            dpath = os.path.join(dirpath, d)
            rel_d = os.path.relpath(dpath, abs_root).replace(os.sep, "/")
            ignored = is_ignored(rel_d, d)
            noise = is_noise_dir(d, force_include)
            if noise or ignored:
                n_files, n_bytes = 0, 0
                for dp2, _, fn2 in os.walk(dpath, followlinks=False):
                    n_files += len(fn2)
                    for fn in fn2:
                        try:
                            n_bytes += os.path.getsize(os.path.join(dp2, fn))
                        except OSError:
                            pass
                label = f"{rel_d} (git-ignored)" if ignored and not noise else rel_d
                bulk_dirs.append({"dir": label, "files": n_files, "bytes": n_bytes})
            else:
                keep.append(d)
        dirnames[:] = keep
        for name in sorted(filenames):
            abs_path = os.path.join(dirpath, name)
            rel_f = os.path.relpath(abs_path, abs_root).replace(os.sep, "/")
            if is_ignored(rel_f, name):
                continue
            files.append((abs_path, rel_f))

    return files, sorted(bulk_dirs, key=lambda b: -b["bytes"])


def load_text(path: str):
    """Return decoded text, or None for binaries / unreadable / oversized files."""
    try:
        if os.path.getsize(path) > MAX_BYTES_FOR_COUNT:
            return None
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    if b"\x00" in raw[:8192]:
        return None
    return raw.decode("utf-8", errors="replace")


def extension_of(rel: str) -> str:
    return os.path.splitext(rel)[1].lower()


def stem_of(rel: str) -> str:
    return os.path.splitext(os.path.basename(rel))[0]


def is_test_path(rel: str) -> bool:
    """Guess whether a path is a test file, using common naming rules."""
    parts = rel.lower().split("/")
    name = parts[-1]
    stem = os.path.splitext(name)[0]
    if any(part in ("tests", "test", "spec", "specs", "__tests__", "testing") for part in parts[:-1]):
        return True
    if stem.startswith(("test_", "test-", "test.")):
        return True
    if stem.endswith(("_test", "-test", "_tests", "_spec", ".test", ".spec")):
        return True
    if "_test_" in stem or "test_" in stem:
        return True
    return False


def scan(root: str, top: int, max_lines: int, force_include: frozenset[str] = frozenset()):
    """Walk the tree once and gather raw data about it."""
    git_ignored = frozenset(get_git_ignored(root))
    file_list, bulk_dirs = walk(root, force_include=force_include, git_ignored=git_ignored)
    data = {
        "root": os.path.abspath(root),
        "file_count": 0,
        "source_file_count": 0,
        "source_lines": 0,
        "by_language": Counter(),
        "by_extension": Counter(),
        "lines_by_language": Counter(),
        "sizes": [],            # (lines, rel) for source files
        "test_sizes": [],       # (lines, rel) for test files
        "markers": [],
        "marker_counts": Counter(),
        "test_marker_counts": Counter(),
        "marker_by_file": Counter(),
        "phase_files": defaultdict(set),
        "source_stems": [],
        "test_stems": [],
        "stems_seen": defaultdict(list),
        "manifests": [],
        "ci": [],
        "enforced_gates": {},
        "bulk_dirs": bulk_dirs,
        "docs": [],
        "rules": [],
        "other_files": Counter(),
    }

    for abs_path, rel in file_list:
        data["file_count"] += 1
        ext = extension_of(rel)
        language = LANGUAGES.get(ext)
        if language is None:
            base = os.path.basename(rel)
            data["other_files"][ext or base] += 1
            if is_manifest(base):
                data["manifests"].append(rel)
            stem = os.path.splitext(base)[0]
            if base.startswith(DOC_MARKERS) or stem.startswith(DOC_MARKERS):
                data["docs"].append(rel)
            if base in RULE_FILES:
                data["rules"].append(rel)
            phase = PHASE_RE.search(stem)
            if phase:
                data["phase_files"][phase.group("base").lower()].add(int(phase.group("num")))
            continue

        text = load_text(abs_path)
        if text is None:
            data["other_files"]["<binary>"] += 1
            continue

        lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
        data["by_language"][language] += 1
        data["by_extension"][ext] += 1
        data["lines_by_language"][language] += lines

        base = os.path.basename(rel)
        stem = os.path.splitext(base)[0]
        if base.startswith(DOC_MARKERS) or stem.startswith(DOC_MARKERS):
            data["docs"].append(rel)
        if base in RULE_FILES:
            data["rules"].append(rel)

        in_test = is_test_path(rel)
        if in_test:
            data["test_sizes"].append((lines, rel))
            data["test_stems"].append(stem.lower())
        else:
            data["source_file_count"] += 1
            data["source_lines"] += lines
            data["sizes"].append((lines, rel))
            data["source_stems"].append((stem.lower(), rel))
            data["stems_seen"][stem.lower()].append(rel)

        for line_no, line in enumerate(text.splitlines(), start=1):
            if len(line) > 400:
                continue
            found = MARKER_RE.search(line)
            if found:
                kind = found.group(1)
                if in_test:
                    data["test_marker_counts"][kind] += 1
                else:
                    data["marker_counts"][kind] += 1
                    data["marker_by_file"][rel] += 1
                if len(data["markers"]) < 500:
                    data["markers"].append({
                        "kind": kind,
                        "path": rel,
                        "line": line_no,
                        "in_test": in_test,
                        "text": line.strip()[:200],
                    })

        phase = PHASE_RE.search(stem)
        if phase:
            data["phase_files"][phase.group("base").lower()].add(int(phase.group("num")))

    data["sizes"].sort(reverse=True)
    data["test_sizes"].sort(reverse=True)
    data["largest"] = data["sizes"][:top]
    data["oversized"] = [item for item in data["sizes"] if item[0] > max_lines]
    return data


def find_ci_and_manifests(root: str, data: dict):
    """Detect CI configuration, enforced gates, and read dependency names from manifests."""
    for marker in CI_MARKERS:
        candidate = os.path.join(root, marker.replace("/", os.sep))
        if os.path.exists(candidate):
            data["ci"].append(marker)
    data["enforced_gates"] = detect_enforced_gates(Path(root))

    deps = []
    for rel in data["manifests"]:
        path = os.path.join(root, rel.replace("/", os.sep))
        text = load_text(path) or ""
        base = os.path.basename(rel)
        names = []
        try:
            if base == "package.json":
                payload = json.loads(text)
                for key in ("dependencies", "devDependencies", "peerDependencies"):
                    names.extend(sorted(payload.get(key) or {}))
            elif base.endswith(".csproj") or base.endswith(".fsproj"):
                names = re.findall(r'PackageReference\s+Include="([^"]+)"', text)
            elif base == "requirements.txt" or base.startswith("requirements"):
                for line in text.splitlines():
                    line = line.strip()
                    if not line or line.startswith(("#", "-", "git+", "http")):
                        continue
                    names.append(re.split(r"[<>=!~\[; ]", line, maxsplit=1)[0].strip())
            elif base == "go.mod":
                names = re.findall(r"^\s*([\w./\-]+)\s+v[\d.]+", text, re.MULTILINE)
            elif base == "Cargo.toml":
                section = re.search(r"\[dependencies\](.*?)(\n\[|\Z)", text, re.DOTALL)
                if section:
                    names = re.findall(r"^\s*([\w\-]+)\s*=", section.group(1), re.MULTILINE)
            elif base in ("pyproject.toml", "Pipfile", "setup.cfg"):
                names = re.findall(r'"([A-Za-z][\w.\-]+)\s*(?:[<>=!~;]|")', text)
            elif base in ("build.gradle", "build.gradle.kts"):
                names = re.findall(r"(?:implementation|api|compileOnly|testImplementation)\s*[( ]\s*['\"]([^'\"]+)['\"]", text)
            elif base == "pom.xml":
                names = re.findall(r"<artifactId>([^<]+)</artifactId>", text)
            elif base == "Gemfile":
                names = re.findall(r"^\s*gem\s+['\"]([^'\"]+)['\"]", text, re.MULTILINE)
            elif base == "composer.json":
                payload = json.loads(text)
                names = sorted((payload.get("require") or {}).keys())
        except (ValueError, TypeError, AttributeError):
            names = []

        cleaned = sorted({n for n in names if n and not n.startswith(("python", "node"))})
        deps.append({"path": rel, "count": len(cleaned), "names": cleaned[:80]})

    data["dependencies"] = deps
    data["dependency_count"] = sum(d["count"] for d in deps)
    return data


def git_churn(root: str, days: int):
    """Top files by commit count over the window. Returns None when unavailable."""
    def run(args):
        try:
            result = subprocess.run(
                ["git", "-C", root] + args,
                capture_output=True, text=True, timeout=60,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if result.returncode != 0:
            return None
        return result.stdout

    branch = run(["rev-parse", "--abbrev-ref", "HEAD"])
    if branch is None:
        return None
    # --name-only prints paths relative to the repository top level even when
    # `root` is a subdirectory, so resolve against that, not against root.
    toplevel = run(["rev-parse", "--show-toplevel"])
    if toplevel is None:
        return None
    repo_root = os.path.realpath(toplevel.strip())
    total = run(["rev-list", "--count", "HEAD"]) or "0"
    log = run(["log", f"--since={days}.days", "--name-only", "--pretty=format:"])
    if log is None:
        return None

    counts = Counter()
    root_real = os.path.realpath(root)
    for line in log.splitlines():
        line = line.strip()
        if not line or line.startswith("Merge "):
            continue
        # History also lists renamed, deleted and out-of-root paths. Reporting
        # those as churn sends the reader to files that no longer exist.
        target = os.path.realpath(os.path.join(repo_root, line))
        if not target.startswith(root_real + os.sep) or not os.path.isfile(target):
            continue
        # Report the path the caller's root is expressed in.
        counts[os.path.relpath(target, root_real).replace(os.sep, "/")] += 1
    return {
        "branch": branch.strip(),
        "total_commits": int(total.strip() or 0),
        "window_days": days,
        "changed_file_count": len(counts),
        "top_churn": counts.most_common(25),
    }


def derive(data: dict):
    """Turn raw counts into the signals worth reading."""
    test_text = " ".join(sorted(set(data["test_stems"])))
    untested = []
    for stem, rel in data["source_stems"]:
        if len(stem) < 4 or stem in test_text:
            continue
        untested.append(rel)
    data["untested"] = sorted(untested)

    data["phase_groups"] = sorted(
        [(base, sorted(nums)) for base, nums in data["phase_files"].items() if len(nums) >= 2],
        key=lambda item: (-len(item[1]), item[0]),
    )
    data["phase_file_count"] = sum(len(v) for v in data["phase_files"].values())

    data["duplicate_stems"] = sorted(
        [(stem, sorted(paths)) for stem, paths in data["stems_seen"].items() if len(paths) > 1],
        key=lambda item: (-len(item[1]), item[0]),
    )

    line_counts = [lines for lines, _ in data["sizes"]]
    data["file_stats"] = {
        "source_files": data["source_file_count"],
        "test_files": len(data["test_sizes"]),
        "source_lines": data["source_lines"],
        "median_lines": median(line_counts),
        "mean_lines": round(sum(line_counts) / len(line_counts), 1) if line_counts else 0,
        "largest_lines": line_counts[0] if line_counts else 0,
        "test_ratio": round(len(data["test_sizes"]) / data["source_file_count"], 2) if data["source_file_count"] else 0,
    }
    return data


def median(values):
    if not values:
        return 0
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def render_text(data: dict, args) -> str:
    out = []
    add = out.append
    stats = data["file_stats"]

    add("=" * 72)
    add("REPOSITORY SURVEY")
    add("=" * 72)
    add(f"root              {data['root']}")
    add(f"files scanned     {data['file_count']} "
        f"(source {stats['source_files']}, tests {stats['test_files']})")
    add(f"source lines      {stats['source_lines']:,}  "
        f"(mean {stats['mean_lines']}, median {stats['median_lines']})")
    add(f"largest file      {stats['largest_lines']:,} lines")
    add("")

    add("LANGUAGES (files / lines)")
    for language, count in data["lines_by_language"].most_common():
        files = data["by_language"].get(language, 0)
        add(f"  {language:<16}{files:>5} files {count:>10,} lines")
    if not data["lines_by_language"]:
        add("  (none detected)")
    add("")

    add(f"LARGEST SOURCE FILES (top {len(data['largest'])})")
    for lines, rel in data["largest"]:
        add(f"  {lines:>7,}  {rel}")
    add(f"  over {args.max_lines} lines: {len(data['oversized'])} files")
    add("")

    add("AUTHOR MARKERS (source)")
    add(f"  total {sum(data['marker_counts'].values())}   "
        + "  ".join(f"{k} {v}" for k, v in data["marker_counts"].most_common()))
    if data.get("test_marker_counts"):
        add(f"  test markers (excluded from source debt): {sum(data['test_marker_counts'].values())}")
    for rel, count in data["marker_by_file"].most_common(10):
        add(f"    {count:>3}  {rel}")
    add("")

    add("TESTS")
    add(f"  test files {stats['test_files']}   "
        f"ratio {stats['test_ratio']} test files per source file")
    add(f"  source modules with no test reference: {len(data['untested'])}")
    for rel in data["untested"][:20]:
        add(f"    - {rel}")
    if len(data["untested"]) > 20:
        add(f"    ... and {len(data['untested']) - 20} more")
    add("")

    if data["phase_groups"]:
        add("PHASE-SUFFIXED FEATURES (patched repeatedly - Rework candidates)")
        for base, nums in data["phase_groups"][:15]:
            add(f"  {base}  phases {','.join(str(n) for n in nums)}  ({len(nums)} files)")
        add(f"  total phase-suffixed files: {data['phase_file_count']}")
        add("")

    if data["duplicate_stems"]:
        add("DUPLICATE FILE STEMS (possible copies or parallel implementations)")
        for stem, paths in data["duplicate_stems"][:15]:
            add(f"  {stem}: {', '.join(paths)}")
        add("")

    add("DECLARED DEPENDENCIES")
    if data.get("dependencies"):
        for entry in data["dependencies"]:
            sample = ", ".join(entry["names"][:12]) or "(none parsed)"
            add(f"  {entry['path']} ({entry['count']})")
            add(f"    {sample}")
    else:
        add("  (no manifest found)")
    add("")

    add("DELIVERY & ENFORCED GATES")
    add(f"  CI                      {', '.join(data['ci']) if data['ci'] else 'none found'}")
    add(f"  docs                    {', '.join(data['docs'][:10]) if data['docs'] else 'none found'}")
    add(f"  rule / config files     {', '.join(data['rules'][:10]) if data['rules'] else 'none found'}")
    gates = data.get("enforced_gates") or {}
    if gates:
        for cat, tools in sorted(gates.items()):
            add(f"  gate ({cat:<13})  {', '.join(tools)}")
    else:
        add("  enforced gates          none detected")
    if data.get("bulk_dirs"):
        add("  skipped bulk dirs       " + ", ".join(
            f"{b['dir']} ({b['files']}f)" for b in data["bulk_dirs"][:10]
        ))
    add("")

    git = data.get("git")
    add("GIT")
    if git:
        add(f"  branch {git['branch']}   commits {git['total_commits']}   "
            f"files changed in last {git['window_days']}d: {git['changed_file_count']}")
        add("  top churn:")
        for rel, count in git["top_churn"][:20]:
            add(f"    {count:>4}  {rel}")
    elif args.no_git:
        add("  skipped (--no-git)")
    else:
        add("  unavailable (not a git repository, or git not installed)")
    add("")
    add("Reminder: this is a map, not findings. Nothing is a recommendation until")
    add("the code behind it has been read.")
    return "\n".join(out)


def render_markdown(data: dict, args) -> str:
    stats = data["file_stats"]
    out = []
    add = out.append
    add(f"# Repository Survey — {os.path.basename(data['root'])}")
    add("")
    add(f"- **Root:** `{data['root']}`")
    add(f"- **Files scanned:** {data['file_count']} "
        f"(source {stats['source_files']}, tests {stats['test_files']})")
    add(f"- **Source lines:** {stats['source_lines']:,} "
        f"(mean {stats['mean_lines']}, median {stats['median_lines']})")
    add(f"- **Test ratio:** {stats['test_ratio']} test files per source file")
    add("")

    add("## Languages")
    add("")
    add("| Language | Files | Lines |")
    add("|---|---:|---:|")
    for language, count in data["lines_by_language"].most_common():
        add(f"| {language} | {data['by_language'].get(language, 0)} | {count:,} |")
    add("")

    add(f"## Largest source files (top {len(data['largest'])})")
    add("")
    for lines, rel in data["largest"]:
        add(f"- `{lines:,}` — `{rel}`")
    add(f"- Files over {args.max_lines} lines: **{len(data['oversized'])}**")
    add("")

    add("## Author markers (source)")
    add("")
    add(f"Total: {sum(data['marker_counts'].values())}. "
        + ", ".join(f"{k} {v}" for k, v in data["marker_counts"].most_common()))
    if data.get("test_marker_counts"):
        add(f"Test markers (excluded from source debt): {sum(data['test_marker_counts'].values())}.")
    add("")
    for rel, count in data["marker_by_file"].most_common(10):
        add(f"- `{count}` — `{rel}`")
    add("")

    add("## Tests")
    add("")
    add(f"Source modules with no test reference: **{len(data['untested'])}**")
    add("")
    for rel in data["untested"][:25]:
        add(f"- `{rel}`")
    add("")

    if data["phase_groups"]:
        add("## Phase-suffixed features (Rework candidates)")
        add("")
        for base, nums in data["phase_groups"][:20]:
            add(f"- `{base}` — phases {', '.join(str(n) for n in nums)} ({len(nums)} files)")
        add("")
        add(f"Total phase-suffixed files: {data['phase_file_count']}")
        add("")

    if data["duplicate_stems"]:
        add("## Duplicate file stems")
        add("")
        for stem, paths in data["duplicate_stems"][:20]:
            add(f"- `{stem}` — {', '.join('`' + p + '`' for p in paths)}")
        add("")

    add("## Declared dependencies")
    add("")
    for entry in data.get("dependencies", []):
        add(f"- `{entry['path']}` — {entry['count']} packages: "
            + (", ".join(f"`{n}`" for n in entry["names"][:15]) or "(none parsed)"))
    add("")

    add("## Delivery & enforced gates")
    add("")
    add(f"- CI: {', '.join(data['ci']) if data['ci'] else 'none found'}")
    add(f"- Docs: {', '.join(data['docs'][:12]) if data['docs'] else 'none found'}")
    add(f"- Rule / config: {', '.join(data['rules'][:12]) if data['rules'] else 'none found'}")
    gates = data.get("enforced_gates") or {}
    if gates:
        for cat, tools in sorted(gates.items()):
            add(f"- Enforced {cat}: {', '.join(f'`{t}`' for t in tools)}")
    if data.get("bulk_dirs"):
        add("- Skipped bulk directories (use `--force-include` if authored): " + ", ".join(
            f"`{b['dir']}` ({b['files']} files)" for b in data["bulk_dirs"][:12]
        ))
    add("")

    git = data.get("git")
    add("## Git")
    add("")
    if git:
        add(f"Branch `{git['branch']}`, {git['total_commits']} commits, "
            f"{git['changed_file_count']} files changed in the last {git['window_days']} days.")
        add("")
        for rel, count in git["top_churn"][:20]:
            add(f"- `{count}` — `{rel}`")
    elif args.no_git:
        add("Skipped (`--no-git`).")
    else:
        add("Unavailable (not a git repository, or git not installed).")
    add("")
    add("This is a map, not findings. Nothing is a recommendation until the code behind it has been read.")
    return "\n".join(out)


def jsonable(value: Any) -> Any:
    """Convert Counters, sets and tuples into plain JSON-safe structures."""
    if isinstance(value, Counter):
        return dict(value.most_common())
    if isinstance(value, defaultdict):
        return {k: (sorted(v) if isinstance(v, set) else v) for k, v in value.items()}
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, set):
        return sorted(value)
    return value


def main(argv=None) -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    parser = argparse.ArgumentParser(
        prog="repo_survey",
        description="Inventory a repository for the improvement-advisor skill.",
    )
    parser.add_argument("root", nargs="?", default=".",
                        help="project directory to survey (default: current directory)")
    parser.add_argument("--json", metavar="PATH",
                        help="write the full machine-readable survey to PATH")
    parser.add_argument("--markdown", action="store_true",
                        help="print the summary as markdown instead of plain text")
    parser.add_argument("--max-lines", type=int, default=500,
                        help="line threshold for oversized files (default: 500)")
    parser.add_argument("--top", type=int, default=20,
                        help="how many large files to list (default: 20)")
    parser.add_argument("--days", type=int, default=90,
                        help="git churn window in days (default: 90)")
    parser.add_argument("--no-git", action="store_true",
                        help="skip git-derived churn data")
    parser.add_argument("--force-include", default="",
                        help="comma-separated directory names to include even if skipped as bulk")
    parser.add_argument("--temp", action="store_true",
                        help="write survey.json and digest.md to an isolated OS temp directory")
    parser.add_argument("--quiet", action="store_true",
                        help="suppress the printed summary (use with --json or --temp)")
    args = parser.parse_args(argv)
    force_include = frozenset(s.strip() for s in args.force_include.split(",") if s.strip())

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2

    data = scan(root, args.top, args.max_lines, force_include=force_include)
    find_ci_and_manifests(root, data)
    data["git"] = None if args.no_git else git_churn(root, args.days)
    derive(data)

    payload: dict = jsonable(data)
    payload["options"] = {
        "max_lines": args.max_lines,
        "top": args.top,
        "days": args.days,
        "no_git": args.no_git,
        "force_include": sorted(force_include),
    }

    if args.temp:
        temp_dir = Path(tempfile.mkdtemp(prefix="repo_survey_"))
        json_path = temp_dir / "survey.json"
        digest_path = temp_dir / "digest.md"
        json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        digest_path.write_text(render_markdown(data, args) + "\n", encoding="utf-8")
        print(f"survey json: {json_path}")
        print(f"digest md:   {digest_path}")

    if args.json:
        try:
            with open(args.json, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2)
        except OSError as exc:
            print(f"error: could not write {args.json}: {exc}", file=sys.stderr)
            return 2

    if not args.quiet:
        print(render_markdown(data, args) if args.markdown else render_text(data, args))
    return 0


if __name__ == "__main__":
    sys.exit(main())
