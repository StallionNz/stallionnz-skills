#!/usr/bin/env python3
"""Render the new pages through GitHub's own markdown API and check the HTML."""

import glob
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "StallionNz/stallionnz-skills"
BASE = "https://github.com/%s/blob/main/" % REPO

TARGETS = ["AGENTS.md", "README.md"] + sorted(glob.glob("categories/*.md"))


def render(path):
    text = open(path, encoding="utf-8").read()
    payload = json.dumps({"text": text, "mode": "gfm", "context": REPO})
    out = subprocess.run(
        ["gh", "api", "--method", "POST", "markdown", "--input", "-"],
        input=payload,
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        raise SystemExit("render failed for %s: %s" % (path, out.stderr.strip()))
    return text, out.stdout


def check(path, text, html):
    problems = []
    rel = os.path.relpath(path, ROOT)

    # 1. every table row in the source must produce one <tr> with the same cell count
    src_rows = [
        line
        for line in text.splitlines()
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line)
    ]
    html_rows = re.findall(r"<tr>(.*?)</tr>", html, re.S)
    if len(src_rows) != len(html_rows):
        problems.append("%d source rows -> %d html rows" % (len(src_rows), len(html_rows)))
    for line, row in zip(src_rows, html_rows):
        cells = len(re.findall(r"<t[hd][ >]", row))
        expected = len(re.split(r"(?<!\\)\|", line.strip())) - 2
        if cells != expected:
            problems.append("row %r -> %d cells, expected %d" % (line[:60], cells, expected))

    # 2. no raw pipe leaking into a rendered cell, no doubled table
    for cell in re.findall(r"<td[^>]*>(.*?)</td>", html, re.S):
        if " | " in cell:
            problems.append("pipe inside a cell: %r" % cell[:80])

    # 3. every link resolves to a real file. The markdown API leaves relative
    # hrefs alone (the web UI resolves them), so resolve them here the way the
    # repo view would: relative to the page that contains them.
    here = os.path.dirname(os.path.join(ROOT, rel))
    anchors = 0
    for href, label in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        if href.startswith("#"):
            anchors += 1
            continue
        if href.startswith(("http://", "https://", "mailto:")):
            if href.startswith(BASE):
                target = os.path.join(ROOT, href[len(BASE):].replace("%20", " "))
            else:
                continue
        else:
            target = os.path.normpath(os.path.join(here, href))
        if not os.path.exists(target):
            problems.append("dead link: %s (%s)" % (href, label[:40]))
    if not anchors and "](#" in text:
        problems.append("in-page anchors were not rendered")

    # 4. code that must stay code, not become HTML
    for snippet in ("<name>", "<skill-name>"):
        escaped = snippet.replace("<", "&lt;").replace(">", "&gt;")
        if snippet in text and escaped not in html:
            problems.append("swallowed by html: %s" % snippet)

    # 5. headings survive (ignore lines inside fences: bash comments are not headings)
    prose = re.sub(r"(?ms)^```.*?^```", "", text)
    src_heads = len(re.findall(r"^#{1,2} ", prose, re.M))
    html_heads = len(re.findall(r"<h[12][ >]", html))
    if src_heads != html_heads:
        problems.append("%d source headings -> %d html" % (src_heads, html_heads))

    # 6. fences become code blocks, not raw pipes or tables
    src_fences = text.count("```") // 2
    html_fences = len(re.findall(r"<pre", html))
    if src_fences != html_fences:
        problems.append("%d source fences -> %d pre" % (src_fences, html_fences))

    return problems


total = 0
for path in TARGETS:
    text, html = render(path)
    problems = check(path, text, html)
    total += len(problems)
    status = "ok  " if not problems else "FAIL"
    print("%s %s (%d chars -> %d html)" % (status, path, len(text), len(html)))
    for problem in problems:
        print("     " + problem)

print("problems:", total)
raise SystemExit(1 if total else 0)
