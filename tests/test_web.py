"""Tests of the JSON files for the online lessons."""

import contextlib
import io
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from press import edition, lesson, web
from press.book import Book

ROOT = pathlib.Path(__file__).parent.parent
FOLDERS = sorted(x.parent for x in (ROOT / "books").rglob("book.yaml"))


def one(text, learner="en"):
    return web.block(lesson.blocks(text.split("\n"))[0], learner)


def right(text, gaps=1, learner="en"):
    return [["".join(x) for x in way] for way in web.answer(text, learner, gaps)["right"]]


class Answers(unittest.TestCase):
    def test_one_answer(self):
        self.assertEqual(right("1. *anh*"), [["anh"]])
        self.assertEqual(right("2. *Em tên gì?* A reason with *gì*."), [["Em tên gì?"]])

    def test_more_answers(self):
        self.assertEqual(right("1. *Chị tên là Hoa.* Also right: *Tên chị là Hoa.*"), [["Chị tên là Hoa."], ["Tên chị là Hoa."]])
        self.assertEqual(right("1. *Fēlīx sum.* or *Mihi nōmen est Fēlīx.*"), [["Fēlīx sum."], ["Mihi nōmen est Fēlīx."]])
        self.assertEqual(right("1. *a*. Cũng đúng: *an*.", learner="vi"), [["a"], ["an"]])

    def test_an_answer_for_each_gap(self):
        self.assertEqual(right("4. *a*, *She's*. *Woman* is a word.", 2), [["a", "She’s"]])
        self.assertEqual(right("4. *a*.", 2), [])

    def test_free_answer(self):
        self.assertEqual(right("1. *Trà đá*, iced tea."), [["Trà đá"]])
        self.assertEqual(right("2. Milk."), [])


class Blocks(unittest.TestCase):
    def test_spans(self):
        self.assertEqual(web.spans("Say *{日本|にほん}* ___ **now**"), ["Say ", {"target": [{"ruby": ["日本", "にほん"]}]}, " ", {"blank": 3}, " ", {"strong": ["now"]}])

    def test_talk(self):
        b = one("::: talk Hello\nanna: Dạ! | Yes! | dạ = yes\n:::")
        self.assertEqual(b["rows"], [{"who": "anna", "text": ["Dạ!"], "meaning": ["Yes!"], "glosses": [{"text": ["dạ"], "meaning": ["yes"]}]}])

    def test_talk_without_a_translation(self):
        b = one("::: talk Hello\nanna: Dạ! | | dạ = yes\nanna: Chào!\n:::")
        self.assertEqual([(x["text"], x["meaning"], x["glosses"]) for x in b["rows"]], [(["Dạ!"], [], [{"text": ["dạ"], "meaning": ["yes"]}]), (["Chào!"], [], [])])

    def test_words(self):
        b = one("::: words People\n你好 (nǐ hǎo) | hello | *你好！* | hello-1\n:::")
        self.assertEqual(b["rows"], [{"text": ["你好"], "reading": ["nǐ hǎo"], "meaning": ["hello"], "example": [{"target": ["你好！"]}], "picture": "hello-1"}])

    def test_pattern(self):
        b = one("::: pattern\nEm | tên | gì?\nyou | name | what\n+ Em | tên | là Anna.\n+ Em\n:::")
        self.assertEqual((b["parts"], b["meanings"]), ([["Em"], ["tên"], ["gì?"]], [["you"], ["name"], ["what"]]))
        self.assertEqual(b["more"], [[["Em"], ["tên"], ["là Anna."]], [["Em"], [], []]])

    def test_a_pattern_with_an_empty_part(self):
        b = one("::: pattern\n | come | ti chiami?\n | how | you call yourself\n+ e | come | ti chiami?\n:::")
        self.assertEqual((b["parts"], b["more"][0][0]), ([[], ["come"], ["ti chiami?"]], ["e"]))

    def test_song(self):
        b = web.block(lesson.Block("song", "Min", ["One"], ["min, tâd | one, two", "", "neder | nine", "by: Language3"]), "en")
        self.assertEqual((b["title"], b["meaning"], b["by"]), (["Min"], ["One"], ["Language3"]))
        self.assertEqual(b["verses"], [[{"text": ["min, tâd"], "meaning": ["one, two"]}], [{"text": ["neder"], "meaning": ["nine"]}]])

    def test_strokes(self):
        lines = ["口 | kǒu | mouth | Three strokes.", "word: 你好 | nǐ hǎo | hello"]
        b = web.block(lesson.Block("strokes", "Two", lines=lines), "en", "zh")
        self.assertEqual(b["rows"], [{"text": ["口"], "reading": ["kǒu"], "meaning": ["mouth"], "about": ["Three strokes."]}])
        self.assertEqual(b["words"], [{"form": "word", "text": ["你好"], "reading": ["nǐ hǎo"], "meaning": ["hello"], "letters": []}])
        b = web.block(lesson.Block("strokes", "Two", lines=["word: mellon | friend | malta, númen with o"]), "en", "sjn")
        self.assertEqual((b["words"][0]["meaning"], b["words"][0]["letters"]), (["friend"], ["malta, númen with o"]))

    def test_exercise(self):
        b = one("::: exercise A\nChoose.\nlisten: x / y\nbank: a / b\n1. ___\n2. ___ c\n= 1. *a*\n= 2. *b*\n:::")
        self.assertEqual(b["bank"], [["a"], ["b"]])
        self.assertEqual([x["heard"] for x in b["items"]], [["x"], ["y"]])
        self.assertEqual([x["answer"]["right"] for x in b["items"]], [[[["a"]]], [[["b"]]]])
        self.assertEqual(b["text"][0]["rows"], [["Choose."]])

    def test_recall(self):
        b = web.block(lesson.Block("recall", lines=["You see a man of 40. | *Em chào anh.*", ""]), "en")
        self.assertEqual(b["rows"], [{"text": ["You see a man of 40."], "answer": [{"target": ["Em chào anh."]}]}])

    def test_real(self):
        b = one("::: real chat | Lan\nChào!\nChào em! | me\n:::")
        self.assertEqual((b["form"], b["title"], b["rows"]), ("chat", ["Lan"], [{"text": ["Chào!"]}, {"text": ["Chào em!"], "me": True}]))

    def test_the_strokes_of_the_signs(self):
        def drawn(target, *rows):
            return web.drawn(mock.Mock(blocks=[lesson.Block("signs", lines=[*rows, "word: x | y | z | tinco"])]), target)
        self.assertEqual([len(x["strokes"]) for x in drawn("zh", "口 | kǒu | mouth", "龘 | dá | dragons").values()], [3])
        found = drawn("sjn", "númen with a | na | sun", "dấu e | e | ")
        self.assertEqual({k: "under" in v for k, v in found.items()}, {"númen with a": False, "dấu e": True})
        self.assertEqual(drawn("el", "α | a | alpha"), {})

    def test_the_meaning_of_a_word_in_a_real(self):
        """The meaning is not the second part of the line."""
        rows = one("::: real menu | Trà\ntrà đá | 5.000 | đá = ice\ntrà | trà = tea\n:::")["rows"]
        self.assertEqual(rows, [{"text": ["trà đá"], "second": ["5.000"], "glosses": [{"text": ["đá"], "meaning": ["ice"]}]}, {"text": ["trà"], "glosses": [{"text": ["trà"], "meaning": ["tea"]}]}])


class Units(unittest.TestCase):
    def test_all_units(self):
        """Each block of each unit has a form, and its data can go into a file."""
        for folder in FOLDERS:
            book = Book(folder)
            for x in book.lessons:
                with self.subTest(x.path):
                    data = web.unit(book, x)
                    self.assertEqual(data, json.loads(json.dumps(data)))
                    self.assertEqual([b["skill"] for b in data["blocks"] if b["kind"] == "step"], list(lesson.SKILLS))
                    self.assertTrue(all(b["track"] in data["tracks"] for b in data["blocks"] if "track" in b))
                    for b in data["blocks"]:
                        if b["kind"] == "talk":
                            self.assertEqual(len(b["rows"]), len(data["tracks"][b["track"]]["lines"]))

    def test_an_edition(self):
        """An edition and its complete text give the same files, and no file has a string of the core."""
        folders = [x for x in FOLDERS if any(x.glob("[0-9][0-9].txt"))][:1]
        with tempfile.TemporaryDirectory() as t, contextlib.chdir(ROOT):
            t = pathlib.Path(t)
            for folder in folders:
                with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(sys, "argv", ["edition", str(folder.relative_to(ROOT)), "--out", str(t / "books")]):
                    edition.main()
                for source, out in ((str(folder.relative_to(ROOT)), "a"), (str(t / "books"), "b")):
                    with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(sys, "argv", ["web", source, "--out", str(t / out)]):
                        web.main()
                files = sorted(x.relative_to(t / "a") for x in (t / "a").rglob("*.json"))
                self.assertTrue(files)
                for x in files:
                    self.assertEqual((t / "a" / x).read_bytes(), (t / "b" / x).read_bytes(), x)
                # A copy of the edition without its first unit text has strings that are missing.
                here = folder.relative_to(ROOT)
                for x in (folder, edition.core_of(folder)):
                    shutil.copytree(x, t / "copy" / x.relative_to(ROOT))
                for x in ("learners", "levels", "press", "pictures"):
                    (t / "copy" / x).symlink_to(ROOT / x)
                (t / "copy" / here / "01.txt").write_text("")
                with contextlib.chdir(t / "copy"), mock.patch.object(sys, "argv", ["web", str(here), "--out", str(t / "c")]), self.assertRaises(SystemExit) as stop:
                    web.main()
                self.assertIn("strings are missing", str(stop.exception))

    def test_sound(self):
        book = Book(FOLDERS[0])
        with tempfile.TemporaryDirectory() as folder:
            book.audio = pathlib.Path(folder)
            track = {"id": "01-01", "lines": [{"text": "a"}]}
            self.assertIsNone(web.sound(book, track))
            (book.audio / "01-01.m4a").write_bytes(b"")
            times = book.audio / "01-01.json"
            times.write_text(json.dumps({"cues": [{"text": "a", "start": 1, "end": 2}], "speakers": {"x": {"credit": "A voice"}}}))
            self.assertEqual(web.sound(book, track), {"file": f"{book.name}/01-01.m4a", "times": [[1, 2]], "credit": ["A voice"]})
            self.assertIsNotNone(web.sound(book, {"id": "01-01", "lines": [{"text": "“a”"}]}))
            times.write_text(json.dumps({"cues": [{"text": "b", "start": 1, "end": 2}]}))
            self.assertIsNone(web.sound(book, track))


if __name__ == "__main__":
    unittest.main()
