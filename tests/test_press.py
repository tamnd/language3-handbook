"""Tests of the parser, the tracks and the puzzle."""

import json
import pathlib
import re
import shutil
import tempfile
import unicodedata
import unittest
import zipfile
from unittest import mock

import typst
import yaml

from press import check, lesson, order, puzzle, script, strokes, tracks
from press.__main__ import FACES, cause_first, small_fonts, some
from press.book import AUTHOR, Book, translated
from press.epub import OWN, Epub
from press.typ import Writer, german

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
        self.assertEqual(lesson.inline("***Mày***: you"), [("strong", [("target", [("text", "Mày")])]), ("text", ": you")])
        self.assertEqual(lesson.inline("***Mày* is you.**"), [("strong", [("target", [("text", "Mày")]), ("text", " is you.")])])

    def test_a_star_with_no_partner(self):
        for text, loose in (("*a* and **b *c***", False), ("***a***", False), ("**a***b* c", False), ("**a *b***", False), ("* word | *Le suilon.*", False), ("[a](https://x.org/10*.html)", False), ("*a* and *b", True), ("**a* b", True), ("= 1. a*", True)):
            self.assertEqual(check.loose_star(text), loose, text)

    def test_a_link_with_brackets_in_its_address(self):
        url = "https://it.wikipedia.org/wiki/Ben-Hur_(film_1959)"
        self.assertEqual(lesson.inline(f"See [Ben-Hur]({url}) (1959)."), [("text", "See "), ("link", ("Ben-Hur", url)), ("text", " (1959).")])

    def test_exercise(self):
        intro, items, answers, bank, heard = lesson.task_parts(["Choose.", "bank: a / b", "1. ___ x", "2. y", "= 1. a", "= 2. b"])
        self.assertEqual((intro, items, answers, bank, heard), (["Choose."], ["___ x", "y"], ["1. a", "2. b"], ["a", "b"], []))

    def test_a_colon_in_the_head(self):
        """A goal with a colon is text. YAML alone reads a dictionary or stops."""
        head = lesson.head('unit: 1\ntitle: Rain: a day\ngoals:\n  - say one thing: *I am here*\n  - "ask: why"\n  - wait')
        self.assertEqual((head["title"], head["goals"]), ("Rain: a day", ["say one thing: *I am here*", "ask: why", "wait"]))
        for text, line in (("unit: 1\ngoals:\n  - {a: b}", 4), ("unit: 1\ntitle: [a", 3)):
            with self.assertRaisesRegex(lesson.LessonError, f"^x.md:{line}: "):
                lesson.head(text, "x.md")

    def test_a_thing_from_life(self):
        """The meaning of a word is not the second part of the line."""
        b = lesson.blocks(["::: real note", "text | word = meaning", "price | 20", "hello | me | a = b | c = d", ":::"])[0]
        self.assertEqual(lesson.real_parts(b)[2], [("text", "", "word = meaning"), ("price", "20", ""), ("hello", "me", "a = b; c = d")])

    def test_parts_of_a_pattern_that_change(self):
        rows = [["Anh", "tên", "gì"], ["you", "name", "what"], ["Em", "tên", "gì?"]]
        self.assertEqual(lesson.changes(rows), [True, False, False])
        self.assertEqual(lesson.changes(rows[:2]), [True, True, True])

    def test_a_table_has_no_voice(self):
        book = Book(ROOT / "books/vi/en/a1")
        table = lesson.blocks(["| a | b |", "| --- | --- |", "| c | d |"])[0]
        self.assertEqual((table.kind, tracks.lines_of(table, book)), ("table", []))

    def test_a_table_can_have_empty_cells(self):
        """An empty cell in the corner keeps its column, and a head with only empty cells is no head."""
        rows = lambda *lines: lesson.blocks([lines[0], "| --- | --- | --- |", *lines[1:]])[0].lines
        self.assertEqual(rows("| | he | she |", "| near | hic | haec |"), [["", "he", "she"], ["near", "hic", "haec"]])
        self.assertEqual(rows("|| he | she |", "| near | hic ||", "| far |"), [["", "he", "she"], ["near", "hic", ""], ["far", "", ""]])
        self.assertEqual(rows("| | | |", "| 1 | 2 | 3 |"), [["", "", ""], ["1", "2", "3"]])
        book = Book(ROOT / "books/vi/en/a1")
        plain, headed = (lesson.blocks([x, "| --- | --- |", "| 1 | 2 |"])[0] for x in ("| | |", "| | b |"))
        self.assertEqual([Writer(book).b_table(x, 1).startswith("#plaintable(head: true") for x in (plain, headed)], [False, True])
        self.assertEqual(["<thead>" in Epub(book).b_table(x, 1) for x in (plain, headed)], [False, True])

    def test_a_line_after_the_sounds_stays_with_them(self):
        """In Korean unit 6, the line about two sounds stood alone at the left, over the cards to play."""
        book = Book(ROOT / "books/vi/en/a1")
        parts = lambda *lines: [x.endswith("glue: true)") for x in re.split(r" \+ (?=[nwa]\()", Writer(book).items(lesson.blocks(lines), 1))]
        self.assertEqual(parts("::: say", "a | b", ":::", "About a.", "::: role", "You", "- Ask.", ":::"), [True, False, False])
        self.assertEqual(parts("Now play it.", "::: role", "You", "- Ask.", ":::"), [True, False])


class Song(unittest.TestCase):
    TEXT = ["::: song *Ad corvum* | At the raven", "corve, veni | raven, come", "corve, mane | raven, stay", "", "nox est | it is night", "by: Language 3.0, CC BY-SA 4.0", ":::"]

    def faults(self, lines):
        book = Book(ROOT / "books/vi/en/a1")
        unit = book.lessons[0]
        return [text for _, text in check.faults(book, lesson.Lesson(unit.path, unit.head, [*unit.blocks, *lesson.blocks(lines)]))]

    def test_verses(self):
        verses, by = lesson.song_parts(lesson.blocks(self.TEXT)[0].lines)
        self.assertEqual(([len(v) for v in verses], verses[1], by), ([2, 1], [("nox est", "it is night")], "Language 3.0, CC BY-SA 4.0"))

    def test_the_voice_waits_after_a_verse(self):
        lines = tracks.lines_of(lesson.blocks(self.TEXT)[0], Book(ROOT / "books/vi/en/a1"))
        self.assertEqual([(text, gap) for _, text, gap in lines], [("corve, veni", 0.9), ("corve, mane", 1.8), ("nox est", 1.8)])

    def test_check(self):
        self.assertEqual(self.faults(self.TEXT), [])
        self.assertIn("a line of a song has its translation after it", self.faults([*self.TEXT[:1], "corve, veni", *self.TEXT[2:]]))
        self.assertTrue(any("by:" in x for x in self.faults([*self.TEXT[:-2], ":::"])))
        self.assertTrue(any("title" in x for x in self.faults(["::: song", *self.TEXT[1:]])))


class Talk(unittest.TestCase):
    LINES = ["::: talk On the bus", "an: Chào em.", "minh: Dạ, em chào anh. | | dạ = yes", ":::"]

    def book(self, level="A1", **head):
        book = Book(ROOT / "books/vi/en/a1")
        book.people = dict(zip(("an", "minh"), book.people.values()))
        book.level, book.translated = level, translated(level, head)
        return book

    def faults(self, rows, *level, **head):
        return [text for _, text in check.faults(self.book(*level, **head), lesson.Lesson(pathlib.Path("01.md"), {"unit": 1}, lesson.blocks(rows))) if "gloss" in text or "meaning" in text]

    def test_a_part_of_a_book(self):
        self.assertEqual((some("7-12"), some("7")), ((7, 12), (7, 7)))

    def test_the_first_levels_need_a_translation(self):
        self.assertEqual(self.faults(self.LINES), ["this line has no meaning"] * 2)
        self.assertEqual(self.faults(self.LINES, "B1"), ["this line has no meaning"] * 2)

    def test_the_later_levels_need_none(self):
        self.assertEqual([self.faults(self.LINES, x) for x in ("B2", "C1", "C2", "F3", "F4")], [[]] * 5)
        self.assertEqual(self.faults(self.LINES, "B1", lines="target"), [])

    def test_a_gloss_in_the_place_of_the_meaning(self):
        self.assertEqual(len(self.faults(["::: talk", "an: Dạ. | dạ = yes", ":::"], "B2")), 1)
        self.assertEqual(len(self.faults(["::: story T", "Dạ. | | dạ = yes", ":::"], "B2")), 1)

        self.assertEqual(len(self.faults(["::: talk", "an: Dạ. | dạ = yes", ":::"])), 1)
        self.assertEqual(len(self.faults(["::: story T", "Dạ. | Yes. | dạ = yes", ":::"])), 1)

    def test_the_pages_have_no_empty_translation(self):
        book, b = self.book("B2"), lesson.blocks(self.LINES)[0]
        book.record = lambda name: None
        self.assertTrue(Writer(book).b_talk(b, 1).endswith(", translation: [])"))
        self.assertIn("yes", Writer(book).b_talk(b, 1))
        page = Epub(book).b_talk(b, book.lessons[0])
        self.assertNotIn('class="meaning"', page)
        self.assertIn("yes", page)
        self.assertEqual([x for _, x, _ in tracks.lines_of(b, book)], ["Chào em.", "Dạ, em chào anh."])


class Sign(unittest.TestCase):
    def test_the_title_does_not_stand_two_times(self):
        def title(head):
            return lesson.real_parts(lesson.blocks([head, "QUÁN CHÚ BẢY", "HÔM NAY", ":::"])[0])[1]
        self.assertEqual(title("::: real sign | Quán Chú Bảy"), "")
        self.assertEqual(title("::: real sign | Over the door"), "Over the door")

    def test_a_meaning_is_not_in_the_language_of_the_book(self):
        book = Book(ROOT / "books/ja/en/a1")
        book.learner = "zh"
        self.assertRegex(Writer(book).with_words("ミルク = 牛奶"), r"^\[#\[.*kana\[.*ミルク.*\]\] = #\[.*牛奶.*\]\]$")      # without the # the reader sees the brackets
        page = "".join(Epub(book).b_signs(lesson.blocks(["::: signs", "ミ | mi | 米 |  | ミルク = 牛奶", ":::"])[0], book.lessons[0]))
        self.assertIn("</strong> 米</p>", page)
        self.assertIn("ミルク</span> = 牛奶</p>", page)


class NoTitle(unittest.TestCase):
    def test_the_title_of_a_story_can_stand_alone(self):
        book, b = Book(ROOT / "books/en/vi/b2-1"), lesson.blocks(["::: story Snow", "It snowed.", ":::"])[0]
        self.assertIn("translation: []", Writer(book).b_story(b, 1))
        self.assertNotIn('<p class="m">', Epub(book).b_story(b, book.lessons[0]))


class Pattern(unittest.TestCase):
    def test_a_part_can_be_empty(self):
        rows = lesson.pattern_rows(["Tôi | uống | trà", "I | drink | tea", "+ | uống | trà", "+  |  | trà", "+ Tôi |  | trà", "+ Tôi | uống |", "+ {茶|ちゃ} | を"])
        self.assertEqual(rows[2:], [["", "uống", "trà"], ["", "", "trà"], ["Tôi", "", "trà"], ["Tôi", "uống", ""], ["{茶|ちゃ}", "を", ""]])


class Exercise(unittest.TestCase):
    def test_short_answers(self):
        heard = ["listen: a / b", "1. ___", "2. ___"]
        self.assertTrue(lesson.short_answers([*heard, "= 1. *tea*", "= 2. 三十五"]))
        self.assertFalse(lesson.short_answers([*heard, "= 1. *tea*", "= 2. She says that it is late."]))
        self.assertFalse(lesson.short_answers(["1. ___", "= 1. tea"]))


class Meanings(unittest.TestCase):
    def test_a_word_with_two_meanings(self):
        with tempfile.TemporaryDirectory() as t:
            folder = pathlib.Path(t) / "vi/en/a1"
            shutil.copytree(ROOT / "books/vi/en/a1", folder)
            for name, rows in (("01.md", "xoa | one | *Xoa.*"), ("02.md", "xoa | two | *Xoa.*\nxoa | one | *Xoa.*")):
                path = folder / name
                path.write_text(path.read_text(encoding="utf-8").replace("::: words ", f"::: words More\n{rows}\n:::\n\n::: words ", 1), encoding="utf-8")
            found = {lesson.plain(w): m for w, _, m in Book(folder, ROOT / "pictures").wordlist()}
            self.assertEqual(found["xoa"], [("one", 1), ("two", 2)])


class LinePicture(unittest.TestCase):
    def test_a_whole_line_stands_below_its_word(self):
        with tempfile.TemporaryDirectory() as t:
            folder = pathlib.Path(t) / "sjn/en/f2"
            shutil.copytree(ROOT / "books/sjn/en/f2", folder)
            book = Book(folder, ROOT / "pictures")
            self.assertEqual([book.wide(x) for x in ("word-teng-line-4", "word-teng-daer", "", None)], [True, False, False, False])
            block = next(b for x in book.lessons for b in x.blocks if b.kind == "words" and "word-teng-line-4" in "".join(b.lines))
            self.assertIn("wide: true", Writer(book).b_words(block, 6))

    def test_a_long_word_tells_the_page_to_make_it_fit(self):
        book = Book(ROOT / "books/de/en/a1", ROOT / "pictures")
        block = next(b for x in book.lessons for b in x.blocks if b.kind == "words" and any(line.startswith("Entschuldigung") for line in b.lines))
        text = Writer(book).b_words(block, 1)
        self.assertEqual((text.count('long: "Entschuldigung"'), 'long: ""' in text), (1, True))


class Check(unittest.TestCase):
    def found(self, folder, *change):
        """The faults of the first unit of a book after each change, `(old, new)`."""
        with tempfile.TemporaryDirectory() as t:
            copy = pathlib.Path(t) / folder
            shutil.copytree(ROOT / "books" / folder, copy)
            path = copy / "01.md"
            text = path.read_text(encoding="utf-8")
            for old, new in change:
                self.assertIn(old, text)
                text = text.replace(old, new, 1)
            path.write_text(text, encoding="utf-8")
            book = Book(copy, ROOT / "pictures")
            lines = text.split("\n")
            return [(lines[n - 1], message) for n, message in check.faults(book, book.lessons[0])]

    def test_the_line_of_each_fault(self):
        self.assertEqual(self.found("vi/en/a1"), [])
        end = "\n::: can"
        for line, block in (("a | b | c | d", "::: ladder\n%s\n:::\n"), ("a | b | c", "::: real note\n%s\n:::\n"), ("a | you", "::: real chat\n%s\n:::\n"),
                            ("1. 1. ___ a", "::: try\n%s\n:::\n"), ("2. 2. b", "1. a\n%s\n")):
            self.assertEqual([x for x, _ in self.found("vi/en/a1", (end, "\n" + block % line + end))], [line])
        for block in ("::: ladder\na | b | c\n:::\n", "::: real chat\na | me\nb | c = d\n:::\n", "::: try\n1. 2. b\n:::\n"):
            self.assertEqual(self.found("vi/en/a1", (end, "\n" + block + end)), [])

    def raw(self, *lines):
        """The number of each line with a bar that no page sets, and the message."""
        found = check.faults(Book(ROOT / "books/vi/en/a1"), lesson.Lesson(pathlib.Path("01.md"), {"unit": 1}, lesson.blocks(list(lines))))
        return [(n, x) for n, x in found if "prints" in x or "not print" in x]

    def test_a_gloss_in_a_block_that_sets_none(self):
        line = "Phở nóng. | nóng = hot"
        for kind in ("first", "next", "culture T", "task T", "note T", "smile T", "role", "write T", "sources", "big", "try T", "exercise T"):
            (n, message), = self.raw("::: " + kind, "One line.", line, ":::")
            self.assertEqual(n, 3, kind)
            self.assertIn(f"a block {kind.split()[0]} sets no gloss, so the page prints `| nóng = hot`", message)
        for row in ("- " + line, "1. " + line, "= 1. " + line, "= " + line, "listen: " + line, "Nóng. | | nóng = hot"):
            self.assertEqual([n for n, _ in self.raw("::: exercise T", row, ":::")], [2], row)

    def test_a_gloss_outside_of_the_blocks(self):
        for row in ("Phở. | phở = soup", "- Phở. | phở = soup", "1. Phở. | phở = soup", "### Phở | phở = soup"):
            (n, message), = self.raw("", row)
            self.assertEqual(n, 2, row)
            self.assertIn("the text of a unit sets no gloss", message)

    def test_a_part_that_the_book_does_not_print(self):
        for kind, row in (("examples", "a | b | c = d"), ("can", "I can. | a | c = d"), ("tones", "a | b | c | 3 1 | d"), ("pitch", "a | b | c | H | d")):
            (n, message), = self.raw("::: " + kind, row, ":::")
            self.assertEqual(n, 2, kind)
            self.assertIn("the book does not print", message)
        self.assertEqual([n for n, _ in self.raw("::: real note | Title | c = d", "a", ":::")], [1])

    def test_a_bar_without_a_gloss(self):
        self.assertIn("the page prints the bar", self.raw("::: culture T", "one | two", ":::")[0][1])
        for rows in (["::: exercise T", "1. ___", "= 1. *Noc-te di- | ēqu' e-go*", ":::"], ["::: culture T", "| a | b = c |", "| --- | --- |", "| d | e |", ":::"],
                     ["| a | b = c |", "| --- | --- |"], ["::: note T", "{日本|にほん} a = b", ":::"], ["::: real chat", "a | me", "b | c = d", ":::"],
                     ["::: mistake", "no: Est meum | mori.", ":::"], ["::: story T", "a | b = c", ":::"], ["::: signs", "女 | nǚ | woman | about | 女人 = woman", ":::"], ["::: words", "a | b | *c* = d", ":::"]):
            self.assertEqual(self.raw(*rows), [], rows)

    def test_a_colon_in_a_goal_needs_quotes(self):
        self.assertEqual([x for x, _ in self.found("vi/en/a1", ("goals:\n", "goals:\n  - say: hello\n"))], ["  - say: hello"])
        self.assertEqual(self.found("vi/en/a1", ("goals:\n", 'goals:\n  - "say: hello"\n')), [])

    def test_a_voice_line_in_korean_has_no_latin_letters(self):
        block = "\n::: examples\nUSB{가|ga} | a stick\n{가|ga} | go, *OK*\n:::\n"
        self.assertEqual([x for x, _ in self.found("ko/en/a1", ("\n::: can", block + "\n::: can"))], ["USB{가|ga} | a stick"])


class Order(unittest.TestCase):
    """The list of all words has the order of a dictionary of its language."""

    def test_each_language(self):
        for target, words in {
            "vi": "ạ ai ăn bán bạn cà_chua cá cảm_ơn dạ đá đó em mưa na ngày nghề ổ ở ơi tên trà uống ước",
            "eo": "cent ĉambro dek geavo ĝis sed ŝuo tablo unu ŭa valizo",
            "la": "amīcus an ānulus aqua fīcus fūr salvē salvēte",
            "sjn": "adan ionn sardh sell sûl û ú-chenion",
            "es": "año árbol nada niño noche ñu ojo",
            "fr": "un_ami la_baguette ça le_café c'est_ça la_clé l'eau l'école une_lettre le_livre un_nœud non l'œuf l'ordre où une_page du_pain",
            "pt": "a_água amigo a_avó o_avô cá o_café a_irmã_mais_velha o_irmão a_mãe não o_nariz o_pão o_pau a_rede tu",
            "it": "l'acqua un'amica l'amico il_biglietto il_caffè c'è chi la_città gli_gnocchi i_guanti il_libro lo_zio",
            "de": "der_Apfel arbeiten backen die_Bäckerei das_Brot die_Straße der_Teig die_Tür eine_Zeitung zu",
            "ko": "가 가나 각 까 나 물 사과 우유",
            "en": "bus_driver bye my Sunday to_go",
            "hi": "अंक अच्छा आप एक कंबल कमल कल काम किताब की क्या क्षमा खाना ज़रा जल जाना हंस हँस",
            "km": "កង កា កាហ្វេ កុំ កំពង់ កាំ កោះ ក្បាល ខ្ញុំ គាត់ ឆ្នាំ តែ ទឹក ភ្នំ រឿង ឫស លក់ សៀវភៅ ឡាន អរគុណ អាយុ ឥឡូវ ឯណា អ្នក",
            "ja": "ありがとう いいえ {絵|え} {鍵|かぎ} かさ {学校|がっこう} コーヒー この タオル {誰|だれ} {日本|にほん} はい",
        }.items():
            words = [x.replace("_", " ") for x in words.split()]
            self.assertEqual(sorted(reversed(words), key=lambda x: order.key(x, "", target)), words, target)

    def test_pinyin(self):
        words = "bà bāo bù dìdi dòujiāng duì duìbuqǐ lù lǜ mā má mǎ mà ma mèimei nǐ nǐmen Xī'ān xiān".split()
        self.assertEqual(sorted(reversed(words), key=lambda x: order.key("字", x, "zh")), words)

    def test_the_sound_does_not_change_the_order(self):
        self.assertLess(order.key("ionn", "yon", "sjn"), order.key("sardh", "*th* of this", "sjn"))


class Script(unittest.TestCase):
    """Hindi and Khmer. One written sign is often two to five signs in the file."""

    def test_whole_signs(self):
        for text, signs in {"हिन्दी": "हि न्दी", "विद्यार्थी": "वि द्या र्थी", "हूँ": "हूँ", "ज़रूर": "ज़ रू र", "क्षत्रिय": "क्ष त्रि य", "ऑफ़िस": "ऑ फ़ि स", "ខ្ញុំ": "ខ្ញុំ", "ស្ត្រី": "ស្ត្រី", "ដារ៉ា": "ដា រ៉ា",
                            "សៀវភៅ": "សៀ វ ភៅ", "ប៉ុន្តែ": "ប៉ុ ន្តែ", "ភាសា\u200bខ្មែរ": "ភា សា ខ្មែ រ", "bạn": "b ạ n"}.items():
            self.assertEqual(script.clusters(text), unicodedata.normalize("NFC", signs).split(), text)

    def test_puzzle(self):
        self.assertEqual(puzzle.letters("नमस्ते!"), ["न", "म", "स्ते"])
        self.assertEqual(puzzle.letters("តែ\u200bមួយ"), ["តែ", "មួ", "យ"])
        self.assertIn("ស្ត្រី", [c for r in puzzle.square(["ស្ត្រី\u200bម្នាក់", "ភាសា"])[0] for c in r])
        with self.assertRaisesRegex(ValueError, "have one: ស្ត្រី$"):
            puzzle.square(["ស្ត្រី", "ភាសា"])

    def test_the_breaks_do_not_count(self):
        self.assertEqual(lesson.plain("*ចង់\u200bបាន*"), "ចង់បាន")
        self.assertEqual(lesson.plain("*ចង់\u200bបាន*", breaks=True), "ចង់\u200bបាន")
        self.assertEqual(tracks.spoken("{ខ្ញុំ|khnhom}\u200b{ទៅ|tŏu}។", "km"), {"text": "ខ្ញុំទៅ។"})
        self.assertEqual(tracks.spoken("{नमस्ते|namaste}!", "hi"), {"text": "नमस्ते!"})

    def test_a_vowel_sign_is_a_change(self):
        self.assertEqual(lesson.changes([["अच्छा", "है"], ["good", "is"], ["अच्छी", "है"]]), [True, False])

    def test_typing(self):
        for target, good in (("hi", "नमस्ते! {मैं|maiṁ} हूँ। | *-ा* अँग्रेज़ी, ऑफ़िस, रु॰"), ("km", "ខ្ញុំ\u200bទៅ\u200bផ្សារ។ {ទឹក|tœ̆k}\u200b{មួយ|muŏy} *-ា* ញ៉ាំ, ស្ត្រី, ធំៗ, ប៉ុន្តែ, ពណ៌")):
            self.assertEqual(script.faults(good, target), [], target)
        for target, text, part in (("hi", "न ा", "no consonant"), ("hi", "अाप", "one letter"), ("hi", "चाय है|", "ends with ।"), ("km", "ក ា", "no consonant"), ("km", "បេី", "one sign each"), ("km", "ខ្ញំុ", "after the vowel"),
                                   ("km", "ក \u200bខ", "a break"), ("km", "ក\u200b\u200bខ", "a break"), ("km", "ទៅ\u200b។", "a break"), ("km", "ខ្ញុំចង់ទៅផ្សារជាមួយអ្នក", "without a break")):
            self.assertTrue(any(part in x for x in script.faults(text, target)), (text, script.faults(text, target)))

    def test_the_books(self):
        """Each block of the two small books goes into the PDF and into the EPUB. The faults are only about the size of the unit."""
        for target, font in (("hi", "NotoSansDevanagari-Regular.ttf"), ("km", "NotoSansKhmer-Regular.ttf")):
            book = Book(ROOT / f"tests/books/{target}/en/a1")
            self.assertEqual([x for _, x in check.faults(book, book.lessons[0]) if "exercises; a unit has" not in x], [])
            with tempfile.TemporaryDirectory() as t:
                root = pathlib.Path(t)
                shutil.copytree(ROOT / "press/icons", root / "icons")
                shutil.copytree(ROOT / "pictures" / target, root / "pictures" / target)
                shutil.copy(ROOT / "press/book.typ", root)
                shutil.copy(ROOT / "press/strokes.typ", root)
                (root / "main.typ").write_text(Writer(book).write(), encoding="utf-8")
                self.assertGreater(len(typst.compile(root / "main.typ", ignore_system_fonts=True)), 10000)
                Epub(book).write(root / "x.epub", b"", lambda text: {})
                with zipfile.ZipFile(root / "x.epub") as z:
                    self.assertIn("Own3", z.read("book/book.css").decode())
                    self.assertIn('<ruby><span class="base">', z.read("book/unit-01.xhtml").decode())
            self.assertIn(font, OWN[target].values())

    def test_the_small_font_of_hindi_has_the_circle_for_a_sign_that_stands_alone(self):
        fake = mock.MagicMock()
        with mock.patch.dict("sys.modules", {"fontTools": fake}):
            self.assertEqual(set(small_fonts(ROOT, "hi")("ि")), {*FACES, *OWN["hi"]})
        self.assertEqual([x.kwargs["text"] for x in fake.subset.Subsetter.return_value.populate.call_args_list], ["ि"] * len(FACES) + ["ि\u25cc"] * 2)

    def test_a_mark_stays_at_its_word_and_not_at_the_end_of_a_wide_reading(self):
        parts = [("ruby", ("है", "hai")), ("text", "। "), ("ruby", ("ये", "ye")), ("text", " वह")]
        self.assertEqual(lesson.closed(parts), [("ruby", ("है", "hai", "।")), ("text", " "), ("ruby", ("ये", "ye")), ("text", " वह")])
        self.assertIn(', after: "', Writer(Book(ROOT / "tests/books/hi/en/a1")).write())
        self.assertNotIn(', after: "', Writer(Book(ROOT / "books/ja/en/a1")).write())


class Pages(unittest.TestCase):
    def test_no_code_goes_into_the_text(self):
        """A block that is a part of the pages must not stand inside a text, because then the reader sees its code."""
        for folder in sorted(x.parent for x in (ROOT / "books").glob("*/*/*/book.yaml")):
            text = Writer(Book(folder, ROOT / "pictures")).write()
            for name in ("wordrows", "talk", "story", "step", "exercise", "ending"):
                self.assertNotIn(f"[{name}(", text, folder)

    def pages(self, *units):
        """The number of pages of each unit. A unit is Typst code for the parts after its first step. Typst stops if a unit has a fault or no label."""
        code = "".join(f'#flow(own: [My own words], step(unit: {i}, n: 1, name: [Listen], title: [Rain]) + {x})\n#pagebreak()\n#link(label-of({i}, 1))[back]\n#pagebreak()\n' for i, x in enumerate(units))
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            for name in ("book.typ", "icons"):
                (shutil.copytree if name == "icons" else shutil.copy)(ROOT / "press" / name, root / name)
            (root / "main.typ").write_text('#import "book.typ": *\n#set page(paper: "a4", margin: (left: L, right: R, top: TOP, bottom: BOT))\n#let part(h, ..more) = n(block(height: h * 1mm, width: 100%), ..more)\n'
                '#let ROOM = (AREA - band-high((:), true) + TOP) / 1mm - 5.6\n' + code + f'#context [#metadata(range({len(units)}).map(i => locate(label-of(i, 1)).page())) <starts>]\n'
                + '#context [#metadata(counter(page).final().first()) <last>]\n', encoding="utf-8")
            query = lambda x: json.loads(typst.query(root / "main.typ", x, field="value", one=True, ignore_system_fonts=True))
            starts, last = query("<starts>"), query("<last>")
        return [b - a - 1 for a, b in zip(starts, [*starts[1:], last])]

    def typst(self, code, name="<x>"):
        """The metadata with this label in a page of Typst code."""
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            shutil.copytree(ROOT / "press/icons", root / "icons")
            shutil.copy(ROOT / "press/book.typ", root)
            (root / "main.typ").write_text('#import "book.typ": *\n#set page(paper: "a4", margin: (left: L, right: R, top: TOP, bottom: BOT))\n' + code, encoding="utf-8")
            return [x["value"] for x in json.loads(typst.query(root / "main.typ", name, ignore_system_fonts=True))]

    def test_the_word_list_goes_on_in_each_column(self):
        """Each page of the list is full before the next one starts, and its words go down the first column and then down the next."""
        items = "".join(f'([#context [#metadata((here().page(), here().position().x.pt(), here().position().y.pt())) <x>]w{i}], [], (([{"a long meaning " * (i % 7)}m], "1"),)),' for i in range(300))
        answers = '(3mm, [#part[Key] #v(20mm)]),' * 2
        end = '#context [#metadata(here().page()) <end>] #context [#metadata(counter(page).final().first()) <end>]'
        code = f"#back-pages(key: [#part[Key]], answers: ({answers}), words: [#part[Words]], items: ({items}))\n{end}"
        places = self.typst(code)
        self.assertEqual(len(places), 300)
        self.assertEqual(places, sorted(places))
        self.assertEqual(places[0][0], 1)      # the page of a short key has room for the first words
        for page in range(2, places[-1][0]):
            self.assertEqual(len({x for p, x, _ in places if p == page}), 4)
        self.assertEqual(len({y for p, _, y in places if p == places[-1][0] and y == min(z for q, _, z in places if q == p)}), 1)
        self.assertEqual(self.typst(code, "<end>"), [places[-1][0]] * 2)

    def test_a_heading_keeps_its_weight_for_words_with_stars(self):
        self.assertEqual(self.typst('#let w = context [#metadata(text.weight) <x>]\n#h3[A #t[#w]]\nText #t[#w]'), ["extrabold", "semibold"])

    def test_a_long_second_part_goes_below_or_gets_a_column(self):
        """Nothing in a thing from life stands over another text, and the meaning of a word does not take the room of the text."""
        at = '#context [#metadata((here().position().x.pt(), here().position().y.pt())) <x>]'
        long = "a long text that needs more than one line on the page of a book " * 3
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = self.typst(f'#real(kind: "note", title: [Note], rows: (([{at}Day], [{at}{long}], ()), ([{at}Word], [], (([{at}word], [{long}]),))))')
        self.assertGreater(x2, x1 + 20)
        self.assertLess(abs(x3 - x1), 3)
        self.assertGreater(y4, y3 + 5)

    def test_a_latin_font_has_no_khmer_or_hindi_sign(self):
        """A Latin font with an empty circle would print only the circle for a vowel sign that stands alone. Baloo 2 draws the Hindi titles."""
        code = r'#for x in (sans, display, hand) [#metadata(("\u{17c1}", "\u{1780}", "\u{93f}", "a").map(y => y.contains(x.at(0).covers))) <x>]'
        self.assertEqual(self.typst(code), [[False, False, False, True], [False, False, True, True], [False, False, False, True]])

    def test_a_mark_before_a_bracket_keeps_its_room(self):
        """Klee One has ！ in the middle of its room, so the bracket stood on the mark."""
        code = '#for x in (("Klee One", "LXGW WenKai GB"), ("LXGW WenKai GB", "Klee One")) { set text(font: x, lang: "en"); before-bracket(context [#metadata((text.lang, text.tracking.em)) <x>]) }'
        self.assertEqual(self.typst(code), [["ja", 0], ["en", 0.12]])

    def test_each_line_of_book_yaml_has_a_reader(self):
        """An old or misspelled line does nothing, and nobody sees it."""
        for folder in [*(ROOT / "books").glob("*/*/*"), *(ROOT / "tests/books").glob("*/*/*")]:
            self.assertEqual(set(yaml.safe_load((folder / "book.yaml").read_text(encoding="utf-8"))) - check.LINES, set(), folder)

    def test_a_mark_of_a_title_has_its_own_room(self):
        """A mark above or below a letter touches neither the label above the title nor the next line of it. A title without such marks stays as it was."""
        code = '#set par(leading: 0.3em)\n#context for x in ([O], [gà], [Ổ], [Ý], [ọ], [O\\ O], [Ọ\\ Ổ]) [#metadata(measure(big-type(20pt, x)).height.pt()) <x>]'
        plain, same, *marks, two, far = self.typst(code)
        self.assertAlmostEqual(same, plain)
        self.assertGreater(min(marks), plain + 3)
        self.assertGreater(far, two + 8)

    def test_the_epub_names_the_language_of_an_instruction(self):
        """From level B1 an instruction can be in the language that the book teaches, with no stars around it."""
        epub = Epub(Book(ROOT / "books/en/vi/b2-1", ROOT / "pictures"))
        self.assertIn('lang="en"', epub.x("Speak in groups. Take a short breath at each line."))
        for text in ("Che cột bên phải rồi đọc lại.", "Sau *even though* là một câu đủ.", "Dana"):
            self.assertEqual(epub.x(text).count("<span"), text.count("*") // 2, text)

    def test_contents_and_people_have_two_pages_at_most(self):
        """The people of a book stand together. In release 0.1.7 the last people of a list stood alone on a page."""
        text = "She cooked for her sister, and now she has her own shop in the city. She asks nobody for help."
        unit = "(unit: {}, title: [Where are you from?], subtitle: [Say where you are from, and what you are not], goals: ([say where you are from, and ask others],) * 4)"
        person = f'(name: [Xiaomei], age: "28", about: [{text}], face: none)'
        cases = [(n, k) for n in (3, 6, 10, 15, 20, 24, 32, 36) for k in (4, 6, 7, 10)]
        code = "".join(f'#context [#metadata(here().page()) <x>]\n#front(contents: [Contents], people: [People], units: ({", ".join(unit.format(i + 1) for i in range(n))},), items: ({person},) * {k})\n#pagebreak()\n' for n, k in cases)
        starts = self.typst(code + "#context [#metadata(here().page()) <x>]\n" + "".join(f"#[x#label-of({i}, 1)]" for i in range(1, 37)))
        pages = {case: b - a for case, a, b in zip(cases, starts, starts[1:])}
        self.assertEqual({k: v for k, v in pages.items() if v > 2}, {})
        self.assertEqual([pages[x] for x in ((3, 4), (10, 6), (15, 4), (36, 10))], [1, 1, 1, 2])

    def test_the_start_of_a_unit_stays_on_one_page(self):
        """Unit 1 of a book from level A2 has a guess and four questions. The line under the people goes up for them."""
        steps = "(" + "(skill: \"listen\", name: [Listen], title: [The first guest]), " * 8 + ")"
        more = "first(head: [Guess])[A sign on a door. Can you go in now, or only tomorrow? Guess, then listen.] + v(3mm) + recall(head: [Do you still know?], about: [Answer from memory.], items: ([You want one bowl of noodles, not too hot.],) * 4) + [#context [#metadata(here().position().y / 1mm) <x>]]"
        code = f"#opener(first: {more}, steps: {steps}, unit: 1, name: [Unit 1], title: [Open], subtitle: [Say what is done], goals: ([say what is done already, and what is not yet],) * 4, goals-label: [Goals], running: [Open])\n#[x#label-of(1, 1)]" + "".join(f"#[x#label-of(1, {i})]" for i in range(2, 9))
        self.assertEqual([x < 290 for x in self.typst(code)], [True])

    def test_signs_are_larger_on_a_page_with_room(self):
        """The large signs must not need one more page, and all signs of a list have one size."""
        signs = "signs(((sign: [A], reading: [a], meaning: [one], about: [], small: false, more: []),) * 8).flatten()"
        self.assertEqual(self.pages(signs, f"w(block(height: (ROOM - 100) * 1mm)) + {signs}", f"w(block(height: (ROOM - 130) * 1mm)) + {signs}"), [1, 1, 1])
        text = "#let sign(n) = (sign: [A], reading: [a#context [#metadata(here().position().x / 1mm) <x>]], meaning: [one], about: [], small: false, more: [])\n"
        code = "".join(f"#flow({x}signs((sign(1),) * 8).flatten())\n#pagebreak()\n" for x in ("", "w(block(height: AREA - 105mm, width: 100%)) + "))
        at = self.typst(text + code)
        self.assertEqual([len({round(x, 1) for x in at[i:i + 8]}) for i in (0, 8)], [2, 2])
        self.assertAlmostEqual(at[0] - at[8], 8, 1)

    def test_a_unit_ends_at_the_end_of_the_page(self):
        self.assertEqual(self.pages("part(ROOM)", "part(ROOM + 5)", "part(ROOM) + part(ROOM)", "part(ROOM) + part(ROOM) + part(10)"), [1, 2, 1, 2])

    def test_a_large_part_at_each_place_of_the_page(self):
        """In Esperanto unit 10, a part with 8 lines was too high for the second column, and the unit stopped."""
        some = [f"w(block(height: {a}mm)) + part(20) + part({b}) + part(10)" for a in range(10, 200, 30) for b in (60, 140)]
        self.assertLessEqual(max(self.pages(*some)), 3)
        chain = [f"part({a}) + part(60, chain: \"talk\") + part(60, chain: \"talk\") + part({b}, alone: true) + w(block(height: 40mm))" for a in range(20, 220, 60) for b in (60, 120)]
        self.assertLessEqual(max(self.pages(*chain)), 3)

    def test_a_long_talk_goes_on_in_the_next_column_and_on_the_next_page(self):
        """A talk of 16 to 34 lines is higher than one column, and it can start at each height of the page."""
        text = "#let line(i) = (person: calc.rem(i, 2), target: [When I was twenty-four, I opened my own café. It was full every day.#context [#metadata((i, here().page(), here().position().x / 1mm, here().position().y / 1mm)) <x>]], notes: ())\n"
        cases = [(before, n) for before in (0, 90, 170, 230) for n in (6, 16, 20, 34)]
        talk = "talk(title: [The first café], people: ((n: 0, name: [Linh], face: none), (n: 1, name: [Sam], face: none)), lines: range({}).map(line), translation: [{}]).flatten()"
        code = "".join(f"#flow(step(unit: {i}, n: 1, name: [Listen], title: [Rain]) + w(block(height: {before}mm, width: 100%)) + {talk.format(n, 'It was full every day. ' * 40)} + n(block(height: 30mm)))\n#pagebreak()\n" for i, (before, n) in enumerate(cases))
        at = self.typst(text + code)
        for before, n in cases:
            lines, at = at[:n], at[n:]
            self.assertEqual([x[0] for x in lines], list(range(n)))
            place = [(page, x > 105, y) for _, page, x, y in lines]
            self.assertEqual(place, sorted(place), (before, n))         # down the left column, down the right column, then the next page
            self.assertLess(max(y for *_, y in lines), 280, (before, n))
            self.assertLessEqual(lines[-1][1] - lines[0][1], 1 if n < 30 else 2, (before, n))
        self.assertEqual(at, [])

    def test_the_last_step_leaves_the_second_column_empty(self):
        """The last units of a book end with a long check of oneself."""
        last = lambda *more: "part(60) + part(60) + step(unit: 0, n: 2, name: [Task], title: [Check]) + " + " + ".join(more)
        units = [last("part(150)"), last("part(ROOM)"), last("part(20)", "part(180)"), last("part(150)", "part(20, glue: true)"), last("part(100, chain: \"parts\")", "part(140, chain: \"parts\", tail: true)")]
        units = [x.replace("unit: 0", f"unit: {i + 100}") for i, x in enumerate(units)]
        self.assertEqual(self.pages(*units), [1, 2, 2, 1, 1])

    def test_the_cause_of_a_fault_comes_first(self):
        text = "error: label `<u10-1>` does not exist in the document\n  a\n\nerror: array index out of bounds\n  b\n\n"
        self.assertTrue(cause_first(text).startswith("error: array"))
        self.assertIn("<u10-1>", cause_first(text))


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


class Cover(unittest.TestCase):
    def test_the_title_has_the_level_and_the_number_of_the_book(self):
        first, second = Book(ROOT / "books/vi/en/a1", ROOT / "pictures"), Book(ROOT / "books/vi/en/b1-2", ROOT / "pictures")
        self.assertEqual((first.volume, second.volume), ("", "Book 2"))
        self.assertEqual(first.full_title, f"Tiếng Việt A1. {first.title}")
        self.assertEqual(second.full_title, f"Tiếng Việt B1 Book 2. {second.title}")

    def test_the_cover_has_the_author(self):
        self.assertIn(f'author: "{AUTHOR}"', Writer(Book(ROOT / "books/vi/en/a1", ROOT / "pictures")).cover())

    def test_no_book_without_a_level(self):
        self.assertEqual([p.parent for p in ROOT.glob("books/*/*/book.yaml")], [])


class Strokes(unittest.TestCase):
    CHINESE = ["好 | hǎo | good | A woman and a child.", "口 | kǒu | mouth", "word: 你好 | nǐ hǎo | hello", "hand: 我叫小兰。 | Wǒ jiào Xiǎolán. | I am Xiaolan."]
    SINDARIN = ["malta | m | gold", "the mark for e | e | | One short stroke.", "word: mellon | a friend | malta, lambe with e and the line inside, númen with o"]

    def test_block(self):
        signs, words = strokes.block(self.CHINESE, "zh")
        self.assertEqual(signs, [("好", "hǎo", "good", "A woman and a child.", ""), ("口", "kǒu", "mouth", "", "")])
        self.assertEqual(words[0], ("word", "你好", "nǐ hǎo", "hello", ""))
        signs, words = strokes.block(self.SINDARIN, "sjn")
        self.assertEqual(signs[1], ("the mark for e", "e", "", "One short stroke.", ""))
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

    def test_only_a_strokes_block_needs_data(self):
        """The old block `signs` has no drawing, so it can show each sign, and Korean and Hindi use it too."""
        for folder in ("books/zh/en/a1", "books/hi/en/f1"):
            book = Book(ROOT / folder)
            unit = book.lessons[0]
            for kind, bad in (("signs", False), ("strokes", True)):
                blocks = lesson.blocks([f"::: {kind} New", "龘 | dá | a dragon | One.", "ㅏ | a | a | Two.", ":::"])
                found = [x for _, x in check.faults(book, lesson.Lesson(unit.path, unit.head, [*unit.blocks, *blocks]))]
                self.assertEqual(any("stroke" in x for x in found), bad, (folder, kind))

    def test_the_number_of_strokes(self):
        for target, counts in {"zh": {"口": 3, "好": 6, "我": 7, "国": 8}, "ja": {"す": 2, "ほ": 4, "日": 4, "水": 4, "゛": 2, "ゃ": 3, "ッ": 3, "ヴ": 5}, "ko": {"ㄱ": 1, "ㄹ": 3, "ㅂ": 4, "ㅇ": 1, "ㅎ": 3, "ㅃ": 8}, "sjn": {"tinco": 2, "malta": 4, "númen": 3}}.items():
            for name, n in counts.items():
                self.assertEqual(len(strokes.sign(name, target)["strokes"]), n, name)

    def test_the_data_are_complete(self):
        for kind in ("zh", "ja", "ko"):
            for name, made in strokes.data(kind).items():
                self.assertTrue(made and all(s["shape"].startswith("M") and len(s["line"]) > 1 and len(s["number"]) == 2 for s in made), name)
        for name in strokes.data("tengwar")["letters"]:
            strokes.sign(name + "+a", "sjn")

    def test_each_kana_and_each_hangul_letter(self):
        """A beginner can write each one, also a sign that no lesson shows."""
        kana = {chr(c) for a, b in ((0x3041, 0x3096), (0x30a1, 0x30fa)) for c in range(a, b + 1)} | set("ー゛゜ゝゞヽヾ")
        self.assertEqual(kana - set(strokes.data("ja")), set())
        self.assertEqual({chr(c) for c in range(0x3131, 0x3164)} - set("ㄳㄵㄶㄺㄻㄼㄽㄾㄿㅀㅄ") - set(strokes.data("ko")), set())

    def test_charts(self):
        for kind in ("hiragana", "katakana"):
            cells = [c for column in strokes.chart(kind) for group in column for row in group for c in row if c]
            self.assertEqual(len({a for a, _ in cells}), len(cells))
            for name, _ in cells:
                strokes.sign(name, "ja")
        self.assertIn(("チ", "chi"), [c for g in strokes.chart("katakana")[0] for row in g for c in row])
        self.assertRaises(ValueError, strokes.chart, "kanji")

    def test_an_example_and_a_letter_without_a_sound(self):
        lines = ["ㅇ | | no sound | | 아이", "ㅏ | a | | | 아이 = a child"]
        self.assertEqual(strokes.block(lines, "ko")[0], [("ㅇ", "", "no sound", "", "아이"), ("ㅏ", "a", "", "", "아이 = a child")])
        self.assertEqual(list(strokes.faults(lines, "ko")), [])
        self.assertTrue(any("has no sound" in x for x in strokes.faults(["ㅇ | | | | 아이", lines[1]], "ko")))

    def test_the_name_of_a_tengwar_letter_in_other_languages(self):
        for name, same in (("dấu e", "the mark for e"), ("gạch trên", "the line above"), ("anna với a", "anna with a"), ("符号o", "the mark for o"), ("上横线", "the line above"), ("anna加u", "anna+u")):
            self.assertEqual(strokes.names(name), strokes.names(same), name)

    def test_tengwar_letters_do_not_touch(self):
        one, two = strokes.word("", "malta, lambe with e", "sjn")
        a, b = strokes.edges(one), strokes.edges(two)
        move = one["width"] - two["left"] + one["left"]
        self.assertGreater(min(b[k][0] + move - a[k][1] for k in a if k in b), 30)

    def test_svg(self):
        d = strokes.sign("好", "zh")
        self.assertEqual(strokes.svg_model(d, "好").count("<text"), 6)
        self.assertIn("#c42169", strokes.svg_step(d, 2, "#c42169", "好 2"))


class Quotes(unittest.TestCase):
    def test_a_word_that_starts_with_an_apostrophe(self):
        """A cell of a pattern in the second English book is only 'm going to. It is not a quote, so the sign does not open."""
        for text, good in (("'m going to", "’m going to"), ("*'ll*, *'s* and *'m*.", "’ll, ’s and ’m."), ("Tell 'em, 'cause it's late.", "Tell ’em, ’cause it’s late."), ("('Tis the '90s)", "(’Tis the ’90s)"),
                           ("'Where's the bus?'", "‘Where’s the bus?’"), ("*'Some tea?'*", "‘Some tea?’"), ("The word 'cause' and the letter 's'.", "The word ‘cause’ and the letter ‘s’."), ("\"'Hola', he says.\"", "“‘Hola’, he says.”")):
            self.assertEqual(lesson.plain(text), good)

    def test_a_quote_after_the_spanish_marks(self):
        """A Spanish question or shout can start with a quote. The quote opens there too."""
        for text, good in (('¿"Nos"?', "¿“Nos”?"), ('¡"Ñiiic"! ¡Oigo la puerta!', "¡“Ñiiic”! ¡Oigo la puerta!"), ("¿'Nos'?", "¿‘Nos’?"), ('*¿"Mañana"?*', "¿“Mañana”?"), ('Dijo: "¿Qué?"', "Dijo: “¿Qué?”")):
            self.assertEqual(lesson.plain(text), good)

    def test_the_pdf_and_the_epub(self):
        book = Book(ROOT / "books/en/vi/a2")
        block = lesson.blocks(["::: pattern", "I | 'm going to | paint", "a | b | c", ":::"])[0]
        for writer in (Writer(book), Epub(book)):
            text = str(writer.b_pattern(block, 9))
            self.assertIn("’m going to", text)
            self.assertNotIn("‘", text)

    def test_a_german_quote_in_a_chinese_book(self):
        """The typesetter takes “ as the start of a Chinese quote, and a line began with the mark that closes a German one."""
        joined, end = "\u2060“", "\u200b"
        for text, good in (("*„Gut“* 是“好”。", f"*„Gut{joined}{end}* 是“好”。"), ("*„Ja“*，他说“对”。", f"*„Ja{joined}*，他说“对”。"), ("„Ja“, sagt sie.", f"„Ja{joined}, sagt sie."),
                           ("说„Nein“然后", f"说„Nein{joined}{end}然后"), ("„Er sagt ‚gut‘ dazu.“", f"„Er sagt ‚gut\u2060‘{end} dazu.{joined}"), ("“好”和‘对’，*«Sí»*，*“Oui”*", "“好”和‘对’，*«Sí»*，*“Oui”*")):
            self.assertEqual(german(text), good)
        chinese, english = (Writer(Book(ROOT / f"books/de/{x}/a1")) for x in ("zh", "en"))
        self.assertIn(joined, chinese.x("*„Gut“*") + chinese.b_p(lesson.blocks(["„Gut“"])[0], 1))
        self.assertNotIn(joined, english.x("*„Gut“*"))
        self.assertNotIn("\u2060", chinese.x("这是“好”。"))


class Say(unittest.TestCase):
    def test_a_line_without_a_pair(self):
        """In Sindarin unit 17 a song stood in this block, and its lines became one paragraph."""
        book = Book(ROOT / "books/vi/en/a1")
        unit = book.lessons[0]
        for lines, faults in ((["Say both.", "ba | bà"], 0), (["ba | bà"], 0), (["ba | bà", "Say both."], 1), (["Say both.", "ba|bà", "ma | mà"], 1), (["one, two", "three, four"], 1)):
            blocks = lesson.blocks(["::: say", *lines, ":::"])
            self.assertEqual(sum("a pair" in x for _, x in check.faults(book, lesson.Lesson(unit.path, unit.head, [*unit.blocks, *blocks]))), faults, lines)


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
