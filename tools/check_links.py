#!/usr/bin/env python3
"""Check that relative Markdown links resolve inside the repository.

Code fences and inline code are ignored. External URLs are skipped.
    python tools/check_links.py
"""

from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def main():
    broken = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
        if os.path.relpath(base, ROOT).replace(os.sep, "/").startswith("templates"):
            continue
        for filename in files:
            if not filename.endswith(".md"):
                continue
            path = os.path.join(base, filename)
            text = strip_code(open(path, encoding="utf-8", errors="replace").read())
            for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
                target = match.group(1).split("#")[0].strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1]
                if target.startswith("data:"):
                    continue
                resolved = os.path.normpath(os.path.join(base, target))
                if not os.path.exists(resolved):
                    broken.append((os.path.relpath(path, ROOT), match.group(1)))
    for path, target in broken:
        print("broken: %s -> %s" % (path, target))
    if broken:
        print("%d broken link(s)" % len(broken))
        return 1
    print("all relative Markdown links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
