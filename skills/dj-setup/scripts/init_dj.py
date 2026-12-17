#!/usr/bin/env python3
"""
init_dj.py
Automated setup script for the DJ spec-driven development framework.
Scaffolds dj/ directory, product.md, product-guidelines.md, tech-stack.md,
workflow.md, tool_use_rules.md, tracks.md, setup_state.json, root AGENTS.md,
and a root CHANGELOG.md when one does not already exist.
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path


def detect_enforced_gates(project_dir: Path) -> dict[str, list[str]]:
    """Detect active linters, typecheckers, formatters, and CI workflows."""
    gates: dict[str, list[str]] = {}

    def add_gate(cat: str, label: str) -> None:
        gates.setdefault(cat, []).append(label)

    pyproject = project_dir / "pyproject.toml"
    if pyproject.is_file():
        txt = pyproject.read_text(encoding="utf-8", errors="ignore").lower()
        if "[tool.ruff]" in txt or "tool.ruff" in txt:
            add_gate("linter", "ruff (pyproject.toml)")
        if "[tool.mypy]" in txt:
            add_gate("typechecker", "mypy (pyproject.toml)")
        if "[tool.black]" in txt:
            add_gate("formatter", "black (pyproject.toml)")
        if "[tool.pytest" in txt:
            add_gate("test-framework", "pytest (pyproject.toml)")

    for name in ("ruff.toml", ".ruff.toml"):
        if (project_dir / name).is_file():
            add_gate("linter", f"ruff ({name})")
    if (project_dir / "mypy.ini").is_file():
        add_gate("typechecker", "mypy (mypy.ini)")
    if (project_dir / ".flake8").is_file():
        add_gate("linter", "flake8 (.flake8)")

    for name in (
        ".eslintrc", ".eslintrc.json", ".eslintrc.js", ".eslintrc.cjs",
        ".eslintrc.yaml", ".eslintrc.yml", "eslint.config.js", "eslint.config.mjs",
        "eslint.config.ts",
    ):
        if (project_dir / name).is_file():
            add_gate("linter", f"eslint ({name})")
            break
    if (project_dir / "biome.json").is_file():
        add_gate("linter", "biome (biome.json)")
    if (project_dir / "tsconfig.json").is_file():
        add_gate("typechecker", "typescript (tsconfig.json)")

    if (project_dir / "clippy.toml").is_file():
        add_gate("linter", "clippy (clippy.toml)")
    for name in (".golangci.yml", ".golangci.yaml", ".golangci.toml"):
        if (project_dir / name).is_file():
            add_gate("linter", f"golangci-lint ({name})")
            break

    wf_dir = project_dir / ".github" / "workflows"
    if wf_dir.is_dir():
        wfs = [f.name for f in wf_dir.glob("*.y*ml") if f.is_file()]
        if wfs:
            add_gate("ci", f"GitHub Actions ({len(wfs)} workflow(s))")

    return gates


def detect_tech_stack(project_dir: Path) -> dict:
    """Analyze project files to infer tech stack defaults."""
    detected = {
        "primary_language": "General Software",
        "core_framework": "Modular Application Architecture",
        "test_framework": "Automated Test Suite",
        "storage_tech": "Local filesystem / configuration files",
        "build_tool": "Standard build and packaging tools",
        "enforced_gates": detect_enforced_gates(project_dir),
    }

    # Python
    if (project_dir / "pyproject.toml").exists() or (project_dir / "requirements.txt").exists() or list(project_dir.glob("*.py")):
        detected["primary_language"] = "Python (3.10+)"
        detected["test_framework"] = "pytest (`python -m pytest`)"
        detected["build_tool"] = "pip / venv / pyproject.toml"
        req_text = ""
        for fname in ("requirements.txt", "pyproject.toml"):
            fpath = project_dir / fname
            if fpath.exists():
                req_text += "\n" + fpath.read_text(encoding="utf-8", errors="ignore").lower()
        if "customtkinter" in req_text or "tkinter" in req_text:
            detected["core_framework"] = "CustomTkinter / Tkinter Desktop GUI"
        elif "fastapi" in req_text:
            detected["core_framework"] = "FastAPI asynchronous web API"
        elif "django" in req_text:
            detected["core_framework"] = "Django web framework"
        elif "flask" in req_text:
            detected["core_framework"] = "Flask web framework"
        return detected

    # Node / TypeScript
    if (project_dir / "package.json").exists():
        pkg_data = {}
        try:
            pkg_data = json.loads((project_dir / "package.json").read_text(encoding="utf-8"))
        except Exception:
            pass
        deps = {**pkg_data.get("dependencies", {}), **pkg_data.get("devDependencies", {})}
        is_ts = (project_dir / "tsconfig.json").exists() or "typescript" in deps
        detected["primary_language"] = "TypeScript / Node.js" if is_ts else "JavaScript / Node.js"
        if "react" in deps or "next" in deps:
            detected["core_framework"] = "Next.js / React" if "next" in deps else "React SPA"
        elif "vue" in deps or "nuxt" in deps:
            detected["core_framework"] = "Nuxt / Vue" if "nuxt" in deps else "Vue SPA"
        elif "express" in deps or "fastify" in deps:
            detected["core_framework"] = "Express / Fastify Backend"
        else:
            detected["core_framework"] = "Node.js application"

        if "vitest" in deps:
            detected["test_framework"] = "Vitest (`npm test` / `vitest run`)"
        elif "jest" in deps:
            detected["test_framework"] = "Jest (`npm test`)"
        else:
            detected["test_framework"] = "npm test"
        detected["build_tool"] = "npm / pnpm / yarn / bun"
        return detected

    # Rust
    if (project_dir / "Cargo.toml").exists():
        detected["primary_language"] = "Rust"
        detected["core_framework"] = "Cargo Rust Crates"
        detected["test_framework"] = "cargo test"
        detected["build_tool"] = "Cargo"
        return detected

    # Go
    if (project_dir / "go.mod").exists():
        detected["primary_language"] = "Go"
        detected["core_framework"] = "Standard Go Modules"
        detected["test_framework"] = "go test ./..."
        detected["build_tool"] = "Go CLI"
        return detected

    # C# / .NET
    csproj_files = list(project_dir.glob("*.csproj")) + list(project_dir.glob("*.sln"))
    if csproj_files:
        detected["primary_language"] = "C# / .NET"
        detected["core_framework"] = ".NET SDK Application"
        detected["test_framework"] = "dotnet test"
        detected["build_tool"] = "dotnet CLI / MSBuild"
        return detected

    # Java / Kotlin
    if (project_dir / "pom.xml").exists() or (project_dir / "build.gradle").exists() or (project_dir / "build.gradle.kts").exists():
        is_gradle = (project_dir / "build.gradle").exists() or (project_dir / "build.gradle.kts").exists()
        is_kt = (project_dir / "build.gradle.kts").exists() or any(project_dir.glob("**/*.kt"))
        detected["primary_language"] = "Kotlin / JVM" if is_kt else "Java / JVM"
        detected["core_framework"] = "Gradle JVM Project" if is_gradle else "Maven JVM Project"
        detected["test_framework"] = "gradle test" if is_gradle else "mvn test"
        detected["build_tool"] = "Gradle" if is_gradle else "Maven"
        return detected

    # C / C++
    if (project_dir / "CMakeLists.txt").exists() or (project_dir / "Makefile").exists():
        has_cpp = any(project_dir.glob("**/*.cpp")) or any(project_dir.glob("**/*.cc"))
        detected["primary_language"] = "C++" if has_cpp else "C / C++"
        detected["core_framework"] = "CMake Project" if (project_dir / "CMakeLists.txt").exists() else "Make Project"
        detected["test_framework"] = "ctest" if (project_dir / "CMakeLists.txt").exists() else "make test"
        detected["build_tool"] = "CMake" if (project_dir / "CMakeLists.txt").exists() else "Make"
        return detected

    return detected


def extract_readme_summary(project_dir: Path) -> tuple[str, str]:
    """Extract project name and brief summary from README.md if present."""
    readme_path = project_dir / "README.md"
    name = project_dir.name
    desc = "A software project adhering to the DJ development method"
    if readme_path.exists():
        try:
            lines = [line.strip() for line in readme_path.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]
            for line in lines:
                if line.startswith("# "):
                    name = line.replace("# ", "").strip()
                    break
            for line in lines:
                if not line.startswith("#") and len(line) > 10:
                    desc = line
                    break
        except Exception:
            pass
    return name, desc


def render_template(template_path: Path, replacements: dict) -> str:
    """Read a template and replace {{PLACEHOLDER}} tags."""
    content = template_path.read_text(encoding="utf-8")
    for key, value in replacements.items():
        content = content.replace(f"{{{{{key}}}}}", str(value))
    return content


def setup_dj(project_dir: Path, name: str = None, description: str = None, force: bool = False) -> dict:
    project_dir = project_dir.resolve()
    templates_dir = Path(__file__).resolve().parent.parent / "assets" / "templates"
    
    if not templates_dir.exists():
        raise FileNotFoundError(f"Templates directory not found at {templates_dir}")

    readme_name, readme_desc = extract_readme_summary(project_dir)
    project_name = name or readme_name or project_dir.name
    project_desc = description or readme_desc

    tech = detect_tech_stack(project_dir)

    replacements = {
        "PROJECT_NAME": project_name,
        "PROJECT_ONE_LINER": project_desc,
        "PRODUCT_VISION": f"empower users with {project_name}'s core capabilities",
        "PRIMARY_LANGUAGE": tech["primary_language"],
        "CORE_FRAMEWORK": tech["core_framework"],
        "TEST_FRAMEWORK": tech["test_framework"],
        "STORAGE_TECH": tech["storage_tech"],
        "BUILD_TOOL": tech["build_tool"],
    }

    dj_dir = project_dir / "dj"
    tracks_dir = dj_dir / "tracks"
    archive_dir = dj_dir / "archive"

    dj_dir.mkdir(parents=True, exist_ok=True)
    tracks_dir.mkdir(parents=True, exist_ok=True)
    archive_dir.mkdir(parents=True, exist_ok=True)

    files_to_generate = [
        ("product.md", "product.md.template"),
        ("product-guidelines.md", "product-guidelines.md.template"),
        ("tech-stack.md", "tech-stack.md.template"),
        ("workflow.md", "workflow.md.template"),
        ("tool_use_rules.md", "tool_use_rules.md.template"),
        ("tracks.md", "tracks.md.template"),
    ]

    created_files = []
    skipped_files = []

    # Root CHANGELOG.md: dj-archive-track moves entries out of [Unreleased] here.
    changelog = project_dir / "CHANGELOG.md"
    if not changelog.exists() or force:
        changelog_content = (
            "# Changelog\n\n"
            "All notable changes to this project are recorded here.\n\n"
            "## [Unreleased]\n"
        )
        changelog.write_text(changelog_content, encoding="utf-8")
        created_files.append(str(changelog))
    else:
        skipped_files.append(str(changelog))

    for dest_name, tmpl_name in files_to_generate:
        dest_file = dj_dir / dest_name
        tmpl_file = templates_dir / tmpl_name
        if dest_file.exists() and not force:
            skipped_files.append(str(dest_file))
            continue
        rendered = render_template(tmpl_file, replacements)
        dest_file.write_text(rendered, encoding="utf-8")
        created_files.append(str(dest_file))

    # setup_state.json
    state_file = dj_dir / "setup_state.json"
    if not state_file.exists() or force:
        state_data = {
            "schema": "dj-state/1",
            "project_name": project_name,
            "status": "initialized",
            "last_step": "dj_setup_complete",
            "initialized_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "detected_stack": tech,
            "version": "1.1.0",
        }
        state_file.write_text(json.dumps(state_data, indent=2), encoding="utf-8")
        created_files.append(str(state_file))

    # Root AGENTS.md
    agents_md = project_dir / "AGENTS.md"
    if not agents_md.exists() or force:
        agents_content = f"""# Agent Instructions - READ THIS FIRST

You are the AI agent working on **{project_name}**.

Before any tool call, **consult the full rulebook**:
[`dj/tool_use_rules.md`](dj/tool_use_rules.md) - every rule there
was distilled from real failures in this repo's session history. It is the
authority; consult the active track before implementing.

## Core Rules
1. Anchor all project scans and file tools strictly to the active workspace root (`{project_dir.as_posix()}`).
2. Write unit tests first before implementing code (Test-Driven Development).
3. Commit after every task with a descriptive conventional commit message; update `CHANGELOG.md` under `## [Unreleased]`.
4. Consult `dj/tracks.md` and the active track plan before implementing any feature.
"""
        agents_md.write_text(agents_content, encoding="utf-8")
        created_files.append(str(agents_md))
    else:
        # Keep the user's file, but do not leave them guessing why the setup
        # instructions are absent: report it like every other skipped file.
        skipped_files.append(str(agents_md))

    return {
        "project_dir": str(project_dir),
        "project_name": project_name,
        "created_files": created_files,
        "skipped_files": skipped_files,
    }


def main():
    parser = argparse.ArgumentParser(description="Initialize the DJ development framework.")
    parser.add_argument("--project-dir", "-d", default=".", help="Project directory (default: current directory)")
    parser.add_argument("--name", "-n", default=None, help="Project name")
    parser.add_argument("--description", "--desc", default=None, help="One-line project description")
    parser.add_argument("--force", "-f", action="store_true", help="Overwrite existing dj files")
    parser.add_argument("--dry-run", action="store_true", help="List the files that would be written and make no changes")
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    if args.dry_run:
        dj_dir = project_dir / "dj"
        candidates = [
            project_dir / "CHANGELOG.md",
            dj_dir / "product.md",
            dj_dir / "product-guidelines.md",
            dj_dir / "tech-stack.md",
            dj_dir / "workflow.md",
            dj_dir / "tool_use_rules.md",
            dj_dir / "tracks.md",
            dj_dir / "setup_state.json",
            project_dir / "AGENTS.md",
        ]
        print("Dry run: no files written.")
        for path in candidates:
            if path.exists() and not args.force:
                print(f"  skip:    {path}")
            elif path.exists():
                print(f"  replace: {path}")
            else:
                print(f"  create:  {path}")
        return
    res = setup_dj(project_dir, name=args.name, description=args.description, force=args.force)
    print(f"\n[SUCCESS] DJ initialized for '{res['project_name']}' in {res['project_dir']}")
    if res["created_files"]:
        print(f"Created {len(res['created_files'])} files:")
        for f in res["created_files"]:
            print(f"  + {f}")
    if res["skipped_files"]:
        print(f"Skipped {len(res['skipped_files'])} existing files (use --force to overwrite):")
        for f in res["skipped_files"]:
            print(f"  ~ {f}")


if __name__ == "__main__":
    main()
