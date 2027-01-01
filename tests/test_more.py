"""The word pages at the end of a unit."""

import pathlib
import tempfile
import unittest

import yaml

from press import check, method, more
from press.book import Book
from press.epub import Epub
from press.lesson import LessonError
from press.levels import found_in
from press.typ import Writer

UNIT = """---
unit: {n}
title: Hi!
subtitle: Chào
goals: [chào]
---

## words: Từ

::: words Từ
{word} | /x/ nghĩa | *{word}*
:::
"""
PAGE = """# At the counter

## Sweet things
cookie (/ˈkʊki/) | two cookies to go
go (/ɡoʊ/, *went*) | I *went* home.

## Money
> Cash or a credit card?
cash (/kæʃ/)
credit card (/ˈkredɪt ˌkɑːrd/)

? fill
1. Two ___, please. = cookies
2. Cash or ___? = credit card
"""
GLOSS = "At the counter = Ở quầy\nSweet things = đồ ngọt\nMoney = tiền\ncookie = bánh quy\ngo = đi\ncash = tiền mặt\ncredit card = thẻ tín dụng\n"


class More(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))

    def write(self, path, text):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def book(self, page=PAGE, gloss=GLOSS, level="a1", words=("hello", "tea")):
        folder = f"books/en/vi/{level}"
        self.write(f"{folder}/book.yaml", yaml.safe_dump({"name": level, "target": "en", "learner": "vi", "title": "T", "subtitle": "S", "own_name": "English", "level": level[:2].upper(), "people": {"an": {"name": "An", "voice": "f1"}}}))
        for n, word in enumerate(words, 1):
            self.write(f"{folder}/{n:02}.md", UNIT.format(n=n, word=word))
        if page:
            self.write(f"books/en/more/{level}/01.txt", page)
        if gloss:
            self.write(f"learners/vi/more/en/{level}/01.txt", gloss)
        return Book(self.root / folder)

    def faults(self, *args, before=(), **more):
        return [m for _, m in check.page_faults(self.book(*args, **more), before)]

    def test_the_parts_of_a_page(self):
        p = self.book().lessons[0].more
        self.assertEqual([(g.title, g.gloss, [w.word for w in g.words]) for g in p.groups], [("Sweet things", "đồ ngọt", ["cookie", "go"]), ("Money", "tiền", ["cash", "credit card"])])
        self.assertEqual((p.words[0].reading, p.words[0].phrase, p.words[0].gloss), ("/ˈkʊki/", "two cookies to go", "bánh quy"))
        self.assertEqual((p.kind, p.items[1][1:]), ("fill", ("Cash or ___?", "credit card")))

    def test_a_good_page_has_no_fault(self):
        self.assertEqual(self.faults(), [])

    def test_a_page_needs_its_file_and_its_meanings(self):
        self.assertIsNone(self.book().lessons[1].more)
        (self.root / "learners/vi/more/en/a1/01.txt").unlink()
        self.assertIsNone(self.book(gloss="").lessons[0].more)

    def test_a_line_that_is_wrong(self):
        for page in (PAGE.replace("? fill", "? sing"), PAGE.replace(" = cookies", ""), PAGE.replace("# At the counter\n", ""), PAGE.replace("to go\n", "to go | more\n")):
            with self.assertRaises(LessonError):
                more.read(self.write("x.txt", page))
        for gloss in ("cookie\n", "cookie = \n", "cookie = a\ncookie = b\n"):
            with self.assertRaises(LessonError):
                more.glosses(self.write("x.txt", gloss))

    def test_a_word_without_a_meaning(self):
        self.assertIn("cash has no meaning", self.faults(gloss=GLOSS.replace("cash = tiền mặt\n", ""))[0])
        self.assertIn("cake is not on the page", self.faults(gloss=GLOSS + "cake = bánh kem\n")[0])

    def test_a_word_that_the_reader_has(self):
        self.assertEqual(self.faults(words=("hello", "cookie")), ["unit 2 of a1 teaches cookie; take another word"])
        before = self.book(words=("cash",))
        self.assertEqual(self.faults(before=[before], level="a2", page=PAGE, gloss=GLOSS)[0], "unit 1 of a1 teaches cookie; take another word")

    def test_a_phrase_without_the_word(self):
        self.assertIn("no phrase has a form of cookie", self.faults(PAGE.replace("two cookies", "two teas"))[0])
        self.assertIn("no phrase has a form of go", self.faults(PAGE.replace("*went*", "went"))[0])

    def test_a_page_that_is_too_long(self):
        words = [f"w{chr(97 + i // 26)}{chr(97 + i % 26)}" for i in range(70)]
        page = PAGE.replace("## Money", "".join(f"{w} | my {w}\n" for w in words) + "\n## Money")
        self.assertEqual(self.faults(page, GLOSS + "".join(f"{w} = x\n" for w in words)), ["74 words with their phrases are more than one page"])

    def test_what_to_look_at(self):
        self.book(level="a2", page="", gloss="", words=("cookie",))
        look = [m for _, m in method.pages(self.book(words=("hello", "two cards to go")))]
        self.assertEqual(look[0], "unit 1 of a2 teaches cookie")
        self.assertIn("no unit has home, i before this page", look)

    def test_the_words_count_as_words_to_know(self):
        use, know, *_ = found_in([self.book()])
        self.assertNotIn("cookie", use)
        self.assertLessEqual({"cookie", "credit card"}, know)

    def test_the_book_shows_the_page(self):
        book = self.book()
        w = Writer(book)
        page = w.more(book.lessons[0].more, 1)
        self.assertIn("more-page(", page)
        self.assertEqual(w.key, [(1, "Thêm từ", ["*cookies*", "*credit card*"])])
        self.assertEqual(w.more(book.lessons[1].more, 2), "none")
        self.assertIn("cookie", [x[0] for x in book.wordlist()])
        html = Epub(book).more(book.lessons[0].more, 1)
        for text in ("two cookies to go", "bánh quy", "I went home.", "Từ nào còn thiếu?"):
            self.assertIn(text, html)


if __name__ == "__main__":
    unittest.main()
