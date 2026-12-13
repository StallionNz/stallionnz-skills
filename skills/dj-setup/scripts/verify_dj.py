#!/usr/bin/env python3
"""
verify_dj.py
Mechanically verifies the integrity of a DJ workspace:
1. Required files and directories in dj/ and root AGENTS.md exist.
2. setup_state.json is valid JSON.
3. No unfilled {{PLACEHOLDER}} tokens remain in dj/*.md or AGENTS.md.
4. Registry consistency between dj/tracks.md and directories in
   dj/tracks/ and dj/archive/.

Usage:
    python verify_dj.py --project-dir .

Exit codes: 0 valid; 1 verification errors found; 2 bad arguments.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_FILES = [
    "product.md",
    "product-guidelines.md",
    "tech-stack.md",
    "workflow.md",
    "tool_use_rules.md",
    "tracks.md",
    "setup_state.json",
]

REQUIRED_DIRS = [
    "tracks",
    "archive",
]

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
TRACK_LINK_RE = re.compile(r"(?:\./)?dj/(tracks|archive)/([A-Za-z0-9_.-]+)")


def verify_workspace(project_dir: Path) -> tuple[list[str], list[str], dict]:
    """Verify DJ structure and registry integrity. Returns (errors, warnings, stats)."""
    errors: list[str] = []
    warnings: list[str] = []
    root = project_dir.resolve()
    dj_dir = root / "dj"

    if not dj_dir.is_dir():
        return [f"missing dj directory: {dj_dir}"], [], {}

    for fname in REQUIRED_FILES:
        fpath = dj_dir / fname
        if not fpath.is_file():
            errors.append(f"missing required file: dj/{fname}")
        elif fpath.stat().st_size == 0:
            errors.append(f"required file is empty: dj/{fname}")

    for dname in REQUIRED_DIRS:
        dpath = dj_dir / dname
        if not dpath.is_dir():
            errors.append(f"missing required directory: dj/{dname}/")

    agents_md = root / "AGENTS.md"
    if not agents_md.is_file():
        errors.append("missing root AGENTS.md")
    else:
        # Existence alone proves nothing: the root file is only useful if it
        # sends the agent to the DJ rulebook and track registry.
        agents_text = agents_md.read_text(encoding="utf-8", errors="replace")
        if "tool_use_rules.md" not in agents_text and "dj/tracks.md" not in agents_text:
            errors.append(
                "root AGENTS.md does not point at the DJ workspace "
                "(expected a reference to `dj/tool_use_rules.md` or `dj/tracks.md`)"
            )

    state_file = dj_dir / "setup_state.json"
    if state_file.is_file():
        try:
            json.loads(state_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in dj/setup_state.json: {exc}")

    # Check for unfilled placeholders
    md_files = list(dj_dir.glob("*.md"))
    if agents_md.is_file():
        md_files.append(agents_md)
    for md_path in sorted(md_files):
        text = md_path.read_text(encoding="utf-8", errors="replace")
        tokens = sorted(set(PLACEHOLDER_RE.findall(text)))
        if tokens:
            rel = md_path.relative_to(root).as_posix()
            errors.append(f"unfilled template token(s) in `{rel}`: {', '.join(tokens)}")

    # Registry consistency
    tracks_dir = dj_dir / "tracks"
    archive_dir = dj_dir / "archive"
    active_on_disk = (
        sorted(d.name for d in tracks_dir.iterdir() if d.is_dir())
        if tracks_dir.is_dir()
        else []
    )
    archived_on_disk = (
        sorted(d.name for d in archive_dir.iterdir() if d.is_dir())
        if archive_dir.is_dir()
        else []
    )

    for tid in active_on_disk:
        tdir = tracks_dir / tid
        for req in ("metadata.json", "spec.md", "plan.md"):
            if not (tdir / req).is_file():
                errors.append(f"active track `{tid}` is missing `{req}`")

    tracks_md = dj_dir / "tracks.md"
    linked_active: set[str] = set()
    linked_archived: set[str] = set()
    if tracks_md.is_file():
        ttext = tracks_md.read_text(encoding="utf-8", errors="replace")
        active_section = ttext
        archived_section = ""
        if "## Archived Tracks" in ttext:
            parts = ttext.split("## Archived Tracks", 1)
            active_section = parts[0]
            archived_section = parts[1]

        for m in TRACK_LINK_RE.finditer(ttext):
            kind, tid = m.group(1), m.group(2)
            target_dir = dj_dir / kind / tid
            if not target_dir.is_dir():
                errors.append(
                    f"dj/tracks.md links to missing directory `dj/{kind}/{tid}/`"
                )
            if kind == "tracks":
                linked_active.add(tid)
            else:
                linked_archived.add(tid)

        # Ensure archive links aren't left in Active Tracks
        for m in TRACK_LINK_RE.finditer(active_section):
            if m.group(1) == "archive":
                warnings.append(
                    f"archived track `{m.group(2)}` is referenced before `## Archived Tracks`"
                )

        # Ensure every active directory on disk is registered in tracks.md
        for tid in active_on_disk:
            if tid not in linked_active:
                errors.append(
                    f"active track directory `dj/tracks/{tid}/` is not linked in `dj/tracks.md`"
                )
        for tid in archived_on_disk:
            if tid not in linked_archived:
                warnings.append(
                    f"archived track directory `dj/archive/{tid}/` is not linked in `dj/tracks.md`"
                )

    stats = {
        "active_tracks": len(active_on_disk),
        "archived_tracks": len(archived_on_disk),
        "linked_active": len(linked_active),
        "linked_archived": len(linked_archived),
    }
    return errors, warnings, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify a DJ project setup.")
    parser.add_argument("--project-dir", "-d", default=".", help="Project root directory (default: .)")
    parser.add_argument("--quiet", action="store_true", help="Only print output on errors")
    args = parser.parse_args(argv)

    project_dir = Path(args.project_dir)
    if not project_dir.is_dir():
        print(f"error: project directory not found: {project_dir}", file=sys.stderr)
        return 2

    errors, warnings, stats = verify_workspace(project_dir)
    if not (args.quiet and not errors):
        status = "FAIL" if errors else "OK"
        print(f"{status}: DJ workspace `{project_dir.resolve()}`")
        if stats:
            print(
                f"  tracks: {stats['active_tracks']} active ({stats['linked_active']} linked), "
                f"{stats['archived_tracks']} archived ({stats['linked_archived']} linked)"
            )
        for w in warnings:
            print(f"  warning: {w}")
        for e in errors:
            print(f"  error: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
