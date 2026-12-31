"""The sound of a lesson: which lines a voice says, in which track. The listen pages, the PDF and the EPUB use the same list."""

import re

from .lesson import fields, inline, plain, song_parts, task_parts
from .script import TALL

SITE = "https://language3.tamnd.com/listen"
OWN_SOUND = {"ko", *TALL}      # the signs say their sound, and the reading above them in Latin letters is only for the eye


def spoken(text, target=""):
    """The text for the voice, and the reading if the text has one: `{日本|にほん}` gives 日本 and にほん. Hangul, Devanagari and Khmer give only themselves."""
    if target in OWN_SOUND:
        return {"text": re.sub(r"(?<!\S)-(?=\w)", "", plain(text))}      # `-에` in a word list is only 에
    reading = "".join(v[1] if k == "ruby" else plain_one(k, v) for k, v in inline(text))
    text = plain(text)
    return {"text": text} if reading == text else {"text": text, "reading": reading}


def plain_one(kind, v):
    return v if kind in ("text", "key") else v[0] if kind == "link" else " " if kind == "blank" else "".join(plain_one(k, x) for k, x in v)


def lines_of(block, book):
    """The lines that a voice says for this block: (speaker, text, gap after it in seconds)."""
    narrator = book.head.get("narrator", next(iter(book.people)))
    rows = [x for x in block.lines if isinstance(x, str) and x.strip()]
    if block.kind == "talk":
        return [(who, fields(rest, 1)[0], 0.5) for who, _, rest in (x.partition(": ") for x in rows)]
    if block.kind == "words":
        out = []
        for row in rows:
            word, _, _, example, _ = book.word(row)
            out.append((narrator, word, 0.9))
            for part in re.findall(r"\*(.+?)\*", example)[:1]:
                out.append((narrator, part, 1.3))
        return out
    if block.kind == "tones":
        return [(narrator, fields(x, 1)[0], 1.2) for x in rows]
    if block.kind in ("say", "pitch"):
        return [(narrator, w, 1.2) for x in rows if " | " in x for w in (x.split(" | ") if block.kind == "say" else x.split(" | ")[:1])]
    if block.kind == "examples":
        return [(narrator, fields(x, 1)[0], 1.2) for x in rows]
    if block.kind == "story":
        return [(narrator, fields(x, 1)[0], 0.7) for x in rows]
    if block.kind == "song":
        return [(narrator, a, 0.9 if i + 1 < len(v) else 1.8) for v in song_parts(block.lines)[0] for i, (a, _) in enumerate(v)]
    if block.kind in ("exercise", "try"):
        return [(narrator, x, 2.5) for x in task_parts(block.lines)[4]]
    return []


def tracks(lesson, book):
    """The tracks of a unit. A track has the number of its place in the unit, and the sound of a book is in audio/<name of the book>/. A line that two books share needs only one recording: the program for the sound knows it by its voice and its text."""
    out = []
    for block in lesson.blocks:
        lines = lines_of(block, book)
        if lines:
            n = len(out) + 1
            unit = lesson.head["unit"]
            block.track = f"{unit:02}-{n:02}"
            out.append({"id": block.track, "kind": block.kind, "title": plain(block.title), "url": f"{SITE}/{book.name}/{unit}/#{n}",
                        "lines": [{"speaker": who, "voice": book.people[who]["voice"], "gap": gap, **spoken(text, book.target)} for who, text, gap in lines]})
    return out
