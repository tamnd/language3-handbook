#!/usr/bin/env python3
"""Check the text rules on the Markdown and YAML files, and on the strings of the editions: no em dash, no en dash, and one paragraph on one line.

usage: python scripts/style.py [PATH ...]
"""

import pathlib
import re
import subprocess
import sys

DASH = re.compile("[\u2013\u2014]")
NOT_PLAIN = re.compile(r"^(\s*([-*+>|#<]|\d+[.)])|\s{4,}|\s*$|\s*\[[^]]+\]:|---)")


def faults(path):
    """The faults of one file as (line, message)."""
    fence, before, block = False, False, False
    lines = path.read_text(encoding="utf-8").splitlines()
    head = lines.index("---", 1) + 1 if path.suffix == ".md" and lines[:1] == ["---"] and "---" in lines[1:] else 0
    for i, line in enumerate(lines, 1):
        if DASH.search(line):
            yield i, "an em dash or an en dash; use a colon, a comma or two sentences"
        if path.suffix != ".md" or i <= head:      # the head of a lesson is YAML
            continue
        if line.lstrip().startswith("```"):
            fence, before = not fence, False
            continue
        if line.startswith(":::"):      # each line of a block in a lesson is one item
            block, before = line.strip() != ":::", False
            continue
        plain = not fence and not block and not NOT_PLAIN.match(line)
        if plain and before:
            yield i, "a line break in a paragraph; write one paragraph on one line"
        before = plain


def files(args):
    if args:
        return [pathlib.Path(a) for a in args]
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "*.md", "*.yaml", "*.yml", "books/*.txt", "learners/*.txt"], check=True, capture_output=True, text=True).stdout
    return [p for p in map(pathlib.Path, out.splitlines()) if p.exists()]


def main(args):
    count = 0
    for path in files(args):
        for line, message in faults(path):
            print(f"{path}:{line}: {message}")
            count += 1
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
