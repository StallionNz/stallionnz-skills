#!/usr/bin/env python3
"""
scaffold_track.py
Automates the creation and registration of a new DJ development track.
Creates dj/tracks/<track_id> with metadata.json, spec.md, and plan.md,
and registers the track in dj/tracks.md and dj/product.md.
"""

import os
import re
import sys
import json
import argparse
import sys
from datetime import datetime
from pathlib import Path


def slugify(text: str) -> str:
    """Convert text to lower snake_case."""
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s-]+", "_", text).strip("_")
    return text


def render_template(template_path: Path, replacements: dict) -> str:
    """Read template and substitute {{KEY}} tags."""
    content = template_path.read_text(encoding="utf-8")
    for key, value in replacements.items():
        content = content.replace(f"{{{{{key}}}}}", str(value))
    return content


def register_in_tracks_md(tracks_md: Path, track_name: str, track_id: str, desc: str) -> bool:
    """Register the new track in dj/tracks.md without duplicating or dropping existing tracks."""
    if not tracks_md.exists():
        return False

    content = tracks_md.read_text(encoding="utf-8")
    if f"dj/tracks/{track_id}" in content:
        return True

    # Strip empty-state placeholder line
    content = re.sub(r"(?m)^\*\(No active tracks yet[^)]*\)\*\s*\n?", "", content)

    entry = (
        f"## [ ] Track: {track_name}\n"
        f"*Link: [./dj/tracks/{track_id}](./dj/tracks/{track_id}/)*\n"
        f"*Status: Initialized — Phase 1 planned ({desc})*\n\n"
        f"---\n"
    )

    if "## Active Tracks" in content:
        before, after = content.split("## Active Tracks", 1)
        after_stripped = after.lstrip("\r\n")
        # If there were no prior active tracks and a lone divider immediately precedes Archived Tracks, drop that divider
        if "## [ " not in after_stripped.split("## Archived Tracks")[0] and after_stripped.startswith("---"):
            after_stripped = after_stripped[3:].lstrip("\r\n")
        new_content = before.rstrip("\r\n") + "\n\n## Active Tracks\n\n" + entry + "\n" + after_stripped
    elif "# Project Tracks" in content:
        before, after = content.split("# Project Tracks", 1)
        new_content = before + "# Project Tracks\n\n" + entry + "\n" + after.lstrip("\r\n")
    else:
        new_content = content.rstrip("\r\n") + "\n\n" + entry

    tracks_md.write_text(new_content, encoding="utf-8")
    return True


def register_in_product_md(product_md: Path, track_name: str, track_id: str = "") -> bool:
    """Add new track to Active Tracks (## or ###) in dj/product.md if present."""
    if not product_md.exists():
        return False
    content = product_md.read_text(encoding="utf-8")
    content = re.sub(r"(?im)^\*\(No active tracks[^)]*\)\*\s*\n?", "", content)
    if track_id and track_id in content:
        product_md.write_text(content, encoding="utf-8")
        return True
    if f"**{track_name}**" in content:
        product_md.write_text(content, encoding="utf-8")
        return True

    lines = content.splitlines()
    new_lines = []
    loc = f"dj/tracks/{track_id}/" if track_id else "dj/tracks/"
    inserted = False
    for line in lines:
        new_lines.append(line)
        if not inserted and re.match(r"^#{2,3}\s+Active Tracks\s*$", line.strip()):
            new_lines.append(f"- **{track_name}** (in progress — see `{loc}`)")
            inserted = True
    if inserted:
        product_md.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        return True
    return False


def create_track(project_dir: Path, name: str, track_type: str = "feature", desc: str = None) -> dict:
    project_dir = project_dir.resolve()
    dj_dir = project_dir / "dj"
    if not dj_dir.exists():
        raise FileNotFoundError(f"DJ directory not found at {dj_dir}. Run dj-setup first.")

    now = datetime.now()
    date_str = now.strftime("%Y%m%d")
    iso_now = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    slug = slugify(name)
    track_id = f"{slug}_{date_str}"
    track_dir = dj_dir / "tracks" / track_id
    track_dir.mkdir(parents=True, exist_ok=True)

    templates_dir = Path(__file__).resolve().parent.parent / "assets" / "templates"
    description = desc or f"Implementation track for {name}"

    replacements = {
        "TRACK_NAME": name,
        "TRACK_ID": track_id,
        "TRACK_TYPE": track_type,
        "TRACK_DESCRIPTION": description,
        "TRACK_OVERVIEW": f"This track implements {name} to deliver enhanced capability and user value.",
        "TRACK_PRIMARY_GOAL": f"Successfully deliver {name} with robust test coverage and intuitive user interaction",
        "TRACK_FEATURES_BREAKDOWN": f"1. Foundation models and schemas\n2. Core processing algorithms\n3. Interface wiring and user controls\n4. Error handling, safety gates, and end-to-end verification",
        "TRACK_DEPENDENCIES": "Existing project modules and testing framework",
        "TRACK_SUMMARY": f"Tracks development of {name}.",
        "CREATED_AT": iso_now,
        "UPDATED_AT": iso_now,
    }

    files = [
        ("metadata.json", "metadata.json.template"),
        ("spec.md", "spec.md.template"),
        ("plan.md", "plan.md.template"),
    ]

    created = []
    for dest_name, tmpl_name in files:
        dest_path = track_dir / dest_name
        tmpl_path = templates_dir / tmpl_name
        content = render_template(tmpl_path, replacements)
        dest_path.write_text(content, encoding="utf-8")
        created.append(str(dest_path))

    tracks_md = dj_dir / "tracks.md"
    product_md = dj_dir / "product.md"

    register_in_tracks_md(tracks_md, name, track_id, description)
    register_in_product_md(product_md, name, track_id=track_id)

    return {
        "track_id": track_id,
        "track_name": name,
        "track_dir": str(track_dir),
        "created_files": created,
    }


def main():
    parser = argparse.ArgumentParser(description="Scaffold a new DJ track.")
    parser.add_argument("--name", "-n", required=True, help="Human-readable track name")
    parser.add_argument("--type", "-t", default="feature", choices=["feature", "refactor", "bugfix", "perf", "architecture"], help="Track type")
    parser.add_argument("--description", "--desc", default=None, help="One-line track summary")
    parser.add_argument("--project-dir", "-d", default=".", help="Project root directory")
    parser.add_argument("--dry-run", action="store_true", help="Show the planned track and files and make no changes")
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    dj_dir = project_dir / "dj"
    if not dj_dir.exists():
        print(f"[ERROR] DJ directory not found at {dj_dir}. Run dj-setup first.", file=sys.stderr)
        sys.exit(1)
    if args.dry_run:
        slug = slugify(args.name)
        track_id = f"{slug}_{datetime.now().strftime('%Y%m%d')}"
        print("Dry run: no files written.")
        print(f"Would create track: {track_id} ({args.type})")
        for name in ("metadata.json", "spec.md", "plan.md"):
            print(f"  create: {dj_dir / 'tracks' / track_id / name}")
        print("Would register the track in dj/tracks.md and dj/product.md")
        return
    res = create_track(project_dir, name=args.name, track_type=args.type, desc=args.description)
    print(f"\n[SUCCESS] Scaffolding complete for track: '{res['track_name']}'")
    print(f"Track ID:  {res['track_id']}")
    print(f"Directory: {res['track_dir']}")
    print("Files created:")
    for f in res["created_files"]:
        print(f"  + {f}")


if __name__ == "__main__":
    main()
