"""Tests of the parser, the tracks and the puzzle."""

import pathlib
import tempfile
import unittest

import yaml

from press import lesson, puzzle, tracks
from press.book import Book
from press.typ import Writer

ROOT = pathlib.Path(__file__).parent.parent


class Lesson(unittest.TestCase):
    def test_step(self):
        b = lesson.blocks(["## listen: At the cart | cart-1", "Text."])
        self.assertEqual([x.kind for x in b], ["step", "p"])
        self.assertEqual(b[0].args, ["listen", "cart-1"])

    def test_a_block_needs_its_end(self):
        with self.assertRaises(lesson.LessonError):
            lesson.blocks(["::: note A", "text"])

    def test_unknown_block(self):
        with self.assertRaises(lesson.LessonError):
            lesson.blocks(["::: nothing", ":::"])

    def test_inline(self):
        self.assertEqual(lesson.plain("Say *{日本|にほん}* **now**, ___!"), "Say 日本 now,  !")

    def test_exercise(self):
        intro, items, answers, bank, heard = lesson.task_parts(["Choose.", "bank: a / b", "1. ___ x", "2. y", "= 1. a", "= 2. b"])
        self.assertEqual((intro, items, answers, bank, heard), (["Choose."], ["___ x", "y"], ["1. a", "2. b"], ["a", "b"], []))

    def test_parts_of_a_pattern_that_change(self):
        rows = [["Anh", "tên", "gì"], ["you", "name", "what"], ["Em", "tên", "gì?"]]
        self.assertEqual(lesson.changes(rows), [True, False, False])
        self.assertEqual(lesson.changes(rows[:2]), [True, True, True])

    def test_a_table_has_no_voice(self):
        book = Book(ROOT / "books/vi/en/a1")
        table = lesson.blocks(["| a | b |", "| --- | --- |", "| c | d |"])[0]
        self.assertEqual((table.kind, tracks.lines_of(table, book)), ("table", []))


class Pages(unittest.TestCase):
    def test_no_code_goes_into_the_text(self):
        """A block that is a part of the pages must not stand inside a text, because then the reader sees its code."""
        for folder in sorted(x.parent for x in (ROOT / "books").glob("*/*/*/book.yaml")):
            text = Writer(Book(folder, ROOT / "pictures")).write()
            for name in ("wordrows", "talk", "story", "step", "exercise"):
                self.assertNotIn(f"[{name}(", text, folder)


class Puzzle(unittest.TestCase):
    def test_the_words_are_where_the_key_says(self):
        words = ["chào", "tên", "bạn", "gì"]
        grid, places = puzzle.square(words)
        step = {"right": (0, 1), "down": (1, 0), "diagonal": (1, 1)}
        for word, (y, x, way) in zip(words, places):
            dy, dx = step[way]
            self.assertEqual([grid[y - 1 + dy * k][x - 1 + dx * k] for k in range(len(word))], puzzle.letters(word))

    def test_same_words_same_square(self):
        self.assertEqual(puzzle.square(["anh", "chị"]), puzzle.square(["anh", "chị"]))


class Tracks(unittest.TestCase):
    def test_numbers(self):
        book = Book(ROOT / "books/vi/en/a1")
        first = [t for t in book.tracks.values() if t["id"].startswith("01-")]
        self.assertEqual([t["id"] for t in first], [f"01-{n:02}" for n in range(1, len(first) + 1)])
        self.assertTrue(all(x["voice"] and x["text"] for t in first for x in t["lines"]))

    def test_the_voice_gets_hangul(self):
        """The Latin letters above Hangul help the eye. A voice that reads them would speak wrong."""
        self.assertEqual(tracks.spoken("{안녕하세요|annyeonghaseyo}!", "ko"), {"text": "안녕하세요!"})
        self.assertEqual(tracks.spoken("-은, -는", "ko"), {"text": "은, 는"})
        self.assertEqual(tracks.spoken("{日本|にほん}", "ja"), {"text": "日本", "reading": "にほん"})
        for folder in sorted(x.parent for x in (ROOT / "books/ko").glob("*/*/book.yaml")):
            lines = [x for t in Book(folder).tracks.values() for x in t["lines"]]
            self.assertTrue(lines)
            for x in lines:
                self.assertNotIn("reading", x)
                self.assertNotRegex(x["text"], "[a-zA-Z]")


class Words(unittest.TestCase):
    def test_hangul_sorts_as_in_a_dictionary(self):
        """가나다, and not the order of the Latin letters."""
        with tempfile.TemporaryDirectory() as t:
            folder = pathlib.Path(t)
            (folder / "book.yaml").write_text(yaml.safe_dump({"name": "x", "target": "ko", "learner": "en", "title": "T", "subtitle": "S", "own_name": "K", "level": "A1", "people": {"mai": {"name": "마이", "voice": "f1"}}}), encoding="utf-8")
            (folder / "01.md").write_text("---\nunit: 1\ntitle: T\n---\n\n::: words A\n하나 (hana) | one\n사과 (sagwa) | apple\n-에 (e) | in\n까지 (kkaji) | until\n나라 (nara) | country\n가방 (gabang) | bag\n싸요 (ssayo) | cheap\n:::\n", encoding="utf-8")
            self.assertEqual([lesson.plain(w[0]) for w in Book(folder).wordlist()], ["가방", "까지", "나라", "사과", "싸요", "-에", "하나"])


if __name__ == "__main__":
    unittest.main()
