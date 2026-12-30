"""Tests of the parser, the tracks and the puzzle."""

import pathlib
import unittest

from press import lesson, puzzle, strokes, tracks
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


class Strokes(unittest.TestCase):
    CHINESE = ["好 | hǎo | good | A woman and a child.", "口 | kǒu | mouth", "word: 你好 | nǐ hǎo | hello", "hand: 我叫小兰。 | Wǒ jiào Xiǎolán. | I am Xiaolan."]
    SINDARIN = ["malta | m | gold", "the mark for e | e | | One short stroke.", "word: mellon | a friend | malta, lambe with e and the line inside, númen with o"]

    def test_block(self):
        signs, words = strokes.block(self.CHINESE, "zh")
        self.assertEqual(signs, [("好", "hǎo", "good", "A woman and a child."), ("口", "kǒu", "mouth", "")])
        self.assertEqual(words[0], ("word", "你好", "nǐ hǎo", "hello", ""))
        signs, words = strokes.block(self.SINDARIN, "sjn")
        self.assertEqual(signs[1], ("the mark for e", "e", "", "One short stroke."))
        self.assertEqual(words[0][:4], ("word", "mellon", "", "a friend"))

    def test_good_blocks(self):
        self.assertEqual(list(strokes.faults(self.CHINESE, "zh")), [])
        self.assertEqual(list(strokes.faults(self.SINDARIN, "sjn")), [])

    def test_faults(self):
        found = "\n".join(strokes.faults(["龘 | dá | | one two three four five six seven eight nine"], "zh"))
        for text in ("2 to 6 signs", "more than 8 words", "龘 has no stroke data"):
            self.assertIn(text, found)
        self.assertTrue(list(strokes.faults(["a | a", "b | b"], "vi")))
        self.assertTrue(list(strokes.faults([*self.SINDARIN[:2], "word: mellon"], "sjn")))

    def test_the_number_of_strokes(self):
        for target, counts in {"zh": {"口": 3, "好": 6, "我": 7, "国": 8}, "ja": {"す": 2, "ほ": 4, "日": 4, "水": 4}, "sjn": {"tinco": 2, "malta": 4, "númen": 3}}.items():
            for name, n in counts.items():
                self.assertEqual(len(strokes.sign(name, target)["strokes"]), n, name)

    def test_the_data_are_complete(self):
        for kind in ("zh", "ja"):
            for name, made in strokes.data(kind).items():
                self.assertTrue(made and all(s["shape"].startswith("M") and len(s["line"]) > 1 and len(s["number"]) == 2 for s in made), name)
        for name in strokes.data("tengwar")["letters"]:
            strokes.sign(name + "+a", "sjn")

    def test_tengwar_letters_do_not_touch(self):
        one, two = strokes.word("", "malta, lambe with e", "sjn")
        a, b = strokes.edges(one), strokes.edges(two)
        move = one["width"] - two["left"] + one["left"]
        self.assertGreater(min(b[k][0] + move - a[k][1] for k in a if k in b), 30)

    def test_svg(self):
        d = strokes.sign("好", "zh")
        self.assertEqual(strokes.svg_model(d, "好").count("<text"), 6)
        self.assertIn("#c42169", strokes.svg_step(d, 2, "#c42169", "好 2"))


class Tracks(unittest.TestCase):
    def test_numbers(self):
        book = Book(ROOT / "books/vi/en/a1")
        first = [t for t in book.tracks.values() if t["id"].startswith("01-")]
        self.assertEqual([t["id"] for t in first], [f"01-{n:02}" for n in range(1, len(first) + 1)])
        self.assertTrue(all(x["voice"] and x["text"] for t in first for x in t["lines"]))


if __name__ == "__main__":
    unittest.main()
