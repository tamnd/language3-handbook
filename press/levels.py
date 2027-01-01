"""Compare a book with its level: which points do the units cover, what is missing, and how many words and signs does the book have.

usage: python3 -m press.levels [BOOKFOLDER ...]

levels/README.md describes the level files and `covers` in the head of a unit. A name that is in no level file is a fault.
A point that no unit covers is a fault only when the book has all units of its level. The parts of a level, as b1-1 and b1-2, count as one book.
"""

import pathlib
import re
import sys

from . import lesson
from .book import Book
from .data import load
from .lesson import LessonError

FILES = pathlib.Path(__file__).parent.parent / "levels"
LEVEL = re.compile(r"([abc][12]|f[1-4])(-\d+)?")
HAN = re.compile(r"[\u3400-\u9fff]")


def plan(target):
    return load(FILES / f"{target}.yaml")["levels"]


def points(level):
    """All that a level holds, as {short name: text}: first what the learner can do, then the grammar."""
    return {k: v for part in (*level["can"].values(), level["points"]) for k, v in part.items()}


def size(levels, name):
    """What the books of one level bring. The numbers of the file count from zero, so the level before goes off."""
    names = list(levels)
    at = names.index(name)
    now, before = levels[name]["size"], levels[names[at - 1]]["size"] if at else {}
    return {f"{kind} to {use}": n - before.get(kind, {}).get(use, 0) for kind in ("words", "signs") for use, n in now.get(kind, {}).items()}


def level_of(book):
    """The level of a book: from the name of its folder, or from book.yaml."""
    m = LEVEL.fullmatch(book.folder.name) or LEVEL.fullmatch(str(book.level).lower())
    return m[1] if m else str(book.level).lower()


def parts(folder):
    """The folders that make one level together: b1-1 and b1-2, or the folder alone."""
    folder = pathlib.Path(folder)
    m = LEVEL.fullmatch(folder.name)
    return tuple(sorted(x.parent for x in folder.parent.glob(f"{m[1]}-*/book.yaml"))) if m and m[2] else (folder,)


def earlier(folder):
    """The books that the reader finished before this one: a1 before a2, and b1-1 before b1-2."""
    folder = pathlib.Path(folder)
    if not LEVEL.fullmatch(folder.name):
        return []
    return sorted(x.parent for x in folder.parent.glob("*/book.yaml") if LEVEL.fullmatch(x.parent.name) and x.parent.name < folder.name)


def later(folder):
    """The books that the reader starts after this one."""
    folder = pathlib.Path(folder)
    return sorted(x.parent for x in folder.parent.glob("*/book.yaml") if LEVEL.fullmatch(x.parent.name) and x.parent.name > folder.name) if LEVEL.fullmatch(folder.name) else []


def clean(word):
    return re.sub(r" \(.*\)$", "", lesson.plain(word)).strip().lower()


def found_in(books):
    """The words of the word lists, the words with a gloss or on a word page, the signs to write, and all signs, each as a set."""
    use = {clean(w[0]) for b in books for w in b.wordlist(more=False)}
    blocks = [x for b in books for u in b.lessons for x in u.blocks]
    glossed = {clean(word) for b in blocks if b.kind in ("talk", "story") for x in b.lines if " | " in x
               for word, _ in lesson.glosses(lesson.fields(x, 1)[-1]) if word}
    glossed |= {clean(w.word) for b in books for u in b.lessons if u.more for w in u.more.words}
    write = {c for b in blocks if b.kind in ("signs", "strokes") for x in b.lines if not x.startswith(("word: ", "hand: ")) for c in HAN.findall(lesson.plain(lesson.fields(x, 1)[0]))}
    return use, use | glossed, write, write | set(HAN.findall("".join(use | glossed)))


def counts(books, before=()):
    """How many words and signs the books bring. What a book before them already has does not count again. The words to know are a rough count."""
    new = (now - old for now, old in zip(found_in(books), found_in(before)))
    return dict(zip(("words to use", "words to know", "signs to write", "signs to read"), map(len, new)))


def compare(books, levels=None):
    """The faults and the lines of the report for the books that make one level together."""
    levels = levels or plan(books[0].target)
    name = level_of(books[0])
    if name not in levels:
        return [f"{books[0].folder}/book.yaml: the level {name} is not in levels/{books[0].target}.yaml"], []
    want, known = points(levels[name]), {k for x in levels.values() for k in points(x)}
    units = [u for b in books for u in b.lessons]
    faults, found, silent = [], {}, []
    for u in units:
        covers = u.head.get("covers") or []
        if not isinstance(covers, list):
            faults.append(f"{u.at(1)}: covers is a list, as [a1-greet, a1-name]")
            continue
        if not covers:
            silent.append(u.head["unit"])
        for k in covers:
            if k not in known:
                faults.append(f"{u.at(1)}: {k} is in no level of levels/{books[0].target}.yaml")
            found.setdefault(k, []).append(u.head["unit"])
    full = levels[name]["size"]["units"]
    missing = [k for k in want if k not in found]
    if len(units) >= full:
        faults += [f"{books[0].folder}: no unit covers {k}: {want[k]}" for k in missing]
    have = counts(books, [b for b in map(Book, earlier(books[0].folder)) if level_of(b) != name])
    lines = [f"{' and '.join(str(b.folder) for b in books)}: level {name}, {len(units)} of {full} units, {len(want) - len(missing)} of {len(want)} points, "
             + ", ".join(f"{have[k]} of {n} {k}" for k, n in size(levels, name).items())]
    more = [("covered", [f"{k} ({', '.join(map(str, found[k]))})" for k in want if k in found]), ("missing", missing),
            ("from another level", [k for k in found if k in known and k not in want]), ("units without covers", map(str, silent))]
    return faults, lines + [f"  {title}: {', '.join(x)}" for title, x in ((t, list(x)) for t, x in more) if x]


def main(folders):
    books = pathlib.Path("books")
    every = sorted(x.parent for x in books.glob("*/*/*/book.yaml"))
    count = 0
    for group in dict.fromkeys(parts(x) for x in folders or every):
        try:
            faults, lines = compare([Book(x) for x in group])
        except (LessonError, OSError, KeyError, ValueError) as e:
            faults, lines = [str(e) if isinstance(e, LessonError) else f"{group[0]}: {type(e).__name__} {e}"], []
        print(*(lines if folders else lines[:1]), *faults, sep="\n")      # all points only for the books that you name
        count += len(faults)
    print(f"levels: {count} faults")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
