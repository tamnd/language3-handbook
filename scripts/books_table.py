#!/usr/bin/env python3
"""Write the table of the course books in README.md. The table comes from the folder books/, so each new book gets its links.

usage: python3 scripts/books_table.py [--check]
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = "https://github.com/tamnd/language3-handbook/releases/latest/download/"
HEAD = "| Course | For English speakers | For Vietnamese speakers | For Chinese speakers |\n| --- | --- | --- | --- |\n"
LEARNERS = ("en", "vi", "zh")
# The order of the rows. A new language needs one entry here.
NAMES = {
    "vi": "Vietnamese",
    "en": "English",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
    "es": "Spanish",
    "pt": "Portuguese",
    "it": "Italian",
    "fr": "French",
    "de": "German",
    "hi": "Hindi",
    "km": "Khmer",
    "eo": "Esperanto",
    "la": "Latin",
    "sjn": "Sindarin",
}


def links(name, label):
    return f"{label}: [PDF]({LINK}{name}.pdf), [EPUB]({LINK}{name}.epub)"


def label(level):
    """The level as a reader knows it: b1-2 is B1, part 2."""
    name, _, part = level.partition("-")
    return name.upper() + (f", part {part}" if part else "")


def books(root):
    """The books of each pair as (target, learner): [level]."""
    out = {}
    for file in sorted((root / "books").glob("*/*/*/book.yaml")):
        target, learner, level = file.parts[-4:-1]
        out.setdefault((target, learner), []).append(level)
    return out


def table(root, readme):
    found = books(root)
    unknown = {t for t, _ in found} - set(NAMES)
    if unknown:
        raise SystemExit(f"books_table: give a name to {', '.join(sorted(unknown))} in scripts/books_table.py")
    # A pair with no folder keeps the link to the book of the first form.
    first = set(re.findall(r"/(\w+)-from-(\w+)\.pdf", readme)) - set(found)
    rows = []
    for target, name in NAMES.items():
        cells = []
        for learner in LEARNERS:
            pair = f"{target}-from-{learner}"
            cell = [links(f"{pair}-{level}", label(level)) for level in found.get((target, learner), [])]
            if (target, learner) in first:
                cell = [links(pair, "First form")]
            cells.append("<br>".join(cell))
        if any(cells):
            rows.append("| " + " | ".join([name, *cells]) + " |\n")
    return HEAD + "".join(rows)


def main():
    file = ROOT / "README.md"
    old = file.read_text(encoding="utf-8")
    place = re.compile(re.escape(HEAD.partition("\n")[0]) + r"\n(?:\|.*\n)*")
    if not place.search(old):
        raise SystemExit("books_table: README.md has no table of the course books")
    text = table(ROOT, old)
    new = place.sub(lambda _: text, old, count=1)
    if new == old:
        print("books_table: the table is right")
    elif "--check" in sys.argv[1:]:
        raise SystemExit("books_table: the table in README.md is old. Run python3 scripts/books_table.py")
    else:
        file.write_text(new, encoding="utf-8")
        print("books_table: wrote the table")


if __name__ == "__main__":
    main()
