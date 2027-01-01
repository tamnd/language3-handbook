"""Tests of the editions: a core and its strings make a complete unit."""

import contextlib
import io
import os
import pathlib
import subprocess
import tempfile
import unittest

from press import check, edition, split
from press.book import Book
from press.lesson import LessonError

CORE = """---
unit: 1
title: ¡Hola!
subtitle: Say hello
goals:
  - greet a neighbour
covers: [a1-greet]
---

## listen: The box

Monday. Somebody knocks.

::: talk At the door
ana: ¿Un paraguas? | An umbrella? | un paraguas = an umbrella
leo: Sí. | Yes.
:::

::: words Words
la casa (KAH-sah) | house | *Es mi casa.* | word-casa
la mesa (MEH-sah) | table
:::

::: mistake
no: Ramón es aquí.
yes: Ramón está aquí.
why: A place has *está*.
:::

::: exercise Who is it?
Read.
1. *Hola* ___
2. the house
= 1. *Ana*
= 2. *la casa*
:::
"""
STRINGS = """Say hello => Chào hỏi
greet a neighbour => chào hàng xóm
The box => Cái hộp
Monday. Somebody… => Thứ Hai. Có người gõ cửa.
At the door => Ở cửa
An umbrella? => Cái ô à?
an umbrella => cái ô
Yes. => Vâng.
Words => Từ
(KAH-sah) => (KA-xa)
house => nhà
(MEH-sah) => (MÊ-xa)
table => bàn
A place has *está*. => Chỗ ở thì dùng *está*.
Who is it? => Ai đó?
Read. => Đọc.
the house => ngôi nhà
"""
HEAD = {"name": "es-from-en-a1", "target": "es", "learner": "en", "level": "A1", "own_name": "Español", "title": "Spanish", "subtitle": "The box", "people": {"ana": {"name": "Ana", "voice": "f1", "about": "A neighbour."}, "leo": {"name": "Leo", "voice": "m1"}}}
OWN = "name: es-from-vi-a1\nlearner: vi\nreadings: own\ntitle: Tiếng Tây Ban Nha\npeople:\n  ana: {about: Hàng xóm.}\n"


class Files(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(t.name)
        self.write("books/es/en/a1/book.yaml", split.head_text(HEAD))
        self.write("books/es/en/a1/01.md", CORE)
        self.write("books/es/vi/a1/book.yaml", OWN)
        self.folder = pathlib.Path("books/es/vi/a1")

    def write(self, path, text):
        path = pathlib.Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def merged(self, text=STRINGS):
        return edition.merged(self.write("books/es/vi/a1/01.txt", text))

    def test_the_strings_make_a_complete_unit(self):
        m = self.merged()
        self.assertEqual((m.missing, m.stale), ([], []))
        for line in ("subtitle: Chào hỏi", "Thứ Hai. Có người gõ cửa.", "ana: ¿Un paraguas? | Cái ô à? | un paraguas = cái ô", "la casa (KA-xa) | nhà | *Es mi casa.* | word-casa", "no: Ramón es aquí.", "1. *Hola* ___", "2. ngôi nhà"):
            self.assertIn(line, m.text.split("\n"))

    def test_the_head_of_the_book(self):
        book = Book(self.folder)
        self.assertEqual((book.target, book.learner, book.level, book.title, book.subtitle), ("es", "vi", "A1", "Tiếng Tây Ban Nha", "The box"))
        self.assertEqual(book.people["ana"], {"name": "Ana", "voice": "f1", "about": "Hàng xóm."})

    def test_missing_and_old_strings(self):
        m = self.merged(STRINGS.replace("Yes. =>", "No. =>"))
        self.assertEqual([k for _, k in m.missing], ["Yes."])
        self.assertEqual([(n, "No." in text) for n, text in m.stale], [(8, True)])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            check.main([self.folder])
        self.assertIn("01.txt:1: no string for `Yes.`, see books/es/en/a1/01.md:16", out.getvalue())
        self.assertIn("01.txt:8: no cell of the core has the text No.", out.getvalue())

    def test_a_place_is_in_the_file_of_the_text(self):
        self.merged()
        unit = edition.units(self.folder)[0]
        line = next(i for i, x in enumerate(unit.strings.text.split("\n"), 1) if x.startswith("la casa"))
        self.assertEqual(unit.at(line), "books/es/vi/a1/01.txt:10")
        self.assertEqual(unit.at(line - 1), "books/es/vi/a1/01.txt:9")

    def test_the_dictionary_gives_words_but_no_sentences(self):
        self.write("learners/vi/words.txt", "house => căn nhà\nYes. => Ừ.\ntable => cái bàn\n")
        m = self.merged("".join(x for x in STRINGS.splitlines(True) if not x.startswith(("house", "Yes."))))
        self.assertIn("la casa (KA-xa) | căn nhà |", m.text)
        self.assertIn("la mesa (MÊ-xa) | bàn\n", m.text)
        self.assertEqual([k for _, k in m.missing], ["Yes."])

    def test_sections(self):
        m = self.merged(STRINGS.replace("A place has *está*. => Chỗ ở thì dùng *está*.\n", "") + "\n@ core mistake 1, talk 1\n\n@ mistake 1\n::: mistake\nno: a\nyes: b\nwhy: c\n:::\n\n@ after talk 1\nMột dòng.\n\n@ head\ncovers: [x]\n")
        self.assertEqual((m.missing, m.stale), ([], []))
        self.assertIn(":::\n\nMột dòng.\n\n::: words Từ", m.text)
        self.assertIn("why: c", m.text)
        self.assertIn("covers: [x]", m.text)
        self.assertNotIn("::: mistake", self.merged(STRINGS + "\n@ drop mistake 1\n").text)
        self.assertEqual([x for _, x in self.merged(STRINGS + "\n@ core note 0\n@ drop note 1\n").stale], ["the core has no note 1"])

    def test_the_core_has_more_blocks_than_before(self):
        text = STRINGS + "\n@ core mistake 1, note 4\n\n@ mistake 1\n::: mistake\nno: a\nyes: b\nwhy: c\n:::\n"
        self.assertEqual(len(self.merged(text.replace("A place has *está*. => Chỗ ở thì dùng *está*.\n", "")).stale), 0)
        self.write("books/es/en/a1/01.md", CORE + "\n::: mistake\nno: x\nyes: y\nwhy: z\n:::\n")
        self.merged(text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            check.main([self.folder])
        self.assertIn("01.txt:21: the core now has 2 blocks mistake, and it had 1 before", out.getvalue())
        self.assertIn("it says: mistake 2", self.merged(text.replace("@ core mistake 1, note 4\n", "")).stale[-1][1])

    def test_the_list_for_a_writer(self):
        (path, lines), = edition.needed(self.folder, ["01"])
        self.assertEqual((path.name, lines[0], lines[-1]), ("01.txt", "Say hello => ", "@ core exercise 1, mistake 1, p 1, step 1, talk 1, words 1"))
        self.write(path, "\n".join(lines))
        self.assertEqual(list(edition.needed(self.folder, ["01"]))[0][1], [])

    def test_own_glosses(self):
        self.assertIn("ana: ¿Un paraguas? | Cái ô à? | paraguas = ô\n", self.merged(STRINGS.replace("an umbrella => cái ô", "*¿Un paraguas?* => paraguas = ô")).text)
        self.assertIn("leo: Sí. | Vâng. | sí = vâng\n", self.merged(STRINGS + "*Sí.* => sí = vâng\n").text)

    def test_the_same_key_with_two_meanings(self):
        self.write("books/es/en/a1/01.md", CORE.replace("| table", "| house"))
        m = self.merged(STRINGS.replace("table => bàn", "house => mái nhà"))
        self.assertIn("| nhà | *Es", m.text)
        self.assertIn("(MÊ-xa) | mái nhà", m.text)

    def test_lines_without_a_translation(self):
        self.write("books/es/vi/a1/book.yaml", OWN + "lines: target\n")
        m = self.merged("".join(x for x in STRINGS.splitlines(True) if not x.startswith(("An umb", "Yes."))))
        self.assertEqual((m.missing, m.stale), ([], []))
        self.assertIn("ana: ¿Un paraguas? | | un paraguas = cái ô\nleo: Sí.\n", m.text)

    def test_a_core_for_other_learners(self):
        self.write("books/es/vi/b1-1/book.yaml", split.head_text(HEAD | {"name": "es-from-vi-b1-1", "learner": "vi", "level": "B1"}))
        self.write("books/es/vi/b1-1/01.md", CORE.replace("| table", "| cái bàn"))
        self.write("books/es/en/b1-1/book.yaml", "name: es-from-en-b1-1\nlearner: en\nbase: vi\n")
        self.write("learners/en/words-vi.txt", "cái bàn => table\n")
        m = edition.merged(self.write("books/es/en/b1-1/01.txt", ""))
        self.assertIn("la mesa (MEH-sah) | table\n", m.text)
        self.assertEqual(Book("books/es/en/b1-1").learner, "en")

    def test_a_gloss_of_a_pattern_is_always_a_meaning(self):
        needs = edition.Needs({"level": "B1", "people": {"ana": {"name": "Ana"}}}, "pt")
        row = edition.cells(edition.Chunk("pattern", ["::: pattern", "A ponte | da | Ana", "opened | | Ana"]), 2)
        self.assertEqual([needs.string(c) for c in row], [True, False, False, False, False])

    def test_the_second_part_of_a_thing_from_life(self):
        """A price and `me` need no string, and each word with its meaning has one cell for the meaning."""
        def sorts(line):
            return [(x.text, x.sort) for x in edition.cells(edition.Chunk("real", ["::: real chat", line]), 1) if x.sort != "="]
        self.assertEqual(sorts("Sí. | me"), [("Sí.", "t")])
        self.assertEqual(sorts("Café | 2 €"), [("Café", "t"), ("2 €", "o")])
        self.assertEqual(sorts("Café | 2 € | la casa = house; aquí = here"), [("Café", "t"), ("2 €", "o"), ("la casa", "w"), ("house", "m"), ("aquí", "w"), ("here", "m")])
        self.assertEqual(sorts("Sí. | sí = yes | me"), [("Sí.", "t"), ("sí", "w"), ("yes", "m")])

    def test_a_gloss_in_brackets_always_needs_its_string(self):
        needs = edition.Needs({"level": "B1"}, "pt")
        self.assertEqual([needs.string(edition.Cell(x, "f")) for x in ("*Alguém chora na escada.* (a escada = stairs)", "*Quando você ___, toque o sino.* (chegar)")], [True, False])
        needs = edition.Needs({"level": "B1", "base": "vi"}, "ko")
        self.assertEqual([needs.string(edition.Cell(x, "f")) for x in ("*국이 탔어요* (cháy)*.*", "*국이 탔어요.* 국")], [True, False])

    def test_glosses_go_only_to_the_line_of_a_voice(self):
        self.write("books/es/en/a1/01.md", CORE.replace("*Es mi casa.*", "*Sí.*").replace("1. *Hola* ___", "1. *Sí.*"))
        m = self.merged(STRINGS + "*Sí.* => sí = vâng\n")
        for line in ("leo: Sí. | Vâng. | sí = vâng", "la casa (KA-xa) | nhà | *Sí.* | word-casa", "1. *Sí.*"):
            self.assertIn(line, m.text.split("\n"))
        m = self.merged(STRINGS + "*Sí.* => Có.\n*Sí.* => sí = vâng\n")      # one line for the exercise, and one for the voice
        for line in ("leo: Sí. | Vâng. | sí = vâng", "1. Có."):
            self.assertIn(line, m.text.split("\n"))
        self.assertIn("1. *Sí.* (sí = vâng)", self.merged(STRINGS + "*Sí.* => *Sí.* (sí = vâng)\n").text)      # a text with a gloss behind it
        self.assertIn("another cell", self.merged(STRINGS + "*Ana* => ana = A Na\n").stale[0][1])

    def test_short_cells_of_the_base_language_need_a_string(self):
        head = HEAD | {"level": "B1"}
        self.write("books/es/en/b1-1/book.yaml", split.head_text(head))
        self.write("books/es/en/b1-1/01.md", CORE + "\n| house | Casa |\n| --- | --- |\n| *casa* | Yes |\n\n::: real chat | Ana\nSí. | me\n:::\n\n::: words\nel guía, *m* or *f* (GEE-a) | one house or two\n:::\n\n::: culture One *casa*\nText.\n:::\n\n::: can\nyes or no | Casa\n:::\n")
        self.write("books/es/vi/b1-1/book.yaml", "name: es-from-vi-b1-1\nlearner: vi\n")
        (_, lines), = edition.needed(pathlib.Path("books/es/vi/b1-1"), ["01"])
        self.assertTrue({"house => ", "Yes => ", "el guía, *m* or *f* => ", "One *casa* => ", "yes or no => "} <= set(lines))
        self.assertFalse({"Casa => ", "me => "} & set(lines))

    def test_one_word_by_chance_says_nothing(self):
        needs = edition.Needs({"level": "B1"}, "es", edition.Speech(frozenset({"do", "once"}), frozenset({"son", "las", "once", "noche"})))
        self.assertEqual([needs.string(edition.Cell(x, "f")) for x in ("Son las once de la noche.", "habl**o** ahora", "Once (*una vez*)", "Dilo otra vez, muy despacio. (do it)")], [False, False, True, True])

    def test_a_cell_that_stays_in_the_base_language_is_missing(self):
        core = CORE + """
::: say
The voice falls.
はしが | down
はしが | {箸|はし}が
:::

::: signs Signs
洗 | あら | wash | Water. | 洗います = wash
静 | しず | quiet | Blue. | 静か
:::

::: real sign | A door
押 | Push here
:::

::: exercise Where?
bank: India / Canada
1. *x*
= 1. India
:::
"""
        self.write("books/ja/en/a1/book.yaml", split.head_text(HEAD | {"target": "ja"}))
        self.write("books/ja/en/a1/01.md", core)
        self.write("books/ja/vi/a1/book.yaml", "name: ja-from-vi-a1\nlearner: vi\n")
        folder = pathlib.Path("books/ja/vi/a1")
        cells = ("*down* => ", "*洗います = wash* => ", "*A door* => ", "*Push here* => ", "*India / Canada* => ")
        (_, lines), = edition.needed(folder, ["01"])
        self.assertTrue({*cells, "wash => ", "quiet => "} <= set(lines), lines)
        self.assertFalse([x for x in lines if x.startswith(("*静か", "*{箸", "*はしが", "*あら", "あら"))])
        self.write("books/ja/vi/a1/01.txt", "wash => giặt\n*洗います = wash* => 洗います = giặt\n*A door* => *A door*\n*Push here*\n")      # a string of another cell is not enough, and a text can stay on purpose
        (_, lines), = edition.needed(folder, ["01"])
        self.assertEqual([x for x in cells if x in lines], ["*down* => ", "*India / Canada* => "])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            check.main([folder])
        self.assertIn("no string for `*down*`", out.getvalue())
        self.assertNotIn("no string for `*Push here*`", out.getvalue())

    def test_short_forms_and_short_parts_of_the_base_language(self):
        needs = edition.Needs({"level": "B1", "people": {"ana": {"name": "Ana"}}}, "la", edition.Speech(frozenset({"let", "somebody", "map", "wall", "under"}), frozenset({"est", "omnia", "stat"})))
        self.assertTrue(all(needs.string(edition.Cell(x, "o")) for x in ("Let's!", "Let’s!", "Ana's list", "Somebody's hidden my keys!", "Under a statue in Pompeii", "fēlēs (map)", "In assēs, on a wall")))
        self.assertTrue(needs.string(edition.Cell("*Aqua in urceo (jug) est.*", "f")))       # a meaning in brackets, in a text that is all in stars
        self.assertFalse(any(needs.string(edition.Cell(x, "f")) for x in ("*Aqua (omnia) est.*", "[Aqua (film)](https://a.org/Aqua_(film))")))
        self.assertFalse(any(needs.string(edition.Cell(x, "o")) for x in ("Omnia stat in map est.", "Ana est.", "va_ca_ta map_pa")))

    def test_a_bank_in_the_base_language_is_missing(self):
        for target, bank in (("es", "one house / two tables"), ("km", "let / food")):
            self.write(f"books/{target}/en/a1/book.yaml", split.head_text(HEAD | {"target": target}))
            self.write(f"books/{target}/en/a1/01.md", CORE + f"\n::: exercise Where?\nbank: {bank}\n1. *x*\n= 1. y\n:::\n")
            self.write(f"books/{target}/vi/a1/book.yaml", f"name: {target}-from-vi-a1\nlearner: vi\n")
            self.write(f"books/{target}/vi/a1/01.txt", STRINGS + "Where? => Ở đâu?\n")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                check.main([pathlib.Path(f"books/{target}/vi/a1")])
            self.assertIn(f"no string for `*{bank}*`", out.getvalue())

    def test_a_word_of_the_base_language_between_two_texts_in_stars(self):
        en = edition.Needs({"level": "B1"}, "es")
        self.assertEqual([en.string(edition.Cell(x, "f")) for x in ("*Ser* or *estar*", "*Ser*, not *estar*", "*hay*", "**or** *ser*", "*ser* o *estar*")], [True, True, False, False, False])
        vi = edition.Needs({"level": "B1", "base": "vi"}, "es")
        self.assertEqual([vi.string(edition.Cell(x, "f")) for x in ("*Ser* hay *estar*", "*No* *hay* *pan*", "*hay*")], [True, False, False])

    def test_a_short_title_with_a_name_or_a_number(self):
        head = HEAD | {"level": "A2"}
        self.write("books/es/en/a2/book.yaml", split.head_text(head))
        for n in ("01", "02"):
            self.write(f"books/es/en/a2/{n}.md", CORE + "\n::: exercise She reads it aloud\nUse your *casa* radio.\n1. *La radio.*\n= 1. *a*\n:::\n")
        self.write("books/es/en/b1-1/book.yaml", split.head_text(head | {"level": "B1"}))
        self.write("books/es/en/b1-1/01.md", CORE + "\n::: culture Ana reads aloud\nText.\n:::\n\n::: culture Leo, La radio\nText.\n:::\n\n::: can\nreads aloud (11) | La radio\n:::\n")
        self.write("books/es/vi/b1-1/book.yaml", "name: es-from-vi-b1-1\nlearner: vi\n")
        folder = pathlib.Path("books/es/vi/b1-1")
        speech = edition.speech_of(edition.core_of(folder), "es")
        self.assertLessEqual({"reads", "aloud"}, speech.free)
        self.assertNotIn("radio", speech.free)
        (_, lines), = edition.needed(folder, ["01"])
        self.assertLessEqual({"Ana reads aloud => ", "reads aloud (11) => "}, set(lines))
        self.assertFalse([x for x in lines if "radio" in x])
        needs = edition.Needs(head | {"level": "B1"}, "es", edition.Speech(taught=frozenset({"ist"}), free=frozenset({"still", "by", "verse"})))
        self.assertEqual([needs.string(edition.Cell(x, "o")) for x in ("Ana ist still", "still", "By Phaedrus, in verse")], [False, False, True])       # one word can also be a word of the taught language

    def test_the_translation_of_the_title_of_a_talk_is_missing(self):
        self.write("books/es/en/a1/01.md", CORE.replace("::: talk At the door", "::: talk *En la puerta* | At the door"))
        self.write("books/es/en/a1/02.md", CORE.replace("::: talk At the door", "::: talk *En la puerta* | target"))
        one, two = (lines for _, lines in edition.needed(pathlib.Path("books/es/vi/a1"), ["01", "02"]))
        self.assertIn("At the door => ", one)
        self.assertNotIn("target => ", two)

    def test_a_string_that_still_has_a_text_of_the_core(self):
        core = CORE.replace("Read.\n1. *Hola* ___", "Read.\n1. *¿Dónde está la casa?* (casa = _house_)")
        key = "*¿Dónde está la casa?* (casa = _house_)"
        self.write("books/es/en/a1/01.md", core)
        (_, lines), = edition.needed(pathlib.Path("books/es/vi/a1"), ["01"])
        self.assertIn(f"{key} => ", lines)      # the key is not cut in the brackets
        self.assertIn("still has `(casa = _house_)`", " ".join(x for _, x in self.merged(STRINGS + f"{key} => *¿Dónde está?* (casa = _house_)\n").stale))
        for right in (f"{key} => *¿Dónde está la casa?* (casa = _nhà_)", key):
            self.assertEqual(self.merged(STRINGS + right + "\n").stale, [])
        needs = edition.Needs(HEAD, "es", edition.Speech(frozenset({"reads", "aloud", "podcast"})))
        self.assertEqual([needs.copied(edition.Entry(x, x, 1, {x})) for x in ("Hoa reads aloud", "podcast", "(NOT)", "*casa* (Ana = Ana)")], ["Hoa reads aloud", None, None, None])

    def test_a_short_key_with_another_text_behind_it(self):
        def git(*args):
            subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)
        self.merged()
        git("init", "-q")
        git("add", ".")
        git("commit", "-qm", "before")
        self.assertEqual(list(edition.changed("HEAD")), [])
        self.write("books/es/en/a1/01.md", CORE.replace("Somebody knocks.", "Nobody knocks.").replace("the house", "the house now"))
        self.assertEqual(list(edition.changed("HEAD")), [])        # no cell for the key: press.check has the fault
        self.write("books/es/en/a1/01.md", CORE.replace("Somebody knocks.", "Somebody sings."))
        fault, = edition.changed("HEAD", [self.folder])
        self.assertIn("01.txt:4: the core has another text behind Monday. Somebody… now", fault)
        self.assertTrue(fault.endswith("before: Monday. Somebody knocks.\n    now: Monday. Somebody sings."))
        for line in ("Monday. Somebody… => Thứ Hai. Có người hát.", "Monday. Somebody sings. => Thứ Hai. Có người gõ cửa."):      # a new string, or the same one with a longer key
            self.merged(STRINGS.replace("Monday. Somebody… => Thứ Hai. Có người gõ cửa.", line))
            self.assertEqual(list(edition.changed("HEAD")), [])
        with self.assertRaises(LessonError):
            list(edition.changed("nothing"))

    def test_one_form_for_a_unit(self):
        self.merged()
        self.write("books/es/vi/a1/01.md", CORE)
        with self.assertRaises(LessonError):
            edition.units(self.folder)

    def test_split_makes_the_strings_again(self):
        old = self.merged(STRINGS + "\n@ after talk 1\nMột dòng.\n").text
        pathlib.Path("books/es/vi/a1/01.txt").unlink()
        path = self.write("books/es/vi/a1/01.md", old)
        work = split.Work(self.folder)
        result = work.results({})[path]
        again = edition.merge(work.units[path][0], result.text, work.head, "es")
        self.assertEqual(again.text, old)
        self.assertEqual((again.missing, again.stale), ([], []))
        self.assertIn("\n\n@ core p 1, talk 1\n\n@ p 1\n", result.text)
        self.assertIn("@ after talk 1\nMột dòng.", result.text)
        self.assertNotIn("Ramón", result.text)


class Checks(unittest.TestCase):
    def test_a_book_is_compared_with_its_other_versions(self):
        with tempfile.TemporaryDirectory() as t, contextlib.chdir(t), contextlib.redirect_stdout(io.StringIO()) as out:
            for learner, text in (("en", CORE), ("vi", CORE.replace("leo: Sí.", "leo: No."))):
                folder = pathlib.Path("books/es", learner, "a1")
                folder.mkdir(parents=True)
                (folder / "book.yaml").write_text(split.head_text(HEAD | {"learner": learner}), encoding="utf-8")
                (folder / "01.md").write_text(text, encoding="utf-8")
            check.main([pathlib.Path("books/es/vi/a1")])
        self.assertEqual(out.getvalue().count("the voice says"), 1)


if __name__ == "__main__":
    unittest.main()
