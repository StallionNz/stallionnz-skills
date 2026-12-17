#!/usr/bin/env python3
"""Validate an improvement-advisor report before delivery.

This file is a shared copy. Keep it in sync with the other citation checkers; see docs/MAINTENANCE.md.

Checks:
1. Every `path:line` citation resolves to a real file and line. File paths in
   `**Read:**` or `**Evidence:**` must exist too. If a line moved, the script
   compares the `**Evidence:**` and `**Symptom:**` snippets to find the new line.
2. Required sections exist:
   - `**Scope:**`, `**Not examined:**`, `**Read:**`
   - `What this is, as read`
   - `Do these first`
   - at least one track section
   - `Considered and rejected`
3. Every recommendation block has all required fields. Blocks start with
   `### ENHANCE-#`, `### EXTEND-#`, or `### REWORK-#`. A `REWORK` block must
   also include `**Migration:**`.
4. Scores are integers from 1 to 5. Main-track recommendations need Confidence
   of at least 3. At least one recommendation must meet the cheap-win rule:
   Effort of 2 or less.

Usage:
    python check_citations.py --report report.md --root .
    python check_citations.py --report - --root . --relaxed-lines
    python check_citations.py --report report.md --root . --json-out parsed.json

Exit codes: 0 valid; 1 errors found; 2 bad arguments.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "node_modules", "target", "dist",
    "build", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache",
    ".tox", "site-packages", "_audit", "_xray_scan", ".next",
}

CITATION_BACKTICK_RE = re.compile(
    r"`(?P<path>[^`\r\n:#]+?\.[A-Za-z0-9_]{1,10})(?::L?|#L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?`"
)
CITATION_LINK_RE = re.compile(
    r"\[[^\]]*\]\((?:file:///)?(?P<path>[^)#\r\n]+?\.[A-Za-z0-9_]{1,10})(?:#L?|:L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?\)"
)
CITATION_BARE_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?P<path>(?:[A-Za-z]:[\\/])?(?:[^\s:`\"'()\[\]{}]+[\\/])*[^\s:`\"'()\[\]{}]+\.[A-Za-z0-9_]{1,10})(?::L?|#L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?"
)
BACKTICK_FILE_RE = re.compile(
    r"`(?P<path>[^`\r\n]+?\.[A-Za-z0-9_]{1,10})(?::\d+(?:\s*[-–]\s*\d+)?)?`"
)

HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
REC_HEADING_RE = re.compile(
    r"^(#{2,4})\s+(?P<track>ENHANCE|EXTEND|REWORK)-(?P<num>\d+)\s*(?:—|--|-|:)\s*(?P<title>.+?)\s*$",
    re.IGNORECASE,
)
FENCE_RE = re.compile(r"^\s*(```|~~~)")

SCORES_RE = re.compile(
    r"Impact\s+(?P<impact>-?\d+).*?"
    r"Effort\s+(?P<effort>-?\d+).*?"
    r"Risk\s+(?P<risk>-?\d+).*?"
    r"Conf(?:idence)?\.?\s+(?P<confidence>-?\d+)",
    re.IGNORECASE | re.DOTALL,
)


class AdvisorChecker:
    def __init__(
        self,
        root: Path,
        report_dir: Path | None = None,
        relaxed_lines: bool = False,
        single_file: bool = False,
    ) -> None:
        self.root = root
        self.report_dir = report_dir or root
        self.relaxed_lines = relaxed_lines
        self.single_file = single_file
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.by_basename: dict[str, list[str]] = {}
        self.by_basename_lower: dict[str, list[str]] = {}
        self._line_cache: dict[Path, int] = {}
        self._file_lines_cache: dict[Path, list[str]] = {}
        self.citations = 0
        self.paths_checked = 0
        self.recommendations: list[dict] = []
        self._build_index()

    def _build_index(self) -> None:
        for path in self.root.rglob("*"):
            if not path.is_file():
                continue
            try:
                rel_parts = path.relative_to(self.root).parts
            except ValueError:
                continue
            if set(rel_parts) & SKIP_DIRS:
                continue
            rel = path.relative_to(self.root).as_posix()
            self.by_basename.setdefault(path.name, []).append(rel)
            self.by_basename_lower.setdefault(path.name.lower(), []).append(rel)

    def _line_count(self, path: Path) -> int:
        if path not in self._line_cache:
            try:
                with path.open("rb") as handle:
                    data = handle.read()
                    count = data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
            except OSError:
                count = -1
            self._line_cache[path] = count
        return self._line_cache[path]

    def _get_file_lines(self, path: Path) -> list[str]:
        if path not in self._file_lines_cache:
            try:
                self._file_lines_cache[path] = path.read_text(
                    encoding="utf-8", errors="replace"
                ).splitlines()
            except OSError:
                self._file_lines_cache[path] = []
        return self._file_lines_cache[path]

    def reconcile_target(
        self, resolved: Path, start: int, end: int, evidence: str = ""
    ) -> tuple[int, int]:
        """Find a moved line by matching evidence or symptom snippets within +/- 20 lines (or the full file)."""
        if not evidence or not resolved.is_file():
            return start, end
        snippets = re.findall(r"`([^`\r\n]{4,})`", evidence)
        if not snippets:
            snippets = re.findall(r'"([^"\r\n]{4,})"', evidence)
        if not snippets:
            return start, end

        lines = self._get_file_lines(resolved)
        if not lines:
            return start, end

        for snip in snippets:
            target = snip.strip()
            if not target or len(target) < 4:
                continue
            if re.match(r"^[A-Za-z0-9_./\\-]+\.[A-Za-z0-9_]+(:\d+(-\d+)?)?$", target):
                continue

            in_range = any(
                target in lines[i - 1]
                for i in range(max(1, start), min(len(lines) + 1, max(end, start) + 1))
            )
            if in_range:
                return start, end

            window_start = max(1, start - 20)
            window_end = min(len(lines), max(end, start) + 20)
            found_line = None
            for line_no in range(window_start, window_end + 1):
                if target in lines[line_no - 1]:
                    found_line = line_no
                    break

            if found_line is None and start > len(lines):
                for line_no in range(1, len(lines) + 1):
                    if target in lines[line_no - 1]:
                        found_line = line_no
                        break

            if found_line is not None:
                drift = found_line - start
                length = max(0, end - start)
                new_start = found_line
                new_end = found_line + length
                self.warnings.append(
                    f"line drift detected in `{resolved.name}`: snippet `{target[:35]}` cited at L{start} "
                    f"reconciled to L{new_start} (drift {drift:+d} lines)"
                )
                return new_start, new_end

        return start, end

    def resolve(self, raw_path: str, allow_dir: bool = False) -> tuple[Path | None, int | None, str]:
        """Resolve a cited file (or dir if allow_dir) against root, report_dir, or unique basename."""
        candidate = raw_path.strip().strip("'\"`")
        if candidate.startswith("file:///"):
            candidate = candidate[8:]
        elif candidate.startswith("file://"):
            candidate = candidate[7:]

        candidate = candidate.replace("\\", "/").lstrip("./")

        as_path = Path(candidate)
        if as_path.is_absolute():
            try:
                rel_to_root = as_path.relative_to(self.root)
                direct = self.root / rel_to_root
                if direct.is_file():
                    return direct, self._line_count(direct), ""
                if allow_dir and direct.is_dir():
                    return direct, None, ""
            except ValueError:
                if as_path.is_file():
                    return as_path, self._line_count(as_path), ""
                if allow_dir and as_path.is_dir():
                    return as_path, None, ""

        for base in (self.root, self.report_dir):
            direct = base / candidate
            if direct.is_file():
                return direct, self._line_count(direct), ""
            if allow_dir and direct.is_dir():
                return direct, None, ""

        if "/" not in candidate:
            matches = self.by_basename.get(Path(candidate).name, [])
            if not matches:
                matches = self.by_basename_lower.get(Path(candidate).name.lower(), [])
            if len(matches) == 1:
                resolved = self.root / matches[0]
                return (
                    resolved,
                    self._line_count(resolved),
                    f"shorthand `{raw_path}` resolved to `{matches[0]}`",
                )
            if len(matches) > 1:
                return None, None, f"ambiguous `{raw_path}` matches {len(matches)} files: " + ", ".join(matches[:4])
        else:
            file_name = Path(candidate).name
            matches = self.by_basename.get(file_name, []) or self.by_basename_lower.get(file_name.lower(), [])
            disambiguated = [m for m in matches if m.lower().endswith(candidate.lower())]
            if len(disambiguated) == 1:
                resolved = self.root / disambiguated[0]
                return (
                    resolved,
                    self._line_count(resolved),
                    f"path `{raw_path}` resolved to `{disambiguated[0]}`",
                )

        return None, None, f"not found: `{raw_path}`"

    def find_citations(self, line: str) -> list[tuple[str, int, int]]:
        """Extract `path:line` citations from a line."""
        matches: list[tuple[str, int, int]] = []
        covered_spans: list[tuple[int, int]] = []

        for rx in (CITATION_BACKTICK_RE, CITATION_LINK_RE):
            for m in rx.finditer(line):
                raw_path = m.group("path").strip()
                if raw_path.startswith(("http://", "https://")):
                    covered_spans.append(m.span())
                    continue
                start = int(m.group("start"))
                end = int(m.group("end") or start)
                matches.append((raw_path, start, end))
                covered_spans.append(m.span())

        for m in CITATION_BARE_RE.finditer(line):
            start_idx, end_idx = m.span()
            if any(cs <= start_idx < ce or cs < end_idx <= ce for cs, ce in covered_spans):
                continue
            pre = line[:start_idx]
            if re.search(r"[a-zA-Z0-9+.-]+://$", pre):
                continue
            raw_path = m.group("path").strip()
            if raw_path.startswith(("http", "//")) or "://" in raw_path:
                continue
            ext = Path(raw_path).suffix.lstrip(".")
            if not ext or ext.isdigit():
                continue
            start = int(m.group("start"))
            end = int(m.group("end") or start)
            matches.append((raw_path, start, end))

        return matches

    def check_citation_target(
        self, raw: str, start: int, end: int, context: str, evidence: str = ""
    ) -> tuple[bool, int, int]:
        resolved, count, note = self.resolve(raw)
        if resolved is None:
            self.errors.append(f"{context}: {note}")
            return False, start, end
        if note:
            self.warnings.append(f"{context}: {note}")
        if start < 1:
            self.errors.append(f"{context}: `{raw}` cites line 0")
            return False, start, end
        if end < start:
            self.errors.append(f"{context}: `{raw}` range ends before it starts")
            return False, start, end

        start, end = self.reconcile_target(resolved, start, end, evidence)

        if count is not None and count >= 0 and (start > count or end > count):
            msg = f"{context}: `{raw}` cites line {max(start, end)} but `{resolved.name}` has {count} lines"
            if self.relaxed_lines:
                self.warnings.append(f"{msg} (relaxed mode: line drift permitted)")
            else:
                self.errors.append(msg)
                return False, start, end
        return True, start, end

    def _extract_field(self, block: str, field_name: str) -> str:
        """Extract single- or multi-line value following **FieldName:** up to next **Field:**."""
        pat = re.compile(
            rf"(?ms)^\*\*{re.escape(field_name)}:\*\*\s*(.*?)(?=^\*\*[A-Za-z][A-Za-z ]+:\*\*|\Z)"
        )
        m = pat.search(block)
        return m.group(1).strip() if m else ""

    def check(self, text: str) -> None:
        lines = text.splitlines()
        in_fence = False
        headings: list[tuple[int, int, str]] = []
        rec_blocks: list[tuple[int, int, str, str, str]] = []
        current: tuple[int, int, str, str, str] | None = None

        for number, line in enumerate(lines, start=1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            heading = HEADING_RE.match(line)
            if heading:
                level, htitle = len(heading.group(1)), heading.group(2)
                headings.append((number, level, htitle))
                if current and level <= current[1]:
                    rec_blocks.append((current[0], number - 1, current[2], current[3], current[4]))
                    current = None
                rmatch = REC_HEADING_RE.match(line)
                if rmatch and current is None:
                    current = (
                        number,
                        len(rmatch.group(1)),
                        rmatch.group("track").upper(),
                        rmatch.group("num"),
                        rmatch.group("title"),
                    )
        if current:
            rec_blocks.append((current[0], len(lines), current[2], current[3], current[4]))

        # Map lines inside recommendation blocks to combined Evidence + Symptom/Where it breaks snippets
        line_to_context: dict[int, str] = {}
        for start, end, _track, _num, _title in rec_blocks:
            block = "\n".join(lines[start - 1 : end])
            ev = self._extract_field(block, "Evidence")
            sym = self._extract_field(block, "Symptom") or self._extract_field(block, "Where it breaks")
            ctx = f"{ev}\n{sym}".strip()
            for ln in range(start, end + 1):
                line_to_context[ln] = ctx

        # Validate line-by-line citations outside code fences, plus **Read:** and **Evidence:** file paths
        in_fence = False
        for number, line in enumerate(lines, start=1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue

            ev_ctx = line_to_context.get(number, "")
            for raw, s_line, e_line in self.find_citations(line):
                ok, _, _ = self.check_citation_target(
                    raw, s_line, e_line, f"line {number}", evidence=ev_ctx
                )
                if ok:
                    self.citations += 1

            stripped = line.strip()
            if stripped.startswith("**Read:**") or stripped.startswith("**Evidence:**"):
                is_read = stripped.startswith("**Read:**")
                for m in BACKTICK_FILE_RE.finditer(line):
                    raw_path = m.group("path").strip()
                    if raw_path.startswith(("http://", "https://")):
                        continue
                    ext = Path(raw_path).suffix.lstrip(".")
                    if not ext or ext.isdigit():
                        continue
                    resolved, _, note = self.resolve(raw_path, allow_dir=is_read)
                    if resolved is None:
                        self.errors.append(f"line {number} ({'Read' if is_read else 'Evidence'}): {note}")
                    else:
                        self.paths_checked += 1
                        if note:
                            self.warnings.append(f"line {number}: {note}")

        # Required header fields
        for header_field in ("Scope", "Not examined", "Read"):
            if not re.search(rf"(?m)^\s*\*\*{re.escape(header_field)}:\*\*", text):
                self.errors.append(f"missing required header line `**{header_field}:**`")

        # Required section headings
        lowered_headings = [ht.lower() for _, _, ht in headings]
        if not self.single_file and not any("what this is" in h for h in lowered_headings):
            self.errors.append("missing `## 1. What this is, as read` section heading")
        if not any("do these first" in h for h in lowered_headings):
            self.errors.append("missing `## 2. Do these first` section heading")
        if not any(any(t in h for t in ("enhance", "extend", "rework")) for h in lowered_headings):
            self.errors.append("missing at least one track section (`Enhance`, `Extend`, or `Rework`)")
        if not any("considered and rejected" in h for h in lowered_headings):
            self.errors.append("missing `Considered and rejected` section heading")

        if not rec_blocks:
            self.errors.append("no recommendation blocks (`### ENHANCE-#`, `### EXTEND-#`, `### REWORK-#`) found")

        efforts: list[int] = []
        rec_ids: list[str] = []

        for start, end, track, num, title in rec_blocks:
            rec_id = f"{track}-{num}"
            rec_ids.append(rec_id)
            block = "\n".join(lines[start - 1 : end])

            ev_val = self._extract_field(block, "Evidence")
            if not ev_val:
                self.errors.append(f"{rec_id} (line {start}) is missing `**Evidence:**`")
            else:
                has_path = bool(self.find_citations(ev_val) or BACKTICK_FILE_RE.search(ev_val))
                if not has_path:
                    self.errors.append(f"{rec_id} (line {start}) `**Evidence:**` has no cited file path")

            if track in ("ENHANCE", "EXTEND"):
                required_fields = ("Symptom", "Change", "Why it matters", "Scope", "Scores", "Verification")
            else:
                required_fields = (
                    "Current assumption",
                    "Where it breaks",
                    "Archaeology",
                    "New decisions",
                    "Migration",
                    "First slice",
                    "Scores",
                    "Verification",
                )

            for fname in required_fields:
                fval = self._extract_field(block, fname)
                if not fval:
                    msg = f"{rec_id} (line {start}) is missing or has empty `**{fname}:**`"
                    if track == "REWORK" and fname == "Migration":
                        msg += " (a Rework proposal without a migration path is not a proposal)"
                    self.errors.append(msg)

            scores_text = self._extract_field(block, "Scores")
            impact = effort = risk = confidence = None
            if scores_text:
                sm = SCORES_RE.search(scores_text)
                if not sm:
                    self.errors.append(
                        f"{rec_id} (line {start}) `**Scores:**` must include Impact, Effort, Risk, and Confidence (1-5)"
                    )
                else:
                    impact = int(sm.group("impact"))
                    effort = int(sm.group("effort"))
                    risk = int(sm.group("risk"))
                    confidence = int(sm.group("confidence"))
                    for sname, sval in (
                        ("Impact", impact),
                        ("Effort", effort),
                        ("Risk", risk),
                        ("Confidence", confidence),
                    ):
                        if not (1 <= sval <= 5):
                            self.errors.append(
                                f"{rec_id} (line {start}) {sname} score {sval} out of range 1-5"
                            )
                    if confidence < 3:
                        self.errors.append(
                            f"{rec_id} (line {start}) has Confidence {confidence} (< 3); demote to 'Worth a look' or read the code"
                        )
                    efforts.append(effort)

            change_text = self._extract_field(block, "Change") or self._extract_field(block, "New decisions")
            primary_cite = self.find_citations(ev_val)
            primary_path = primary_cite[0][0] if primary_cite else ""
            fp = hashlib.sha256(
                f"{rec_id}:{primary_path}:{title.strip().lower()}:{change_text.lower()}".encode("utf-8")
            ).hexdigest()[:8]

            sort_key = (
                round((impact * confidence) / (effort * risk), 3)
                if all(v is not None and v > 0 for v in (impact, effort, risk, confidence))
                else 0.0
            )
            self.recommendations.append({
                "id": rec_id,
                "track": track,
                "title": title,
                "fingerprint": fp,
                "impact": impact,
                "effort": effort,
                "risk": risk,
                "confidence": confidence,
                "priority_score": sort_key,
            })

        if efforts and not any(e <= 2 for e in efforts):
            self.errors.append(
                "no recommendation has Effort <= 2 (at least one cheap win is required)"
            )

        for dup_id, cnt in Counter(rec_ids).items():
            if cnt > 1:
                self.errors.append(f"duplicate recommendation ID: {dup_id}")

    def report(self, label: str, quiet: bool = False) -> int:
        if quiet and not self.errors:
            return 0
        print(f"report: {label}")
        print(f"  citations checked:       {self.citations}")
        print(f"  paths verified:          {self.paths_checked}")
        print(f"  recommendations checked: {len(self.recommendations)}")
        for w in self.warnings:
            print(f"  warning: {w}")
        if self.errors:
            print(f"\n{len(self.errors)} problem(s):")
            for e in self.errors:
                print(f"  - {e}")
            return 1
        if not quiet:
            print("OK: all citations resolve and report structure passes.")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate an improvement-advisor report before delivery."
    )
    parser.add_argument("--report", required=True, help="Report markdown path, or - for stdin.")
    parser.add_argument("--root", default=".", help="Project root used to resolve citations.")
    parser.add_argument(
        "--relaxed-lines",
        action="store_true",
        help="Warn instead of failing when line numbers exceed file line count.",
    )
    parser.add_argument(
        "--single-file",
        action="store_true",
        help="Allow single-file/module scope reports that omit section 1.",
    )
    parser.add_argument(
        "--json-out",
        default="",
        help="Write parsed recommendation metadata and validation summary to JSON.",
    )
    parser.add_argument("--quiet", action="store_true", help="Only print output on errors.")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: root is not a directory: {root}", file=sys.stderr)
        return 2

    if args.report == "-":
        text = sys.stdin.read()
        label = "<stdin>"
        report_dir = root
    else:
        report_path = Path(args.report)
        if not report_path.is_file():
            print(f"error: report not found: {report_path}", file=sys.stderr)
            return 2
        text = report_path.read_text(encoding="utf-8", errors="replace")
        label = str(report_path)
        report_dir = report_path.resolve().parent

    checker = AdvisorChecker(
        root=root,
        report_dir=report_dir,
        relaxed_lines=args.relaxed_lines,
        single_file=args.single_file,
    )
    checker.check(text)
    exit_code = checker.report(label, quiet=args.quiet)
    if args.json_out:
        out_path = Path(args.json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(
                {
                    "valid": len(checker.errors) == 0,
                    "citations": checker.citations,
                    "paths_checked": checker.paths_checked,
                    "recommendations": checker.recommendations,
                    "warnings": checker.warnings,
                    "errors": checker.errors,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
