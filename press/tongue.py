"""The language of a text with no mark. From level B1, many instructions are in the language that the book teaches, and the writer puts no stars around them."""

import collections
import math
import re
import unicodedata

from .lesson import fields, inline, plain, plain_parts

WORD = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3]|[^\W\d_\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3]+")       # a Chinese sign or a syllable of Hangul is a word here


def words(text):
    return WORD.findall(unicodedata.normalize("NFC", text).lower())


def unmarked(parts):
    """The text without the parts that have a mark for their language."""
    return " ".join(unmarked(v) if kind in ("strong", "em") else plain_parts([(kind, v)]) for kind, v in parts if kind in ("text", "strong", "em", "ruby"))


class Tongue:
    """It counts the words of the dialogues and stories, and the words of their translations. So it needs no list of words for a language."""

    def __init__(self, book):
        taught, known = collections.Counter(), collections.Counter()
        for x in book.lessons:
            for b in x.blocks:
                for line in b.lines if b.kind in ("talk", "story", "words", "examples") else ():
                    text, meaning = fields(line.partition(": ")[2] if b.kind == "talk" else line, 2)[:2]
                    taught.update(words(plain(text)))
                    if b.kind != "story":
                        known.update(words(plain(meaning)))
            known.update(words(" ".join(map(str, [x.head.get("subtitle", ""), *x.head.get("goals", [])]))))
        self.taught, self.known = taught, known
        most = len(taught.keys() | known.keys()) / 2 + 1
        self.ratio = math.log((known.total() + most) / (taught.total() + most))

    def score(self, word):
        return self.ratio + math.log((self.taught[word] + .5) / (self.known[word] + .5)) if self.taught[word] + self.known[word] else 0

    def taught_in(self, text):
        """If the unmarked text is in the language that the book teaches. In doubt it is in the language of the learner."""
        found = [self.score(x) for x in words(unmarked(inline(text)))]
        return sum(found) > max(3, len(found))
