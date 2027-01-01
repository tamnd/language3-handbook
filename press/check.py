"""Check the lessons of the course books: the form of each block, the answers, and that all versions of a unit have the same dialogues and story.

usage: python3 -m press.check [FOLDER ...]

With folders, it checks only these books, and it compares their dialogues and stories with the other versions of the same book.
"""

import collections
import pathlib
import re
import sys

from . import method, more, strokes
from .book import Book
from .levels import earlier
from .lesson import FIRST_LEVELS, OPEN, SKILLS, LessonError, fields, inline, plain, song_parts, task_parts, write_parts
from .puzzle import square
from .script import TALL, faults as typing
from .tracks import lines_of, spoken

REAL = ("sign", "menu", "chat", "ticket", "note")
LINES = set("about base charts colour cover english learner level lines name narrator own_name people readings state subtitle target title".split())      # the lines of book.yaml
EVERY = ("talk", "words", "exercise", "story", "culture", "task", "can", "next", "write")


def loose_star(text):
    """Is there a `*` with no partner, so that the page prints it? A star with a space after it is a mark of its own: `* word` is a word that learners made."""
    def texts(parts):
        for kind, v in parts:
            if kind == "text":
                yield v
            elif kind in ("strong", "target", "em"):
                yield from texts(v)
    return any("*" in x for x in texts(inline(re.sub(r"(?<![^ (])\* ", "", text))))


def faults(book, lesson):
    """The faults of one lesson as (line, message)."""
    for name in ("unit", "title", "subtitle", "goals"):
        if not lesson.head.get(name):
            yield 1, f"the head has no {name}"
    if lesson.head.get("picture") or any(len(b.args) > 1 for b in lesson.steps()):
        yield 1, "the books have no photos; take the name of the picture away"
    if lesson.path.suffix == ".md" and lesson.path.exists():
        top = lesson.path.read_text(encoding="utf-8").split("\n---", 1)[0]
        for m in OPEN.finditer(top):
            yield top[:m.start(2)].count("\n") + 1, 'a title or a goal with a colon stands between two "'
    if lesson.path.stem != f"{lesson.head['unit']:02}":
        yield 1, "the name of the file is not the number of the unit"
    kinds = collections.Counter(b.kind for b in lesson.blocks)
    for kind in EVERY:
        if not kinds[kind]:
            yield 1, f"the unit has no block {kind}"
    start = "first" if lesson.head["unit"] == 1 else "recall"
    if kinds[start] != 1:
        yield 1, f"the unit starts with one block {start}"
    if start == "first" and kinds["recall"] > (book.level not in FIRST_LEVELS):
        yield 1, "unit 1 has a block recall only from level A2, and only one"
    if [b.args[0] for b in lesson.steps()] != list(SKILLS):
        yield 1, "a unit has the steps " + ", ".join(SKILLS) + " in this order"
    new = sum(1 for b in lesson.blocks if b.kind == "words" for x in b.lines if x.strip())
    most = {"B2": 20, "C1": 25}.get(book.level, 18)      # see the table in levels/README.md
    if not 8 <= new <= most:
        yield 1, f"{new} new words; a unit has 12 to {most}"
    if not 4 <= kinds["exercise"] <= 8:
        yield 1, f"{kinds['exercise']} exercises; a unit has five to seven"
    notes = {id(b) for b in lesson.blocks if b.kind == "real" and any(x.startswith("(* ") for x in b.lines)}      # a real text with a footnote of its own
    lines = [(b.line + i, y, b) for b in lesson.blocks for i, x in enumerate([" ".join([b.title, *b.args]), *b.lines]) for y in (x if isinstance(x, list) else [x])]
    for n, x in [(1, str(x)) for x in (lesson.head.get("title", ""), lesson.head.get("subtitle", ""), *(lesson.head.get("goals") or []))] + [(n, x) for n, x, b in lines if id(b) not in notes]:
        if loose_star(x):
            yield n, "a * has no partner, and the page prints it"
    if book.target in TALL:
        lines = [(1, str(lesson.head.get("title", "")))] + [(n, x) for n, x, _ in lines]
        yield from ((n, message) for n, x in lines for message in typing(x, book.target))
    for b in lesson.blocks:
        rows = [(b.line + i, x) for i, x in enumerate(b.lines, 1) if isinstance(x, str) and x.strip()]
        if b.kind in ("exercise", "try"):
            for n, x in rows:
                if re.match(r"(?:= )?(\d+)\. \1\. \S", x):
                    yield n, "the number stands two times; the book prints the number itself"
        if b.kind == "ol":
            for i, x in enumerate(b.lines, 1):
                if x.startswith(f"{i}. "):
                    yield b.line + i - 1, "the number stands two times; the book prints the number itself"
        if book.target == "ko":
            for n, x in rows:
                part = type(b)(**{**vars(b), "lines": [x]})
                if any(re.search("[a-zA-Z]", spoken(text, "ko")["text"]) for _, text, _ in lines_of(part, book)):
                    yield n, "the voice says this line, and it has Latin letters; write the word in Hangul"
        if b.kind == "talk":
            for n, x in rows:
                who, _, rest = x.partition(": ")
                parts = fields(rest, 3)
                if who not in book.people:
                    yield n, f"{who} is not in the people of book.yaml"
                if book.translated and not parts[1]:
                    yield n, "this line has no meaning"
                if not book.translated and re.search(r"\S = \S", parts[1]):
                    yield n, "a gloss is the third part: `person: line | | word = gloss`"
                if len(parts) > 3:
                    yield n, "this line has more than three parts"
        elif b.kind == "story":
            for n, x in rows:
                if not book.translated and len(fields(x, 1)) > 2:
                    yield n, "a line of a story has only its glosses after it: `line | word = gloss`"
        elif b.kind == "recall":
            if len(rows) != 4 or any(len(x.split(" | ")) != 2 for _, x in rows):
                yield b.line, "recall has four lines, each one with a situation and its answer"
        elif b.kind == "words":
            for n, x in rows:
                if len(fields(x, 1)) > 4 or not fields(x, 2)[1]:
                    yield n, "a word has a meaning, and at most an example and an icon after it"
        elif b.kind == "pattern":
            sizes = {len(x.split(" | ")) for _, x in rows[:2]}
            if len(rows) < 2 or len(sizes) != 1 or any(len(x.split(" | ")) > max(sizes) for _, x in rows):
                yield b.line, "each part of a pattern has one meaning, and no line has more parts than the first"
        elif b.kind == "mistake":
            if sorted(x.split(": ")[0] for _, x in rows) != ["no", "why", "yes"]:
                yield b.line, "a mistake has the lines no, yes and why"
        elif b.kind == "say":
            for n, x in rows[1:] if len(rows) > 1 else rows:
                if " | " not in x:
                    yield n, "this line is not a pair, `word | word`, so it goes into the text above; only the first line can be an instruction"
        elif b.kind == "tones":
            for n, x in rows:
                if not re.fullmatch(r"[1-5](\.\d)?( [1-5](\.\d)?)+", fields(x, 4)[3]):
                    yield n, "the heights of a tone are two or more numbers from 1 to 5"
        elif b.kind == "pitch":
            for n, x in rows:
                morae, heights = fields(x, 4)[2:4]
                if len(morae.split()) != len(heights) or set(heights) - set("HL"):
                    yield n, "each part of the word has one H or L"
        elif b.kind in ("try", "exercise"):
            _, items, answers, _, heard = task_parts(b.lines)
            if answers and len(answers) != len(items or heard):
                yield b.line, f"{len(items or heard)} items and {len(answers)} answers"
            if heard and items and len(heard) != len(items):
                yield b.line, f"{len(items)} items and {len(heard)} texts to listen to"
            if b.kind == "exercise" and not answers:
                yield b.line, "an exercise has answers"
            if b.kind == "exercise" and not b.title:
                yield b.line, "an exercise has a title"
        elif b.kind == "ladder":
            for n, x in rows:
                if len(x.split(" | ")) > 3:
                    yield n, "a line of a ladder has at most three parts, `word | meaning | note`; the book does not print more"
        elif b.kind == "real":
            if b.title not in REAL:
                yield b.line, "the kind is one of " + ", ".join(REAL)
            for n, x in rows:
                second = [y for y in fields(x, 1)[1:] if y and " = " not in y]
                if len(second) > 1:
                    yield n, "after the text comes one second part, and the meaning of a word as `word = meaning`"
                if b.title == "chat" and second not in ([], ["me"]):
                    yield n, "in a chat the second part is `me`, for a line of the reader"
        elif b.kind == "song":
            verses, by = song_parts(b.lines)
            count = sum(map(len, verses))
            if not b.title or not b.args:
                yield b.line, "a song has a title and its translation"
            if not 2 <= count <= 16:
                yield b.line, f"{count} lines; a song has 2 to 16"
            if not by:
                yield b.line, "a song has a line by: with the maker and the licence, or the words public domain"
            for n, x in rows:
                if not x.startswith("by: ") and (len(x.split(" | ")) != 2 or not all(fields(x, 2))):
                    yield n, "a line of a song has its translation after it"
        elif b.kind == "write" and not write_parts(b.lines)[2]:
            yield b.line, "a text to write has an example for the key"
        elif b.kind == "role" and sum(not x.startswith("- ") for _, x in rows) != 2:
            yield b.line, "a role play has two cards"
        elif b.kind == "strokes":
            for message in strokes.faults(b.lines, book.target):
                yield b.line, message
        elif b.kind == "puzzle":
            try:
                square([plain(x.split(" | ")[0]) for _, x in rows if " | " in x])
            except ValueError as e:
                yield b.line, str(e)


def width(text):
    """The width of a text in letters. A sign of Chinese, Japanese or Korean is as wide as two."""
    return sum(2 if ord(c) > 0x2e7f else 1 for c in plain(text))


def length(page):
    """About how high a word page is, in mm."""
    def rows(text, most):
        return -(-width(text) // most)
    words = sum(2 + 4.2 * max(1, rows(f"{w.reading} {w.gloss}", 34) + rows(w.phrase, 37)) for w in page.words)
    heads = sum(13 + 5 * sum(rows(x, 50) for _, x in g.phrases) for g in page.groups)
    return 32 + (words + heads) / 2 + 6.5 * sum(rows(x, 46) for _, x, _ in page.items) / 2


PAGE = 250      # mm of a page for the words


def head_word(word, target):
    """The word as we compare it: without its article, and for English without `to`."""
    return re.sub(rf"^(?:{'|'.join(sorted(method.ARTICLES.get(target, {'-'}) | ({'to'} if target == 'en' else set())))}) (?=\S)", "", method.clean(word))


def taught(books):
    """The words of the lists and of the word pages as {word: its first place}."""
    out = {}
    for b in books:
        for x in b.lessons:
            where = f"unit {x.head['unit']} of {b.folder.name}"
            for w in [*(w[0] for w in method.words(b, x)), *(w.word for w in (x.more.words if x.more else ()))]:
                out.setdefault(head_word(w, b.target), where)
    return out


def page_faults(book, before=()):
    """The faults of the word pages of a book as (place, message). `before` has the books that the reader finished."""
    if not any(x.more for x in book.lessons):
        return
    old, here = taught(before), {}
    for x in book.lessons:
        for w in method.words(book, x):
            here.setdefault(head_word(w[0], book.target), f"unit {x.head['unit']} of {book.folder.name}")
    for x in book.lessons:
        p = x.more
        if not p:
            continue
        own = more.files(book.folder, book.learner, x.head["unit"])[1]
        for name, gloss, line in [(p.title, p.gloss, 1), *((g.title, g.gloss, g.line) for g in p.groups), *((w.word, w.gloss, w.line) for w in p.words)]:
            if not gloss:
                yield f"{p.path}:{line}", f"{name} has no meaning in {own}"
        names = {p.title, *(g.title for g in p.groups), *(w.word for w in p.words)}
        for name, (line, _) in more.glosses(own).items():
            if name not in names:
                yield f"{own}:{line}", f"{name} is not on the page {p.path}"
        for g in p.groups:
            for w in g.words:
                key, find = head_word(w.word, book.target), method.finder(w.word, book.target)
                if where := old.get(key) or here.get(key):
                    yield f"{p.path}:{w.line}", f"{where} teaches {w.word}; take another word"
                here.setdefault(key, f"the word page of unit {x.head['unit']}")
                if not any("*" in y or find.search(plain(y)) for y in ([w.phrase] if w.phrase else [y for _, y in g.phrases])):
                    yield f"{p.path}:{w.line}", f"no phrase has a form of {w.word}; put stars around a form that is very different"
        if length(p) > PAGE:
            yield f"{p.path}:1", f"{len(p.words)} words with their phrases are more than one page"


def main(folders):
    count, sound, missing = 0, {}, set()
    every = folders or sorted(x.parent for x in pathlib.Path("books").glob("*/*/*/book.yaml"))
    others = {x.parent for f in folders for x in f.parent.parent.glob(f"*/{f.name}/book.yaml")} - set(folders)
    for folder in sorted({*every, *others}):
        try:
            book = Book(folder)
        except (LessonError, KeyError, ValueError) as e:
            if folder not in others:
                print(e if isinstance(e, LessonError) else f"{folder}: {type(e).__name__} {e}")
                count += 1
            continue
        for place, message in page_faults(book, map(Book, earlier(folder))) if folder not in others else ():
            print(f"{place}: {message}")
            count += 1
        pages, own = ({y.stem for y in x.glob("[0-9][0-9].txt")} for x in more.files(folder, book.learner))
        if folder not in others and pages - own:
            print(f"check: {folder} has no word page for the units {', '.join(sorted(pages - own))}: their meanings are not in {more.files(folder, book.learner)[1]} yet")
        for x in sorted(own - pages) if folder not in others else ():
            print(f"{more.files(folder, book.learner)[1] / x}.txt: there is no word page {x}")
            count += 1
        for name in sorted(set(book.head) - LINES) if folder not in others else ():
            print(f"{folder}/book.yaml: no program reads the line `{name}`")
            count += 1
        for lesson in book.lessons:
            for line, message in faults(book, lesson) if folder not in others else ():
                print(f"{lesson.at(line)}: {message}")
                count += 1
            if lesson.strings and folder not in others:
                lost = [f"{lesson.path}:1: no string for `{key}`, see {place}" for place, key in lesson.strings.missing]
                old = [f"{lesson.path}:{line}: {text}" for line, text in lesson.strings.stale]
                print(*lost, *old, sep="\n", end="\n" if lost or old else "")
                count += len(lost) + len(old)
            unit = lesson.head["unit"]
            said = [(t["kind"], x["speaker"], x["text"]) for t in book.tracks.values() if t["id"].startswith(f"{unit:02}-") and t["kind"] in ("talk", "story", "song") for x in t["lines"]]
            other, first = sound.setdefault((book.target, folder.name, unit), (lesson.path, said))
            if first != said and not {folder, other.parent} <= others:
                a, b = next(((a, b) for a, b in zip(first, said) if a != b), (f"{len(first)} lines", f"{len(said)} lines"))
                print(f"{lesson.path}: the voice says {b}, and in {other} it says {a}")
                count += 1
            if folder in others:
                continue
            names = [book.word(x)[4] for b in lesson.blocks if b.kind == "words" for x in b.lines if x.strip()]
            names += [f"face-{x.partition(': ')[0]}" for b in lesson.blocks if b.kind == "talk" for x in b.lines if x.strip()]
            missing |= {f"{book.target}/{n}" for n in names if n and not book.record(n)}
    if missing:
        print("check: no drawing yet for", ", ".join(sorted(missing)))
    print(f"check: {count} faults")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main([pathlib.Path(x) for x in sys.argv[1:]]))
