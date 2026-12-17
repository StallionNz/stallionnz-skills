#!/usr/bin/env python3
"""Validate an audit report before delivery.

This file is a shared copy. Keep it in sync with the other citation checkers; see docs/MAINTENANCE.md.

Checks:
- Every `path:line` citation points to a real file and line.
- All required sections exist.
- Every finding has evidence and a scenario or consequence.
- If a finding claims a severity, the value is valid.

Usage:
    python check_citations.py --report AUDIT_X_REPO_20260101.md --root .
    python check_citations.py --report - --root .        # read stdin
    python check_citations.py --report <report>.md --root . --relaxed-lines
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
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "target",
    "dist",
    "build",
    ".next",
}

# Regex definitions supporting backticks, markdown links, and bare path citations
CITATION_BACKTICK_RE = re.compile(
    r"`(?P<path>[^`\r\n:#]+?\.[A-Za-z0-9]{1,8})(?::L?|#L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?`"
)
CITATION_LINK_RE = re.compile(
    r"\[[^\]]*\]\((?:file:///)?(?P<path>[^)#\r\n]+?\.[A-Za-z0-9]{1,8})(?:#L?|:L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?\)"
)
CITATION_BARE_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?P<path>(?:[A-Za-z]:[\\/])?(?:[^\s:`\"'()\[\]{}]+[\\/])*[^\s:`\"'()\[\]{}]+\.[A-Za-z0-9]{1,8})(?::L?|#L?)(?P<start>\d+)(?:\s*[-–]\s*L?(?P<end>\d+))?"
)

HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
FINDING_HEADING_RE = re.compile(r"^(#{2,4})\s+\[(P[0-3])\]\s+(.+?)\s*$")
SEVERITY_RE = re.compile(r"\*\*Severity:\*\*\s*([A-Za-z]+)")
VERDICT_FIELD_RE = re.compile(r"\*\*Verdict:\*\*\s*([A-Za-z_]+)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
SEVERITIES = {"critical", "high", "medium", "low", "info"}
VERDICTS = {"confirmed", "needs_validation", "rejected"}


class Checker:
    def __init__(self, root: Path, relaxed_lines: bool = False) -> None:
        self.root = root
        self.relaxed_lines = relaxed_lines
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.by_basename: dict[str, list[str]] = {}
        self.by_basename_lower: dict[str, list[str]] = {}
        self._line_cache: dict[Path, int] = {}
        self._file_lines_cache: dict[Path, list[str]] = {}
        self.citations = 0
        self.findings = 0
        self.severity_counts: Counter[str] = Counter()
        self.parsed_findings: list[dict] = []
        self._build_index()

    def _build_index(self) -> None:
        for path in self.root.rglob("*"):
            if not path.is_file():
                continue
            parts = set(path.relative_to(self.root).parts)
            if parts & SKIP_DIRS:
                continue
            rel = path.relative_to(self.root).as_posix()
            self.by_basename.setdefault(path.name, []).append(rel)
            self.by_basename_lower.setdefault(path.name.lower(), []).append(rel)

    def _line_count(self, path: Path) -> int:
        if path not in self._line_cache:
            try:
                with path.open("rb") as handle:
                    count = sum(1 for _ in handle)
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
        """Detect code drift and find the new line by matching the evidence snippet within +/- 20 lines (or the full file)."""
        if not evidence or not resolved.is_file():
            return start, end
        snippets = re.findall(r"`([^`]{4,})`", evidence)
        if not snippets:
            snippets = re.findall(r'"([^"\n]{4,})"', evidence)
        if not snippets and len(evidence.strip()) >= 5 and "\n" not in evidence:
            snippets = [evidence.strip()]

        lines = self._get_file_lines(resolved)
        if not lines:
            return start, end

        for snip in snippets:
            target = snip.strip()
            if not target or len(target) < 3:
                continue

            # Check if target already exists in start..end (1-based)
            in_range = any(
                target in lines[i - 1]
                for i in range(max(1, start), min(len(lines) + 1, max(end, start) + 1))
            )
            if in_range:
                return start, end

            # Window search +/- 20 lines
            window_start = max(1, start - 20)
            window_end = min(len(lines), max(end, start) + 20)
            found_line = None
            for line_no in range(window_start, window_end + 1):
                if target in lines[line_no - 1]:
                    found_line = line_no
                    break

            # If start > len(lines), search entire file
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
        """Resolve a cited path. Returns (resolved, line_count, note)."""
        candidate = raw_path.strip().strip("'\"`")
        if candidate.startswith("file:///"):
            candidate = candidate[8:]
        elif candidate.startswith("file://"):
            candidate = candidate[7:]

        candidate = candidate.replace("\\", "/").lstrip("./")

        # 1. Check if candidate is an absolute path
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

        # 2. Check direct relative path from root
        direct = self.root / candidate
        if direct.is_file():
            return direct, self._line_count(direct), ""

        file_name = Path(candidate).name
        matches = self.by_basename.get(file_name, [])
        if not matches:
            matches = self.by_basename_lower.get(file_name.lower(), [])

        if len(matches) == 1:
            resolved = self.root / matches[0]
            return (
                resolved,
                self._line_count(resolved),
                f"shorthand `{raw_path}` resolved to `{matches[0]}`",
            )
        if len(matches) > 1:
            disambiguated = [m for m in matches if m.lower().endswith(candidate.lower())]
            if len(disambiguated) == 1:
                resolved = self.root / disambiguated[0]
                return (
                    resolved,
                    self._line_count(resolved),
                    f"path `{raw_path}` resolved to `{disambiguated[0]}`",
                )
            return None, None, f"ambiguous `{raw_path}`: " + ", ".join(matches[:5])
        return None, None, f"not found: `{raw_path}`"

    def find_citations(self, line: str) -> list[tuple[str, int, int]]:
        """Extract citations (raw_path, start, end) from a line."""
        matches: list[tuple[str, int, int]] = []
        covered_spans: list[tuple[int, int]] = []

        # 1. Backtick citations
        for m in CITATION_BACKTICK_RE.finditer(line):
            raw_path = m.group("path").strip()
            start = int(m.group("start"))
            end = int(m.group("end") or start)
            matches.append((raw_path, start, end))
            covered_spans.append(m.span())

        # 2. Markdown link citations
        for m in CITATION_LINK_RE.finditer(line):
            raw_path = m.group("path").strip()
            start = int(m.group("start"))
            end = int(m.group("end") or start)
            matches.append((raw_path, start, end))
            covered_spans.append(m.span())

        # 3. Bare unquoted citations
        for m in CITATION_BARE_RE.finditer(line):
            start_idx, end_idx = m.span()
            if any(cs <= start_idx < ce or cs < end_idx <= ce for cs, ce in covered_spans):
                continue
            pre = line[:start_idx]
            if re.search(r"[a-zA-Z0-9+.-]+://$", pre):
                continue
            raw_path = m.group("path").strip()
            if raw_path.startswith("//") or "://" in raw_path:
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

        # Match the evidence snippet to find the new line, if provided.
        start, end = self.reconcile_target(resolved, start, end, evidence)

        if count is not None and count >= 0 and (start > count or end > count):
            msg = f"{context}: `{raw}` cites line {max(start, end)} but the file has {count} lines"
            if self.relaxed_lines:
                self.warnings.append(f"{msg} (relaxed mode: line drift permitted)")
            else:
                self.errors.append(msg)
                return False, start, end
        return True, start, end

    def check_line(self, line: str, number: int, in_fence: bool) -> int:
        """Validate the citations on one line. Returns the count checked."""
        if in_fence:
            return 0
        checked = 0
        citations = self.find_citations(line)
        for raw, start, end in citations:
            ok, _, _ = self.check_citation_target(raw, start, end, f"line {number}")
            if ok:
                checked += 1
        return checked

    def check_json(self, data: dict) -> None:
        """Validate a machine-readable JSON report conforming to audit-findings/1."""
        if not isinstance(data, dict):
            self.errors.append("JSON root is not an object")
            return

        schema = data.get("schema")
        if schema != "audit-findings/1":
            self.errors.append(f"unsupported or missing schema: `{schema}` (expected `audit-findings/1`)")

        if "verdict" not in data or not str(data["verdict"]).strip():
            self.errors.append("missing or empty `verdict` field")

        if "coverage" not in data or not isinstance(data["coverage"], dict):
            self.errors.append("missing or invalid `coverage` object")

        findings = data.get("findings", [])
        if not isinstance(findings, list):
            self.errors.append("`findings` field must be an array")
            findings = []

        if not findings:
            self.warnings.append("no findings in `findings` array — clean audit report?")

        severity_counts: Counter[str] = Counter()
        titles: list[str] = []

        for idx, f in enumerate(findings, start=1):
            if not isinstance(f, dict):
                self.errors.append(f"finding #{idx} is not an object")
                continue

            fid = f.get("id", f"F{idx}")
            title = f.get("title", "")
            titles.append(title.strip().lower())

            verdict = f.get("verdict", "")
            if verdict not in VERDICTS:
                self.errors.append(f"finding {fid} has unknown verdict `{verdict}`")

            severity = f.get("severity")
            if severity:
                val = str(severity).lower()
                if val not in SEVERITIES:
                    self.errors.append(f"finding {fid} has unknown severity `{val}`")
                severity_counts[val] += 1
            elif verdict == "confirmed":
                self.errors.append(f"confirmed finding {fid} is missing a `severity` field")

            priority = f.get("priority", "")
            if priority not in {"P0", "P1", "P2", "P3"}:
                self.errors.append(f"finding {fid} has invalid priority `{priority}` (expected P0..P3)")

            if not f.get("evidence"):
                self.errors.append(f"finding {fid} is missing `evidence`")
            if not f.get("scenario") and not f.get("consequence"):
                self.errors.append(f"finding {fid} has neither `scenario` nor `consequence`")
            if not f.get("verify"):
                self.errors.append(f"finding {fid} is missing `verify` command/test")

            locations = f.get("locations", [])
            if not locations or not isinstance(locations, list):
                self.errors.append(f"finding {fid} has no `locations` array")
                continue

            loc_list = []
            for loc in locations:
                citations = self.find_citations(str(loc))
                if not citations:
                    m = re.match(r"^(?P<path>.+?)(?::|#L?)(?P<start>\d+)(?:[-–](?P<end>\d+))?$", str(loc).strip())
                    if m:
                        raw = m.group("path").strip()
                        s = int(m.group("start"))
                        e = int(m.group("end") or s)
                        citations = [(raw, s, e)]
                if not citations:
                    self.errors.append(f"finding {fid} location `{loc}` is not a valid `path:line` citation")
                    continue
                for raw, start, end in citations:
                    ok, act_start, act_end = self.check_citation_target(
                        raw, start, end, f"finding {fid} location `{loc}`", evidence=f.get("evidence", "")
                    )
                    if ok:
                        self.citations += 1
                        resolved, _, _ = self.resolve(raw)
                        if resolved:
                            try:
                                rel_path = resolved.relative_to(self.root).as_posix()
                            except ValueError:
                                rel_path = resolved.as_posix()
                            loc_list.append({"path": rel_path, "start": act_start, "end": act_end})

            primary_path = loc_list[0]["path"] if loc_list else ""
            norm_title = title.strip().lower()
            norm_fix = str(f.get("fix", "")).strip().lower()
            fingerprint = hashlib.sha256(
                f"{primary_path}:{norm_title}:{norm_fix}".encode("utf-8")
            ).hexdigest()[:8]

            self.parsed_findings.append({
                "id": fid,
                "title": title,
                "severity": (f.get("severity") or "medium").lower(),
                "priority": f.get("priority", "P2"),
                "axis": f.get("axis", "general"),
                "locations": loc_list,
                "evidence": f.get("evidence", ""),
                "message": f.get("scenario") or f.get("consequence") or title,
                "fix": f.get("fix", ""),
                "fingerprint": fingerprint,
            })

        duplicates = [title for title, count in Counter(titles).items() if count > 1 and title]
        for duplicate in duplicates:
            self.warnings.append(f"duplicate finding title: {duplicate[:70]}")

        # Check needs_validation exposure tags
        needs_val = data.get("needs_validation", [])
        if isinstance(needs_val, list):
            for idx, item in enumerate(needs_val, start=1):
                if isinstance(item, dict):
                    exp = item.get("exposure")
                    if exp not in {"public", "boundary", "internal"}:
                        self.warnings.append(
                            f"needs_validation item #{idx} missing standard exposure tag (`public`, `boundary`, `internal`)"
                        )

        self.findings = len(findings)
        self.severity_counts = severity_counts

    def check(self, text: str) -> None:
        stripped = text.strip()
        if stripped.startswith("{") and stripped.endswith("}"):
            try:
                data = json.loads(stripped)
                if isinstance(data, dict):
                    self.check_json(data)
                    return
            except json.JSONDecodeError as err:
                self.errors.append(f"malformed JSON report: {err}")
                return

        lines = text.splitlines()
        in_fence = False
        headings: list[tuple[int, int, str]] = []
        citations = 0
        finding_blocks: list[tuple[int, int, str]] = []
        current: tuple[int, int, str] | None = None

        for number, line in enumerate(lines, start=1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            citations += self.check_line(line, number, in_fence)
            heading = HEADING_RE.match(line)
            if heading:
                level, title = len(heading.group(1)), heading.group(2)
                headings.append((number, level, title))
                if current and level <= current[1]:
                    finding_blocks.append((current[0], number - 1, current[2]))
                    current = None
                finding = FINDING_HEADING_RE.match(line)
                if finding and current is None:
                    current = (number, len(finding.group(1)), finding.group(3))
        if current:
            finding_blocks.append((current[0], len(lines), current[2]))

        lowered = [title.lower() for _, _, title in headings]
        if not any("finding" in title for title in lowered):
            self.errors.append("missing a Findings section heading")
        if not any("coverage" in title for title in lowered) and not re.search(
            r"(?m)^\s*(?:\*\*)?Coverage:", text
        ):
            self.errors.append("missing a Coverage section heading or `**Coverage:**` line")
        if not re.search(r"(?m)^\s*(?:\*\*)?Verdict:", text):
            self.errors.append("missing a one-line `Verdict:` statement")

        if not finding_blocks:
            self.warnings.append(
                "no `### [P0-P3] ...` finding blocks found — is this a clean report?"
            )

        severity_counts: Counter[str] = Counter()
        for start, end, title in finding_blocks:
            block = "\n".join(lines[start - 1 : end])
            if not self.find_citations(block):
                self.errors.append(
                    f"finding at line {start} has no `path:line` citation: {title[:60]}"
                )
            if "**Evidence:**" not in block:
                self.errors.append(
                    f"finding at line {start} has no `**Evidence:**` line: {title[:60]}"
                )
            if "**Scenario:**" not in block and "**Consequence:**" not in block:
                self.errors.append(
                    f"finding at line {start} has neither `**Scenario:**` nor `**Consequence:**`: {title[:60]}"
                )
            severity = SEVERITY_RE.search(block)
            if severity:
                value = severity.group(1).lower()
                if value not in SEVERITIES:
                    self.errors.append(f"finding at line {start} uses unknown severity `{value}`")
                severity_counts[value] += 1
            verdict = VERDICT_FIELD_RE.search(block)
            if verdict and verdict.group(1) not in VERDICTS:
                self.errors.append(
                    f"finding at line {start} uses unknown verdict `{verdict.group(1)}`"
                )

            axis_match = re.search(r"\*\*Axis:\*\*\s*([A-Za-z_-]+)", block)
            axis = axis_match.group(1) if axis_match else "general"
            ev_match = re.search(r"\*\*Evidence:\*\*\s*(.+)", block)
            evidence = ev_match.group(1).strip() if ev_match else ""
            sc_match = re.search(r"\*\*(?:Scenario|Consequence):\*\*\s*(.+)", block)
            message = sc_match.group(1).strip() if sc_match else title
            fix_match = re.search(r"\*\*Fix:\*\*\s*(.+)", block)
            fix = fix_match.group(1).strip() if fix_match else ""
            priority_match = FINDING_HEADING_RE.match(lines[start - 1])
            priority = priority_match.group(2) if priority_match else "P2"
            fid = f"F{len(self.parsed_findings) + 1}"

            loc_list = []
            block_citations = self.find_citations(block)
            for raw, start_line, end_line in block_citations:
                resolved, _, _ = self.resolve(raw)
                if resolved:
                    act_start, act_end = self.reconcile_target(resolved, start_line, end_line, evidence)
                    try:
                        rel_path = resolved.relative_to(self.root).as_posix()
                    except ValueError:
                        rel_path = resolved.as_posix()
                    loc_list.append({"path": rel_path, "start": act_start, "end": act_end})

            primary_path = loc_list[0]["path"] if loc_list else ""
            norm_title = title.strip().lower()
            norm_fix = fix.strip().lower()
            fingerprint = hashlib.sha256(
                f"{primary_path}:{norm_title}:{norm_fix}".encode("utf-8")
            ).hexdigest()[:8]

            self.parsed_findings.append({
                "id": fid,
                "title": title,
                "severity": (severity.group(1).lower() if severity else "medium"),
                "priority": priority,
                "axis": axis,
                "locations": loc_list,
                "evidence": evidence,
                "message": message,
                "fix": fix,
                "fingerprint": fingerprint,
            })

        titles = [title.strip().lower() for _, _, title in finding_blocks]
        duplicates = [title for title, count in Counter(titles).items() if count > 1]
        for duplicate in duplicates:
            self.warnings.append(f"duplicate finding title: {duplicate[:70]}")

        self.citations = citations
        self.findings = len(finding_blocks)
        self.severity_counts = severity_counts

    def report(self, label: str) -> int:
        status = "FAIL" if self.errors else "OK"
        print(f"{status}: {label}")
        print(f"  citations resolved: {self.citations}")
        print(f"  findings checked:   {self.findings}")
        if self.severity_counts:
            formatted = ", ".join(
                f"{name}={count}" for name, count in sorted(self.severity_counts.items())
            )
            print(f"  severities:         {formatted}")
        for warning in self.warnings:
            print(f"  warning: {warning}")
        for error in self.errors:
            print(f"  error: {error}")
        return 1 if self.errors else 0

    def export_sarif(self, out_path: Path) -> None:
        """Export parsed findings to a valid SARIF v2.1.0 document."""
        sarif_level_map = {
            "critical": "error",
            "high": "error",
            "medium": "warning",
            "low": "note",
            "info": "note",
        }
        sarif_score_map = {
            "critical": "9.0",
            "high": "7.5",
            "medium": "5.0",
            "low": "2.5",
            "info": "1.0",
        }

        rules = []
        rule_ids = set()
        results = []

        for f in self.parsed_findings:
            rule_id = f["id"]
            if rule_id not in rule_ids:
                rule_ids.add(rule_id)
                clean_name = re.sub(r"[^A-Za-z0-9_]", "_", f["title"][:64]).strip("_")
                rules.append({
                    "id": rule_id,
                    "name": clean_name or rule_id,
                    "shortDescription": {"text": f["title"]},
                    "fullDescription": {"text": f["title"]},
                    "defaultConfiguration": {
                        "level": sarif_level_map.get(f["severity"], "warning")
                    },
                    "properties": {
                        "security-severity": sarif_score_map.get(f["severity"], "5.0"),
                        "tags": ["security", f["axis"], f["priority"].lower()]
                    }
                })

            locations = []
            for loc in f["locations"]:
                locations.append({
                    "physicalLocation": {
                        "artifactLocation": {
                            "uri": loc["path"]
                        },
                        "region": {
                            "startLine": loc["start"],
                            "endLine": loc["end"]
                        }
                    }
                })

            results.append({
                "ruleId": rule_id,
                "level": sarif_level_map.get(f["severity"], "warning"),
                "message": {
                    "text": f"{f['title']}\n\nEvidence: {f['evidence']}\n\nFix: {f['fix']}"
                },
                "locations": locations,
                "partialFingerprints": {
                    "primaryLocationLineHash": f.get("fingerprint", "")
                }
            })

        sarif_doc = {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "universal-audit-review",
                            "semanticVersion": "1.0.0",
                            "rules": rules
                        }
                    },
                    "results": results
                }
            ]
        }
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(sarif_doc, indent=2), encoding="utf-8")
        print(f"  sarif exported:     {out_path} ({len(results)} results)")

    def export_github_pr(self, out_path: Path) -> None:
        """Export validated findings as GitHub Pull Request Review API JSON."""
        comments = []
        for f in self.parsed_findings:
            fp = f.get("fingerprint", "")
            header = f"### [{f['priority']}] {f['title']} (FP: {fp})\n\n"
            body = (
                f"{header}"
                f"**Severity:** {f['severity']} | **Axis:** {f['axis']}\n\n"
                f"**Evidence:**\n{f['evidence']}\n\n"
                f"**Consequence / Scenario:**\n{f['message']}\n\n"
                f"**Recommended Fix:**\n{f['fix']}"
            )
            for loc in f["locations"]:
                comments.append({
                    "path": loc["path"],
                    "line": loc["end"],
                    "side": "RIGHT",
                    "body": body,
                })

        p_counts = Counter(f["priority"] for f in self.parsed_findings)
        p_summary = ", ".join(f"{k}: {v}" for k, v in sorted(p_counts.items())) or "No findings"
        review_body = (
            f"## Universal Audit Review Summary\n\n"
            f"- **Total findings:** {len(self.parsed_findings)}\n"
            f"- **Priorities:** {p_summary}\n"
            f"- **Inline comments posted:** {len(comments)}\n\n"
            f"_Generated by universal-audit-review._"
        )

        pr_review = {
            "event": "COMMENT",
            "body": review_body,
            "comments": comments,
        }
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(pr_review, indent=2), encoding="utf-8")
        print(f"  github pr review exported: {out_path} ({len(comments)} inline comments)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate audit report citations and structure.")
    parser.add_argument("--report", required=True, help="Report path, or - for stdin.")
    parser.add_argument("--root", default=".", help="Project root used to resolve citations.")
    parser.add_argument(
        "--relaxed-lines",
        action="store_true",
        help="Warn instead of failing when citations exceed file line count (useful during active git rebase/diff).",
    )
    parser.add_argument(
        "--sarif",
        default="",
        help="Export validated findings as a SARIF v2.1.0 JSON file (for GitHub/GitLab code scanning).",
    )
    parser.add_argument(
        "--github-pr",
        default="",
        help="Export validated findings as a GitHub Pull Request Review JSON payload (for PR comments).",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: root is not a directory: {root}", file=sys.stderr)
        return 2

    if args.report == "-":
        text = sys.stdin.read()
        label = "<stdin>"
    else:
        report_path = Path(args.report)
        if not report_path.is_file():
            print(f"error: report not found: {report_path}", file=sys.stderr)
            return 2
        text = report_path.read_text(encoding="utf-8", errors="replace")
        label = report_path.name

    checker = Checker(root, relaxed_lines=args.relaxed_lines)
    checker.check(text)
    exit_code = checker.report(label)
    if args.sarif and not checker.errors:
        checker.export_sarif(Path(args.sarif))
    if args.github_pr and not checker.errors:
        checker.export_github_pr(Path(args.github_pr))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
