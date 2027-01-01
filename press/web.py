"""Write the units of a course book as JSON files for the online lessons. docs/web-lessons.md describes the form.

usage: python3 -m press.web BOOKFOLDER [BOOKFOLDER ...] --out FOLDER

A folder with several books in it, such as books/, gives all of them.
"""

import argparse
import contextlib
import json
import pathlib
import re
import sys

from . import strokes
from .book import TAGS, Book
from .lesson import blocks, changes, fields, glosses, inline, plain, real_parts, task_parts, write_parts
from .tracks import tracks

FORM = 1
# The words of the key that lead to one more answer that is right, for each language of a learner.
MORE = {"en": r"also right:?|also:|or", "vi": r"cũng đúng:?|hoặc", "zh": r"也对[:：]?|也可以[:：]?|或者?"}
# A person can have a face for these feelings too. A book needs none of them, so `pictures` names only the ones that exist.
MOODS = ("happy", "surprised")
TARGET = r"\*(?!\*)(.+?)\*"


def spans(text):
    """The text as a list. A string is normal text, and an object has one key: target, strong, em, key, link, ruby or blank."""
    return [one(kind, v) for kind, v in inline(text)]


def one(kind, v):
    if kind == "text":
        return v
    return {kind: [one(k, x) for k, x in v] if kind in ("target", "strong", "em") else list(v) if isinstance(v, tuple) else v}


def rows(lines):
    return [x for x in lines if x.strip()]


def answer(text, learner, gaps):
    """An answer of the key: the text, the answers that are right, and True if these are all of them.

    `right` has one list for each way to answer, with one text for each gap.
    """
    text = re.sub(r"^\d+[.] ", "", text)
    out = {"text": spans(text), "right": []}
    m = re.match(TARGET, text)
    if not m:
        return out
    first, at = [m[1]], m.end()
    while len(first) < gaps and (m := re.match(r"[,;/]? *" + TARGET, text[at:])):
        first.append(m[1])
        at += m.end()
    right = [first]
    more = re.compile(rf"[ ,.;:]*(?:\(? ?(?:{MORE.get(learner, MORE['en'])}))[ :]*{TARGET}", re.I)
    while gaps == 1 and (m := more.match(text[at:])):
        right.append([m[1]])
        at += m.end()
    if len(first) == gaps:
        out["right"] = [[spans(x) for x in way] for way in right]
    return out


def exercise(b, learner):
    intro, items, answers, bank, heard = task_parts(b.lines)
    out = []
    for i, item in enumerate(items):
        x = {"text": spans(item)}
        if i < len(heard):
            x["heard"] = spans(heard[i])
        if i < len(answers):
            x["answer"] = answer(answers[i], learner, max(1, len(re.findall(r"_{3,}", item))))
        out.append(x)
    return {"text": prose(intro, learner), "bank": [spans(x) for x in bank], "items": out}


def prose(lines, learner):
    return [block(x, learner) for x in blocks(lines)]


def person(line):
    """`minh: Chào em! | Hello! | chào = hello`"""
    who, _, rest = line.partition(": ")
    text, meaning, notes = fields(rest, 3)[:3]
    return {"who": who, "text": spans(text), "meaning": spans(meaning), "glosses": gloss(notes)}


def gloss(text):
    return [{"text": spans(a), "meaning": spans(b)} for a, b in glosses(text)]


def table(names):
    """A block with the same parts in each line."""
    return lambda b, learner: {"rows": [{n: spans(x) for n, x in zip(names, fields(line, len(names)))} for line in rows(b.lines)]}


def words(b, learner):
    out = []
    for line in rows(b.lines):
        word, meaning, example, picture = fields(line, 4)[:4]
        m = re.fullmatch(r"(.+?) \((.+)\)", word)
        out.append({"text": spans(m[1] if m else word), "reading": spans(m[2]) if m else [], "meaning": spans(meaning), "example": spans(example), "picture": picture})
    return {"rows": out}


def pattern(b, learner):
    parts = [[x.strip() for x in re.split(r"(?:^|\s)\|(?=\s|$)", line.strip().removeprefix("+").strip())] for line in rows(b.lines)]     # a part can be empty, also the first one
    n = max(map(len, parts))
    parts = [x + [""] * (n - len(x)) for x in parts]
    return {"parts": [spans(x) for x in parts[0]], "meanings": [spans(x) for x in (parts + [[""] * n])[1]], "more": [[spans(x) for x in y] for y in parts[2:]], "change": changes(parts)}


def say(b, learner):
    lines = rows(b.lines)
    return {"text": [spans(x) for x in lines if " | " not in x], "rows": [[spans(y.strip()) for y in x.split(" | ")] for x in lines if " | " in x]}


def role(b, learner):
    cards = []
    for line in rows(b.lines):
        if line.startswith("- ") and cards:
            cards[-1]["items"].append(spans(line[2:]))
        else:
            cards.append({"name": spans(line), "items": []})
    return {"cards": cards}


def real(b, learner):
    out = [{"text": spans(text)} | ({"me": True} if b.title == "chat" and second == "me" else {"second": spans(second)} if second else {}) | ({"glosses": gloss(words)} if words else {}) for text, second, words in real_parts(b)[2]]
    return {"form": b.title, "title": spans(b.args[0]) if b.args else [], "rows": out}


def write(b, learner):
    text, start, example, _ = write_parts(b.lines)
    return {"text": prose(text, learner), "start": spans(start), "example": [spans(x) for x in example]}


def puzzle(b, learner):
    return {"text": [spans(x) for x in rows(b.lines) if " | " not in x], "rows": [{"text": spans(a), "meaning": spans(m)} for a, m in (fields(x, 2)[:2] for x in b.lines if " | " in x)]}


def number(text):
    return [float(x) for x in text.split()] if re.fullmatch(r"[\d. ]+", text) else []


def heights(b, learner):
    """`tones` has numbers from 1 to 5. `pitch` has a letter for each beat."""
    out = []
    for line in rows(b.lines):
        text, meaning, third, last = fields(line, 4)[:4]
        x = {"text": spans(text), "meaning": spans(meaning)}
        out.append(x | ({"name": spans(third), "heights": number(last)} if b.kind == "tones" else {"beats": third.split(), "heights": [5 if h == "H" else 2 for h in last]}))
    return {"rows": out}


def step(b, learner):
    return {"skill": b.args[0], "picture": (b.args + [""])[1]}


def story(b, learner):
    meaning, picture = (b.args + ["", ""])[:2]
    return {"meaning": spans(meaning), "picture": picture, "rows": [{"text": spans(a), "glosses": gloss(g)} for a, g in (fields(x, 2)[:2] for x in rows(b.lines))]}


def song(b, learner):
    """The verses, each with its lines, and who made it. An empty line ends a verse."""
    verses, by = [[]], []
    for line in b.lines:
        if line.startswith("by: "):
            by = spans(line[4:])
        elif line.strip():
            verses[-1].append(dict(zip(("text", "meaning"), map(spans, fields(line, 2)[:2]))))
        else:
            verses.append([])
    return {"meaning": spans((b.args + [""])[0]), "verses": [v for v in verses if v], "by": by}


def picture(b, learner):
    lines = [(b.title, (b.args + [""])[0])] if b.kind == "picture" else [fields(x, 2)[:2] for x in rows(b.lines)]
    return {"rows": [{"picture": name, "caption": spans(text)} for name, text in lines]}


def signs(b, target):
    """The signs to write by hand, and the words with them. The lines are drawings in the book, and docs/strokes.md has their data."""
    found, more = strokes.block(b.lines, target)
    names = ("text", "reading", "meaning", "about")
    return {"rows": [dict(zip(names, map(spans, x))) for x in found],
            "words": [{"form": form} | dict(zip(("text", "reading", "meaning", "letters"), map(spans, x))) for form, *x in more]}


def lines_of_text(b, learner):
    return {"rows": [[spans(c) for c in x] if isinstance(x, list) else spans(x) for x in b.lines]}


def mistake(b, learner):
    return {k: spans(v) for k, v in (x.split(": ", 1) for x in rows(b.lines))}


def inner(b, learner):
    return {"blocks": prose(b.lines, learner), "picture": (b.args + [""])[0]}


MAKE = {
    "step": step, "talk": lambda b, learner: {"rows": [person(x) for x in rows(b.lines)]}, "words": words, "pattern": pattern, "mistake": mistake, "say": say, "role": role,
    "real": real, "write": write, "puzzle": puzzle, "tones": heights, "pitch": heights, "story": story, "song": song, "picture": picture, "pictures": picture, "try": exercise, "exercise": exercise,
    "ladder": table(("text", "meaning", "note")), "examples": table(("text", "meaning")), "signs": table(("text", "reading", "meaning", "about", "words")), "can": table(("goal", "text")), "recall": table(("text", "answer")),
    "p": lines_of_text, "ul": lines_of_text, "ol": lines_of_text, "table": lines_of_text, "big": lambda b, learner: {"rows": [spans(x) for x in rows(b.lines)]},
}


def block(b, learner, target=""):
    """One block. A kind with no form of its own keeps its text as blocks in it."""
    title = "" if b.kind in ("real", "picture") else b.title
    out = {"kind": b.kind} | ({"title": spans(title)} if title else {}) | ({"track": b.track} if b.track else {})
    return out | (signs(b, target) if b.kind == "strokes" else MAKE.get(b.kind, inner)(b, learner))


def names(x):
    """The names of all pictures in a unit."""
    if isinstance(x, dict):
        return ([x["picture"]] if isinstance(x.get("picture"), str) and x["picture"] else []) + [n for v in x.values() for n in names(v)]
    return [n for v in x for n in names(v)] if isinstance(x, list) else []


def record(book, name):
    """The file of a picture and its record, or None when nobody has made it yet."""
    found = book.record(name)
    if not found:
        return None
    folder, r = found
    keep = ("title", "author", "source", "licence", "licence_url", "changes", "width", "height", "focus")
    return {"file": f"{folder}/{r['file']}", "alt": (r.get("alt") or {}).get(book.learner, "")} | {k: r[k] for k in keep if r.get(k)}


def said(text):
    """The text without its quotation marks: nobody says them, so the file with the times leaves them out."""
    return re.sub(r'["“”„«»「」『』]', "", text).strip()


def sound(book, track):
    """The sound of a track and the time of each line. l3audio writes the times into a file next to the sound."""
    path = book.audio / f"{track['id']}.m4a"
    times = path.with_suffix(".json")
    if not path.exists() or not times.exists():
        return None
    data = json.loads(times.read_text(encoding="utf-8"))
    if [said(x["text"]) for x in data["cues"]] != [said(x["text"]) for x in track["lines"]]:
        return None     # the sound is of an older text
    slow = path.with_suffix(".slow.m4a")
    slow_times = path.with_suffix(".slow.json")
    out = {"file": f"{book.name}/{path.name}", "times": [[x["start"], x["end"]] for x in data["cues"]], "credit": sorted({x["credit"] for x in data.get("speakers", {}).values()})}
    if slow.exists() and slow_times.exists():
        cues = json.loads(slow_times.read_text(encoding="utf-8"))["cues"]
        if len(cues) == len(track["lines"]):
            out |= {"slow": f"{book.name}/{slow.name}", "slow_times": [[x["start"], x["end"]] for x in cues]}
    return out


def level(book):
    """The level in the address of a book: a1, or b1-1 when a level has more than one book. The name of the book has it."""
    m = re.fullmatch(r"[a-z]+-from-[a-z]+-([a-z]\d(?:-\d+)?)", book.name)
    return m[1] if m else str(book.level).lower()


def unit(book, lesson):
    """One unit as data."""
    found = tracks(lesson, book)        # it also gives each block its number
    head, learner = lesson.head, book.learner
    out = {
        "form": FORM,
        "book": {"name": book.name, "target": book.target, "learner": learner, "level": level(book), "tag": TAGS.get(book.target, book.target), "own_name": book.own_name, "title": book.title, "subtitle": book.subtitle, "state": book.head.get("state", "")},
        "unit": head["unit"], "title": spans(head["title"]), "subtitle": spans(head["subtitle"]), "goals": [spans(x) for x in head["goals"]], "picture": head.get("picture", ""),
        "people": {k: {"name": spans(p["name"])} | ({"about": spans(p["about"])} if p.get("about") else {}) | ({"age": p["age"]} if p.get("age") else {}) for k, p in book.people.items()},
        "blocks": [block(b, learner, book.target) for b in lesson.blocks],
    }
    out["tracks"] = {t["id"]: {"lines": [{k: x[k] for k in ("speaker", "text", "reading") if k in x} for x in t["lines"]], "sound": sound(book, t)} for t in found}
    here = {x["who"] for b in out["blocks"] if b["kind"] == "talk" for x in b["rows"]}
    wanted = [*names(out), *(f"{kind}-{who}" for who in book.people if who in here for kind in ("face", "body"))]
    moods = [f"face-{who}-{mood}" for who in book.people if who in here for mood in MOODS]
    out["pictures"] = {n: record(book, n) for n in dict.fromkeys(wanted)} | {n: r for n in moods if (r := record(book, n))}
    return out


def drawn(lesson, target):
    """The strokes of the signs that a learner writes in a unit: {text of the sign: {strokes, under}}. A sign in a `signs` block may have no data, and then it is not here."""
    found = {}
    for b in lesson.blocks:
        for text in [x[0] for x in strokes.block(b.lines, target)[0]] if b.kind in ("signs", "strokes") else []:
            name = plain(text)
            with contextlib.suppress(strokes.Missing):
                sign = strokes.sign(name, target)
                found[name] = {k: sign[k] for k in ("strokes", "under") if k in sign}
    return found


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", nargs="+", type=pathlib.Path)
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--pictures", type=pathlib.Path, default=pathlib.Path("pictures"))
    p.add_argument("--audio", type=pathlib.Path, default=pathlib.Path("audio"))
    a = p.parse_args()
    folders = [x.parent for f in a.folder for x in sorted(f.rglob("book.yaml"))]
    if not folders:
        p.error("no book.yaml in " + ", ".join(map(str, a.folder)))
    for folder in folders:
        book = Book(folder, a.pictures, a.audio)
        for lesson in book.lessons:
            if lesson.strings and lesson.strings.missing:       # the page would show the text of the core
                place, key = lesson.strings.missing[0]
                sys.exit(f"{lesson.path}: {len(lesson.strings.missing)} strings are missing, the first is `{key}`, see {place}. Start the command in the folder with learners/.")
        out = a.out / f"{book.target}-from-{book.learner}-{level(book)}"
        for lesson in book.lessons:
            name = f"{lesson.head['unit']:02}.json"
            put(out / name, unit(book, lesson))
            if signs := drawn(lesson, book.target):
                put(out / "strokes" / name, signs)
        print(f"{out}: {len(book.lessons)} units", flush=True)


if __name__ == "__main__":
    main()
