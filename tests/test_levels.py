"""Tests of the level files and of the check of a book against its level."""

import contextlib
import io
import pathlib
import re
import tempfile
import unittest

import yaml

from press import levels
from press.book import Book

ROOT = pathlib.Path(__file__).parent.parent
TARGETS = sorted(x.stem for x in levels.FILES.glob("*.yaml"))
SKILLS = ["listen", "read", "talk", "tell", "write", "mediate"]
SMALL = {"a1": {"size": {"units": 2, "words": {"use": 4, "know": 6}}, "can": {"talk": {"a1-greet": "Greet."}}, "points": {"a1-la": "Say who you are."}},
         "a2": {"size": {"units": 2, "words": {"use": 10, "know": 15}}, "can": {"talk": {"a2-plan": "Plan."}}, "points": {"a2-hon": "Compare."}}}


def unit(n, covers):
    return f"---\nunit: {n}\ntitle: T\ncovers: [{', '.join(covers)}]\n---\n\n::: words A\nchào {n} | hello\n:::\n\n::: talk B\nan: Chào em. | Hello. | em = you; chào {n} = hello\n:::\n"


class Files(unittest.TestCase):
    def test_every_level_has_all_parts(self):
        for target in TARGETS:
            text = (levels.FILES / f"{target}.yaml").read_text(encoding="utf-8")
            data = yaml.safe_load(text)
            with self.subTest(target):
                self.assertEqual((data["target"], list(data["levels"])[-1]), (target, data["highest"]))
                keys = re.findall(r"^ +((?:[abc][12]|f[1-4])-[a-z0-9-]+):", text, re.M)
                self.assertEqual(len(keys), len(set(keys)), "a name stands two times")
                self.assertEqual(len(keys), sum(len(levels.points(x)) for x in data["levels"].values()))
                for name, level in data["levels"].items():
                    self.assertTrue(all(k.startswith(name + "-") for k in levels.points(level)))
                    self.assertTrue(all(levels.points(level).values()))
                    self.assertEqual(list(level["can"]), [s for s in SKILLS if s in level["can"]])
                    self.assertTrue(level["topics"])
                    self.assertEqual("mediate" in level["can"], name[0] in "bc" or name in ("f3", "f4"))
                    self.assertTrue(all(n > 0 for n in levels.size(data["levels"], name).values()), f"{name} is not larger than the level before")


class Check(unittest.TestCase):
    def book(self, folder, units, level="A1"):
        folder.mkdir(parents=True)
        (folder / "book.yaml").write_text(yaml.safe_dump({"name": "x", "target": "vi", "learner": "en", "title": "T", "subtitle": "S", "own_name": "V", "level": level, "people": {"an": {"name": "An", "voice": "f1"}}}))
        for n, covers in enumerate(units, 1):
            (folder / f"{n:02}.md").write_text(unit(n, covers), encoding="utf-8")
        return Book(folder)

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = pathlib.Path(t.name)

    def test_a_book_in_work_only_reports(self):
        faults, lines = levels.compare([self.book(self.root / "a1", [["a1-greet"]])], SMALL)
        self.assertEqual(faults, [])
        self.assertIn("1 of 2 units, 1 of 2 points, 1 of 4 words to use, 2 of 6 words to know", lines[0])
        self.assertIn("  missing: a1-la", lines)

    def test_a_finished_book_has_all_points(self):
        faults, _ = levels.compare([self.book(self.root / "a1", [["a1-greet"], []])], SMALL)
        self.assertEqual(len(faults), 1)
        self.assertIn("a1-la", faults[0])
        faults, _ = levels.compare([self.book(self.root / "x/a1", [["a1-greet"], ["a1-la"]])], SMALL)
        self.assertEqual(faults, [])

    def test_a_name_that_no_level_has(self):
        faults, lines = levels.compare([self.book(self.root / "a1", [["a1-gret", "a2-plan"]])], SMALL)
        self.assertEqual(len(faults), 1)
        self.assertIn("a1-gret", faults[0])
        self.assertIn("  from another level: a2-plan", lines)

    def test_the_folder_names_the_level(self):
        self.assertEqual(levels.level_of(self.book(self.root / "a2", [[]])), "a2")
        self.assertEqual(levels.level_of(self.book(self.root / "en", [[]], "F1")), "f1")
        self.assertEqual(levels.level_of(self.book(self.root / "f3-2", [[]])), "f3")
        self.assertEqual(levels.level_of(self.book(self.root / "f4", [[]])), "f4")
        self.assertEqual(len(levels.compare([self.book(self.root / "b1", [[]])], SMALL)[0]), 1)

    def test_a_second_level_counts_only_its_own_words(self):
        self.assertEqual(levels.size(SMALL, "a2"), {"words to use": 6, "words to know": 9})

    def test_words_of_the_book_before_do_not_count_again(self):
        self.book(self.root / "a1", [["a1-greet"], []])
        book = self.book(self.root / "a2", [["a2-plan"], [], ["a2-hon"]])      # the units 1 and 2 have words that the first book has too
        faults, lines = levels.compare([book], SMALL)
        self.assertEqual(faults, [])
        self.assertIn("1 of 6 words to use, 1 of 9 words to know", lines[0])

    def test_the_books_before_a_book(self):
        books = [self.book(self.root / x, [[]]).folder for x in ("a1", "a2", "b1-1", "b1-2")]
        self.assertEqual([levels.earlier(x) for x in books], [books[:n] for n in range(4)])
        self.assertEqual(levels.earlier(self.book(self.root / "en", [[]], "A2").folder), [])

    def test_two_parts_are_one_level(self):
        a, b = self.book(self.root / "a2-1", [["a2-plan"]]), self.book(self.root / "a2-2", [["a2-hon"]])
        self.assertEqual(levels.parts(a.folder), (a.folder, b.folder))
        self.assertEqual(levels.compare([a, b], SMALL)[0], [])

    def test_the_books_of_this_repository(self):
        folders = [x.parent for x in sorted((ROOT / "books").glob("**/book.yaml"))]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(levels.main(folders), 0, out.getvalue())


if __name__ == "__main__":
    unittest.main()
