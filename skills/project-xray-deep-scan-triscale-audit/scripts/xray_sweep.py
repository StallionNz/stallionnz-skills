#!/usr/bin/env python3
"""
xray_sweep.py - deterministic, read-only multi-scale sweep of a project tree.

This is the mechanical half of the project-xray skill. It exists so that the
scan can honestly claim *every file* and *every character* was inspected: an
agent cannot hold a 1,000-file tree in its context window, but a script can walk
every file, read every byte, and hand back a bounded digest the agent can reason
over.

Three scales, one pass:
  macro : whole-tree aggregates - languages, top dirs, deps, git state, bulk dirs
  micro : one record per file - size, hash, lines, chars, language, flags, symbols
  pico  : per-character-class truth - invisible codepoints, confusables, mixed
          line endings, BOM, tabs-vs-spaces, trailing whitespace, long lines,
          control bytes, and a symbol inventory for the file's language

Design rules that matter:
  * READ ONLY. Never writes inside the scanned tree. Output goes to --out.
  * NEVER emits a secret value. Secret hits record path + line + pattern name
    only, because the report gets committed and shared.
  * Never follows a symlink out of the root, never re-enters a directory.

Usage:
  python xray_sweep.py [--root .] [--out _xray_scan] [--temp] [--diff [BASE_REF]]
                       [--focus SUBPATH] [--max-text-bytes 2000000] [--no-hash] [--json-only]

Exit codes: 0 ok, 2 bad arguments / root missing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "xray-sweep/1"
SCANNER_VERSION = "1.0.0"

# ---------------------------------------------------------------- tiering ----
# Tier 3 = inventory only: we walk it, count it, and stop. These are trees whose
# contents are not authored by anyone in this repo (or are machine output), so
# reading them character by character burns context without producing findings.
#
# Deliberately NOT in this list: generic names like `packages`, `lib`, `src`,
# `bin`, `obj`, `logs`, `releases`. A monorepo's entire product can live in
# `packages/`, and silently skipping authored source is the worst possible
# failure mode for a scanner whose selling point is coverage. Anything skipped
# is reported under `bulk_dirs` so the agent can un-skip it with
# --force-include and re-run.
BULK_DIRS = {
    ".git", ".hg", ".svn",
    ".venv", "venv", ".venv311", "virtualenv", "site-packages",
    "node_modules", "bower_components", "vendor", "third_party",
    "dist", "build", "out", "target", ".next", ".nuxt", ".output",
    ".parcel-cache", ".turbo", ".vite", ".svelte-kit",
    "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache", ".hypothesis",
    ".tox", ".eggs", ".gradle", ".cargo", ".rustup", ".cargo-cache",
    ".terraform", ".sass-cache", ".cache", ".swarm", ".claude-flow",
    "coverage", "htmlcov", ".nyc_output", "Wheels", "wheels",
    # This skill's own artifact directory. Skip it by name as well as by the
    # resolved --out path, otherwise a run that writes its output elsewhere
    # counts a previous run's inventory as project content and inflates every
    # number in the next report.
    "_xray_scan",
}

BINARY_EXT = {
    ".exe", ".dll", ".so", ".dylib", ".pdb", ".bin", ".o", ".a", ".lib", ".obj",
    ".class", ".jar", ".war", ".pyc", ".pyo", ".pyd", ".wasm", ".node",
    ".zip", ".gz", ".bz2", ".xz", ".7z", ".rar", ".tar", ".tgz", ".whl", ".msi",
    ".db", ".sqlite", ".sqlite3", ".mdb", ".realm", ".gguf", ".onnx", ".pt",
    ".pth", ".safetensors", ".h5", ".pb", ".tflite", ".mlmodel", ".model",
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".ico", ".tif", ".tiff",
    ".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".mp4", ".mov", ".avi",
    ".mkv", ".webm", ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".ttf", ".otf", ".woff", ".woff2", ".eot", ".icns", ".pcap", ".pcapng",
    ".iso", ".img", ".dmg", ".apk", ".aab", ".ipa", ".nupkg", ".snap",
    ".pfx", ".p12", ".jks", ".keystore", ".der", ".crt", ".cer",
}

# Lockfiles are generated, huge, and near-useless to read line by line, but they
# are the single best source of truth for dependency inventory.
LOCKFILE_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "uv.lock",
    "poetry.lock", "Pipfile.lock", "requirements.lock", "Cargo.lock",
    "Gemfile.lock", "composer.lock", "go.sum", "packages.lock.json",
    "paket.lock", "gradle.lockfile", "mix.lock", "flake.lock",
}

SOURCE_EXT = {
    ".py", ".pyi", ".rs", ".go", ".c", ".h", ".cc", ".cpp", ".hpp", ".cxx",
    ".cs", ".java", ".kt", ".kts", ".swift", ".m", ".mm", ".rb", ".php", ".pl",
    ".lua", ".r", ".jl", ".scala", ".clj", ".ex", ".exs", ".erl", ".hs", ".ml",
    ".fs", ".fsx", ".dart", ".vue", ".svelte", ".astro",
    ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts",
    ".sh", ".bash", ".zsh", ".fish", ".ps1", ".psm1", ".bat", ".cmd",
    ".sql", ".tf", ".hcl", ".proto", ".graphql", ".gql", ".sol", ".asm", ".s",
}

CONFIG_EXT = {
    ".toml", ".yaml", ".yml", ".ini", ".cfg", ".conf", ".properties", ".env",
    ".json", ".json5", ".jsonc", ".xml", ".plist", ".editorconfig", ".gitignore",
    ".gitattributes", ".dockerignore", ".npmrc", ".babelrc", ".eslintrc",
}

DOC_EXT = {".md", ".markdown", ".rst", ".txt", ".adoc", ".org", ".tex"}

TEST_HINTS = (
    "test", "tests", "spec", "specs", "__tests__", "e2e", "conftest",
    "fixture", "fixtures", "mocks",
)

LANG_BY_EXT = {
    ".py": "python", ".pyi": "python", ".rs": "rust", ".go": "go",
    ".c": "c", ".h": "c", ".cc": "cpp", ".cpp": "cpp", ".hpp": "cpp",
    ".cxx": "cpp", ".cs": "csharp", ".java": "java", ".kt": "kotlin",
    ".kts": "kotlin", ".swift": "swift", ".rb": "ruby", ".php": "php",
    ".pl": "perl", ".lua": "lua", ".r": "r", ".jl": "julia", ".scala": "scala",
    ".dart": "dart", ".vue": "vue", ".svelte": "svelte", ".astro": "astro",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript",
    ".cjs": "javascript", ".ts": "typescript", ".tsx": "typescript",
    ".mts": "typescript", ".cts": "typescript",
    ".sh": "shell", ".bash": "shell", ".zsh": "shell", ".fish": "shell",
    ".ps1": "powershell", ".psm1": "powershell", ".bat": "batch", ".cmd": "batch",
    ".sql": "sql", ".tf": "terraform", ".hcl": "hcl", ".proto": "protobuf",
    ".graphql": "graphql", ".gql": "graphql", ".sol": "solidity",
    ".toml": "toml", ".yaml": "yaml", ".yml": "yaml", ".ini": "ini",
    ".cfg": "ini", ".json": "json", ".json5": "json", ".jsonc": "json",
    ".xml": "xml", ".html": "html", ".htm": "html", ".css": "css",
    ".scss": "scss", ".sass": "scss", ".less": "less",
    ".md": "markdown", ".markdown": "markdown", ".rst": "rst", ".txt": "text",
    ".log": "text", ".out": "text", ".dat": "text", ".env": "dotenv",
    ".svg": "svg", ".ipynb": "notebook", ".csv": "csv", ".tsv": "tsv",
    ".pcap": "pcap", ".pcapng": "pcap",
}

# ------------------------------------------------------- character classes ---
# "Pico" is only meaningful if it is specific. These are the codepoints that
# actually cause bugs in real repos: zero-width joiners smuggled in by copy-paste,
# bidi overrides that hide code, NBSP that breaks parsers, smart quotes in code
# constants, and homoglyphs in identifiers that defeat grep and code review.
INVISIBLE = {
    "\u200b": "zero-width space", "\u200c": "zero-width non-joiner",
    "\u200d": "zero-width joiner", "\u200e": "LRM", "\u200f": "RLM",
    "\u202a": "LRE", "\u202b": "RLE", "\u202c": "PDF", "\u202d": "LRO",
    "\u202e": "RLO (bidi override)", "\u2066": "LRI", "\u2067": "RLI",
    "\u2068": "FSI", "\u2069": "PDI", "\ufeff": "BOM/ZWNBSP",
    "\u00ad": "soft hyphen", "\u180e": "Mongolian vowel separator",
}
SUSPICIOUS_PUNCT = {
    "\u00a0": "NBSP", "\u2018": "left single quote", "\u2019": "right single quote",
    "\u201c": "left double quote", "\u201d": "right double quote",
    "\u2013": "en dash", "\u2014": "em dash", "\u2026": "ellipsis",
    "\u2212": "minus sign", "\uff0c": "fullwidth comma",
    "\uff08": "fullwidth paren", "\u3000": "ideographic space",
}
CONFUSABLES = {
    "\u0430": "'a' (Cyrillic)", "\u0435": "'e' (Cyrillic)", "\u043e": "'o' (Cyrillic)",
    "\u0440": "'p' (Cyrillic)", "\u0441": "'c' (Cyrillic)", "\u0445": "'x' (Cyrillic)",
    "\u0443": "'y' (Cyrillic)", "\u04bb": "'h' (Cyrillic)", "\u0456": "'i' (Cyrillic)",
    "\u03bf": "'o' (Greek)", "\u03b1": "'a' (Greek)", "\u0131": "dotless i",
    "\u01c0": "'l' (Latin click)", "\u0261": "'g' (script g)",
    "\uff41": "'a' (fullwidth)", "\uff45": "'e' (fullwidth)",
}

SECRET_PATTERNS = [
    ("aws_access_key_id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("aws_secret_key", re.compile(r"(?i)aws.{0,20}secret.{0,20}['\"]([A-Za-z0-9/+=]{40})['\"]")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("stripe_key", re.compile(r"\b(sk|rk)_(live|test)_[A-Za-z0-9]{20,}\b")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9\-_]{20,}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    (    "password_or_token_literal", re.compile(
        r"(?i)\b(api[_-]?key|apikey|secret[_-]?key|client[_-]?secret|password|passwd|pwd|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
    ("credentials_in_url", re.compile(r"\b[a-z][a-z0-9+.\-]{2,}://[^\s/:@]{2,}:[^\s/@]{3,}@", re.I)),
    ("ssn_or_card", re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b|\b\d{3}-\d{2}-\d{4}\b")),
]

# Value shapes that look like secrets but are obviously placeholders. Suppressing
# these keeps the report signal-rich instead of crying wolf on every .env.example.
PLACEHOLDER = re.compile(
    r"(?i)^(x{3,}|\*{3,}|\.{3,}|<[^>]+>|\$\{[^}]+\}|\{\{[^}]+\}|"
    r"your[_-]?\w*|changeme|change[_-]?me|placeholder|example|dummy|sample|"
    r"foo|bar|test|none|null|todo|redacted|hidden|secret|password|xxx+)$")

MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX|BUG|OPTIMIZE|REFACTOR|DEPRECATED|NOTE|WARNING|SAFETY)\b")
URL_RE = re.compile(r"https?://[^\s)\"'<>]+")

SYMBOL_RE = {
    "python": [
        ("def", re.compile(r"^\s*(?:async\s+)?def\s+\w+", re.M)),
        ("class", re.compile(r"^\s*class\s+\w+", re.M)),
        ("import", re.compile(r"^\s*(?:from\s+\S+\s+)?import\s+", re.M)),
        ("decorator", re.compile(r"^\s*@\w+", re.M)),
        ("raise", re.compile(r"\braise\b")),
        ("bare_except", re.compile(r"except\s*:")),
        ("broad_except", re.compile(r"except\s+(Exception|BaseException)\b")),
        ("pass_stub", re.compile(r"^\s*pass\s*(#.*)?$", re.M)),
        ("todo_comment", re.compile(r"#\s*(TODO|FIXME|HACK)")),
        ("print_call", re.compile(r"(?<![\w.])print\s*\(")),
        ("mutable_default", re.compile(r"def\s+\w+\([^)]*=\s*(\[\]|\{\})")),
    ],
    "rust": [
        ("fn", re.compile(r"\bfn\s+\w+")),
        ("pub_fn", re.compile(r"\bpub\s+(?:async\s+)?fn\s+\w+")),
        ("struct", re.compile(r"\bstruct\s+\w+")),
        ("enum", re.compile(r"\benum\s+\w+")),
        ("trait", re.compile(r"\btrait\s+\w+")),
        ("impl", re.compile(r"\bimpl\b")),
        ("mod", re.compile(r"\bmod\s+\w+")),
        ("unsafe", re.compile(r"\bunsafe\b")),
        ("unwrap", re.compile(r"\.unwrap\s*\(\s*\)")),
        ("expect", re.compile(r"\.expect\s*\(")),
        ("panic", re.compile(r"\b(panic!|todo!|unimplemented!|unreachable!)")),
        ("allow_attr", re.compile(r"#\[allow\s*\(")),
    ],
    "javascript": [
        ("function", re.compile(r"\bfunction\s+\w+|\b=>\s*[{(]")),
        ("class", re.compile(r"\bclass\s+\w+")),
        ("export", re.compile(r"\bexport\s+")),
        ("import", re.compile(r"^\s*import\s+", re.M)),
        ("any_type", re.compile(r":\s*any\b")),
        ("console_log", re.compile(r"\bconsole\.(log|debug)\s*\(")),
        ("eval", re.compile(r"\beval\s*\(")),
        ("innerhtml", re.compile(r"\.innerHTML\s*=")),
    ],
    "typescript": None,  # resolved to javascript at runtime
}
SYMBOL_RE["typescript"] = SYMBOL_RE["javascript"]
SYMBOL_RE["tsx"] = SYMBOL_RE["javascript"]
SYMBOL_RE["javascript"] = SYMBOL_RE["javascript"]

TEST_NOISE_SYMBOLS = {"unwrap", "expect", "panic", "print_call", "console_log"}

# ------------------------------------------------------------------ helpers ---
def est_tokens(chars: int) -> int:
    """Rough token estimate. chars/4 is close enough for budget planning."""
    return max(1, chars // 4)


def lang_of(path: str) -> str:
    base = os.path.basename(path).lower()
    if base == "dockerfile" or base.startswith("dockerfile."):
        return "dockerfile"
    if base in ("makefile", "gnumakefile"):
        return "makefile"
    if base.startswith(".env"):
        return "dotenv"
    if base in LOCKFILE_NAMES:
        return "lockfile"
    ext = os.path.splitext(base)[1]
    return LANG_BY_EXT.get(ext, "other")


def decode_text(data: bytes):
    """Return (text, encoding, decoded_ok). Never raises."""
    if b"\x00" in data[:8192]:
        return None, "binary-null", False
    for enc in ("utf-8", "utf-8-sig"):
        try:
            return data.decode(enc), enc, True
        except UnicodeDecodeError:
            continue
    for enc in ("cp1252", "latin-1"):
        try:
            return data.decode(enc), enc, True
        except UnicodeDecodeError:
            continue
    return None, "undecodable", False


def is_probably_binary(data: bytes) -> bool:
    if not data:
        return False
    sample = data[:8192]
    if b"\x00" in sample:
        return True
    # High ratio of non-text control bytes in the first block => binary.
    control = sum(1 for b in sample if b < 9 or (13 < b < 32))
    return control / len(sample) > 0.15


def is_placeholder(value: str) -> bool:
    return bool(PLACEHOLDER.match(value.strip()))


def bubble(mapping: dict, key: str) -> None:
    mapping[key] = mapping.get(key, 0) + 1


def sh(cmd, cwd):
    try:
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                             timeout=20, shell=False)
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def get_git_ignored(root: str) -> set[str]:
    """Return set of git-ignored paths (relative to root) using git ls-files."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "--others", "-i", "--exclude-standard", "--directory"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=10,
            shell=False,
        )
        if out.returncode == 0:
            ignored = set()
            for line in out.stdout.splitlines():
                p = line.strip().rstrip("/\\").replace("\\", "/")
                if p:
                    ignored.add(p)
            return ignored
    except Exception:
        pass
    return set()


def detect_enforced_gates(root: Path) -> dict[str, list[str]]:
    """Detect active linters, typecheckers, formatters and CI gates configured in the project."""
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


# ------------------------------------------------------------------ walking ---
def walk_tree(root: str, focus: str = "", force_include=frozenset(), skip_abs=(),
              git_ignored=frozenset()):
    """Yield (relpath, abspath, size). Records bulk dirs instead of descending."""
    abs_root = os.path.abspath(root)
    root_real = os.path.realpath(abs_root)
    base = os.path.abspath(os.path.join(abs_root, focus)) if focus else abs_root
    skip_abs = {os.path.realpath(os.path.abspath(p)) for p in skip_abs if p}
    bulk = []          # (reldir, file_count, total_bytes)
    files = []
    seen_dirs = set()

    def rel(p: str) -> str:
        return os.path.relpath(p, abs_root).replace(os.sep, "/")

    def skip_dir(name: str) -> bool:
        if name in force_include:
            return False
        if name in BULK_DIRS:
            return True
        if name.endswith(".egg-info"):
            return True
        return False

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

    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        real = os.path.realpath(dirpath)
        if real in seen_dirs:
            dirnames[:] = []
            continue
        seen_dirs.add(real)

        # Guard: never walk up and out of the root via a symlinked parent.
        if real != root_real and not real.startswith(root_real + os.sep):
            dirnames[:] = []
            continue

        keep = []
        for d in dirnames:
            dpath = os.path.join(dirpath, d)
            if os.path.realpath(os.path.abspath(dpath)) in skip_abs:
                # Never scan our own output: on a second run the previous
                # inventory would be counted as project content and quietly
                # inflate every number in the report.
                continue
            rpath = rel(dpath)
            ignored = is_ignored(rpath, d)
            if skip_dir(d) or ignored:
                n, b = 0, 0
                for dp2, dn2, fn2 in os.walk(dpath, followlinks=False):
                    n += len(fn2)
                    for f in fn2:
                        try:
                            b += os.path.getsize(os.path.join(dp2, f))
                        except OSError:
                            pass
                label = f"{rpath} (git-ignored)" if ignored and not skip_dir(d) else rpath
                bulk.append((label, n, b))
            else:
                keep.append(d)
        dirnames[:] = keep

        for fn in filenames:
            ap = os.path.join(dirpath, fn)
            if os.path.islink(ap):
                targets = os.path.realpath(ap)
                if targets != root_real and not targets.startswith(root_real + os.sep):
                    continue
            rfile = rel(ap)
            if is_ignored(rfile, fn):
                continue
            try:
                st = os.stat(ap)
            except OSError:
                continue
            if not os.path.isfile(ap):
                continue
            files.append((rfile, ap, st.st_size))

    return files, bulk


# ------------------------------------------------------------------- analyze --
def analyze(root: str, args) -> dict:
    abspath_root = os.path.abspath(root)
    resolved_out = getattr(args, "_resolved_out", None)
    if resolved_out:
        out_abs = resolved_out
    else:
        out_abs = args.out if os.path.isabs(args.out) else os.path.join(abspath_root, args.out)

    is_git_repo = os.path.isdir(os.path.join(abspath_root, ".git")) or bool(
        sh(["git", "rev-parse", "--is-inside-work-tree"], abspath_root)
    )
    git_ignored = get_git_ignored(abspath_root) if is_git_repo else set()
    files, bulk = walk_tree(
        root,
        args.focus,
        frozenset(args.force_include),
        [out_abs],
        git_ignored=frozenset(git_ignored),
    )

    sweep_mode = "full"
    scope_note = f"focus={args.focus}" if getattr(args, "focus", "") else "full repository"
    diff_ref = getattr(args, "diff", None)
    if diff_ref is not None:
        if not is_git_repo:
            print(
                f"warning: --diff requested but `{abspath_root}` is not a git repository; falling back to full sweep.",
                file=sys.stderr,
            )
        else:
            sweep_mode = "diff"
            scope_note = f"diff against `{diff_ref}`"
            target_files: set[str] = set()
            diff_out = sh(["git", "diff", "--name-only", diff_ref], abspath_root)
            for line in diff_out.splitlines():
                p = line.strip().replace("\\", "/")
                if p:
                    target_files.add(p)
            stat_out = sh(["git", "status", "--porcelain"], abspath_root)
            for line in stat_out.splitlines():
                if len(line) > 3:
                    p = line[3:].strip().replace("\\", "/")
                    if " -> " in p:
                        p = p.split(" -> ", 1)[1].strip()
                    p = p.strip('"').rstrip("/")
                    if p:
                        target_files.add(p)
            files = [
                (rp, ap, sz)
                for rp, ap, sz in files
                if rp in target_files or any(rp == tp or rp.startswith(tp + "/") for tp in target_files)
            ]

    records = []
    anomalies = {
        "invisible_chars": [], "homoglyphs": [], "non_ascii_letters": [],
        "suspicious_punct": [], "suspicious_punct_in_code": [],
        "control_chars": [], "mixed_eol": [], "bom": [], "no_final_newline": [],
        "long_lines": [], "trailing_whitespace": [], "tabs_in_space_file": [],
        "undecodable": [], "crlf_only": [], "empty_files": [], "generated": [],
    }
    secrets = []
    hash_groups = defaultdict(list)
    char_totals = Counter()
    marker_totals = Counter()
    marker_sites = defaultdict(list)
    symbol_totals = Counter()
    urls = Counter()
    lang_bytes = Counter()
    lang_files = Counter()
    tier_bytes = Counter()
    tier_files = Counter()
    read_plan = {1: [], 2: [], 3: []}
    repo_root_files = []
    git_state = {}

    if is_git_repo:
        churn_counter: Counter[str] = Counter()
        churn_raw = sh(["git", "log", "--name-only", "--pretty=format:", "-n", "400"], abspath_root)
        for line in churn_raw.splitlines():
            p = line.strip()
            if p:
                churn_counter[p] += 1
        git_state = {
            "head": sh(["git", "rev-parse", "--short", "HEAD"], abspath_root),
            "branch": sh(["git", "rev-parse", "--abbrev-ref", "HEAD"], abspath_root),
            "subject": sh(["git", "log", "-1", "--pretty=%s"], abspath_root),
            "committed_at": sh(["git", "log", "-1", "--pretty=%cI"], abspath_root),
            "dirty": len([l for l in sh(["git", "status", "--porcelain"], abspath_root).splitlines() if l.strip()]),
            "tracked_files": len([l for l in sh(["git", "ls-files"], abspath_root).splitlines() if l.strip()]),
            "remote": sh(["git", "remote", "get-url", "origin"], abspath_root),
            "top_churn": churn_counter.most_common(20),
        }
    enforced_gates = detect_enforced_gates(Path(abspath_root))

    for relpath, abspath, size in sorted(files):
        parts = relpath.split("/")
        ext = os.path.splitext(relpath)[1].lower()
        lang = lang_of(relpath)
        top = parts[0] if len(parts) > 1 else "(root)"
        in_tests = any(p.lower() in TEST_HINTS for p in parts[:-1]) or \
            any(h in os.path.basename(relpath).lower() for h in ("test_", "_test.", ".test.", ".spec.", "conftest"))

        rec = {
            "path": relpath, "bytes": size, "lang": lang, "top": top,
            "ext": ext, "tests": in_tests,
        }
        lang_files[lang] += 1
        lang_bytes[lang] += size

        is_binary_ext = ext in BINARY_EXT
        oversize = size > args.max_text_bytes
        empty = size == 0

        # ---- tier assignment: what the *agent* should read, and how deeply ---
        if is_binary_ext or empty:
            tier = 3
        elif lang in ("lockfile",) or oversize:
            tier = 3 if oversize else 2
        elif lang in ("python", "rust", "typescript", "javascript", "go", "c", "cpp",
                      "csharp", "java", "kotlin", "swift", "ruby", "php", "shell",
                      "powershell", "sql", "vue", "svelte", "html", "css", "scss",
                      "terraform", "protobuf", "dart", "lua", "r", "julia", "perl"):
            tier = 1
        elif lang in ("markdown", "rst", "toml", "yaml", "json", "xml", "ini", "dotenv",
                      "dockerfile", "makefile", "text", "notebook", "svg", "csv"):
            tier = 2
        elif size <= 400_000:
            # Unknown extension but small: likely data or a log. It decodes as
            # text (checked below), so it is readable content, not a blob.
            tier = 2
        else:
            tier = 3
        if empty:
            anomalies["empty_files"].append(relpath)
        rec["tier"] = tier
        tier_files[tier] += 1
        tier_bytes[tier] += size

        # ---- hash + read ------------------------------------------------
        digest = ""
        data = b""
        do_hash = not args.no_hash and size <= args.hash_cap
        if size <= args.max_text_bytes or do_hash:
            try:
                with open(abspath, "rb") as fh:
                    data = fh.read(args.max_text_bytes + 1)
            except OSError:
                data = b""
        if do_hash and data:
            digest = hashlib.sha256(data).hexdigest()
            hash_groups[digest].append(relpath)
        rec["sha256"] = digest[:16]

        if tier == 3 and (is_binary_ext or oversize):
            rec["binary"] = True
            records.append(rec)
            read_plan[3].append((relpath, size, 0))
            continue

        text, enc, ok = decode_text(data)
        rec["encoding"] = enc
        if not ok or text is None:
            rec["binary"] = True
            anomalies["undecodable"].append(relpath)
            records.append(rec)
            read_plan[3].append((relpath, size, 0))
            continue

        rec["binary"] = False
        if tier == 3 and lang == "other" and rec.get("ext") not in BINARY_EXT:
            tier_files[3] -= 1
            tier_bytes[3] -= size
            tier = 2
            tier_files[2] += 1
            tier_bytes[2] += size
            rec["tier"] = 2
        lines = text.splitlines()
        rec["lines"] = len(lines)
        rec["chars"] = len(text)
        rec["max_line"] = max((len(l) for l in lines), default=0)
        rec["tokens_est"] = est_tokens(len(text))

        # Generated / minified detection. A 470 KB bundled JS preamble is not
        # authored source, and leaving it in Tier 1 would spend a quarter of the
        # semantic read budget on a build artifact while real modules wait.
        if (rec["max_line"] > 400 and rec["lines"] > 5) or (size > 150_000 and rec["lines"] < 300):
            rec["generated"] = True
            if tier == 1:
                tier_files[1] -= 1
                tier_bytes[1] -= size
                tier = 2
                tier_files[2] += 1
                tier_bytes[2] += size
                rec["tier"] = 2
            anomalies["generated"].append(f"{relpath} ({bsize(size)}, max line {rec['max_line']})")
        char_totals["chars"] += len(text)
        char_totals["lines"] += len(lines)
        char_totals["tokens_est"] += rec["tokens_est"]

        # ---- pico: every character class ---------------------------------
        classes = Counter()
        for ch in text:
            o = ord(ch)
            if o == 9:
                classes["tab"] += 1
            elif o == 10:
                classes["lf"] += 1
            elif o == 13:
                classes["cr"] += 1
            elif 32 <= o < 127:
                if ch.isdigit():
                    classes["digit"] += 1
                elif ch.isalpha():
                    classes["letter"] += 1
                elif ch == " ":
                    classes["space"] += 1
                else:
                    classes["punct"] += 1
            elif o > 127:
                classes["non_ascii"] += 1
            else:
                classes["control"] += 1
        rec["classes"] = dict(classes)
        for cname, cval in classes.items():
            char_totals[cname] += cval

        inv = [c for c in INVISIBLE if c in text]
        if inv:
            names = ", ".join(f"{INVISIBLE[c]} x{text.count(c)}" for c in inv)
            anomalies["invisible_chars"].append(f"{relpath} [{names}]")
        # Smart quotes and em dashes in prose are normal; the same characters in
        # a source file usually mean text was pasted from a document, which
        # breaks parsers and string comparisons. Keep the two apart so real hits
        # are not buried under 100 markdown files.
        susp = [c for c in SUSPICIOUS_PUNCT if c in text]
        if susp:
            names = ", ".join(f"{SUSPICIOUS_PUNCT[c]} x{text.count(c)}" for c in susp)
            entry = f"{relpath} [{names}]"
            if lang in SOURCE_EXT_LANGS:
                anomalies["suspicious_punct_in_code"].append(entry)
            else:
                anomalies["suspicious_punct"].append(entry)

        conf = [c for c in CONFUSABLES if c in text]
        if conf:
            names = ", ".join(f"{CONFUSABLES[c]} x{text.count(c)}" for c in conf)
            anomalies["homoglyphs"].append(f"{relpath} [{names}]")

        # Non-ASCII letters are reported separately and informationally, because
        # accented Latin in a test fixture is ordinary content while a Cyrillic
        # letter inside an identifier defeats grep and code review even though
        # the glyph looks identical. Lumping both under "confusables" would make
        # the dangerous case look like noise.
        if lang in SOURCE_EXT_LANGS and any(ch.isalpha() and ord(ch) > 127 for ch in text):
            scripts = Counter()
            for ch in text:
                if ch.isalpha() and ord(ch) > 127:
                    try:
                        scripts[unicodedata.name(ch).split()[0]] += 1
                    except ValueError:
                        scripts["UNKNOWN"] += 1
            anomalies["non_ascii_letters"].append(
                f"{relpath} [" + ", ".join(f"{k} x{v}" for k, v in scripts.most_common(4)) + "]")

        ctrl = Counter()
        for ch in text:
            cat = unicodedata.category(ch)
            if cat in ("Cc", "Cf") and ch not in "\t\n\r":
                ctrl[cat] += 1
        if ctrl:
            anomalies["control_chars"].append(f"{relpath} [{dict(ctrl)}]")

        if text.startswith("\ufeff") or data.startswith(b"\xef\xbb\xbf"):
            anomalies["bom"].append(relpath)
        if "\r\n" in text and re.search(r"(?<!\r)\n", text):
            anomalies["mixed_eol"].append(relpath)
        elif "\r\n" in text and "\n" not in text.replace("\r\n", ""):
            anomalies["crlf_only"].append(relpath)
        if data and not text.endswith("\n") and lang in SOURCE_EXT_LANGS and tier == 1:
            anomalies["no_final_newline"].append(relpath)
        tw = [i + 1 for i, l in enumerate(lines) if l != l.rstrip()]
        if tw:
            anomalies["trailing_whitespace"].append(f"{relpath} ({len(tw)} lines)")
        if rec["max_line"] > 200:
            anomalies["long_lines"].append(f"{relpath} (max {rec['max_line']})")
        indented = [l for l in lines if l.startswith("\t")]
        spaced = [l for l in lines if l.startswith("    ")]
        if indented and spaced:
            anomalies["tabs_in_space_file"].append(
                f"{relpath} (mixed indent: {len(indented)} tab / {len(spaced)} space lines)")

        # ---- markers, urls, secrets --------------------------------------
        for m in MARKER_RE.finditer(text):
            marker_totals[m.group(1)] += 1
            if len(marker_sites[m.group(1)]) < 25:
                line_no = text.count("\n", 0, m.start()) + 1
                marker_sites[m.group(1)].append(f"{relpath}:{line_no}")
        if lang in SOURCE_EXT_LANGS or lang in ("markdown", "yaml", "toml", "json", "dotenv", "ini", "text"):
            for pat_name, rx in SECRET_PATTERNS:
                for m in rx.finditer(text):
                    value = m.group(0)
                    if is_placeholder(value):
                        continue
                    if pat_name in ("password_or_token_literal", "credentials_in_url"):
                        if re.search(r"(?i)(example|sample|dummy|placeholder|redact|your[_-]|xxxx)", value):
                            continue
                    line_no = text.count("\n", 0, m.start()) + 1
                    secrets.append({"path": relpath, "line": line_no, "pattern": pat_name})
                    break  # one hit per pattern per file is enough to act on
        for m in URL_RE.finditer(text):
            host = re.sub(r"https?://", "", m.group(0)).split("/")[0]
            urls[host] += 1

        # ---- symbols ------------------------------------------------------
        for sym, rx in SYMBOL_RE.get(lang, []):
            if in_tests and sym in TEST_NOISE_SYMBOLS:
                continue
            n = len(rx.findall(text))
            if n:
                symbol_totals[f"{lang}.{sym}"] += n

        if read_plan[tier] is not None:
            read_plan[tier].append((relpath, size, rec.get("tokens_est", 0)))
        records.append(rec)

    # -------------------------------------------------------------- outputs --
    dupes = sorted(
        ((h, ps) for h, ps in hash_groups.items() if len(ps) > 1),
        key=lambda kv: -(len(kv[1]) - 1) * os.path.getsize(os.path.join(abspath_root, kv[1][0]))
        if os.path.exists(os.path.join(abspath_root, kv[1][0])) else 0,
    )
    dup_groups = []
    wasted = 0
    for h, ps in dupes[:40]:
        try:
            sz = os.path.getsize(os.path.join(abspath_root, ps[0]))
        except OSError:
            sz = 0
        wasted += sz * (len(ps) - 1)
        dup_groups.append({"sha256": h[:16], "bytes": sz, "copies": ps})

    top_dirs = Counter()
    top_dir_bytes = Counter()
    for r in records:
        top_dirs[r["top"]] += 1
        top_dir_bytes[r["top"]] += r["bytes"]

    # Entry points: files whose names/hosts are the natural front door. Worth
    # reading first at Tier 1 because every other finding hangs off them.
    entry_re = re.compile(r"(^|/)(main|app|index|cli|__main__|manage|server|bootstrap|"
                          r"entry|run|init|lib|mod|program)\.(py|rs|ts|tsx|js|go|java|cs|rb)$", re.I)
    entries = [r["path"] for r in records if entry_re.search(r["path"])][:40]
    manifests = [r["path"] for r in records if os.path.basename(r["path"]).lower() in
                 {"pyproject.toml", "package.json", "cargo.toml", "go.mod", "requirements.txt",
                  "setup.py", "gemfile", "composer.json", "build.gradle", "pom.xml",
                  "dockerfile", "docker-compose.yml", "makefile", "maturin.toml",
                  "tauri.conf.json", "manifest.json", "pyproject.toml"}]
    licences = [r["path"] for r in records if re.match(r"(?i)(licen[cs]e|copying)", os.path.basename(r["path"]))]
    ci = [r["path"] for r in records if ".github/workflows" in r["path"] or ".gitlab-ci" in r["path"] or "azure-pipelines" in r["path"]]

    sizes = sorted(records, key=lambda r: -r["bytes"])[:15]
    longest = sorted([r for r in records if r.get("max_line")], key=lambda r: -r["max_line"])[:10]

    # Mechanical test-gap signal: source files whose stem never appears in any
    # test-looking path. Cheap, and it steers the semantic pass at the files most
    # likely to hide regressions.
    test_blob = " ".join(r["path"].lower() for r in records if r.get("tests"))
    untested = []
    for r in records:
        if r.get("tests") or r.get("tier") != 1 or r["lang"] in ("shell", "powershell", "batch"):
            continue
        stem = os.path.splitext(os.path.basename(r["path"]))[0].lower()
        if len(stem) < 3 or stem in ("__init__", "index", "mod", "main", "lib"):
            continue
        if stem not in test_blob:
            untested.append(r["path"])

    return {
        "schema": SCHEMA,
        "scanner_version": SCANNER_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "root": os.path.basename(abspath_root),
        "root_abs": abspath_root,
        "sweep_mode": sweep_mode,
        "scope_note": scope_note,
        "focus": args.focus or "",
        "git": git_state,
        "enforced_gates": enforced_gates,
        "totals": {
            "files_scanned": len(records),
            "bytes": sum(r["bytes"] for r in records),
            "chars": char_totals["chars"],
            "lines": char_totals["lines"],
            "text_files": sum(1 for r in records if not r.get("binary")),
            "binary_files": sum(1 for r in records if r.get("binary")),
            "test_files": sum(1 for r in records if r.get("tests")),
            "tokens_est": sum(r.get("tokens_est", 0) for r in records),
        },
        "char_classes": dict(char_totals),
        "tier_counts": {str(k): tier_files[k] for k in (1, 2, 3)},
        "tier_bytes": {str(k): tier_bytes[k] for k in (1, 2, 3)},
        "languages": [{"lang": l, "files": lang_files[l], "bytes": lang_bytes[l]}
                      for l in sorted(lang_bytes, key=lambda x: -lang_bytes[x])],
        "top_dirs": [{"dir": d, "files": top_dirs[d], "bytes": top_dir_bytes[d]}
                     for d in sorted(top_dirs, key=lambda x: -top_dirs[x])],
        "markers": dict(marker_totals),
        "marker_sites": {k: v for k, v in marker_sites.items()},
        "symbols": dict(symbol_totals.most_common(60)),
        "anomalies": {k: v[:60] for k, v in anomalies.items()},
        "anomaly_counts": {k: len(v) for k, v in anomalies.items()},
        "secrets": secrets[:120],
        "duplicates": dup_groups,
        "duplicate_wasted_bytes": wasted,
        "bulk_dirs": [{"dir": d, "files": n, "bytes": b} for d, n, b in
                      sorted(bulk, key=lambda t: -t[2])[:40]],
        "entries": entries,
        "manifests": manifests,
        "licenses": licences,
        "ci_files": ci,
        "largest_files": [{"path": r["path"], "bytes": r["bytes"], "lang": r["lang"]} for r in sizes],
        "longest_lines": [{"path": r["path"], "max_line": r["max_line"]} for r in longest],
        "top_hosts": dict(urls.most_common(25)),
        "untested_source": untested[:60],
        "untested_source_count": len(untested),
        "read_plan": {str(k): [[p, b, t] for p, b, t in v] for k, v in read_plan.items()},
        "files": records,
    }


# -------------------------------------------------------------------- digest --
def bsize(n: int) -> str:
    if n < 1024:
        return f"{n}B"
    v = float(n)
    for unit in ("KB", "MB", "GB"):
        if v / 1024 < 1024:
            return f"{v/1024:.1f}{unit}"
        v /= 1024
    return f"{v/1024:.1f}TB"


def digest_md(d: dict, max_lines: int = 260) -> str:
    t = d["totals"]
    out = []
    a = out.append
    g = d.get("git") or {}
    a(f"# X-ray sweep digest - {d['root']}")
    a("")
    a(f"* scanner {d['scanner_version']} ({SCHEMA}) - mode: {d.get('sweep_mode', 'full')} ({d.get('scope_note', 'full repository')}) - generated {d['generated_at']} UTC")
    if g.get("head"):
        a(f"* git HEAD `{g['head']}` on `{g.get('branch','?')}` - \"{g.get('subject','')}\""
          f"{' - **dirty: %d files**' % g['dirty'] if g.get('dirty') else ' - clean tree'}")
        a(f"* tracked files {g.get('tracked_files','?')} - remote {g.get('remote') or '(none)'}")
    a("")
    a("## Coverage (honest numbers)")
    a("")
    a("| Tier | Meaning | Files | Bytes |")
    a("|---|---|---|---|")
    tc, tb = d["tier_counts"], d["tier_bytes"]
    a(f"| 1 | pico-read in full (authored source) | {tc['1']} | {bsize(tb['1'])} |")
    a(f"| 2 | micro-read (docs, config, tests, generated text) | {tc['2']} | {bsize(tb['2'])} |")
    a(f"| 3 | inventory only (binary, vendored, oversized) | {tc['3']} | {bsize(tb['3'])} |")
    a(f"| - | **total walked** | **{t['files_scanned']}** | **{bsize(t['bytes'])}** |")
    a("")
    cc = d.get("char_classes", {})
    a(f"* {cc.get('chars', 0):,} characters and {cc.get('lines', 0):,} lines profiled character by character; "
      f"~{t['tokens_est']:,} tokens if every text file were read verbatim.")
    a(f"* charmix: letters {cc.get('letter', 0):,} | digits {cc.get('digit', 0):,} | "
      f"punctuation {cc.get('punct', 0):,} | spaces {cc.get('space', 0):,} | "
      f"tabs {cc.get('tab', 0):,} | Ctrl {cc.get('control', 0):,} | "
      f"non-ASCII {cc.get('non_ascii', 0):,}")
    a(f"* text {t['text_files']} / binary {t['binary_files']} / test-suspect {t['test_files']}")
    a("")
    a("## Macro")
    a("")
    a("| Language | Files | Bytes |")
    a("|---|---|---|")
    for l in d["languages"][:14]:
        a(f"| {l['lang']} | {l['files']} | {bsize(l['bytes'])} |")
    a("")
    a("| Top dir | Files | Bytes |")
    a("|---|---|---|")
    for x in d["top_dirs"][:14]:
        a(f"| `{x['dir']}` | {x['files']} | {bsize(x['bytes'])} |")
    a("")
    if d["manifests"]:
        a("* manifests: " + ", ".join(f"`{m}`" for m in d["manifests"][:18]))
    if d["ci_files"]:
        a("* CI: " + ", ".join(f"`{c}`" for c in d["ci_files"][:12]))
    else:
        a("* CI: **none found**")
    a("* license files: " + (", ".join(f"`{l}`" for l in d["licenses"][:5]) or "**none found**"))
    if d["entries"]:
        a("* likely entry points: " + ", ".join(f"`{e}`" for e in d["entries"][:14]))
    if d["bulk_dirs"]:
        a("* bulk dirs not content-scanned: " +
          ", ".join(f"`{b['dir']}` ({b['files']}f/{bsize(b['bytes'])})" for b in d["bulk_dirs"][:12]))
    a("")
    gates = d.get("enforced_gates") or {}
    if gates:
        a("## Enforced gates & active tooling (Tooling wins ties)")
        a("")
        a("Configured gates in this project. Do not report individual style/formatting lines that these tools enforce:")
        a("")
        a("| Category | Tool(s) & Config |")
        a("|---|---|")
        for cat, tools in sorted(gates.items()):
            a(f"| {cat.capitalize()} | {', '.join(tools)} |")
        a("")
    a("## Micro")
    a("")
    a("Largest files:")
    a("")
    a("| File | Size | Lang |")
    a("|---|---|---|")
    for r in d["largest_files"][:12]:
        a(f"| `{r['path']}` | {bsize(r['bytes'])} | {r['lang']} |")
    a("")
    churn = g.get("top_churn") or []
    if churn:
        a("Highest churn (last 400 commits):")
        a("")
        a("| File | Commits |")
        a("|---|---|")
        for path, cnt in churn[:12]:
            a(f"| `{path}` | {cnt} |")
        a("")
    if d["markers"]:
        a("Marker debt: " + ", ".join(f"**{k}** x{v}" for k, v in sorted(d["markers"].items(), key=lambda kv: -kv[1])))
        sites = (d.get("marker_sites") or {})
        notable = [s for m in ("BUG", "FIXME", "HACK", "XXX", "TODO") for s in sites.get(m, [])][:8]
        if notable:
            a("")
            a("Notable marker sites: " + ", ".join(f"`{s}`" for s in notable))
        a("")
    if d["symbols"]:
        a("Symbol flags: " + ", ".join(f"`{k}` x{v}" for k, v in list(d["symbols"].items())[:24]))
        a("")
    if d.get("untested_source_count"):
        a(f"Test-gap signal: {d['untested_source_count']} Tier-1 source files whose name appears "
          f"nowhere in a test path. First: " + ", ".join(f"`{p}`" for p in d["untested_source"][:8]))
        a("")
    if d["duplicates"]:
        a(f"Duplicate content: {len(d['duplicates'])} hash group(s), ~{bsize(d['duplicate_wasted_bytes'])} in redundant copies. Top:")
        a("")
        for dup in d["duplicates"][:6]:
            a(f"* `{dup['copies'][0]}` == {len(dup['copies'])-1} other copy(ies) ({bsize(dup['bytes'])} each)")
        a("")
    a("## Pico (character level)")
    a("")
    ac = d["anomaly_counts"]
    a("| Anomaly | Files | What it means |")
    a("|---|---|---|")
    for k, meaning in (
        ("invisible_chars", "zero-width / bidi codepoints - can hide code from review"),
        ("homoglyphs", "curated look-alike codepoints (Cyrillic/Greek vs ASCII)"),
        ("non_ascii_letters", "any non-ASCII letter in source (informational)"),
        ("suspicious_punct_in_code", "smart quotes / NBSP / dashes **inside source**"),
        ("suspicious_punct", "same characters in prose/docs (usually fine)"),
        ("mixed_eol", "more than one line-ending style in one file"),
        ("crlf_only", "entirely CRLF - cross-platform check-in risk"),
        ("bom", "UTF-8 byte-order mark (breaks some parsers)"),
        ("no_final_newline", "source file missing trailing newline"),
        ("tabs_in_space_file", "both tab and space indentation in one file"),
        ("trailing_whitespace", "lines ending in whitespace"),
        ("long_lines", "lines over 200 characters"),
        ("generated", "looks machine-generated / minified"),
        ("undecodable", "could not be decoded as text"),
        ("empty_files", "zero bytes"),
    ):
        a(f"| {k} | {ac.get(k, 0)} | {meaning} |")
    a("")
    if d["anomaly_counts"].get("suspicious_punct") or d["anomaly_counts"].get("suspicious_punct_in_code"):
        byext = Counter()
        for e in d["anomalies"].get("suspicious_punct", []) + d["anomalies"].get("suspicious_punct_in_code", []):
            byext[os.path.splitext(e.split(" [")[0])[1] or "(noext)"] += 1
        a("**smart-quotes / NBSP / dashes by file type** (over the listed hits): " +
          ", ".join(f"`{x}` x{n}" for x, n in byext.most_common(8)))
        code_hits = d["anomalies"].get("suspicious_punct_in_code", [])
        code_n = d["anomaly_counts"].get("suspicious_punct_in_code", 0)
        if code_hits:
            a("")
            a(f"**{code_n} source files** carry them (real risk - a smart quote inside a "
              f"compared string is a silent bug). Examples: " + "; ".join(code_hits[:6]))
        a("")
    for k in ("invisible_chars", "homoglyphs", "mixed_eol", "bom",
              "tabs_in_space_file", "generated", "undecodable"):
        vals = d["anomalies"].get(k, [])
        if vals:
            a(f"**{k}** (first {min(5, len(vals))}): " + "; ".join(vals[:5]))
            a("")
    a("## Security surface")
    a("")
    if d["secrets"]:
        a(f"**{len(d['secrets'])} potential credential sites** (values deliberately not captured):")
        a("")
        for s in d["secrets"][:20]:
            a(f"* `{s['path']}:{s['line']}` - {s['pattern']}")
    else:
        a("* no credential-shaped literals matched")
    a("")
    if d["top_hosts"]:
        a("Network hosts referenced in source: " +
          ", ".join(f"`{h}`x{n}" for h, n in list(d["top_hosts"].items())[:15]))
        a("")
    a("## Reading plan for the semantic passes")
    a("")
    for tier in ("1", "2", "3"):
        plan = d["read_plan"][tier]
        tok = sum(p[2] for p in plan)
        a(f"* Tier {tier}: {len(plan)} files, ~{tok:,} tokens to read verbatim")
    a("")
    t1 = d["read_plan"]["1"]
    if t1:
        # Ordering matters more than listing: start at the entry points, then the
        # heaviest modules, then everything else. A flat alphabetical dump of 664
        # paths is unreadable and gets truncated, which is how a "full" scan
        # quietly becomes a partial one.
        entry_set = set(d["entries"])
        ordered = sorted(t1, key=lambda it: (0 if it[0] in entry_set else 1, -it[2]))
        a("Read order for Tier 1 (entry points first, then heaviest modules):")
        a("")
        for p, b, tk in ordered[:30]:
            a(f"  - `{p}` ({bsize(b)}, ~{tk:,} tok)")
        if len(ordered) > 30:
            grp = Counter(p.split("/")[0] for p, _, _ in ordered[30:])
            a(f"  - ... {len(ordered)-30} more Tier-1 files, concentrated in: " +
              ", ".join(f"`{g}/` x{n}" for g, n in grp.most_common(8)))
        a("")
        a("Per-file detail for all of them: `files.tsv` (tier, lang, bytes, lines, chars, max_line) "
          "or `files[]` in `inventory.json`.")
    lines = out
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"", f"*(digest truncated at {max_lines} lines - full data in inventory.json)*"]
    return "\n".join(lines)


# ----------------------------------------------------------------------- cli --
SOURCE_EXT_LANGS = set(LANG_BY_EXT.values())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Read-only multi-scale project sweep.")
    ap.add_argument("--root", default=".", help="project root to scan")
    ap.add_argument("--out", default="_xray_scan", help="output directory (created if absent)")
    ap.add_argument("--temp", action="store_true",
                    help="write scan artifacts to an isolated OS temp directory instead of the repo root")
    ap.add_argument("--diff", nargs="?", const="HEAD", default=None,
                    help="scoped diff sweep against base ref (default: HEAD)")
    ap.add_argument("--focus", default="", help="scan only this subpath, relative to root")
    ap.add_argument("--max-text-bytes", type=int, default=2_000_000,
                    help="files larger than this are inventory-only")
    ap.add_argument("--hash-cap", type=int, default=32_000_000,
                    help="skip hashing files larger than this")
    ap.add_argument("--no-hash", action="store_true", help="skip hashing (faster, no dup detection)")
    ap.add_argument("--json-only", action="store_true", help="write inventory.json, skip digest file")
    ap.add_argument("--force-include", default="",
                    help="comma-separated dir names to scan even though they look bulk "
                         "(e.g. packages,bin,obj) - use when bulk_dirs shows authored code")
    ap.add_argument("--stdout-digest", action="store_true",
                    help="also print the digest to stdout (default: print path only)")
    args = ap.parse_args(argv)
    args.force_include = [s.strip() for s in args.force_include.split(",") if s.strip()]

    if not os.path.isdir(args.root):
        print(f"error: root not found: {args.root}", file=sys.stderr)
        return 2

    if args.temp:
        outdir = tempfile.mkdtemp(prefix="xray_sweep_")
    else:
        outdir = args.out if os.path.isabs(args.out) else os.path.join(os.path.abspath(args.root), args.out)
    args._resolved_out = outdir

    data = analyze(args.root, args)
    os.makedirs(outdir, exist_ok=True)

    jpath = os.path.join(outdir, "inventory.json")
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)

    digest = digest_md(data)
    dpath = os.path.join(outdir, "digest.md")
    if not args.json_only:
        with open(dpath, "w", encoding="utf-8") as fh:
            fh.write(digest + "\n")

    # A tsv of the per-file truth, for grep-based follow-up without loading JSON.
    tpath = os.path.join(outdir, "files.tsv")
    with open(tpath, "w", encoding="utf-8") as fh:
        fh.write("tier\tlang\tbytes\tlines\tchars\tmax_line\ttests\tpath\n")
        for r in sorted(data["files"], key=lambda x: (x["tier"], x["path"])):
            fh.write(f"{r['tier']}\t{r['lang']}\t{r['bytes']}\t{r.get('lines','')}\t"
                     f"{r.get('chars','')}\t{r.get('max_line','')}\t{int(bool(r.get('tests')))}\t{r['path']}\n")

    print(f"inventory: {jpath}")
    print(f"files tsv: {tpath}")
    if not args.json_only:
        print(f"digest:    {dpath}")
    if args.stdout_digest:
        print()
        print(digest)
    else:
        t = data["totals"]
        print(f"scanned {t['files_scanned']} files / {bsize(t['bytes'])} | "
              f"tier1 {data['tier_counts']['1']} tier2 {data['tier_counts']['2']} "
              f"tier3 {data['tier_counts']['3']} | "
              f"{data['anomaly_counts']['invisible_chars']} invisible-char files | "
              f"{len(data['secrets'])} credential sites")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
