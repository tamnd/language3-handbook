"""One core, many editions. A unit is written one time in the base language, and an edition for other learners has only its strings. docs/editions.md describes the files.

usage: python3 -m press.edition BOOKFOLDER [--out DIR]       write the units of a book as complete Markdown files
       python3 -m press.edition --all --out DIR              the same for all books
       python3 -m press.edition BOOKFOLDER --missing [NN ...]   the strings that an edition still needs, ready to fill in
       python3 -m press.edition [BOOKFOLDER ...] --changed COMMIT ...   the strings with a short key whose text in the core is not the same as in COMMIT
"""

import argparse
import collections
import dataclasses
import functools
import pathlib
import re
import shutil
import subprocess
import sys
import typing

from . import lesson
from .data import load, parse
from .lesson import FIRST_LEVELS, LessonError, inline

MORE = "…"      # at the end of a key: the key is the start of a longer text
ARROW = re.compile(r" =>(?: |$)")
SECTION = re.compile(r"@ (?:(drop|after) )?([a-z0-9]+)(?: (\d+))?")
CORE = re.compile(r"@ core( [a-z0-9]+ \d+(?:, [a-z0-9]+ \d+)*)")
LISTS = {"ul": r"- ", "ol": r"\d+\. ", "table": r"\|"}
PREFIX = re.compile(r"(?:= )?(?:\d+\. |- |### )?")
# Words of the base language that the other languages of the books do not have. They show that a cell waits for its string.
SPEAKS = {"en": re.compile(r"\b(?:the|you|your|are|what|which|who|how|does|with|from|and|of|to|this|that|they|she|not|have|has|write|read|answer|opened|Wikipedia in (?-i:[A-Z])\w+)\b", re.IGNORECASE),
          "vi": re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.IGNORECASE)}
# A word of the base language alone between two texts in stars, as in `*ser* or *estar*`. Another language can have the same word, so `SPEAKS` and the words of the cores do not always show it.
JOINS = {"en": re.compile(r"(?<=\S\*),? (?:or|and|but|not|then) \*(?=\S)"), "vi": re.compile(r"(?<=\S\*),? (?:hay|hoặc|và|không|rồi) \*(?=\S)")}
GLOSS = re.compile(r"\([^()]*= [^()]*[^\W\d_][^()]*\)")      # a word with its meaning in brackets: (a escada = stairs)
OTHER_SCRIPTS = ("zh", "ja", "ko", "hi", "km")
SOUND = re.compile(r"/[^/\s]+/")      # how an English word sounds: /tə/
WORD = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?")
SHORT = re.compile(r"(?:n't|'(?:s|m|re|ve|ll|d))$")      # the end of a short form, as in "let's" and "haven't"
MEANS = re.compile(r" = .*[^\W\d_]")      # an example with its meaning: 洗います = wash
LINK = re.compile(r"\[[^\]]*\]\([^)]*\)|\{[^}]*\}")      # a link, and a word with its reading
TAUGHT = re.compile(r"\*[^*]+\*")      # a text only in the language that the book teaches


def base_of(target, head=()):
    """The language of the core: the line `base` in book.yaml of the edition. Without it, English, and Vietnamese for the books that teach English."""
    return dict(head).get("base") or ("vi" if target == "en" else "en")


def core_of(folder, base=None):
    """The folder of the core of a book, or None when the book is written in the base language itself."""
    folder = pathlib.Path(folder)
    target, learner, level = folder.parts[-3:] if len(folder.parts) > 2 else folder.resolve().parts[-3:]
    base = base or base_of(target, load(folder / "book.yaml") if (folder / "book.yaml").exists() else ())
    return None if learner == base else folder.parent.parent / base / level


def head_of(folder):
    """The data of book.yaml. An edition writes only what is its own, and has no `target`: the rest comes from the core."""
    folder = pathlib.Path(folder)
    own = load(folder / "book.yaml")
    if "target" in own:
        return own
    core = core_of(folder)
    if not core or not (core / "book.yaml").exists() or "target" not in load(core / "book.yaml"):
        raise LessonError(f"{folder}/book.yaml: there is no target, and no complete book.yaml in {core or folder}")
    return joined(load(core / "book.yaml"), own)


def joined(a, b):
    return a | {k: joined(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v for k, v in b.items()}


def dictionary_of(head, root="learners"):
    """The file with the strings that all books for these learners share: words.txt for the cores in English, and words-vi.txt for those in Vietnamese."""
    base = base_of(head["target"], head)
    return pathlib.Path(root) / head["learner"] / ("words.txt" if base == "en" else f"words-{base}.txt")


# The pieces of a unit


@dataclasses.dataclass
class Chunk:
    kind: str       # a kind of block, or: step, h2, h3, p, ul, ol, table
    lines: list     # with the line of `:::` at the start and at the end
    line: int = 0


@dataclasses.dataclass
class Cell:
    """A piece of a line. The sorts are:
    =  a part of the form, or a text that all versions have
    v  a line that a voice says; a string for it gives other glosses
    t  a text in the language that the book teaches; it needs no string, but it can have one
    r  how a word sounds, in brackets; see `readings` in book.yaml
    p  the name of a picture
    o  a text that is nearly always in the language that the book teaches; it needs a string when its words are of the base language
    x  an example of a sign, which can have a meaning: `text = meaning`
    f  a free text: it needs a string when it has words outside the stars
    m  a meaning: it always needs a string
    d  the translation of a line of a dialogue: a book with `lines: target` does not print it
    """
    text: str
    sort: str = "="
    shared: bool = False        # the dictionary can have its string


def normal(line):
    return re.sub(r"[ \t]+", " ", line).strip()


def chunks(lines, start=0, path=""):
    out, i = [], 0
    while i < len(lines):
        line, at = normal(lines[i]), start + i + 1
        if not line:
            i += 1
        elif line.startswith("::: "):
            body = [line]
            while (i := i + 1) < len(lines) and normal(lines[i]) != ":::":
                body.append(normal(lines[i]))
            if i == len(lines):
                raise LessonError(f"{path}:{at}: the block has no end")
            i += 1
            out.append(Chunk(line[4:].split(" ")[0], [*body, ":::"], at))
        else:
            kind = next((k for k, x in LISTS.items() if re.match(x, line)), None)
            body = [line]
            i += 1
            while kind and i < len(lines) and re.match(LISTS[kind], lines[i]):
                body.append(normal(lines[i]))
                i += 1
            if not kind:
                m = re.match(r"(##|###) (\w+)", line)
                kind = "p" if not m else "h3" if m[1] == "###" else "step" if m[2] in lesson.SKILLS and line.startswith(f"## {m[2]}: ") else "h2"
            out.append(Chunk(kind, body, at))
    return out


def unit(text, path=""):
    """A complete unit as (head, chunks)."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        raise LessonError(f"{path}: the head between two lines --- is missing")
    return lesson.head(m[1], path), chunks(text[m.end():].split("\n"), text[:m.end()].count("\n"), path)


def parts(line):
    return [x.strip() for x in re.split(r"(?:^| )\|(?= |$)", line)]


def row(line, sorts, shared="m"):
    """The cells of a line with parts between ` | `. The last sort counts for all that follow."""
    out = []
    for i, x in enumerate(parts(line)):
        if i:
            out.append(Cell(" | "))
        sort = sorts[min(i, len(sorts) - 1)]
        if sort == "g":
            out += glosses(x)
        elif sort == "r" and (m := re.fullmatch(r"(.+?) (\(.+\))", x)):
            out += [Cell(m[1], head_sort(m[1])), Cell(" "), Cell(m[2], "r")]
        else:
            out.append(Cell(x, head_sort(x) if sort == "r" else sort, sort in shared))
    return out


def head_sort(word):
    """A headword is a text that the book teaches. With a word between two labels, as `l'erede, *m* or *f*`, it is a text of the base language."""
    return "f" if re.search(r"\*[^*]+\*[^*]*[^\W\d_][^*]*\*[^*]+\*", word) else "t"


def glosses(text):
    out = []
    for x in re.split(r"(; ?)", text):
        word, mark, meaning = x.partition(" = ")
        out += [Cell(word, "w"), Cell(mark), Cell(meaning, "m", True)] if mark else [Cell(x, "=" if x.startswith(";") or not x else "m", True)]
    return out


ROWS = {"words": "rmfp", "examples": "tf", "ladder": "fff", "puzzle": "tm", "recall": "ff", "can": "fo", "pitch": "rm==", "tones": "rmo=", "signs": "ttffx"}
TITLES = {"story": "of", "song": "tm", "real": "=o", "talk": "ff"}


def cells(chunk, i, target=""):
    """The cells of line i of a chunk. Their texts together are the line."""
    kind, line = chunk.kind, chunk.lines[i]
    if kind == "step":
        skill, _, title = line.partition(": ")
        return [Cell(f"{skill}: "), *row(title, "f=", "f")]
    if line.startswith("::: "):
        name, _, title = line[4:].partition(" ")
        if not title:
            return [Cell(line)]
        sorts = "t=" if kind == "talk" and parts(title)[1:] == ["target"] else TITLES.get(kind, "f=")
        return [Cell(f"::: {name} "), *row(title, sorts, "f")]
    if line == ":::" or not line:
        return [Cell(line)]
    if kind == "talk":
        who, _, rest = line.partition(": ")
        return [Cell(f"{who}: "), *row(rest, "vdg")]
    if kind == "story":
        return row(line, "vg")
    if kind in ("words", "examples", "ladder", "recall", "can", "pitch", "tones", "signs", "real") or kind == "puzzle" and " | " in line:
        if kind == "real":      # after the text: a price, `me` for a line of a chat at the right, or the words that the row explains
            return row(line, "t" + "".join("=" if x == "me" else "g" if " = " in x else "o" for x in parts(line)[1:]))
        return row(line, ROWS[kind])
    if kind == "song":
        return [Cell("by: "), Cell(line[4:], "o")] if line.startswith("by: ") else row(line, "vm", "")
    if kind == "pattern":
        return [Cell("+ "), *row(line[2:], "o")] if line.startswith("+ ") else row(line, "m" if i == 2 else "t" if i == 1 else "o")
    if kind == "strokes":
        if m := re.match(r"(word|hand): (.+)", line):
            n = len(parts(m[2]))
            return [Cell(f"{m[1]}: "), *row(m[2], ("t" + ("=" if n == 2 else "m=" if n == 3 else "om=")) if target == "sjn" else "ttm")]
        return row(line, "otmf")
    if kind == "say":
        if " | " not in line:
            return [Cell(line, "f", True)]
        return [Cell(x.text, "t") if x.sort == "o" and target not in OTHER_SCRIPTS and " " not in x.text else x for x in row(line, "o")]       # one word is the word to say
    if kind == "table":
        return [Cell(line)] if re.fullmatch(r"[|\s:]*-[|\s:-]*", line) else [x for c in re.split(r"(\|)", line) for x in ([Cell(c)] if c in ("|", "") else [Cell(" "), Cell(c.strip(), "f", True), Cell(" ")])]
    if kind == "mistake" and (m := re.match(r"(no|yes|why): ", line)):
        return [Cell(m[0]), Cell(line[m.end():], "f" if m[1] == "why" else "o")]
    if m := re.match(r"(bank|listen|start|lines): ", line) if kind in ("exercise", "try", "write") else None:
        return [Cell(m[0]), Cell(line[m.end():], "=" if m[1] == "lines" else "o")]
    m = PREFIX.match(line)
    return [Cell(m[0]), Cell(line[m.end():], "f", kind in ("h3", "exercise", "try", "write") and not m[0].startswith("= "))]


ASIDE = re.compile(r"(?<=\w) \(([^\W\d_][^()\[\]/]*)\)")     # a meaning in brackets behind a word


class Speech(typing.NamedTuple):
    """The words that only the base language has, and the words that only the language has that the book teaches. The words of `free` come from the titles, tasks and tips in the base language. They are less sure, because such a text can quote a word without stars."""
    base: frozenset = frozenset()
    taught: frozenset = frozenset()
    free: frozenset = frozenset()


class Needs:
    """If a cell of a book must have a string."""

    def __init__(self, head, target, speech=Speech()):
        self.target, self.base, self.speech = target, base_of(target, head), speech
        self.readings = head.get("readings", "same")
        self.lines = head.get("lines") != "target"
        self.first = head["level"] in (*FIRST_LEVELS, "A2", "F2")
        names = {w for p in head.get("people", {}).values() for w in str(p["name"]).split() if len(w) > 1}
        self.names = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(names, key=len, reverse=True))) + r")\b") if names else re.compile(r"(?!)")

    def words(self, text):
        """The words outside the stars, without the names of the people and without the signs of the language that the book teaches."""
        def rest(xs):
            return " ".join(v if k == "text" else v[0] if k == "link" else rest(v) if k == "strong" else "" for k, v in xs)
        text = self.names.sub("", rest(inline(re.sub(r"(?<=\w)_|_(?=\w)", "", text.replace("**", "")))))      # the bold end of a word is a part of it
        if self.target in OTHER_SCRIPTS:
            text = re.sub(r"[^\u0000-\u024f\u1e00-\u1eff]", "", text)
        return text

    def string(self, cell):
        if cell.sort == "r":
            return self.readings == "own"
        if cell.sort in "=vtwp" or not cell.text:
            return False
        if cell.sort in "mh":
            return bool(re.search(r"[^\W\d_]", self.names.sub("", cell.text)))
        if cell.sort == "d":
            return self.lines
        if cell.sort == "x" and MEANS.search(cell.text):
            return True
        if any(self.gloss(x) for x in ASIDE.findall(re.sub(r"\[[^\]]*\]\(\S*", "", cell.text))):
            return True
        if JOINS[self.base].search(cell.text.replace("**", "")):
            return True
        text = self.words(cell.text)
        if self.first and self.lines and cell.sort == "f":
            return bool(re.search(r"[^\W\d_]", text))
        if self.target in OTHER_SCRIPTS and cell.sort == "f":
            return bool(re.search(r"[^\W\d_]{2}", text))
        if self.target in OTHER_SCRIPTS and re.search(r"[^\W\d_]{2}", text) and not re.search(r"[^\W\d_]", re.sub(r"[\u0000-\u024f\u1e00-\u1eff]", "", cell.text)):
            return True         # a text with no sign of the language that the book teaches
        if self.base == "en" and re.search(r"(?<!\w)['’]s\b", text):
            return True         # "Ana's map", without the name
        return bool(SPEAKS[self.base].search(text) or GLOSS.search(text)) or any(self.spoken(x) for x in (text, *re.findall(r"\(([^()]*)\)", text))) or any(self.spoken(x, 2) for x in re.split(r"[,:;/]", text) if len(x.split()) > 1) or self.titled(text, 1 if cell.sort == "f" else 2)

    def gloss(self, text):
        """If the words between two brackets give a meaning, as in `tekruĉo (teapot)`, also in a text that is all in stars. No word of them is one that the book teaches."""
        found = WORD.findall(text.replace("’", "'"))
        return bool(found) and text == text.lower() and not any(x in self.speech.taught for x in found) and (self.target not in OTHER_SCRIPTS or any(x in self.speech.base for x in found))

    def copied(self, entry):
        """What a string still has of the core: a meaning in brackets, as in `(구 = _bridge_)`, or the complete text. A text that stays on purpose is a line with the key alone."""
        for x in sorted({x for text in entry.texts for x in GLOSS.findall(text) if x in (entry.value or "")}):
            if re.search(r"[^\W\d_]", self.names.sub("", x.split("= ", 1)[1])):
                return x
        found = [x for x in WORD.findall(self.words(LINK.sub("", entry.value or ""))) if len(x) > 1 and x == x.lower()] if entry.value in entry.texts else []
        known = sum(x in self.speech.base or x in self.speech.free or bool(SPEAKS[self.base].fullmatch(x)) for x in found)
        return entry.value if known > 1 and 2 * known >= len(found) else None      # one word can be a name, or a word that the learner also uses: "podcast"

    def spoken(self, text, part=3):
        """If a third of the words, or more, are words that only the base language has. One such word in a long text says nothing. In a short part between two commas, it is a half. A text with fewer of them also counts, if it has not more words of the language that the book teaches."""
        found = [x.lower() for x in WORD.findall(SOUND.sub("", text).replace("’", "'")) if len(x) > 1]
        base = sum(x in self.speech.base or self.base == "en" and SHORT.sub("", x) in self.speech.base for x in found)
        return base > 0 and (part * base >= len(found) or base >= sum(x in self.speech.taught for x in found))

    def titled(self, text, least):
        """If half of the words, or more, are words of `free`, as in "Hoa reads aloud". There must be more of them than words of the language that the book teaches."""
        found = [x.lower() for x in WORD.findall(SOUND.sub("", text).replace("’", "'")) if len(x) > 1]
        free = sum(x in self.speech.free for x in found)
        return free >= least and 2 * free >= len(found) and free > sum(x in self.speech.taught for x in found)


def speech_of(core, target):
    """The words that only the base language has: they stand in a meaning or a translation of a core of this language, and not (or only as a rare quotation) in the texts that the book teaches. They show a short cell that waits for its string, as `One word` or `Now`. All levels give their words, because a short title often has a word that its own book does not explain."""
    paths = sorted(pathlib.Path(core).parent.glob("*/[0-9][0-9].md"))
    return _speech(tuple((p, (s := p.stat()).st_mtime_ns, s.st_size) for p in paths), target, base_of(target, head_of(core)))


@functools.cache
def _speech(paths, target, base_language):
    base, taught, free = collections.Counter(), collections.Counter(), collections.Counter()
    units, meant = collections.defaultdict(set), set()

    def add(to, text):
        to.update(x.lower() for x in WORD.findall(SOUND.sub("", ASIDE.sub("", text) if to is taught else text).replace("’", "'")))
    own = functools.cache(lambda folder: base_of(target, head_of(folder)) == base_language)
    first = functools.cache(lambda folder: head_of(folder)["level"] in (*FIRST_LEVELS, "A2", "F2"))       # a later book has free texts in the language that it teaches
    for path in paths:
        head, body = _core(*path)
        add(taught, str(head["title"]))
        for kind, c in ((x.kind, c) for x in body for i in range(len(x.lines)) for c in cells(x, i, target)):
            if c.sort in "md":
                if own(path[0].parent):
                    add(base, TAUGHT.sub("", c.text))
            elif c.sort in "vtw":
                add(taught, c.text)
            for x in TAUGHT.findall(c.text):
                add(taught, x)
            if own(path[0].parent) and (c.sort in "md" or c.sort == "f" and kind != "sources" and first(path[0].parent)):
                found = [x for x in WORD.findall(SOUND.sub("", TAUGHT.sub("", LINK.sub("", c.text))).replace("’", "'")) if x == x.lower()]
                free.update(found)
                meant.update(found if c.sort in "md" else ())
                for x in found:
                    units[x].add(path[0])
    base, taught, free = (frozenset(w for w, n in a.items() if n > 5 * b[w]) for a, b in ((base, taught), (taught, base), (free, taught)))      # a book can quote a word of the base language in stars
    return Speech(base, taught, frozenset(w for w in free if w in meant or len(units[w]) > 1))


def key_of(cell):
    """The key of a cell. A text in the language that the book teaches stands between stars."""
    return f"*{cell.text}*" if cell.sort in "vtox" and "*" not in cell.text else cell.text


def looked(cell):
    """If a cell can have a string."""
    return bool(cell.text) and cell.sort not in "=w"


# The files of an edition


@dataclasses.dataclass
class Entry:
    key: str
    value: str | None       # None: the text stays as it is in the core
    line: int
    texts: set = dataclasses.field(default_factory=set)      # the complete texts of the core that it replaces

    @property
    def glosses(self):
        """If the value has the glosses of a line, `word = meaning`, or takes them away. A text with a gloss behind it, `*text* (word = meaning)`, is a text."""
        return self.value == "" or " = " in (self.value or "") and " = " not in self.key and not self.value.startswith("*")


def entry(line, n, path):
    key, *value = ARROW.split(line, maxsplit=1)
    if value and ARROW.search(value[0]):
        raise LessonError(f"{path}:{n}: a line has one arrow: `text of the core => text for the learner`")
    return Entry(key.strip(), value[0].strip() if value else None, n)


class Strings:
    """The strings of one unit, and behind them the dictionary of the learners."""

    def __init__(self, entries=(), words=None):
        self.entries, self.words, self.seen = {}, words or {}, collections.Counter()
        for x in entries:
            self.entries.setdefault(x.key, []).append(x)
        self.short = [k for k in self.entries if k.endswith(MORE)]

    def find(self, key, sort="f"):
        """The entry for a key. A key with more than one line gives its lines in the order of the cells, and the last one counts for the rest. Glosses go only to a line that a voice says, and the same text in another cell does not get them."""
        voice = sort == "v"
        rest = sort in "tox" or bool(TAUGHT.fullmatch(key))
        every = [key] * (key in self.entries) + sorted((k for k in self.short if key.startswith(k[:-1])), key=len, reverse=True)
        for name in every:
            fit = [x for x in self.entries[name] if x.value is None or not (voice or rest) or voice == x.glosses]
            if fit:
                found = fit[min(self.seen[name, voice], len(fit) - 1)]
                self.seen[name, voice] += 1
                found.texts.add(key)
                return found
        return None

    def stale(self):
        return [x for xs in self.entries.values() for x in xs if not x.texts]


@functools.cache
def _words(path, time, size):
    out = {}
    for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if line.strip() and not line.startswith("# "):
            x = entry(line, n, path)
            if x.key in out:
                raise LessonError(f"{path}:{n}: the key {x.key} is there two times")
            out[x.key] = x
    return out


def words(path):
    """The dictionary of the learners, as {key: entry}."""
    path = pathlib.Path(path)
    if not path.exists():
        return {}
    s = path.stat()
    return _words(path, s.st_mtime_ns, s.st_size)


def sections(text, path=""):
    """The file NN.txt of a unit: its strings, its sections as [(order, kind, number, lines, line)], and the line `@ core` as {kind: number of blocks}."""
    strings, found, size = [], [], {}
    for n, line in enumerate(text.split("\n"), 1):
        if m := CORE.fullmatch(line.strip()):
            size |= {k: int(x) for k, x in re.findall(r"(\w+) (\d+)", m[1])}
        elif line.startswith("@ "):
            m = SECTION.fullmatch(line.strip())
            if not m:
                raise LessonError(f"{path}:{n}: a section is `@ KIND N`, `@ drop KIND N`, `@ after KIND N` or `@ head`, and the blocks of the core are `@ core KIND NUMBER, KIND NUMBER`")
            found.append((m[1] or "instead", m[2], int(m[3] or 1), [], n))
        elif found:
            found[-1][3].append(line)
        elif line.strip() and not line.startswith("# "):
            strings.append(entry(line, n, path))
    return strings, found, size


def core_line(body, kinds=None):
    """The line that says how many blocks of each kind the core has. The numbers of the sections are right only for this core."""
    count = collections.Counter(c.kind for c in body)
    return "@ core " + ", ".join(f"{k} {count[k]}" for k in dict.fromkeys(kinds or sorted(count)))


@dataclasses.dataclass
class Merged:
    text: str
    places: list        # for each line of the text, the file and the line that it comes from
    missing: list       # (place, key)
    stale: list         # (line, text)
    entries: list


@functools.cache
def _core(path, time, size):
    return unit(path.read_text(encoding="utf-8"), path)


def core_unit(path):
    s = path.stat()
    return _core(path, s.st_mtime_ns, s.st_size)


def head_cells(head):
    return [Cell(str(head["subtitle"]), "h"), *(Cell(str(x), "h") for x in head["goals"])]


def head_lines(head):
    """The head of a unit as YAML, each value in one line."""
    def value(x):
        if isinstance(x, list):
            return "[" + ", ".join(map(value, x)) + "]"
        x = str(x) if not isinstance(x, str) else x
        plain = parse(f"k: {x}") if x and not re.search(r"[#\[\]{}]|: |:$", x) and x[0] not in "\"'&*!|>%@`-?," else None
        return x if plain and str(plain["k"]) == x and "\n" not in x else '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return ["---", *(y for k, x in head.items() for y in ([f"{k}:", *(f"  - {value(v)}" for v in x)] if k == "goals" else [f"{k}: {value(x)}"])), "---"]


def translated(line, needs, strings, missing, place):
    """A line of the core with the strings of the learner, and the line of the first string in it."""
    out, skip, first = [], False, 0
    for c in line:
        if skip is not False and c.sort in "=wm" and c.text != " | " or c.sort == "r" and needs.readings == "none":
            continue
        if c.sort == "d" and not needs.lines:
            out.append("")
            continue
        found = strings.find(key_of(c), c.sort) if looked(c) else None
        if not found and c.shared and needs.string(c) and (found := strings.words.get(c.text)):
            out.append(c.text if found.value is None else found.value)
            continue
        if found:
            first = first or found.line
        if c.sort == "v":
            out.append(c.text)
            if found and found.value is not None:
                skip = found.value
        elif found:
            out.append(c.text if found.value is None else found.value)
        else:
            if needs.string(c):
                missing.append((place, key_of(c)))
            out.append(c.text)
    return "".join(out), skip, first


def line_of(chunk, i, needs, strings, missing, place):
    line = cells(chunk, i, needs.target)
    text, own, first = translated(line, needs, strings, missing, place)
    if own is not False and (chunk.kind == "talk" or chunk.kind == "story" and i):
        at = 2 if chunk.kind == "talk" else 1      # the glosses of the learner, in their place
        cut = parts(text)
        text = " | ".join([*cut[:at], *[""] * (at - len(cut)), own])
    return normal(text) if chunk.kind in ("pattern", "table") else re.sub(r"(?: \|)+$", "", normal(text)), first


def merge(core, text, head, target, words=None, path="", core_path="", speech=Speech()):
    """The complete unit from a core (head, chunks) and the text of NN.txt. `head` is the head of the book, and `speech` has the words of the base language."""
    entries, own, size = sections(text, path)
    strings, missing, places = Strings(entries, words), [], []
    needs = Needs(head, target, speech)
    top, body = core
    top = dict(top)

    def string(x):
        found = strings.find(x)
        if not found:
            missing.append((f"{core_path}:1", x))
        return x if not found or found.value is None else found.value
    top["subtitle"], top["goals"] = string(str(top["subtitle"])), [string(str(x)) for x in top["goals"]]
    at, stale = {}, []
    for order, kind, n, lines, line in own:
        if kind == "head" and order == "instead":
            top |= lesson.head("\n".join(lines), path)
            continue
        if (order, kind, n) in at:
            raise LessonError(f"{path}:{line}: this section is there two times")
        at[order, kind, n] = (chunks(lines, line, path), line)
    out = head_lines(top)
    places = [(core_path, 1)] * len(out)

    def add(chunk, file):
        out.append("")
        places.append((file, chunk.line))
        for i, x in enumerate(chunk.lines):
            out.append(x)
            places.append((file, chunk.line + i))

    def more(key):
        if key in at:
            for c in at.pop(key)[0]:
                add(c, path)

    more(("after", "start", 1))
    count = {}
    for c in body:
        n = count[c.kind] = count.get(c.kind, 0) + 1
        if ("drop", c.kind, n) in at:
            at.pop(("drop", c.kind, n))
        elif ("instead", c.kind, n) in at:
            more(("instead", c.kind, n))
        else:
            out.append("")
            places.append((core_path, c.line))
            for i in range(len(c.lines)):
                x, first = line_of(c, i, needs, strings, missing, f"{core_path}:{c.line + i}")
                out.append(x)
                places.append((path, first) if first else (core_path, c.line + i))
        more(("after", c.kind, n))
    stale = [(x.line, f"no cell of the core has the text {x.key}" + (", or the line is for another cell: `word = meaning` goes only to a line of a talk, a story or a song" if x.key.startswith("*") and x.value is not None else "")) for x in strings.stale()]
    stale += [(x.line, f"the string still has `{old}` of the core. Write it for the learner, or write only the key if the text stays") for x in entries if (old := needs.copied(x))]
    stale += [(line, f"the core has no {kind} {n}") for (_, kind, n), (_, line) in at.items()]
    for kind, line in {kind: line for _, kind, _, _, line in reversed(own) if kind not in ("head", "start")}.items():
        if kind not in size:
            stale.append((line, f"a file with sections has a line `@ core`, and it says: {kind} {count.get(kind, 0)}"))
        elif size[kind] != count.get(kind, 0):
            stale.append((line, f"the core now has {count.get(kind, 0)} blocks {kind}, and it had {size[kind]} before; look at the numbers of the sections for {kind}, and then correct the line `@ core`"))
    return Merged("\n".join(out) + "\n", places, missing, sorted(stale), entries)


def files(folder):
    """The units of a book: complete ones (NN.md) and those that have only their strings (NN.txt)."""
    folder = pathlib.Path(folder)
    found = {}
    for p in sorted([*folder.glob("[0-9][0-9].md"), *folder.glob("[0-9][0-9].txt")]):
        if p.stem in found:
            raise LessonError(f"{p}: the unit is also in {found[p.stem].name}; delete one of them")
        found[p.stem] = p
    return [found[k] for k in sorted(found)]


def merged(path, root="learners"):
    """The complete unit of a file NN.txt."""
    path = pathlib.Path(path)
    folder, core = path.parent, core_of(path.parent)
    if not core or not (core / f"{path.stem}.md").exists():
        raise LessonError(f"{path}: there is no core for this unit in {core or folder}")
    head = head_of(folder)
    source = core / f"{path.stem}.md"
    return merge(core_unit(source), path.read_text(encoding="utf-8"), head, head["target"], words(dictionary_of(head, root)), path, source, speech_of(core, head["target"]))


def units(folder, root="learners"):
    """All units of a book as lessons. Each reader of a book uses this function, so it does not matter in which form a unit is."""
    out = []
    for p in files(folder):
        if p.suffix == ".md":
            out.append(lesson.read(p))
        else:
            m = merged(p, root)
            x = lesson.unit(m.text, p)
            x.places, x.strings = m.places, m
            out.append(x)
    return out


def text_of(path):
    """The complete Markdown text of a unit."""
    return path.read_text(encoding="utf-8") if path.suffix == ".md" else merged(path).text


def short(key, every):
    """The start of a long key, if no other cell of the unit has the same start. A meaning in brackets, as `(구 = _bridge_)`, always shows, because the writer must see it."""
    for m in re.finditer(r"\s", key):
        cut = key[:m.start()]
        if len(cut) >= 18 and len(key) - len(cut) > 8 and not any(g.end() > len(cut) for g in GLOSS.finditer(key)) and not any(k != key and k.startswith(cut) for k in every):
            return cut + MORE
    return key


def keys_of(core, target):
    """The keys of all cells of a unit."""
    return {key_of(c) for c in [*head_cells(core[0]), *(c for x in core[1] for i in range(len(x.lines)) for c in cells(x, i, target))] if looked(c)}


def needed(folder, numbers=()):
    """The lines of NN.txt that an edition still needs, for each unit."""
    head, core = head_of(folder), core_of(folder)
    shared = words(dictionary_of(head))
    for source in sorted(core.glob("[0-9][0-9].md")):
        own = folder / f"{source.stem}.txt"
        if source.stem in numbers or not numbers and own.exists():
            text = own.read_text(encoding="utf-8") if own.exists() else ""
            m = merge(core_unit(source), text, head, head["target"], shared, own, source, speech_of(core, head["target"]))
            every = keys_of(core_unit(source), head["target"])
            lines = [f"{short(k, every)} => " for k in dict.fromkeys(k for _, k in m.missing)]
            _, own_sections, size = sections(text, own)
            yield own, lines + [core_line(core_unit(source)[1])] * bool(not size and (lines or own_sections))


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else None


def changed(commit, folders=()):
    """The strings that can be old, as lines of text. A key with `…` has only the start of a text of the core. When the text behind it is not the same as in the commit, and the line of the edition is, somebody must read the two again."""
    names = git("diff", "--name-only", "--no-renames", "--relative", commit, "--", "books")
    if names is None:
        raise LessonError(f"git cannot compare with {commit}")
    for source in map(pathlib.Path, names.split()):
        if not re.fullmatch(r"\d\d\.md", source.name) or not source.exists():
            continue
        for folder in sorted(source.parent.parent.parent.glob(f"*/{source.parts[-2]}")):
            path = folder / f"{source.stem}.txt"
            if folders and folder not in folders or not path.exists() or core_of(folder) != source.parent:
                continue
            core, text = (git("show", f"{commit}:./{x}") for x in (source, path))
            if core is None or text is None:
                continue
            head = head_of(folder)

            def texts(core, text):
                out = {}
                for x in merge(core, text, head, head["target"], path=path, core_path=source).entries:
                    if x.key.endswith(MORE):
                        out.setdefault((x.key, x.value), (x.line, set()))[1].update(x.texts)
                return out
            before = texts(unit(core, source), text)
            for key, (line, now) in texts(core_unit(source), path.read_text(encoding="utf-8")).items():
                if key in before and now - before[key][1]:
                    yield f"{path}:{line}: the core has another text behind {key[0]} now. Correct the string, or write more words in the key if the string is still right" + "".join(f"\n    {name}: {x}" for name, xs in (("before", before[key][1] - now), ("now", now - before[key][1])) for x in sorted(xs))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="*", type=pathlib.Path, help="the folder of a book")
    p.add_argument("--all", action="store_true")
    p.add_argument("--missing", nargs="*", metavar="NN", help="the numbers of units; without a number, all units that have a file")
    p.add_argument("--changed", nargs="+", metavar="COMMIT", help="without a folder, all books")
    p.add_argument("--out", type=pathlib.Path)
    a = p.parse_args()
    if a.changed:
        try:
            found = list(dict.fromkeys(x for commit in a.changed for x in changed(commit, a.folder)))
        except LessonError as e:
            found = [str(e)]
        print(*found, f"strings to read again: {len(found)}", sep="\n")
        return bool(found)
    folders = a.folder
    if a.all:
        folders = sorted(x.parent for x in pathlib.Path("books").glob("*/*/*/book.yaml"))
    if not folders or a.all and not a.out:
        p.error("give the folder of a book, or --all --out DIR")
    try:
        for folder in folders:
            if a.missing is not None:
                for path, lines in needed(folder, a.missing):
                    if lines:
                        print(f"# {path}", *lines, sep="\n")
                continue
            for path in files(folder):
                if not a.out:
                    print(text_of(path))
            if a.out:
                to = a.out.joinpath(*folder.parts[-3:])
                to.mkdir(parents=True, exist_ok=True)
                for path in files(folder):
                    (to / f"{path.stem}.md").write_text(text_of(path), encoding="utf-8")
                own = folder / "book.yaml"
                if "target" in load(own):
                    shutil.copyfile(own, to / "book.yaml")
                else:
                    import yaml
                    (to / "book.yaml").write_text(yaml.safe_dump(head_of(folder), allow_unicode=True, sort_keys=False, width=100000), encoding="utf-8")
    except LessonError as e:
        print(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
