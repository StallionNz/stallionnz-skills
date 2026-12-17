#!/usr/bin/env python3
"""
check_report_citations.py - validate a SCAN_REPORT against the tree it describes.

This file is a shared copy. Keep it in sync with the other citation checkers; see docs/MAINTENANCE.md.

Every finding in an x-ray report cites `path:line`. Readers check these citations
first. They also go stale when a report is written from memory. This script
resolves each citation against the project. It compares snippets to find lines
that have moved. It also checks required sections, tags and Pass A finding
structure. It can export SARIF v2.1.0.

Usage:
  python check_report_citations.py --report SCAN_REPORT_foo_20261016.md --root .
  python check_report_citations.py --report - --root . --relaxed-lines
  python check_report_citations.py --report SCAN_REPORT_foo_20261016.md --root . --sarif out.sarif

Exit codes: 0 all citations resolve and checks pass; 1 problems found; 2 bad args.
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
    ".hypothesis", ".tox", "site-packages", "_xray_scan", "_audit", ".next",
}

REQUIRED_SECTIONS = [
    ("coverage ledger", r"coverage ledger"),
    ("executive summary", r"executive summary"),
    ("macro scan", r"macro scan"),
    ("micro scan", r"micro scan"),
    ("pico scan", r"pico scan"),
    ("pass A", r"pass a"),
    ("pass B", r"pass b"),
    ("pass C", r"pass c"),
    ("ranked best options", r"ranked best options"),
    ("dj handoff", r"dj handoff"),
    ("verification appendix", r"verification appendix"),
]

REQUIRED_TAGS = ["[improved]", "[upgraded]", "[new feature]", "[UI/GUI/UX/GUX]"]

CITATION_BACKTICK_RE = re.compile(
    r"`(?P<path>[^`\r\n:#]+?\.[A-Za-z0-9_]{1,10})(?::L?|#L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?`"
)
CITATION_LINK_RE = re.compile(
    r"\[[^\]]*\]\((?:file:///)?(?P<path>[^)#\r\n]+?\.[A-Za-z0-9_]{1,10})(?:#L?|:L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?\)"
)
CITATION_BARE_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?P<path>(?:[A-Za-z]:[\\/])?(?:[^\s:`\"'()\[\]{}]+[\\/])*[^\s:`\"'()\[\]{}]+\.[A-Za-z0-9_]{1,10})(?::L?|#L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?"
)

HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
FINDING_HEADING_RE = re.compile(
    r"^(#{2,4})\s+(\[(?:improved|upgraded|new feature|UI/GUI/UX/GUX)\])\s+(F-\d+):\s+(.+?)\s*$"
)
FENCE_RE = re.compile(r"^\s*(```|~~~)")


class XRayReportChecker:
    def __init__(
        self,
        root: Path,
        report_dir: Path | None = None,
        relaxed_lines: bool = False,
    ) -> None:
        self.root = root
        self.report_dir = report_dir or root
        self.relaxed_lines = relaxed_lines
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.by_basename: dict[str, list[str]] = {}
        self.by_basename_lower: dict[str, list[str]] = {}
        self._line_cache: dict[Path, int] = {}
        self._file_lines_cache: dict[Path, list[str]] = {}
        self.citations = 0
        self.unique_citations: set[tuple[str, int, int]] = set()
        self.findings = 0
        self.parsed_findings: list[dict] = []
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
        """Find a moved line by matching code or quoted evidence snippets within +/- 20 lines (or the full file)."""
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

            # Ignore snippets that themselves look like file:line citations
            if re.match(r"^[A-Za-z0-9_./\\-]+\.[A-Za-z0-9_]+:\d+", target):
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

    def resolve(self, raw_path: str) -> tuple[Path | None, int | None, str]:
        """Resolve a cited path against root, report_dir, or unique basename."""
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
            except ValueError:
                if as_path.is_file():
                    return as_path, self._line_count(as_path), ""

        for base in (self.root, self.report_dir):
            direct = base / candidate
            if direct.is_file():
                return direct, self._line_count(direct), ""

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
                return None, None, f"ambiguous citation `{raw_path}` matches {len(matches)} files: " + ", ".join(matches[:4])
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

        return None, None, f"missing file `{raw_path}`"

    def find_citations(self, line: str) -> list[tuple[str, int, int]]:
        """Extract citations (raw_path, start, end) from a line."""
        matches: list[tuple[str, int, int]] = []
        covered_spans: list[tuple[int, int]] = []

        for rx in (CITATION_BACKTICK_RE, CITATION_LINK_RE):
            for m in rx.finditer(line):
                raw_path = m.group("path").strip()
                if raw_path.startswith(("http://", "https://", "_xray_scan/")):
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
            if raw_path.startswith(("http", "//", "_xray_scan/")) or "://" in raw_path:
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

    def check(self, text: str) -> None:
        lines = text.splitlines()
        in_fence = False
        headings: list[tuple[int, int, str]] = []
        finding_blocks: list[tuple[int, int, str, str, str]] = []
        current: tuple[int, int, str, str, str] | None = None

        for number, line in enumerate(lines, start=1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            heading = HEADING_RE.match(line)
            if heading:
                level = len(heading.group(1))
                headings.append((number, level, heading.group(2)))
                if current and level <= current[1]:
                    finding_blocks.append((current[0], number - 1, current[2], current[3], current[4]))
                    current = None
                fmatch = FINDING_HEADING_RE.match(line)
                if fmatch and current is None:
                    current = (
                        number,
                        len(fmatch.group(1)),
                        fmatch.group(2),
                        fmatch.group(3),
                        fmatch.group(4),
                    )
        if current:
            finding_blocks.append((current[0], len(lines), current[2], current[3], current[4]))

        # Map each line inside a Pass A finding block to that block's Evidence line
        line_to_evidence: dict[int, str] = {}
        for start, end, _tag, _fid, _title in finding_blocks:
            block_text = "\n".join(lines[start - 1 : end])
            ev_match = re.search(r"\*\*Evidence:\*\*\s*(.+)", block_text)
            ev_text = ev_match.group(1).strip() if ev_match else ""
            if ev_text:
                for ln in range(start, end + 1):
                    line_to_evidence[ln] = ev_text

        # Validate every citation outside code fences
        in_fence = False
        for number, line in enumerate(lines, start=1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            ev = line_to_evidence.get(number, "")
            for raw, s_line, e_line in self.find_citations(line):
                ok, act_s, act_e = self.check_citation_target(
                    raw, s_line, e_line, f"line {number}", evidence=ev
                )
                self.unique_citations.add((raw, s_line, e_line))
                if ok:
                    self.citations += 1

        # Required sections & tags
        lower = text.lower()
        for label, pat in REQUIRED_SECTIONS:
            if not re.search(pat, lower):
                self.errors.append(f"missing required section: {label}")
        for tag in REQUIRED_TAGS:
            if tag not in text:
                self.errors.append(f"missing required tag: {tag}")

        # Validate Pass A finding block completeness and collect for SARIF
        for start, end, tag, fid, title in finding_blocks:
            block = "\n".join(lines[start - 1 : end])
            if not self.find_citations(block):
                self.errors.append(f"finding {fid} at line {start} has no `path:line` citation: {title[:60]}")
            for field_label, field_pat in (
                ("**Evidence:**", r"\*\*Evidence:\*\*"),
                ("**Consequence:**", r"\*\*Consequence:\*\*"),
                ("**Confidence:**", r"\*\*Confidence:\*\*"),
                ("**Impact / Effort / Risk:**", r"\*\*Impact\s*/\s*Effort\s*/\s*Risk:\*\*"),
                ("**Proposed change:**", r"\*\*Proposed change:\*\*"),
                ("**Verify with:**", r"\*\*Verify with:\*\*"),
            ):
                if not re.search(field_pat, block, re.IGNORECASE):
                    self.errors.append(
                        f"finding {fid} at line {start} is missing {field_label}: {title[:60]}"
                    )

            ev_m = re.search(r"\*\*Evidence:\*\*\s*(.+)", block)
            ev_text = ev_m.group(1).strip() if ev_m else ""
            cons_m = re.search(r"\*\*Consequence:\*\*\s*(.+)", block)
            cons_text = cons_m.group(1).strip() if cons_m else title
            chg_m = re.search(r"\*\*Proposed change:\*\*\s*(.+)", block, re.IGNORECASE)
            chg_text = chg_m.group(1).strip() if chg_m else ""
            ier_m = re.search(r"\*\*Impact\s*/\s*Effort\s*/\s*Risk:\*\*\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)", block, re.IGNORECASE)
            impact = int(ier_m.group(1)) if ier_m else 3

            loc_list = []
            for raw, s_line, e_line in self.find_citations(block):
                resolved, _, _ = self.resolve(raw)
                if resolved:
                    act_s, act_e = self.reconcile_target(resolved, s_line, e_line, ev_text)
                    try:
                        rel_path = resolved.relative_to(self.root).as_posix()
                    except ValueError:
                        rel_path = resolved.as_posix()
                    loc_list.append({"path": rel_path, "start": act_s, "end": act_e})

            primary_path = loc_list[0]["path"] if loc_list else ""
            fingerprint = hashlib.sha256(
                f"{primary_path}:{title.strip().lower()}:{chg_text.lower()}".encode("utf-8")
            ).hexdigest()[:8]

            self.parsed_findings.append({
                "id": fid,
                "tag": tag,
                "title": title,
                "impact": impact,
                "locations": loc_list,
                "evidence": ev_text,
                "consequence": cons_text,
                "proposed_change": chg_text,
                "fingerprint": fingerprint,
            })

        titles = [t.strip().lower() for _, _, _, _, t in finding_blocks]
        for dup_title, count in Counter(titles).items():
            if count > 1:
                self.warnings.append(f"duplicate finding title: {dup_title[:70]}")

        self.findings = len(finding_blocks)

    def export_sarif(self, out_path: Path) -> None:
        """Export parsed Pass A findings to SARIF v2.1.0."""
        rules = []
        rule_ids = set()
        results = []

        for f in self.parsed_findings:
            rule_id = f["id"]
            impact = f["impact"]
            level = "error" if impact >= 4 else ("warning" if impact == 3 else "note")
            sec_score = {5: "9.0", 4: "7.5", 3: "5.0", 2: "2.5", 1: "1.0"}.get(impact, "5.0")

            if rule_id not in rule_ids:
                rule_ids.add(rule_id)
                clean_name = re.sub(r"[^A-Za-z0-9_]", "_", f["title"][:64]).strip("_")
                rules.append({
                    "id": rule_id,
                    "name": clean_name or rule_id,
                    "shortDescription": {"text": f"{f['tag']} {f['title']}"},
                    "fullDescription": {"text": f["consequence"]},
                    "defaultConfiguration": {"level": level},
                    "properties": {
                        "security-severity": sec_score,
                        "tags": ["project-xray", f["tag"].strip("[]")],
                    },
                })

            locations = [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": loc["path"]},
                        "region": {"startLine": loc["start"], "endLine": loc["end"]},
                    }
                }
                for loc in f["locations"]
            ]

            results.append({
                "ruleId": rule_id,
                "level": level,
                "message": {
                    "text": f"{f['tag']} {f['title']}\n\nEvidence: {f['evidence']}\n\nConsequence: {f['consequence']}\n\nProposed change: {f['proposed_change']}"
                },
                "locations": locations,
                "partialFingerprints": {"primaryLocationLineHash": f["fingerprint"]},
            })

        sarif_doc = {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [{
                "tool": {
                    "driver": {
                        "name": "project-xray-deep-scan-triscale-audit",
                        "semanticVersion": "1.1.0",
                        "rules": rules,
                    }
                },
                "results": results,
            }],
        }
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(sarif_doc, indent=2), encoding="utf-8")
        print(f"sarif exported:     {out_path} ({len(results)} results)")

    def report(self, label: str, quiet: bool = False) -> int:
        if quiet and not self.errors:
            return 0
        print(f"report: {label}")
        print(f"citations checked: {self.citations} (unique: {len(self.unique_citations)})")
        print(f"findings checked:  {self.findings}")
        for w in self.warnings:
            print(f"  warning: {w}")
        if self.errors:
            print(f"\n{len(self.errors)} problem(s):")
            for e in self.errors:
                print(f"  - {e}")
            return 1
        if not quiet:
            print("all citations resolve; required sections and tags present")
        return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate SCAN_REPORT citations and structure.")
    ap.add_argument("--report", required=True, help="path to SCAN_REPORT markdown file, or - for stdin")
    ap.add_argument("--root", default=".", help="project root the report describes")
    ap.add_argument(
        "--relaxed-lines",
        action="store_true",
        help="warn instead of failing when citations exceed file line count",
    )
    ap.add_argument(
        "--sarif",
        default="",
        help="export validated Pass A findings to a SARIF v2.1.0 file",
    )
    ap.add_argument("--quiet", action="store_true", help="only print problems")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: root not found: {root}", file=sys.stderr)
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

    checker = XRayReportChecker(
        root=root,
        report_dir=report_dir,
        relaxed_lines=args.relaxed_lines,
    )
    checker.check(text)
    exit_code = checker.report(label, quiet=args.quiet)
    if args.sarif and not checker.errors:
        checker.export_sarif(Path(args.sarif))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
