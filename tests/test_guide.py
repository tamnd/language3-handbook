"""Tests of "How to learn a language" and of the format of its pages."""

import pathlib
import re
import tempfile
import unittest

import yaml

from press import guide
from press.book import AUTHOR
from press.edition import files, text_of
from scripts import books

ROOT = pathlib.Path(__file__).parent.parent
FOLDERS = [p.parent for p in sorted((ROOT / "general" / "how-to-learn").glob("*/book.yaml")) if "labels" in yaml.safe_load(p.read_text(encoding="utf-8"))]
HEAD = """name: x
title: X
subtitle: Y
language: en
about: Z
licence: none
cover: [anna]
people: {anna: vi/anna}
parts: {01-a: A}
labels: {try: Try, why: Why, easy: Easy, hard: Hard, page: "on page {n}", page_title: "on {title}", answer: "{n}", ours: ours, edition: Edition, contents: Contents}
"""


def bare(text):
    """The words without the marks of the format and without the reading of a sign."""
    text = re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", text)
    return re.sub(r"[ \t]+", " ", re.sub(r"[*_]", "", text)).replace("’", "'")


class Format(unittest.TestCase):
    def make(self, text):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = pathlib.Path(folder.name)
        (path / "book.yaml").write_text(HEAD, encoding="utf-8")
        (path / "01-a.md").write_text(text, encoding="utf-8")
        return guide.Guide(path)

    def test_a_page(self):
        g = self.make("=== notice one vi\n# Title\n> Lead\nLoose.\n::: try Do it\nText.\n!faces: Two people.\n| a | b\n| c | d\n= The answer.\n- one\n- two\n:::\n")
        page = g.byid["one"]
        self.assertEqual((page.kind, page.lang, page.title, page.lead), ("notice", "vi", "Title", "Lead"))
        self.assertEqual([p[0] for p in page.parts], ["text", "try"])
        self.assertEqual(page.parts[1][2], [("p", "Text."), ("draw", "faces", "Two people.", [["a", "b"], ["c", "d"]]), ("answer", "The answer."), ("list", ["one", "two"])])
        self.assertEqual(g.answers, [(page, ["The answer."])])

    def test_faults(self):
        for text in ("Text before a page.", "=== notice one\n::: nothing", "=== notice one\n=== notice one", "=== notice one\nSee [[two]].",
                     "=== notice one\nA claim. [^kim]\n!sources\n| lee | Claim | Lee (2000). Title. | https://example.org", "=== notice one\n!sources\n| lee | Claim | Lee (2000). Title. | https://example.org"):
            with self.subTest(text), self.assertRaises(guide.Fault):
                self.make(text)

    def test_numbers_follow_the_text(self):
        g = self.make("=== notice one\nA. [^b] B. [^a, b]\n!sources\n| a | A | A (2000). T. | https://example.org/a\n| b | B | B (2000). T. | https://example.org/b")
        self.assertEqual(g.numbers, {"b": 1, "a": 2})


class Books(unittest.TestCase):
    def each(self):
        return map(guide.Guide, FOLDERS)

    def test_there_is_a_book(self):
        self.assertIn("en", [f.name for f in FOLDERS])

    def test_a_page_for_each_language(self):
        targets = {p.name for p in (ROOT / "books").iterdir() if p.is_dir()}
        for g in self.each():
            self.assertEqual({p.lang for p in g.pages if p.kind == "language"}, targets - {g.lang})

    def test_the_parts_of_a_language_page(self):
        for g in self.each():
            for p in g.pages:
                if p.kind == "language":
                    self.assertEqual([k for k, *_ in p.parts if k != "why"], ["try", "easy", "hard", "say", "week"], p.id)

    def test_the_sentences_stand_in_the_course_books(self):
        for g in self.each():
            for p in g.pages:
                if p.kind != "language":
                    continue
                course = ROOT / "books" / p.lang / g.lang
                course = course if course.is_dir() else course.with_name("en")  # There is no such course yet, and the page says so.
                text = bare("\n".join(text_of(f) for b in sorted(course.glob("*/book.yaml")) for f in files(b.parent)))
                rows = [r for _, _, xs in p.parts for b in xs if b[:2] == ("draw", "sentences") for r in b[3]]
                self.assertEqual(len(rows), 10, p.id)
                self.assertEqual([r[0] for r in rows if bare(r[0]).rstrip(".") not in text], [], p.id)

    def test_drawings_have_a_text(self):
        for g in self.each():
            self.assertEqual([(p.id, b[1]) for p, b in g.drawings() if not b[2]], [])

    def test_the_people_are_there(self):
        for g in self.each():
            typ = guide.Typ(g)
            self.assertEqual([k for k in g.people if not (ROOT / typ.picture(k)).exists()], [])
            self.assertIn(AUTHOR, typ.cover())


class Release(unittest.TestCase):
    def test_the_command(self):
        """The new form goes to press.guide, and an old translation still goes to lhb."""
        want = books.books(pathlib.Path("data"), "0")
        for folder in sorted((ROOT / "general" / "how-to-learn").glob("*/")):
            command = want[f"how-to-learn-{folder.name}"][1]
            self.assertEqual("press.guide" in command, folder in FOLDERS)
            self.assertTrue((ROOT / (command[-1] if folder in FOLDERS else command[command.index("--text") + 1])).is_dir())


if __name__ == "__main__":
    unittest.main()
