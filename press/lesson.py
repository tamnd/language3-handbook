"""Read a lesson: Markdown with blocks. The same tree makes the PDF and the EPUB. docs/lesson-format.md describes the format."""

import dataclasses
import json
import pathlib
import re
import unicodedata

import yaml

from .data import parse
from .script import BREAK, sounds

BLOCKS = {"first", "recall", "talk", "big", "words", "note", "ladder", "try", "pattern", "mistake", "examples", "tones", "pitch", "say", "exercise", "story", "song",
          "culture", "task", "can", "next", "signs", "strokes", "sources", "role", "real", "write", "puzzle", "smile"}
FIRST_LEVELS = ("A1", "F1")      # no book of the same language comes before a book of these levels
LATER_LEVELS = ("B2", "C1", "C2", "F3", "F4")      # the lines of a dialogue need no translation, and the instructions can be in the language of the book
SKILLS = ("listen", "words", "build", "speak", "read", "write")      # the steps of a unit
QUOTES = {"en": "“”‘’", "vi": "“”‘’", "zh": "“”‘’"}


class LessonError(ValueError):
    pass


@dataclasses.dataclass
class Block:
    kind: str                       # one of BLOCKS, or: h2, h3, p, ul, ol, table
    title: str = ""
    args: list = dataclasses.field(default_factory=list)
    lines: list = dataclasses.field(default_factory=list)
    line: int = 0
    track: str = ""                 # the number of its sound, from tracks.py


@dataclasses.dataclass
class Lesson:
    path: pathlib.Path
    head: dict
    blocks: list
    places: list = dataclasses.field(default_factory=list)      # for an edition: the file and the line where each line comes from
    strings: object = None                                      # for an edition: its strings, see edition.py
    more: object = None                                         # its word page, see more.py

    def at(self, line):
        """The place of a line, as `file:line`."""
        path, line = self.places[line - 1] if 0 < line <= len(self.places) else (self.path, line)
        return f"{path}:{line}"

    def steps(self):
        return [b for b in self.blocks if b.kind == "step"]


def read(path):
    return unit(path.read_text(encoding="utf-8"), path)


def unit(text, path):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise LessonError(f"{path}: the head between two lines --- is missing")
    start = text[:m.end()].count("\n")
    return Lesson(path, head(m[1], path), blocks(text[m.end():].split("\n"), path, start))


OPEN = re.compile(r"""(?m)^(title: |subtitle: |\s*- )([^\s"'\[{].*?:(?: .*)?)$""")      # a title or a goal with a colon and without quotes


def head(text, path=""):
    """The head of a unit. A title and a goal are plain text, so a colon in them is a colon and not YAML. The check asks for the quotes, because other programs read the head too."""
    try:
        out = parse(OPEN.sub(lambda m: m[1] + json.dumps(m[2].strip(), ensure_ascii=False), text)) or {}
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        raise LessonError(f"{path}:{min(mark.line + 2, text.count(chr(10)) + 2) if mark else 1}: the head has a fault in this line; put a text with marks between two \"") from None
    for i, goal in enumerate(out.get("goals") or []):
        if not isinstance(goal, str):
            lines = [n for n, x in enumerate(text.split("\n"), 2) if re.match(r"\s*- ", x)]
            raise LessonError(f"{path}:{lines[i] if i < len(lines) else 1}: a goal is one line of text")
    return out


def blocks(lines, path="", start=0):
    out, i = [], 0

    def fail(text):
        raise LessonError(f"{path}:{start + i + 1}: {text}")

    while i < len(lines):
        line = lines[i]
        at = start + i + 1
        if not line.strip():
            i += 1
        elif line.startswith("::: "):
            kind, _, rest = line[4:].partition(" ")
            if kind not in BLOCKS:
                fail(f"no block has the name {kind}")
            body, i = [], i + 1
            while i < len(lines) and lines[i].strip() != ":::":
                if lines[i].startswith("::: "):
                    fail(f"the block {kind} has no end")
                body.append(lines[i])
                i += 1
            if i == len(lines):
                fail(f"the block {kind} has no end")
            i += 1
            title, *args = [x.strip() for x in rest.split(" | ")]
            out.append(Block(kind, title, args, body, at))
        elif m := re.match(r"(##|###) (.+)", line):
            skill, _, rest = m[2].partition(": ")
            if len(m[1]) == 2 and skill in SKILLS:
                title, *args = [x.strip() for x in rest.split(" | ")]
                out.append(Block("step", title, [skill, *args], line=at))
            else:
                out.append(Block("h2" if len(m[1]) == 2 else "h3", m[2], line=at))
            i += 1
        elif re.match(r"(- |\d+\. |\|)", line):
            kind = "ul" if line[0] == "-" else "table" if line[0] == "|" else "ol"
            body = []
            while i < len(lines) and re.match({"ul": r"- ", "ol": r"\d+\. ", "table": r"\|"}[kind], lines[i]):
                body.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            if kind == "table":
                body = table_rows(body)
            out.append(Block(kind, lines=body, line=at))
        elif line.startswith("#") or line.startswith(":::"):
            fail("this line is not a heading and not a block")
        else:
            out.append(Block("p", lines=[line], line=at))
            i += 1
    return out


def fields(line, n):
    """The parts of a line between ` | `, filled up to n. A part can be empty: `line | | word = gloss`."""
    parts = [x.strip() for x in re.split(r" \|(?= )", line)]
    return parts + [""] * (n - len(parts))


def table_rows(lines):
    """The rows of a Markdown table without the line under the head, each with the same number of cells. A cell can be empty, also the first one. A head with only empty cells stays, as a row of empty cells."""
    rows = [[c.strip() for c in x.strip().removeprefix("|").removesuffix("|").split("|")] for x in lines if not re.fullmatch(r"[|\s:]*-[|\s:-]*", x)]
    n = max(map(len, rows), default=0)
    return [r + [""] * (n - len(r)) for r in rows]


def pattern_rows(lines):
    """The rows of a pattern, each with the same number of parts. A part can be empty, also the first and the last one."""
    rows = [[x.strip() for x in re.split(r"(?:^|\s)\|(?=\s|$)", line.strip().removeprefix("+").strip())] for line in lines if line.strip()]
    n = max(map(len, rows), default=0)
    return [r + [""] * (n - len(r)) for r in rows]


def changes(rows):
    """For each part of a pattern, if one of the lines below it has another word there. With no line below, or with no change, each part counts."""
    def same(x):
        return sounds(plain(x)).lower()
    change = [any(same(r[i]) != same(rows[0][i]) for r in rows[2:] if any(r)) for i in range(len(rows[0]))]
    return change if any(change) else [True] * len(change)


def glosses(text):
    """`chào = to greet; em = younger person` as pairs."""
    return [tuple(x.strip() for x in part.split(" = ", 1)) if " = " in part else ("", part.strip()) for part in text.split(";") if part.strip()]


def task_parts(lines):
    """An exercise: the text before the items, the items, the answers, the bank and what the voice says."""
    intro, items, answers, bank, heard = [], [], [], [], []
    for line in lines:
        if line.startswith("= "):
            answers.append(line[2:])
        elif line.startswith("bank: "):
            bank = [x.strip() for x in line[6:].split(" / ")]
        elif line.startswith("listen: "):
            heard = [x.strip() for x in line[8:].split(" / ")]
        elif m := re.match(r"\d+\. (.+)", line):
            items.append(m[1])
        elif line.strip():
            (items if items else intro).append(line)
    return intro, items, answers, bank, heard


def write_parts(lines):
    """A text to write: the instruction, the start of the text, an answer for the key, and the number of lines on the paper."""
    text, start, answer, n = [], "", [], 5
    for line in lines:
        if line.startswith("start: "):
            start = line[7:]
        elif line.startswith("lines: "):
            n = int(line[7:])
        elif line.startswith("= "):
            answer.append(line[2:])
        else:
            text.append(line)
    return text, start, answer, n


def small(sign):
    """If the sign is one of the small kana, for example ゃ and っ."""
    return bool(re.fullmatch("[ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ]", plain(sign)))


def short_answers(lines):
    """If each item of an exercise for the ear is an empty line and has a short answer. Then a short line is enough."""
    _, items, answers, _, heard = task_parts(lines)
    def wide(x):
        return sum(0 if unicodedata.category(c) == "Mn" else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in plain(re.sub(r"^\d+[.] ", "", x)))
    return bool(heard and answers and items) and all(re.fullmatch(r"\**_{3,}\**", x) for x in items) and all(wide(x) <= 14 for x in answers)


def real_parts(b):
    """A thing from life: its kind, its title and its rows. A row is a text, a second part (a price, or `me` in a chat), and the words that it explains: `text | word = meaning`. The title goes away if the first line of a sign says the same."""
    kind, title = b.title, b.args[0] if b.args else ""
    rows = []
    for text, *more in (fields(x, 1) for x in b.lines if x.strip()):
        second = [x for x in more if x and " = " not in x]
        rows.append((text, second[0] if second else "", "; ".join(x for x in more if " = " in x)))
    if kind == "sign" and rows and plain(title).lower() == plain(rows[0][0]).lower():
        title = ""
    return kind, title, rows


def song_parts(lines):
    """A song or a poem: the verses, each with its lines and their translations, and who made it. An empty line ends a verse."""
    verses, by = [[]], ""
    for line in lines:
        if line.startswith("by: "):
            by = line[4:]
        elif line.strip():
            verses[-1].append(tuple(fields(line, 2)[:2]))
        elif verses[-1]:
            verses.append([])
    return [v for v in verses if v], by


INLINE = re.compile(r"\*\*(?P<strong>(?:\*[^*]+\*|[^*])+?)\*\*|\*(?P<target>.+?)\*|`(?P<key>.+?)`|\[(?P<text>[^\]]+)\]\((?P<url>(?:[^()]|\([^()]*\))+)\)|\{(?P<base>[^|{}]+)\|(?P<ruby>[^{}]+)\}|(?P<blank>_{3,})|_(?P<em>[^_]+)_")


# The English words that start with an apostrophe: the ends in "I'm" and "we'll" alone, the short words, and "the '90s". With a mark on both sides it is a quote: 'cause'.
SHORT = re.compile(r"(?:s|m|d|t|ll|re|ve|em|n|[Cc]ause|[Tt]il|[Tt]is|[Tt]was|\d0s)(?![\w'’])")


def curly(text, before=""):
    """Straight quotes become curly ones. A quote opens at the start and after a space, a bracket, `¿` or `¡`, but not in a word that starts with an apostrophe."""
    def one(m):
        left = (before + text[:m.start()]).rstrip("\"'")[-1:]      # a quote in a quote opens as the first one
        opens = (not left or left in " \u3000([“‘¿¡") and not (m[0] == "'" and SHORT.match(text, m.end()))
        return {'"': "“" if opens else "”", "'": "‘" if opens else "’"}[m[0]]
    return re.sub("[\"']", one, text)


def inline(text, before=""):
    """The text as a list of (kind, value). `*x*` is the language that the book teaches, and `{x|y}` puts y above x."""
    out, at = [], 0
    for m in INLINE.finditer(text):
        if m.start() > at:
            out.append(("text", curly(text[at:m.start()], text[at - 1] if at else before)))
        left = text[m.start() - 1] if m.start() else before
        if m["strong"]:
            out.append(("strong", inline(m["strong"])))
        elif m["target"]:
            out.append(("target", inline(m["target"])))
        elif m["em"]:
            out.append(("em", inline(m["em"])))
        elif m["key"]:
            out.append(("key", m["key"]))
        elif m["url"]:
            out.append(("link", (m["text"], m["url"])))
        elif m["base"]:
            out.append(("ruby", (m["base"], m["ruby"])))
        else:
            out.append(("blank", len(m["blank"])))
        at = m.end()
    if at < len(text):
        out.append(("text", curly(text[at:], text[at - 1] if at else before)))
    return out


# The marks that stand right after a word, without a space.
CLOSING = re.compile(r"[।॥.,:;?!…”’)។៕៖]+")


def closed(parts):
    """The same parts, but a word with a reading also has the marks after it: (word, reading, marks). A reading can be wider than its word, and then the marks stay at the word and not at the end of the reading."""
    out = []
    for kind, v in parts:
        m = CLOSING.match(v) if kind == "text" and out and out[-1][0] == "ruby" else None
        if m:
            out[-1] = ("ruby", (*out[-1][1][:2], m[0]))
            v = v[m.end():]
        if v or kind != "text":
            out.append((kind, v))
    return out


def plain(text, breaks=False):
    """The text without marks, without readings, and without the breaks between Khmer words."""
    text = plain_parts(inline(text))
    return text if breaks else text.replace(BREAK, "")


def plain_parts(parts):
    return "".join(v if k in ("text", "key") else v[0] if k in ("link", "ruby") else " " if k == "blank" else plain_parts(v) for k, v in parts)
