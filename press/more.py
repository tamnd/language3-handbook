"""Read the word page of a unit: more words on its topic. It is written once for each language, and each learner has only the meanings. docs/word-pages.md describes the files.

books/<target>/more/<level>/NN.txt                the page: title, groups, words with a phrase, and one exercise
learners/<learner>/more/<target>/<level>/NN.txt   the meanings: word = gloss
"""

import dataclasses
import pathlib
import re

from .lesson import LessonError, fields

KINDS = ("fill", "odd", "guess")      # the exercises. The book has their instructions in the language of the learner


@dataclasses.dataclass
class Word:
    word: str
    reading: str
    phrase: str
    line: int
    gloss: str = ""


@dataclasses.dataclass
class Group:
    title: str
    line: int
    words: list = dataclasses.field(default_factory=list)
    phrases: list = dataclasses.field(default_factory=list)      # (line, phrase): a phrase for more than one word
    gloss: str = ""


@dataclasses.dataclass
class Page:
    path: pathlib.Path
    title: str
    groups: list
    kind: str
    items: list         # (line, text, answer)
    gloss: str = ""     # of the title

    @property
    def words(self):
        return [w for g in self.groups for w in g.words]


def files(folder, learner, unit=0):
    """The file of a unit and the file with its meanings. Without a unit: their two folders."""
    folder = pathlib.Path(folder)
    target, _, level = folder.parts[-3:]
    out = folder.parent.parent / "more" / level, folder.parent.parent.parent.parent / "learners" / learner / "more" / target / level
    return tuple(x / f"{unit:02}.txt" for x in out) if unit else out


def rows(path):
    """The lines with text, as (number, line). A line with `//` at its start is a comment."""
    return [(n, x.strip()) for n, x in enumerate(path.read_text(encoding="utf-8").split("\n"), 1) if x.strip() and not x.startswith("//")]


def read(path):
    """The page without meanings."""
    title, groups, kind, items = "", [], "", []
    for n, x in rows(path):
        if x.startswith("# ") and not title:
            title = x[2:].strip()
        elif x.startswith("## ") and not kind:
            groups.append(Group(x[3:].strip(), n))
        elif x.startswith("? ") and not kind:
            kind = x[2:].strip()
            if kind not in KINDS:
                raise LessonError(f"{path}:{n}: the exercise is one of {', '.join(KINDS)}")
        elif kind:
            text, equal, answer = re.sub(r"^\d+\. ", "", x).rpartition(" = ")
            if not equal:
                raise LessonError(f"{path}:{n}: a line of the exercise is `text = answer`")
            items.append((n, text.strip(), answer.strip()))
        elif not groups:
            raise LessonError(f"{path}:{n}: the page starts with `# title` and then `## group`")
        elif x.startswith("> "):
            groups[-1].phrases.append((n, x[2:].strip()))
        else:
            word, phrase, *rest = fields(x, 2)
            if rest:
                raise LessonError(f"{path}:{n}: a line has a word and one phrase, `word (reading) | phrase`")
            m = re.fullmatch(r"(.+?) \((.+)\)", word)
            groups[-1].words.append(Word(m[1] if m else word, m[2] if m else "", phrase, n))
    if not title or not groups or not items:
        raise LessonError(f"{path}:1: a page has a title, groups of words and one exercise")
    return Page(path, title, groups, kind, items)


def glosses(path):
    """The meanings as {word: (line, meaning)}."""
    out = {}
    for n, x in rows(path):
        word, equal, gloss = x.partition(" = ")
        if not equal or not gloss.strip():
            raise LessonError(f"{path}:{n}: a line is `word = meaning`")
        if word.strip() in out:
            raise LessonError(f"{path}:{n}: {word.strip()} has a meaning already in line {out[word.strip()][0]}")
        out[word.strip()] = n, gloss.strip()
    return out


def page(folder, learner, unit):
    """The word page of a unit with the meanings for its learner. None when there is no page yet, or when it has no meanings yet in this language."""
    path, own = files(folder, learner, unit)
    if not path.exists() or not own.exists():
        return None
    out, given = read(path), glosses(own)
    for x, name in [(out, out.title), *((g, g.title) for g in out.groups), *((w, w.word) for w in out.words)]:
        x.gloss = given.get(name, (0, ""))[1]
    return out
