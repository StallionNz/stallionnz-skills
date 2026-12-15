#!/usr/bin/env python3
"""Search the generated skill catalogue.

    python tools/search.py <query> [--category <substring>] [--trigger-only]

Matches name, purpose, description, trigger and category in catalog.json.
Run `python tools/build_index.py` first if catalog.json is missing or stale.
"""

from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog.json")


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print("usage: python tools/search.py <query> [--category <substring>] [--trigger-only]")
        return 0
    category = None
    trigger_only = "--trigger-only" in args
    terms = []
    i = 0
    while i < len(args):
        if args[i] == "--category" and i + 1 < len(args):
            category = args[i + 1].lower()
            i += 2
            continue
        if args[i] == "--trigger-only":
            i += 1
            continue
        terms.append(args[i].lower())
        i += 1
    query = " ".join(terms).strip()
    if not query:
        print("error: empty query")
        return 1
    if not os.path.isfile(CATALOG):
        print("error: catalog.json missing; run python tools/build_index.py")
        return 1
    try:
        catalog = json.load(open(CATALOG, encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("error: cannot read catalog.json: %s" % exc)
        return 1
    hits = []
    for skill in catalog.get("skills", []):
        haystack = " ".join(
            str(skill.get(k, ""))
            for k in (("name", "trigger") if trigger_only else ("name", "purpose", "description", "trigger", "category"))
        ).lower()
        if query in haystack and (category is None or category in skill.get("category_slug", "").lower()):
            hits.append(skill)
    if not hits:
        print("no matches for: " + query)
        return 1
    for skill in hits:
        print(
            "%s [%s] — %s"
            % (skill["name"], skill["category"], skill.get("purpose", ""))
        )
    print("\n%d match(es)" % len(hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
