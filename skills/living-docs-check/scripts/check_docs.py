#!/usr/bin/env python3
"""Cross-check living project docs against the code, tests and build files.

Usage:
    python scripts/check_docs.py [--config tools/docs_check.json] [--root .]

The JSON config holds every project-specific choice. These include doc names,
feature and backlog map tables, claim patterns, build file layout, and what
counts as a frozen reference copy. With that config, the engine works for any
repo with PLAN/FEATURES-style living docs. See references/config.md for the
schema.

It exits with status 1 when it flags anything, so it can block a commit.
It uses only the standard library: no pip installs, no build step. It runs on
Python 3.9+ anywhere.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Keep these claim patterns in the engine, not the config. They name details
# that every Gradle/Android doc phrases the same way. A doc that never mentions
# them matches nothing, so they add no noise to other repos.
VERSION_CLAIMS = {
    "Gradle": re.compile(r"\bGradle (\d+\.\d+(?:\.\d+)?)"),
    "AGP": re.compile(r"\bAGP (\d+\.\d+(?:\.\d+)?)"),
    "JDK": re.compile(r"\bJDK (\d+)"),
}
META_CLAIMS = {
    "versionCode": re.compile(r"\bversionCode\s+(\d+)"),
    # A versionName starts with a digit, so prose like "the versionName comes from
    # gradle.properties" is not mistaken for a claim.
    "versionName": re.compile(r"\bversionName\s+['\"]?(\d[\w.\-]*)"),
    "minSdk": re.compile(r"\bminSdk\s+(\d+)"),
}
DEP_LINE = re.compile(
    r"\b(?:implementation|api|compileOnly|runtimeOnly|testImplementation|"
    r"androidTestImplementation|debugImplementation|releaseImplementation)"
    r"\s*\(?\s*['\"]([^'\"]+)['\"]"
)
DEP_ACCESSOR = re.compile(
    r"\b(?:implementation|api|compileOnly|runtimeOnly|testImplementation|"
    r"androidTestImplementation|debugImplementation|releaseImplementation)"
    r"\s*\(?\s*libs\.([\w.]+)"
)


class Report:
    """Collects failures plus the number of assertions actually exercised."""

    def __init__(self) -> None:
        self.checks = 0
        self.failures: list[tuple[str, int, str]] = []

    def check(self, condition: bool, name: str, line: int, message: str) -> None:
        self.checks += 1
        if not condition:
            self.failures.append((name, line, message))

    def flag(self, name: str, line: int, message: str) -> None:
        self.failures.append((name, line, message))


# --------------------------------------------------------------- pure helpers


def unquote(value: str) -> str:
    return value.strip().strip('"').strip("'")


def alias_key(value: str) -> str:
    """libs.foo.bar and a catalog key foo-bar are the same accessor."""
    return re.sub(r"[-_.]", "", value.lower())


def norm_release(value: str) -> str:
    """Treat 8, 8.0 and 8.0.0 as the same Android release name."""
    release = value.strip().lower().replace(" ", "")
    while release.endswith(".0"):
        release = release[:-2]
    return release


def norm_name(value: str) -> str:
    """Compare codenames ignoring spaces and punctuation ("Upside Down Cake")."""
    return re.sub(r"[^a-z0-9]", "", value.lower())


def strip_comment(line: str) -> str:
    """Drop a trailing # comment without touching quoted strings."""
    quote = None
    out = []
    i = 0
    while i < len(line):
        char = line[i]
        if quote:
            out.append(char)
            if char == "\\" and i + 1 < len(line):
                out.append(line[i + 1])
                i += 2
                continue
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
            out.append(char)
        elif char == "#":
            break
        else:
            out.append(char)
        i += 1
    return "".join(out)


def balanced(value: str) -> bool:
    """True when every { and [ in the fragment is closed (quotes ignored)."""
    curly = square = 0
    quote = None
    i = 0
    while i < len(value):
        char = value[i]
        if quote:
            if char == "\\":
                i += 2
                continue
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char == "{":
            curly += 1
        elif char == "}":
            curly -= 1
        elif char == "[":
            square += 1
        elif char == "]":
            square -= 1
        i += 1
    return curly == 0 and square == 0


def catalog_version(value: str, versions: dict[str, str]):
    ref = re.search(r"version\.ref\s*=\s*[\"']([^\"']+)[\"']", value)
    if ref:
        return versions.get(ref.group(1))
    literal = re.search(r"\bversion\s*=\s*[\"']([^\"']+)[\"']", value)
    return literal.group(1) if literal else None


def catalog_library(value: str, versions: dict[str, str]):
    """(coordinate, version) for a [libraries] entry, or None."""
    version = catalog_version(value, versions)
    if value.startswith(("\"", "'")):
        coordinate = unquote(value)
        parts = coordinate.split(":")
        return (coordinate, parts[2]) if len(parts) >= 3 else None
    module = re.search(r"\bmodule\s*=\s*[\"']([^\"']+)[\"']", value)
    if module:
        coordinate = module.group(1)
        parts = coordinate.split(":")
        if version is None and len(parts) >= 3:
            version = parts[2]
        return (coordinate, version) if version else None
    group = re.search(r"\bgroup\s*=\s*[\"']([^\"']+)[\"']", value)
    name = re.search(r"\bname\s*=\s*[\"']([^\"']+)[\"']", value)
    if group and name and version:
        return f"{group.group(1)}:{name.group(1)}", version
    return None


def catalog_plugin(value: str, versions: dict[str, str]):
    """(plugin id, version) for a [plugins] entry, or None."""
    version = catalog_version(value, versions)
    if value.startswith(("\"", "'")):
        text = unquote(value)
        if ":" in text:
            plugin_id, _, embedded = text.rpartition(":")
            return plugin_id, version or embedded
        return (text, version) if version else None
    plugin_id = re.search(r"\bid\s*=\s*[\"']([^\"']+)[\"']", value)
    if plugin_id and version:
        return plugin_id.group(1), version
    return None


def catalog_add(section, key, value, versions, libraries, plugins, bundles) -> None:
    if section == "versions":
        versions[key] = unquote(value)
    elif section == "libraries":
        entry = catalog_library(value, versions)
        if entry:
            libraries[key] = entry
    elif section == "plugins":
        entry = catalog_plugin(value, versions)
        if entry:
            plugins[key] = entry
    elif section == "bundles":
        refs = re.findall(r"[\"']([^\"']+)[\"']", value)
        if refs:
            bundles[key] = refs


def catalog_entries(path: Path, report: Report):
    """Minimal TOML reader: versions, libraries, plugins and bundles.

    Inline tables and bundles may span lines; a fragment is buffered until its
    braces/brackets balance. Reading the catalog directly (instead of requiring
    tomllib) keeps the script dependency-free on older interpreters.
    """
    versions: dict[str, str] = {}
    libraries: dict[str, tuple[str, str]] = {}
    plugins: dict[str, tuple[str, str]] = {}
    bundles: dict[str, list[str]] = {}
    if not path.is_file():
        return versions, libraries, plugins, bundles
    section = ""
    pending = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = strip_comment(raw).strip()
        if pending is not None:
            pending = (pending[0], pending[1] + " " + line)
            if balanced(pending[1]):
                catalog_add(section, pending[0], pending[1], versions, libraries,
                            plugins, bundles)
                pending = None
            continue
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = unquote(key.strip())
        value = value.strip()
        if (value.startswith("{") or value.startswith("[")) and not balanced(value):
            pending = (key, value)
            continue
        catalog_add(section, key, value, versions, libraries, plugins, bundles)
    if pending is not None:
        report.flag(str(path), 0, f"unterminated version catalog entry {pending[0]!r}")
    return versions, libraries, plugins, bundles


# --------------------------------------------------------------------- checker


class Checker:
    def __init__(self, config: dict, root: Path) -> None:
        self.cfg = config
        self.root = root
        self.report = Report()

        docs = config.get("docs", {})
        self.index = docs.get("index")
        self.living = list(docs.get("living", []))
        self.matrix = docs.get("matrix")
        self.backlog = docs.get("backlog")
        self.plan = docs.get("plan")
        names: list[str] = []
        for name in ([self.index] if self.index else []) + self.living:
            if name and name not in names:
                names.append(name)
        self.names = names
        self.texts = {name: self.read(name) for name in names}

        status = config.get("status", {})
        self.legend = list(status.get("legend", ["x", "~", " "]))
        # Alternation, not a character class: "~" and " " must match individually.
        self.marker_pattern = "|".join(re.escape(marker) for marker in self.legend)

        android = config.get("android", {})
        self.releases = {int(k): v for k, v in android.get("releases", {}).items()}
        self.codenames = {int(k): v for k, v in android.get("codenames", {}).items()}

        self.deps: dict[str, str] = {}
        self.actual: dict[str, str | None] = {}
        self.test_count = 0
        self.test_names: set[str] = set()
        self.steps: list[tuple[int, str, str]] = []

    # ---------------------------------------------------------------- basics

    def read(self, name: str) -> str:
        path = self.root / name
        if not path.is_file():
            self.report.flag(name, 0, "document is missing")
            return ""
        return path.read_text(encoding="utf-8")

    def read_build(self, rel: str) -> str:
        if not rel:
            return ""
        path = self.root / rel
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    @staticmethod
    def line_of(text: str, needle: str) -> int:
        at = text.find(needle)
        return text[:at].count("\n") + 1 if at >= 0 else 0

    def find_status(self, text: str, needle: str) -> tuple[str | None, int]:
        """Marker and line number of the first status line containing needle."""
        for number, line in enumerate(text.splitlines(), 1):
            if needle.lower() not in line.lower():
                continue
            match = re.search(rf"`?\[({self.marker_pattern})\]`?", line)
            if match:
                return match.group(1), number
        return None, 0

    @staticmethod
    def flat(text: str) -> str:
        """Lowercase and collapse newlines so wrapped prose still matches."""
        return re.sub(r"\s+", " ", text).lower()

    @staticmethod
    def fmt(marker: str) -> str:
        return f"[{marker}]"

    def release_matches(self, token: str, api: int) -> bool:
        numeric = self.releases.get(api)
        if numeric and norm_release(token) == norm_release(numeric):
            return True
        codename = self.codenames.get(api)
        return bool(codename) and norm_name(token) == norm_name(codename)

    def release_aliases_match(self, token: str, api: int) -> bool:
        """Every comma-separated alias ("8.0, Oreo") must fit the API level."""
        parts = [part.strip() for part in token.split(",") if part.strip()]
        return bool(parts) and all(self.release_matches(part, api) for part in parts)

    # ------------------------------------------------------- status vocabulary

    def check_status_vocabulary(self) -> None:
        cfg = self.cfg.get("status", {})
        for name in cfg.get("docs", []):
            text = self.texts.get(name, "")
            for marker in self.legend:
                self.report.check(f"[{marker}]" in text, name, 0,
                                  f"status legend is missing [{marker}]")
            for number, line in enumerate(text.splitlines(), 1):
                for match in re.finditer(r"`\[([^\]]*)\]`", line):
                    found = match.group(1)
                    self.report.check(found in self.legend, name, number,
                                      f"unknown status marker [{found}]")

    # ------------------------------------------------- README claims vs matrix

    def check_readme_claims(self) -> None:
        index_text = self.texts.get(self.index, "")
        matrix_text = self.texts.get(self.matrix, "")
        for entry in self.cfg.get("readme_claims", []):
            label, claim, needles, allowed = entry
            self.report.check(claim.lower() in index_text.lower(), self.index, 0,
                              f"{self.index} no longer states the {label!r} claim")
            for needle in needles:
                marker, line = self.find_status(matrix_text, needle)
                self.report.check(marker is not None, self.matrix, 0,
                                  f"no status row for claim {label!r} ({needle!r})")
                if marker is None:
                    continue
                self.report.check(marker in allowed, self.matrix, line,
                                  f"{self.index} claims {label!r} works, but "
                                  f"{self.matrix} marks it {self.fmt(marker)}")

    # ------------------------------------------- feature matrix vs backlog parity

    def check_parity(self) -> None:
        matrix_text = self.texts.get(self.matrix, "")
        backlog_text = self.texts.get(self.backlog, "")
        for label, mneedle, bneedle, expected in self.cfg.get("parity", []):
            mmarker, mline = self.find_status(matrix_text, mneedle)
            bmarker, _ = self.find_status(backlog_text, bneedle)
            self.report.check(mmarker is not None, self.matrix, 0,
                              f"no status row for {label!r}")
            self.report.check(bmarker is not None, self.backlog, 0,
                              f"no status row for {label!r}")
            if mmarker is None or bmarker is None:
                continue
            self.report.check(mmarker == bmarker, self.matrix, mline,
                              f"{label}: {self.matrix} {self.fmt(mmarker)} vs "
                              f"{self.backlog} {self.fmt(bmarker)}")
            self.report.check(mmarker == expected, self.matrix, mline,
                              f"{label}: expected {self.fmt(expected)}, "
                              f"found {self.fmt(mmarker)}")

    # --------------------------------------------------- plan milestones and Next

    def check_plan(self) -> None:
        plan_text = self.texts.get(self.plan, "")
        plan_flat = self.flat(plan_text)
        backlog_text = self.texts.get(self.backlog, "")
        cfg = self.cfg

        for label, needle, claims in cfg.get("plan_done", []):
            self.report.check(self.flat(needle) in plan_flat, self.plan, 0,
                              f"completed milestone {label!r} is no longer in "
                              f"{self.plan}")
            for doc, claim_needle, allowed in claims:
                marker, line = self.find_status(self.texts.get(doc, ""), claim_needle)
                self.report.check(marker is not None, doc, 0,
                                  f"no status row for milestone {label!r} "
                                  f"({claim_needle!r})")
                if marker is None:
                    continue
                self.report.check(marker in allowed, doc, line,
                                  f"{self.plan} marks {label!r} done, but {doc} "
                                  f"says {self.fmt(marker)}")

        for label, needle, _step, claims in cfg.get("plan_next", []):
            self.report.check(self.flat(needle) in plan_flat, self.plan, 0,
                              f"next step {label!r} is missing from {self.plan}")
            for claim_needle, expected in claims:
                marker, line = self.find_status(backlog_text, claim_needle)
                self.report.check(marker is not None, self.backlog, 0,
                                  f"no status row for next step {label!r} "
                                  f"({claim_needle!r})")
                if marker is None:
                    continue
                self.report.check(marker == expected, self.backlog, line,
                                  f"{self.plan} lists {label!r} as next, but "
                                  f"{self.backlog} marks it {self.fmt(marker)}")

        # Every open roadmap step must appear in the plan's Next list, and a step the
        # plan advertises must still be open there. This is the check that catches
        # "shipped it, moved on" drift in either direction.
        roadmap = cfg.get("roadmap", {})
        if roadmap:
            self.check_roadmap(plan_flat)

    def parse_roadmap(self) -> list[tuple[int, str, str]]:
        roadmap = self.cfg.get("roadmap", {})
        text = self.texts.get(roadmap.get("doc", self.backlog), "")
        heading = roadmap.get("heading", "## 11.")
        stop = roadmap.get("stop_heading", "## ")
        steps = []
        in_section = False
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith(heading):
                in_section = True
                continue
            if in_section and line.startswith(stop):
                break
            if not in_section:
                continue
            match = re.match(
                r"^\s*\d+\.\s*`?\[(" + self.marker_pattern + r")\]`?\s*(.+)$", line)
            if match:
                steps.append((number, match.group(1), match.group(2).strip()))
        return steps

    def check_roadmap(self, plan_flat: str) -> None:
        roadmap = self.cfg.get("roadmap", {})
        doc = roadmap.get("doc", self.backlog)
        self.steps = self.parse_roadmap()
        self.report.check(bool(self.steps), doc, 0,
                          "no numbered status steps found in the roadmap section")
        for label, _needle, step_needle, _claims in self.cfg.get("plan_next", []):
            if step_needle is None:
                continue
            matches = [(line, marker) for line, marker, text in self.steps
                       if self.flat(step_needle) in self.flat(text)]
            self.report.check(len(matches) == 1, doc, 0,
                              f"next step {label!r} maps to {len(matches)} roadmap "
                              f"steps (want 1)")
            if matches:
                line, marker = matches[0]
                self.report.check(marker == " ", doc, line,
                                  f"{self.plan} lists {label!r} as next, but its "
                                  f"roadmap step is {self.fmt(marker)}")
        for number, marker, text in self.steps:
            if marker != " ":
                continue  # done and ongoing steps need not be repeated as Next
            covered = any(step_needle is not None and self.flat(step_needle) in self.flat(text)
                          for _, _, step_needle, _ in self.cfg.get("plan_next", []))
            self.report.check(covered, doc, number,
                              f"open roadmap step {text!r} is missing from "
                              f"{self.plan}'s Next list")
        del plan_flat

    # ----------------------------------------------------- build file versions

    def collect_actual(self) -> None:
        build = self.cfg.get("build", {})
        if not build:
            return
        app_build = self.read_build(build.get("app", ""))
        root_build = self.read_build(build.get("root", ""))
        wrapper = self.read_build(build.get("wrapper", ""))

        catalog_path = None
        for candidate in build.get("catalog", []):
            path = self.root / candidate
            if path.is_file():
                catalog_path = path
                break
        versions, libraries, plugins, bundles = (
            catalog_entries(catalog_path, self.report)
            if catalog_path else ({}, {}, {}, {}))
        library_by_key = {alias_key(key): entry for key, entry in libraries.items()}
        plugin_by_key = {alias_key(key): entry for key, entry in plugins.items()}

        deps: dict[str, str] = {}
        for line in app_build.splitlines():
            match = DEP_LINE.search(line)
            if match:
                coordinate = match.group(1)
                parts = coordinate.split(":")
                if len(parts) >= 3:
                    deps[coordinate] = parts[2]
                    deps.setdefault(parts[1], parts[2])
            for match in DEP_ACCESSOR.finditer(line):
                path = match.group(1)
                if path.startswith("bundles."):
                    refs = bundles.get(alias_key(path.split(".", 1)[1]))
                    for ref in refs or []:
                        entry = library_by_key.get(alias_key(ref))
                        if entry:
                            coordinate, version = entry
                            deps[coordinate] = version
                            deps.setdefault(coordinate.split(":")[1], version)
                    continue
                entry = library_by_key.get(alias_key(path))
                if entry:
                    coordinate, version = entry
                    deps[coordinate] = version
                    deps.setdefault(coordinate.split(":")[1], version)
        self.deps = deps

        if not deps and app_build:
            self.report.flag("build files", 0,
                             "could not parse dependencies from the app build script "
                             "or the version catalog")

        agp = None
        inline = re.search(
            r"com\.android\.application['\"]?\s+version\s+['\"]([\d.]+)['\"]", root_build)
        if inline is None:
            inline = re.search(r"com\.android\.tools\.build:gradle:([\d.]+)", root_build)
        if inline:
            agp = inline.group(1)
        else:
            alias = re.search(r"alias\(\s*libs\.plugins\.([\w.]+)\s*\)", root_build)
            if alias:
                entry = plugin_by_key.get(alias_key(alias.group(1)))
                if entry:
                    agp = entry[1]
            if agp is None:
                for plugin_id, version in plugins.values():
                    if plugin_id.endswith(".application"):
                        agp = version
                        break

        def grab(source: str, patterns, label: str):
            for pattern in ([patterns] if isinstance(patterns, str) else patterns):
                match = re.search(pattern, source)
                if match:
                    return match.group(1)
            self.report.flag("build files", 0, f"could not read {label}")
            return None

        self.actual = {
            "Gradle": grab(wrapper, r"gradle-(\d+\.\d+(?:\.\d+)?)-bin\.zip",
                           "Gradle version from the wrapper"),
            "AGP": agp,
            "JDK": grab(app_build, r"VERSION_(\d+)",
                        "Java compatibility version from the app build script"),
            "compileSdk": grab(app_build, r"compileSdk\s+(\d+)", "compileSdk"),
            "targetSdk": grab(app_build, r"targetSdk\s+(\d+)", "targetSdk"),
            "versionCode": grab(app_build, r"versionCode\s+(\d+)", "versionCode"),
            "versionName": grab(app_build, r"versionName\s+['\"]([^'\"]+)['\"]",
                                "versionName"),
            "minSdk": grab(app_build, r"minSdk\s+(\d+)", "minSdk"),
        }
        if agp is None:
            self.report.flag("build files", 0,
                             "could not read AGP version from the build script or the "
                             "version catalog")

    def check_version_claims(self) -> None:
        build = self.cfg.get("build", {})
        if not build or not self.actual:
            return
        actual = self.actual
        skip = [re.compile(pattern, re.I)
                for pattern in build.get("skip_line_patterns", [])]
        dependency_claims = [
            (label, artifact, [re.compile(p) for p in patterns])
            for label, artifact, patterns in self.cfg.get("dependency_claims", [])
        ]
        meta_seen = {label: 0 for label in META_CLAIMS}
        release_claims = 0

        for name in self.names:
            text = self.texts.get(name, "")
            for number, line in enumerate(text.splitlines(), 1):
                if any(pattern.search(line) for pattern in skip):
                    # A frozen previous build documented on purpose; its versions are
                    # history, not claims about this tree.
                    continue
                meta = line.replace("`", "").replace("*", "")
                for label, pattern in META_CLAIMS.items():
                    if actual.get(label) is None:
                        continue
                    for match in pattern.finditer(meta):
                        meta_seen[label] += 1
                        self.report.check(match.group(1) == actual[label], name, number,
                                          f"says {label} {match.group(1)}, build files "
                                          f"have {actual[label]}")
                for match in re.finditer(
                        r"\bminSdk\s+\d+\s*\(\s*Android\s+([^()]+?)\s*\)", meta, re.I):
                    release_claims += 1
                    min_sdk = actual.get("minSdk")
                    if min_sdk is None:
                        continue
                    token = match.group(1)
                    if int(min_sdk) not in self.releases:
                        self.report.check(
                            False, name, number,
                            f"says Android {token} for minSdk {min_sdk}, but no "
                            f"release name is known for API {min_sdk}")
                        continue
                    self.report.check(
                        self.release_aliases_match(token, int(min_sdk)), name, number,
                        f"says minSdk Android {token}, but minSdk {min_sdk} is Android "
                        f"{self.releases[int(min_sdk)]}")
                for match in re.finditer(
                        r"\bAndroid\s+([^()]+?)\s*\(\s*API\s+(\d+)\s*"
                        r"(?:,\s*([^()]+?))?\s*\)", meta, re.I):
                    release_claims += 1
                    token, api = match.group(1), int(match.group(2))
                    suffix = match.group(3)
                    parts = [p.strip() for p in token.split(",") if p.strip()]
                    if suffix:
                        parts += [p.strip() for p in suffix.split(",") if p.strip()]
                    claim = ", ".join(parts)
                    if api not in self.releases:
                        self.report.check(
                            False, name, number,
                            f"says Android {claim} for API {api}, but no release name "
                            f"is known for API {api}")
                        continue
                    expected = self.releases[api]
                    codename = self.codenames.get(api)
                    self.report.check(
                        all(self.release_matches(part, api) for part in parts),
                        name, number,
                        f"says Android {claim} for API {api}, but API {api} is Android "
                        f"{expected}" + (f" ({codename})" if codename else ""))
                    if re.search(r"\b(minSdk|minimum|oldest|floor)\b", meta, re.I):
                        min_sdk = actual.get("minSdk")
                        if min_sdk is not None:
                            self.report.check(
                                api == int(min_sdk), name, number,
                                f"says the runtime floor is API {api}, but minSdk is "
                                f"{min_sdk}")
                for label, pattern in VERSION_CLAIMS.items():
                    expected = actual.get(label)
                    if expected is None:
                        continue
                    for match in pattern.finditer(line):
                        self.report.check(match.group(1) == expected, name, number,
                                          f"says {label} {match.group(1)}, build files "
                                          f"have {expected}")
                for label, artifact, patterns in dependency_claims:
                    expected = self.deps.get(artifact)
                    for pattern in patterns:
                        for match in pattern.finditer(line):
                            found = match.group(1)
                            if expected is None:
                                self.report.check(
                                    False, name, number,
                                    f"says {label} {found}, but {artifact} is not "
                                    f"declared in the build script")
                            else:
                                self.report.check(
                                    found == expected, name, number,
                                    f"says {label} {found}, build files have {expected}")
                for match in re.finditer(r"`([\w.\-]+:[\w.\-]+):([\w.\-]+)`", line):
                    coordinate, found = match.group(1), match.group(2)
                    if coordinate in self.deps:
                        self.report.check(
                            found == self.deps[coordinate], name, number,
                            f"says {coordinate} {found}, build files have "
                            f"{self.deps[coordinate]}")
                for match in re.finditer(r"\bAndroid SDK (\d+)", line):
                    self.report.check(
                        match.group(1) == actual.get("compileSdk"), name, number,
                        f"says Android SDK {match.group(1)}, compileSdk is "
                        f"{actual.get('compileSdk')}")
                for match in re.finditer(r"\bcompile and target SDK (\d+)", line, re.I):
                    self.report.check(
                        match.group(1) == actual.get("compileSdk") == actual.get("targetSdk"),
                        name, number,
                        f"says compile/target SDK {match.group(1)}, build files have "
                        f"compileSdk {actual.get('compileSdk')} / targetSdk "
                        f"{actual.get('targetSdk')}")
                for match in re.finditer(r"\bTarget SDK (\d+)", line):
                    if actual.get("targetSdk") is not None:
                        # A backlog entry asking to move the target forward is stale
                        # the moment the build already targets that level.
                        self.report.check(
                            int(match.group(1)) > int(actual["targetSdk"]), name, number,
                            f"targets SDK {match.group(1)}, but targetSdk is already "
                            f"{actual['targetSdk']} - mark the backlog item done")

        for label, count in meta_seen.items():
            if actual.get(label) is None:
                continue
            self.report.check(count > 0, "docs", 0, f"no {label} claim to verify")
        if self.releases and actual.get("minSdk") is not None:
            self.report.check(release_claims > 0, "docs", 0,
                              "no minSdk Android release claim to verify")

    # ------------------------------------------------------------- test counts

    def check_tests(self) -> None:
        cfg = self.cfg.get("tests", {})
        if not cfg:
            return
        directory = self.root / cfg.get("dir", "")
        if not directory.is_dir():
            self.report.flag("tests", 0, f"test directory is missing: {cfg.get('dir')}")
            return
        pattern = cfg.get("glob", "*Test.java")
        files = sorted(directory.glob(pattern))
        count = 0
        for path in files:
            count += len(re.findall(r"@Test\b", path.read_text(encoding="utf-8")))
        self.test_count = count
        self.test_names = {path.stem for path in files}

        claim = re.compile(r"(\d+)\s+" + cfg.get("claim_unit", r"JVM\s+(?:unit\s+)?tests?"))
        for name in cfg.get("count_docs", []):
            seen = 0
            for number, line in enumerate(self.texts.get(name, "").splitlines(), 1):
                for match in claim.finditer(line):
                    seen += 1
                    self.report.check(int(match.group(1)) == count, name, number,
                                      f"says {match.group(1)} tests, but "
                                      f"{cfg.get('dir')} has {count}")
            if cfg.get("count_docs"):
                self.report.check(seen > 0, name, 0, "no test count to verify")

        list_doc = cfg.get("list_doc")
        list_pattern = re.compile(cfg.get("list_pattern", r"unit tests \(([^)]*)\)"))
        if list_doc:
            text = self.texts.get(list_doc, "")
            listed = list_pattern.search(text)
            self.report.check(listed is not None, list_doc, 0,
                              "test class list is missing")
            if listed is not None:
                names = set(re.findall(r"`([^`]+)`", listed.group(1)))
                self.report.check(names == self.test_names, list_doc,
                                  self.line_of(text, listed.group(0)),
                                  f"test list {sorted(names)} != files "
                                  f"{sorted(self.test_names)}")

    # ------------------------------------------- links, sections, class names

    def check_references(self) -> None:
        link = re.compile(r"\[[^\]]*\]\(([^)\s]+)")
        for name in self.names:
            text = self.texts.get(name, "")
            for match in link.finditer(text):
                target = match.group(1)
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                rel = target.split("#", 1)[0]
                target_path = (self.root / name).parent / rel
                self.report.check(target_path.exists(), name,
                                  self.line_of(text, match.group(0)),
                                  f"link target is missing: {rel}")

        sections = self.cfg.get("sections", {})
        if sections:
            refs_doc = sections.get("refs_in", self.matrix)
            defined_doc = sections.get("defined_in", self.backlog)
            refs_text = self.texts.get(refs_doc, "")
            defined_text = self.texts.get(defined_doc, "")
            for match in re.finditer(r"§(\d+)", refs_text):
                section = match.group(1)
                self.report.check(
                    re.search(rf"^##\s+{section}\.", defined_text, re.M) is not None,
                    refs_doc, self.line_of(refs_text, match.group(0)),
                    f"§{section} does not exist in {defined_doc}")

        classes = self.cfg.get("classes", {})
        if classes:
            directory = self.root / classes.get("dir", "")
            sources = {path.stem for path in directory.glob("*.java")} \
                if directory.is_dir() else set()
            suffixes = tuple(classes.get("suffixes", []))
            ignore = set(classes.get("ignore", []))
            for name in self.names:
                text = self.texts.get(name, "")
                for match in re.finditer(r"`([A-Z][A-Za-z0-9]+)`", text):
                    cls = match.group(1)
                    if cls in ignore or (suffixes and not cls.endswith(suffixes)):
                        continue
                    self.report.check(cls in sources, name,
                                      self.line_of(text, match.group(0)),
                                      f"documented class {cls} has no source file in "
                                      f"{classes.get('dir')}")

    # ------------------------------------------------ stale phrases and index

    def check_language(self) -> None:
        stale = self.cfg.get("stale", {})
        if stale:
            for name in self.living:
                text = self.texts.get(name, "")
                for phrase, why in stale.items():
                    self.report.check(phrase.lower() not in text.lower(), name,
                                      self.line_of(text, phrase),
                                      f"stale phrase {phrase!r}: {why}")
        if self.index:
            index_text = self.texts.get(self.index, "")
            for doc in self.living:
                self.report.check(doc in index_text, self.index, 0,
                                  f"{self.index} does not index {doc}")
        for name, phrase, message in self.cfg.get("required_phrases", []):
            self.report.check(phrase.lower() in self.texts.get(name, "").lower(),
                              name, 0, message)

    # -------------------------------------------------------------- run them all

    def run(self) -> Report:
        self.check_status_vocabulary()
        self.check_readme_claims()
        self.check_parity()
        self.check_plan()
        self.collect_actual()
        self.check_version_claims()
        self.check_tests()
        self.check_references()
        self.check_language()
        return self.report


def summarise(checker: Checker, report: Report) -> str:
    parts = [f"{report.checks} checks", f"{len(checker.names)} docs"]
    if checker.test_count or checker.test_names:
        parts.append(f"{checker.test_count} tests in {len(checker.test_names)} classes")
    parity = len(checker.cfg.get("parity", []))
    if parity:
        parts.append(f"{parity} status pairs")
    done = len(checker.cfg.get("plan_done", []))
    nxt = len(checker.cfg.get("plan_next", []))
    if done or nxt:
        parts.append(f"{done}+{nxt} plan items")
    if checker.steps:
        parts.append(f"{len(checker.steps)} roadmap steps")
    deps = len(checker.cfg.get("dependency_claims", []))
    if deps:
        parts.append(f"{deps} dependency families tracked")
    return "doc check OK - " + "; ".join(parts)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="tools/docs_check.json",
                        help="path to the checker config (default: tools/docs_check.json)")
    parser.add_argument("--root", default=".",
                        help="project root the config paths are relative to")
    args = parser.parse_args(argv)

    config_path = Path(args.config).resolve()
    if not config_path.is_file():
        print(f"doc check: config not found: {args.config}")
        return 2
    config = json.loads(config_path.read_text(encoding="utf-8"))
    root = Path(args.root).resolve()

    checker = Checker(config, root)
    report = checker.run()

    if report.failures:
        print(f"doc check: {len(report.failures)} problem(s) across "
              f"{len(checker.names)} docs")
        for name, number, message in report.failures:
            where = f"{name}:{number}" if number else name
            print(f"  {where}: {message}")
        print(f"\nUpdate the docs (or the expectations in {args.config}) and rerun.")
        return 1

    print(summarise(checker, report))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
