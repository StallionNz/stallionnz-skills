#!/usr/bin/env python3
"""
archive_track.py
Automates verifying completion and archiving a DJ track.
Moves dj/tracks/<track_id> to dj/archive/<track_id>, updates
metadata.json, dj/tracks.md, and dj/product.md.
Supports --check (dry-run readiness verification) and --force (override incomplete gate).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterable


CHECKBOX_RE = re.compile(r"^\s*-\s+\[([ x~])\]\s+(.+)$")
MANUAL_CHECKPOINT_TEXT = "DJ - User Manual Verification"
PATH_LINE_RE = re.compile(
    r"(?<![A-Za-z0-9_/:\\])([A-Za-z0-9_.\-/\\]+?\.[A-Za-z0-9_]+):(\d+)(?:-(\d+))?(?![A-Za-z0-9_])"
)
MARK_NEW_BEFORE_RE = re.compile(r"(?:\bnew:\s*|\[new\]\s*)$", re.IGNORECASE)
MARK_NEW_AFTER_RE = re.compile(r"^\s*(?:\(new\)|\[new\])", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")


def iter_non_fenced_lines(text: str) -> Iterable[tuple[int, str]]:
    """Yield (1-based line_num, line_text) outside fenced code blocks."""
    in_fence = False
    fence_char = ""
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            ch = stripped[0]
            if not in_fence:
                in_fence = True
                fence_char = ch
                continue
            if ch == fence_char:
                in_fence = False
                fence_char = ""
                continue
        if not in_fence:
            yield idx, line


def resolve_source_track(active_tracks_dir: Path, track_identifier: str) -> Path:
    """Resolve track_identifier against dj/tracks/."""
    if not active_tracks_dir.is_dir():
        raise FileNotFoundError(f"Active tracks directory not found: {active_tracks_dir}")

    direct = active_tracks_dir / track_identifier
    if direct.is_dir():
        return direct.resolve()

    needle = track_identifier.lower()
    matches = [
        d for d in sorted(active_tracks_dir.iterdir())
        if d.is_dir() and needle in d.name.lower()
    ]
    if not matches:
        # Also try matching by metadata.json "name"
        for d in sorted(active_tracks_dir.iterdir()):
            if not d.is_dir():
                continue
            meta_file = d / "metadata.json"
            if meta_file.is_file():
                try:
                    m = json.loads(meta_file.read_text(encoding="utf-8"))
                    if needle in str(m.get("name", "")).lower():
                        matches.append(d)
                except Exception:
                    pass
    if len(matches) == 1:
        return matches[0].resolve()
    if len(matches) > 1:
        names = ", ".join(m.name for m in matches)
        raise ValueError(f"Ambiguous track '{track_identifier}' matches multiple directories: {names}")

    raise FileNotFoundError(f"Track '{track_identifier}' not found in {active_tracks_dir}")


def resolve_track_name(source_dir: Path, track_id: str) -> str:
    """Resolve human-readable track name from metadata.json, plan.md, or spec.md."""
    meta_path = source_dir / "metadata.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            name = meta.get("name")
            if isinstance(name, str) and name.strip() and not PLACEHOLDER_RE.search(name):
                return name.strip()
        except Exception:
            pass

    plan_path = source_dir / "plan.md"
    if plan_path.is_file():
        for line in plan_path.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^#\s+Implementation Plan:\s*(.+)$", line.strip())
            if m and not PLACEHOLDER_RE.search(m.group(1)):
                return m.group(1).strip()

    spec_path = source_dir / "spec.md"
    if spec_path.is_file():
        for line in spec_path.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^#\s+Feature Specification:\s*(.+)$", line.strip())
            if m and not PLACEHOLDER_RE.search(m.group(1)):
                return m.group(1).strip()

    # If missing, use metadata.json track_id or the directory name.
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            tid = meta.get("track_id")
            if isinstance(tid, str) and tid.strip():
                return tid.strip()
        except Exception:
            pass
    return track_id


def check_path_line_citations(
    doc_path: Path, doc_text: str, project_dir: Path, issues: list[str]
) -> int:
    """Verify existing path:line citations in doc_text against project_dir. Returns count checked."""
    checked = 0
    line_counts: dict[Path, int] = {}

    for idx, line in iter_non_fenced_lines(doc_text):
        for m in PATH_LINE_RE.finditer(line):
            raw_path = m.group(1)
            start_line = int(m.group(2))
            end_line = int(m.group(3)) if m.group(3) else start_line

            prefix_ctx = line[:m.start()]
            if prefix_ctx.endswith("://") or "://" in line[max(0, m.start() - 12):m.start()]:
                continue
            ext = Path(raw_path).suffix
            if ext and ext[1:].isdigit():
                continue
            if MARK_NEW_BEFORE_RE.search(prefix_ctx) or MARK_NEW_AFTER_RE.match(line[m.end():]):
                continue

            norm = raw_path.replace("\\", "/").strip()
            while norm.startswith("./"):
                norm = norm[2:]
            if norm == "dj" or norm.startswith("dj/"):
                continue

            target = Path(norm) if Path(norm).is_absolute() else (project_dir / norm).resolve()
            checked += 1
            if not target.is_file():
                issues.append(
                    f"{doc_path.name}:{idx}: cited file not found: '{raw_path}' -> {target}"
                )
                continue

            if target not in line_counts:
                try:
                    line_counts[target] = len(
                        target.read_text(encoding="utf-8", errors="replace").splitlines()
                    )
                except OSError:
                    line_counts[target] = -1

            total = line_counts[target]
            if total < 0:
                issues.append(f"{doc_path.name}:{idx}: unreadable cited file: '{raw_path}'")
            elif start_line < 1 or end_line < start_line or end_line > total:
                issues.append(
                    f"{doc_path.name}:{idx}: cited line range {start_line}-{end_line} out of bounds "
                    f"for '{raw_path}' (has {total} lines)"
                )
    return checked


def verify_track_completion(project_dir: Path, source_dir: Path) -> dict:
    """Inspect plan.md checkboxes, manual checkpoints, spec.md criteria, and path:line citations."""
    issues: list[str] = []
    plan_done = 0
    plan_open = 0
    checkpoints_done = 0
    checkpoints_open = 0
    spec_done = 0
    spec_open = 0
    citations_checked = 0

    plan_path = source_dir / "plan.md"
    if not plan_path.is_file():
        issues.append(f"Missing required file: {plan_path}")
    else:
        plan_text = plan_path.read_text(encoding="utf-8", errors="replace")
        for idx, line in iter_non_fenced_lines(plan_text):
            if PLACEHOLDER_RE.search(line):
                issues.append(f"plan.md:{idx}: unreplaced template placeholder")
            cb = CHECKBOX_RE.match(line)
            if cb:
                state, desc = cb.group(1), cb.group(2).strip()
                is_checkpoint = MANUAL_CHECKPOINT_TEXT in desc
                if state == "x":
                    plan_done += 1
                    if is_checkpoint:
                        checkpoints_done += 1
                else:
                    plan_open += 1
                    if is_checkpoint:
                        checkpoints_open += 1
                        issues.append(f"plan.md:{idx}: manual checkpoint incomplete: '{desc}'")
                    else:
                        issues.append(f"plan.md:{idx}: task incomplete ([{state}]): '{desc}'")
        if plan_done + plan_open == 0:
            issues.append("plan.md: contains no track tasks/checkboxes")
        citations_checked += check_path_line_citations(plan_path, plan_text, project_dir, issues)

    spec_path = source_dir / "spec.md"
    if not spec_path.is_file():
        issues.append(f"Missing required file: {spec_path}")
    else:
        spec_text = spec_path.read_text(encoding="utf-8", errors="replace")
        for idx, line in iter_non_fenced_lines(spec_text):
            if PLACEHOLDER_RE.search(line):
                issues.append(f"spec.md:{idx}: unreplaced template placeholder")
            cb = CHECKBOX_RE.match(line)
            if cb:
                state, desc = cb.group(1), cb.group(2).strip()
                if state == "x":
                    spec_done += 1
                else:
                    spec_open += 1
                    issues.append(f"spec.md:{idx}: acceptance criterion unchecked ([{state}]): '{desc}'")
        citations_checked += check_path_line_citations(spec_path, spec_text, project_dir, issues)

    return {
        "ready": len(issues) == 0,
        "issues": issues,
        "plan_done": plan_done,
        "plan_open": plan_open,
        "checkpoints_done": checkpoints_done,
        "checkpoints_open": checkpoints_open,
        "spec_done": spec_done,
        "spec_open": spec_open,
        "citations_checked": citations_checked,
    }


def print_readiness_report(track_id: str, track_name: str, report: dict) -> None:
    status = "READY" if report["ready"] else "INCOMPLETE"
    print(f"Archive Readiness [{status}] — Track: {track_name} ({track_id})")
    print(
        f"  plan.md tasks:       {report['plan_done']} done, {report['plan_open']} incomplete"
    )
    print(
        f"  Manual checkpoints:  {report['checkpoints_done']} done, {report['checkpoints_open']} incomplete"
    )
    print(
        f"  spec.md criteria:    {report['spec_done']} done, {report['spec_open']} incomplete"
    )
    print(f"  path:line citations: {report['citations_checked']} checked")
    if report["issues"]:
        print("  Issues:")
        for issue in report["issues"]:
            print(f"    - {issue}")


def update_metadata(track_dir: Path, notes: str | None = None) -> dict:
    meta_path = track_dir / "metadata.json"
    if not meta_path.exists():
        return {}
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["status"] = "completed"
    meta["updated_at"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    if notes:
        meta["notes"] = notes
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def update_tracks_md(tracks_md: Path, track_id: str, track_name: str, notes: str | None) -> None:
    if not tracks_md.exists():
        return
    content = tracks_md.read_text(encoding="utf-8")

    # Remove active track section matching either track_name in heading or track_id link in body
    section_re = re.compile(r"(?:^|\n)(?:---\s*\n+)?## \[[ x~]\] Track: [^\n]*[\s\S]*?(?=\n## |\Z)")

    def should_remove(block: str) -> bool:
        heading_line = next((ln for ln in block.splitlines() if ln.strip().startswith("## ")), "")
        if track_name and track_name.lower() in heading_line.lower():
            return True
        if f"dj/tracks/{track_id}" in block:
            return True
        return False

    new_parts: list[str] = []
    last_end = 0
    for m in section_re.finditer(content):
        if should_remove(m.group(0)):
            new_parts.append(content[last_end:m.start()])
            last_end = m.end()
    new_parts.append(content[last_end:])
    content = "".join(new_parts)

    # Clean up redundant dividers and extra blank lines
    content = re.sub(r"(\n---\s*){2,}", "\n---", content)
    content = re.sub(r"\n{3,}", "\n\n", content)

    # Ensure ## Active Tracks isn't left dangling without placeholder if empty
    active_match = re.search(r"(## Active Tracks\n)([\s\S]*?)(\n## Archived Tracks|\Z)", content)
    if active_match:
        body = active_match.group(2)
        meaningful = [
            ln.strip() for ln in body.splitlines()
            if ln.strip() and ln.strip() != "---"
        ]
        if not meaningful:
            content = (
                content[:active_match.start(2)]
                + "\n*(No active tracks)*\n\n---\n"
                + content[active_match.end(2):]
            )

    # Add to Archived Tracks (stripping empty placeholder if present)
    archive_line = (
        f"- **{track_name}** — archived: "
        f"[./dj/archive/{track_id}](./dj/archive/{track_id}/) "
        f"({notes or 'Phases complete; verified.'})\n"
    )

    if "## Archived Tracks" in content:
        parts = content.split("## Archived Tracks", 1)
        tail = parts[1].lstrip("\n")
        tail = re.sub(r"^\*\(No archived tracks yet\)\*\s*\n*", "", tail)
        content = parts[0] + "## Archived Tracks\n\n" + archive_line + tail
    else:
        content = content.rstrip() + "\n\n## Archived Tracks\n\n" + archive_line

    tracks_md.write_text(content.rstrip() + "\n", encoding="utf-8")


def update_product_md(product_md: Path, track_id: str, track_name: str, notes: str | None) -> None:
    if not product_md.exists():
        return
    content = product_md.read_text(encoding="utf-8")

    # Remove from Active Tracks (supports ## or ### headings)
    lines = content.splitlines()
    filtered_lines: list[str] = []
    in_active = False
    active_remaining = 0
    for line in lines:
        if re.match(r"^#{2,3}\s+Active Tracks\s*$", line.strip()):
            in_active = True
            filtered_lines.append(line)
            continue
        if in_active and re.match(r"^#{1,3}\s+", line.strip()):
            if active_remaining == 0:
                filtered_lines.append("")
                filtered_lines.append("*(No active tracks)*")
                filtered_lines.append("")
            in_active = False
        if in_active:
            matches_id = f"dj/tracks/{track_id}" in line
            matches_name = bool(track_name) and track_name.lower() in line.lower()
            if matches_id or matches_name:
                continue
            if line.strip().startswith("- ") or line.strip().startswith("* "):
                active_remaining += 1
        filtered_lines.append(line)
    if in_active and active_remaining == 0:
        filtered_lines.append("")
        filtered_lines.append("*(No active tracks)*")

    content = "\n".join(filtered_lines)

    # Add to Archived Tracks in product.md (supports ## or ### headings)
    today = datetime.now().strftime("%Y-%m-%d")
    arch_match = re.search(r"(?m)^(#{2,3}\s+Archived Tracks)\s*$", content)
    if arch_match:
        archived_heading = arch_match.group(1)
        entry_prefix = "####" if archived_heading.startswith("###") else "###"
        archive_entry = (
            f"{entry_prefix} {track_name} — COMPLETE (archived {today})\n"
            f"{notes or 'All phases implemented and tested.'}\n"
        )
        head = content[:arch_match.start()]
        tail = content[arch_match.end():].lstrip("\n")
        tail = re.sub(r"(?i)^\*\(No archived tracks[^)]*\)\*\s*\n*", "", tail)
        content = head + archived_heading + "\n\n" + archive_entry + "\n" + tail
    else:
        archive_entry = (
            f"### {track_name} — COMPLETE (archived {today})\n"
            f"{notes or 'All phases implemented and tested.'}\n"
        )
        content = content.rstrip() + "\n\n## Archived Tracks\n\n" + archive_entry

    content = re.sub(r"\n{3,}", "\n\n", content)
    product_md.write_text(content.rstrip() + "\n", encoding="utf-8")


def archive_track(
    project_dir: Path,
    track_identifier: str,
    notes: str | None = None,
    check_only: bool = False,
    force: bool = False,
) -> dict:
    project_dir = project_dir.resolve()
    dj_dir = project_dir / "dj"
    active_tracks_dir = dj_dir / "tracks"

    source_dir = resolve_source_track(active_tracks_dir, track_identifier)
    track_id = source_dir.name
    track_name = resolve_track_name(source_dir, track_id)

    report = verify_track_completion(project_dir, source_dir)
    if check_only:
        return {
            "track_id": track_id,
            "track_name": track_name,
            "check_only": True,
            "report": report,
        }

    if not report["ready"] and not force:
        return {
            "track_id": track_id,
            "track_name": track_name,
            "aborted": True,
            "report": report,
        }

    archive_dir = dj_dir / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)

    # Update metadata before moving
    update_metadata(source_dir, notes=notes)

    dest_dir = archive_dir / track_id
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    shutil.move(str(source_dir), str(dest_dir))

    tracks_md = dj_dir / "tracks.md"
    product_md = dj_dir / "product.md"
    update_tracks_md(tracks_md, track_id, track_name, notes)
    update_product_md(product_md, track_id, track_name, notes)

    return {
        "track_id": track_id,
        "track_name": track_name,
        "archived_path": str(dest_dir),
        "notes": notes,
        "report": report,
        "aborted": False,
        "check_only": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify completion and archive a DJ track.")
    parser.add_argument("track", help="Track ID or name to archive")
    parser.add_argument("--notes", "-n", default=None, help="Completion summary notes")
    parser.add_argument("--project-dir", "-d", default=".", help="Project root directory")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify completion readiness and print report without moving files",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Archive even if tasks, manual checkpoints, or spec criteria are incomplete",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the readiness report and what would change without moving files",
    )
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    if not project_dir.is_dir():
        print(f"[ERROR] Project directory not found: {project_dir}", file=sys.stderr)
        return 2

    try:
        res = archive_track(
            project_dir,
            args.track,
            notes=args.notes,
            check_only=args.check or args.dry_run,
            force=args.force,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print_readiness_report(res["track_id"], res["track_name"], res["report"])

    if res.get("check_only"):
        if args.dry_run and not args.check:
            if res["report"]["ready"]:
                print("Dry run: would move the track to dj/archive and update dj/tracks.md and dj/product.md.")
                return 0
            print("Dry run: track is not ready to archive.")
            return 1
        return 0 if res["report"]["ready"] else 1

    if res.get("aborted"):
        print(
            "\n[ABORTED] Track is not ready to archive. Complete open items or pass --force to override.",
            file=sys.stderr,
        )
        return 1

    print(f"\n[SUCCESS] Track '{res['track_name']}' successfully archived!")
    print(f"Location: {res['archived_path']}")
    print("Registries updated: dj/tracks.md and dj/product.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())

