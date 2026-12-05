#!/usr/bin/env python3
"""
verify_track.py
Deterministic verification script for a Conductor development track.
Validates metadata.json, spec.md, plan.md structure, remaining template placeholders,
file/line citations against --project-dir, and registration in conductor/tracks.md
and conductor/product.md.

Exit codes:
  0 = valid
  1 = verification failure(s)
  2 = invalid arguments / invocation error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable


PLACEHOLDER_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
PHASE_HEADING_RE = re.compile(r"^##\s+Phase\b(.*)$", re.IGNORECASE)
TASK_LINE_RE = re.compile(r"^\s*-\s+\[([ x~])\]\s+Task:\s*(.+)$")
MANUAL_CHECKPOINT_TEXT = "Conductor - User Manual Verification"

PATH_LINE_RE = re.compile(
    r"(?<![A-Za-z0-9_/:\\])([A-Za-z0-9_.\-/\\]+?\.[A-Za-z0-9_]+):(\d+)(?:-(\d+))?(?![A-Za-z0-9_])"
)
BACKTICK_SPAN_RE = re.compile(r"`([^`\n]+)`")

FILE_EXTENSIONS = {
    ".py", ".pyi", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".rs", ".go", ".java", ".kt", ".kts", ".cs", ".cpp", ".cc", ".c", ".h", ".hpp",
    ".rb", ".php", ".swift", ".scala", ".sql", ".sh", ".bash", ".ps1", ".bat", ".cmd",
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml", ".md", ".txt",
    ".html", ".htm", ".css", ".scss", ".less", ".env",
}

MARK_NEW_LINE_RE = re.compile(r"(\(new\)|\[new\]|\bnew:)", re.IGNORECASE)
MARK_NEW_BEFORE_RE = re.compile(r"(?:\bnew:\s*|\[new\]\s*)$", re.IGNORECASE)
MARK_NEW_AFTER_RE = re.compile(r"^\s*(?:\(new\)|\[new\])", re.IGNORECASE)


def resolve_track_dir(project_dir: Path, track_arg: str) -> Path:
    """Resolve --track argument to a track directory."""
    candidate = Path(track_arg)
    if candidate.is_dir():
        return candidate.resolve()

    tracks_root = project_dir / "conductor" / "tracks"
    direct = tracks_root / track_arg
    if direct.is_dir():
        return direct.resolve()

    if tracks_root.is_dir():
        needle = track_arg.lower()
        matches = [
            d for d in sorted(tracks_root.iterdir())
            if d.is_dir() and needle in d.name.lower()
        ]
        if len(matches) == 1:
            return matches[0].resolve()
        if len(matches) > 1:
            names = ", ".join(m.name for m in matches)
            raise ValueError(f"Ambiguous track '{track_arg}' matches multiple directories: {names}")

    raise FileNotFoundError(
        f"Track '{track_arg}' not found at '{candidate}' or under '{tracks_root}'"
    )


def strip_rel_prefix(raw_path: str) -> str:
    norm = raw_path.replace("\\", "/").strip()
    while norm.startswith("./"):
        norm = norm[2:]
    return norm


def is_new_marked(line: str, start: int, end: int, require_adjacent: bool) -> bool:
    before = line[:start]
    after = line[end:]
    if MARK_NEW_BEFORE_RE.search(before) or MARK_NEW_AFTER_RE.match(after):
        return True
    if not require_adjacent and MARK_NEW_LINE_RE.search(line):
        return True
    return False


def looks_like_repo_file(token: str) -> bool:
    """Heuristic filter to separate file paths from commands, globs, or dotted symbols."""
    if not token or any(ch in token for ch in (" ", "\t", "*", "?", "<", ">", "|", "$", "{", "}")):
        return False
    if "://" in token or token.startswith(("http:", "https:", "mailto:", "-")):
        return False
    norm = strip_rel_prefix(token)
    if not norm or norm.endswith("/"):
        return False
    # Strip trailing :line or :start-end if present when passed here
    base = re.sub(r":\d+(?:-\d+)?$", "", norm)
    ext = Path(base).suffix.lower()
    if not ext or ext[1:].isdigit():
        return False
    if "/" in base:
        return ext in FILE_EXTENSIONS or True
    return ext in FILE_EXTENSIONS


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


def check_placeholders(file_path: Path, text: str, errors: list[str]) -> None:
    for idx, line in iter_non_fenced_lines(text):
        for match in PLACEHOLDER_RE.finditer(line):
            errors.append(
                f"{file_path.name}:{idx}: unreplaced template placeholder '{match.group(0)}'"
            )


def validate_metadata(track_dir: Path, errors: list[str]) -> dict | None:
    meta_path = track_dir / "metadata.json"
    if not meta_path.is_file():
        errors.append(f"Missing required file: {meta_path}")
        return None
    try:
        raw = meta_path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Invalid metadata.json ({meta_path}): {exc}")
        return None
    if not isinstance(data, dict):
        errors.append(f"metadata.json must be a JSON object ({meta_path})")
        return None

    for key in ("track_id", "name", "type", "status"):
        val = data.get(key)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"metadata.json missing or empty required key '{key}'")
        elif PLACEHOLDER_RE.search(val):
            errors.append(f"metadata.json key '{key}' contains unreplaced placeholder '{val}'")

    return data


def validate_plan_structure(plan_path: Path, plan_text: str, errors: list[str]) -> None:
    phases: list[tuple[str, int, list[tuple[int, str, str]]]] = []
    current_title: str | None = None
    current_line = 0
    current_tasks: list[tuple[int, str, str]] = []

    for idx, line in iter_non_fenced_lines(plan_text):
        phase_m = PHASE_HEADING_RE.match(line.strip())
        if phase_m:
            if current_title is not None:
                phases.append((current_title, current_line, current_tasks))
            current_title = line.strip()
            current_line = idx
            current_tasks = []
            continue

        if current_title is not None:
            task_m = TASK_LINE_RE.match(line)
            if task_m:
                current_tasks.append((idx, task_m.group(1), task_m.group(2).strip()))

    if current_title is not None:
        phases.append((current_title, current_line, current_tasks))

    if not phases:
        errors.append(f"{plan_path.name}: expected at least one '## Phase ...' section")
        return

    for title, line_no, tasks in phases:
        if not tasks:
            errors.append(f"{plan_path.name}:{line_no}: phase '{title}' has no '- [ ] Task:' items")
            continue
        last_line, _state, last_desc = tasks[-1]
        if MANUAL_CHECKPOINT_TEXT not in last_desc:
            errors.append(
                f"{plan_path.name}:{last_line}: phase '{title}' must end with a "
                f"'{MANUAL_CHECKPOINT_TEXT}' task"
            )


def resolve_repo_target(
    raw_path: str, project_dir: Path, track_dir: Path
) -> tuple[bool, Path]:
    """Return (should_skip, resolved_path) for a cited path."""
    norm = strip_rel_prefix(raw_path)
    if norm == "conductor" or norm.startswith("conductor/"):
        return True, project_dir / norm

    candidate = Path(norm)
    if candidate.is_absolute():
        return False, candidate

    proj_target = (project_dir / norm).resolve()
    if "/" not in norm:
        # Bare filename (e.g. spec.md, workflow.md, metadata.json) may live inside track or conductor/
        for alt in (track_dir / norm, project_dir / "conductor" / norm):
            if alt.exists():
                return False, alt.resolve()
    return False, proj_target


def validate_citations_in_file(
    doc_path: Path,
    doc_text: str,
    project_dir: Path,
    track_dir: Path,
    errors: list[str],
) -> None:
    line_counts: dict[Path, int] = {}

    def get_line_count(path: Path) -> int:
        if path not in line_counts:
            try:
                content = path.read_text(encoding="utf-8", errors="replace")
                line_counts[path] = len(content.splitlines())
            except OSError:
                line_counts[path] = -1
        return line_counts[path]

    for idx, line in iter_non_fenced_lines(doc_text):
        checked_spans: list[tuple[int, int]] = []

        # 1. Check explicit path:line or path:start-end citations
        for m in PATH_LINE_RE.finditer(line):
            raw_path = m.group(1)
            start_line = int(m.group(2))
            end_line = int(m.group(3)) if m.group(3) else start_line

            # Skip URLs like https://example.com:8080 or IP:port (numeric extension)
            prefix_ctx = line[:m.start()]
            if prefix_ctx.endswith("://") or "://" in line[max(0, m.start() - 12):m.start()]:
                continue
            ext = Path(raw_path).suffix
            if ext and ext[1:].isdigit():
                continue
            if is_new_marked(line, m.start(), m.end(), require_adjacent=True):
                continue

            should_skip, target = resolve_repo_target(raw_path, project_dir, track_dir)
            checked_spans.append((m.start(), m.end()))
            if should_skip:
                continue

            if not target.is_file():
                errors.append(
                    f"{doc_path.name}:{idx}: cited file not found: '{raw_path}' -> {target}"
                )
                continue

            total = get_line_count(target)
            if total < 0:
                errors.append(f"{doc_path.name}:{idx}: unreadable cited file: '{raw_path}'")
                continue
            if start_line < 1 or end_line < start_line or end_line > total:
                errors.append(
                    f"{doc_path.name}:{idx}: line range {start_line}-{end_line} out of bounds "
                    f"for '{raw_path}' (file has {total} lines)"
                )

        # 2. Check backticked file paths without :line
        for m in BACKTICK_SPAN_RE.finditer(line):
            span_start, span_end = m.start(), m.end()
            if any(cs <= span_start and span_end <= ce for cs, ce in checked_spans):
                continue
            token = m.group(1).strip()
            # If token is path:line already handled above, skip here
            if PATH_LINE_RE.fullmatch(token):
                continue
            if not looks_like_repo_file(token):
                continue
            if is_new_marked(line, span_start, span_end, require_adjacent=False):
                continue

            should_skip, target = resolve_repo_target(token, project_dir, track_dir)
            if should_skip:
                continue
            if not target.exists():
                errors.append(
                    f"{doc_path.name}:{idx}: cited backticked path not found: '{token}' -> {target}"
                )


def validate_registry_links(
    project_dir: Path, track_id: str, track_name: str, errors: list[str]
) -> None:
    conductor_dir = project_dir / "conductor"
    tracks_md = conductor_dir / "tracks.md"
    product_md = conductor_dir / "product.md"

    expected_link_fragment = f"conductor/tracks/{track_id}"

    if not tracks_md.is_file():
        errors.append(f"Missing registry file: {tracks_md}")
    else:
        tracks_text = tracks_md.read_text(encoding="utf-8", errors="replace")
        if expected_link_fragment not in tracks_text:
            errors.append(
                f"conductor/tracks.md does not register link to '{expected_link_fragment}'"
            )

    if not product_md.is_file():
        errors.append(f"Missing product registry file: {product_md}")
    else:
        product_text = product_md.read_text(encoding="utf-8", errors="replace")
        has_link = expected_link_fragment in product_text
        has_name = bool(track_name) and track_name in product_text
        if not (has_link or has_name):
            errors.append(
                f"conductor/product.md does not register active track '{track_name}' "
                f"or link '{expected_link_fragment}'"
            )


def verify_track(project_dir: Path, track_arg: str) -> tuple[bool, list[str], Path | None]:
    errors: list[str] = []
    track_dir = resolve_track_dir(project_dir, track_arg)
    track_id = track_dir.name

    meta = validate_metadata(track_dir, errors)
    track_name = (meta or {}).get("name", "") if isinstance(meta, dict) else ""

    spec_path = track_dir / "spec.md"
    plan_path = track_dir / "plan.md"

    if not spec_path.is_file():
        errors.append(f"Missing required file: {spec_path}")
    else:
        spec_text = spec_path.read_text(encoding="utf-8", errors="replace")
        if not spec_text.strip():
            errors.append(f"{spec_path.name}: file is empty")
        else:
            check_placeholders(spec_path, spec_text, errors)
            validate_citations_in_file(spec_path, spec_text, project_dir, track_dir, errors)

    if not plan_path.is_file():
        errors.append(f"Missing required file: {plan_path}")
    else:
        plan_text = plan_path.read_text(encoding="utf-8", errors="replace")
        if not plan_text.strip():
            errors.append(f"{plan_path.name}: file is empty")
        else:
            check_placeholders(plan_path, plan_text, errors)
            validate_plan_structure(plan_path, plan_text, errors)
            validate_citations_in_file(plan_path, plan_text, project_dir, track_dir, errors)

    validate_registry_links(project_dir, track_id, track_name, errors)
    return len(errors) == 0, errors, track_dir


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify structure, placeholders, citations, and registration of a Conductor track."
    )
    parser.add_argument(
        "--track", required=True, help="Track ID, directory path, or unique substring in conductor/tracks/"
    )
    parser.add_argument(
        "--project-dir", "-d", default=".", help="Project root directory (default: .)"
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true", help="Suppress OK output; only print errors"
    )
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    if not project_dir.is_dir():
        print(f"[ERROR] Project directory not found: {project_dir}", file=sys.stderr)
        return 2

    try:
        ok, errors, track_dir = verify_track(project_dir, args.track)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if not ok:
        print(f"[FAIL] Track verification failed for {track_dir.name}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if not args.quiet:
        print(f"[OK] Track '{track_dir.name}' passed verification ({track_dir})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
