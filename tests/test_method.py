"""Tests of the check of a unit against the method."""

import contextlib
import io
import pathlib
import tempfile
import unittest

import yaml

from press import method
from press.book import Book

GOOD = """---
unit: {n}
title: T
---

::: {start}

## listen: At the stall

::: talk Good morning
an: Em chào anh, cà phê ạ. | Hello, coffee please.
:::

::: exercise What happens?
1. Who says hello?
= 1. An.
:::

## words: What stands there

::: words Drinks
{words}
:::

## build: Two words

### I want

::: pattern
Em | muốn | cà phê
I | want | coffee
:::

*Muốn* never changes.

::: exercise Ask for it
{items}
:::

## speak: At the stall

Say the talk again, faster, without the page.

## read: A story

::: story Minh | Minh
{story}
:::

## write: A note

::: exercise All together
1. Say hello to a man of 40.
2. Ask for the first drink.
= 1. *Em chào anh.*
= 2. *Em muốn {one}.*
:::

::: task Go out
Ask for a drink.
:::

::: can
I can ask for a drink | *Em muốn {one}.*
:::
"""
WORDS = {n: x.split() for n, x in enumerate(("trà sữa bia phở cơm trứng xôi đường đá ghế", "táo cam mít nho dưa bưởi chuối xoài ổi lê", "mèo chó gà vịt cá bò lợn ngựa chuột trâu"), 1)}
RECALL = "recall\nGreet a man of 40. | *Em chào anh.*\nAsk for water. | *Em muốn trà.*\nAsk for tea. | *Em muốn sữa.*\nAsk again. | *Em muốn bia.*\n:::"


def unit(n, **change):
    names = WORDS[n]
    lists = [names[:5], names[5:]]
    part = {"start": "first\nWho stands there?\n:::" if n == 1 else RECALL,
            "words": "\n:::\n\n::: words More\n".join("\n".join(f"{w} | thing {i} | *Em muốn {w}.*" for i, w in enumerate(x)) for x in lists),
            "items": "\n".join([f"{i}. Ask for thing {i}." for i, w in enumerate(names, 1)] + [f"= {i}. *Em muốn {w}.*" for i, w in enumerate(names, 1)]),
            "story": "\n".join(f"Minh có {w}." for w in names)}
    return GOOD.format(n=n, one=names[0], **(part | change))


class Method(unittest.TestCase):
    def book(self, *units, target="vi", learner="en", level="A1", folder=None):
        folder = folder or pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        folder.mkdir(exist_ok=True)
        (folder / "book.yaml").write_text(yaml.safe_dump({"name": "x", "target": target, "learner": learner, "title": "T", "subtitle": "S", "own_name": "V", "level": level, "people": {"an": {"name": "An", "voice": "f1"}}}))
        for n, text in enumerate(units, 1):
            (folder / f"{n:02}.md").write_text(text, encoding="utf-8")
        return Book(folder)

    def has(self, lines, text):
        self.assertTrue(any(text in x for x in lines), f"{text!r} is not in {lines}")

    def test_a_good_unit_has_no_fault(self):
        faults, look = method.report(self.book(unit(1), unit(2)))
        self.assertEqual(faults, [])
        self.assertEqual([x.partition("look: ")[2][:19] for x in look], ["not again in unit 2"])
        self.assertNotIn("trà", look[0])      # the recall of unit 2 uses it

    def test_the_second_book_knows_the_words_of_the_first(self):
        root = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.book(unit(1), folder=root / "a1")
        again = unit(2).replace("unit: 2", "unit: 1").replace(RECALL, "first\nWho stands there?\n:::").replace("::: words Drinks\n", f"::: words Drinks\n{WORDS[1][0]} | thing | *Em muốn {WORDS[1][0]}.*\n")
        look = method.report(self.book(again, folder=root / "a2"))[1]
        self.has(look, f"{WORDS[1][0]} is not new; the book before has it")
        self.assertEqual(sum("is not new" in x for x in look), 1)

    def test_the_start(self):
        self.has(method.report(self.book(unit(1, start=RECALL)))[0], "opens with first")
        both = "first\nWho stands there?\n:::\n\n::: " + RECALL
        self.has(method.report(self.book(unit(1, start=both)))[0], "only from level A2")
        faults = method.report(self.book(unit(1, start=both), level="A2"))[0]
        self.assertNotIn("recall", str(faults))
        self.assertNotIn("opens with", str(faults))
        long = RECALL.replace("Ask again.", "You stand at the stall in the rain and you want to ask one more time.")
        faults = method.report(self.book(unit(1), unit(2, start=long.replace("Ask for tea. | *Em muốn sữa.*\n", ""))))[0]
        self.has(faults, "four lines")
        self.has(faults, "more than 10 words")
        self.has(method.report(self.book(unit(1), unit(2, start=RECALL.replace("bia", "mít"))))[1], "new word of this unit")
        self.has(method.report(self.book(unit(1), unit(2), unit(3)))[1], "two questions are from unit 2")

    def test_form_after_meaning_and_text_after_examples(self):
        early = unit(1).replace("::: exercise What", "::: examples\nCà phê ạ. | Coffee, please.\n:::\n\n::: exercise What")
        self.has(method.report(self.book(early))[0], "before the first question")
        self.has(method.report(self.book(unit(1).replace("### I want\n", "### I want\n\nThe verb is second.\n")))[0], "before the examples")

    def test_the_number_of_words(self):
        many = "\n".join(f"{w} | thing | *Em muốn {w}.*" for w in WORDS[1][:8])
        faults = method.report(self.book(unit(1, words=many)))[0]
        self.has(faults, "8 new words; a unit")
        self.has(faults, "8 words in one group")

    def test_a_higher_level_has_more_words(self):
        fifteen = "\n".join(f"w{i} | thing | *Em muốn w{i}.*" for i in range(15))
        book = self.book(unit(1, words=fifteen))
        self.has(method.report(book)[0], "15 new words; a unit has 10 to 14")
        book.level = "A2"
        self.assertFalse([x for x in method.report(book)[0] if "a unit has" in x])

    def test_level_b1_has_up_to_18_words(self):
        for number, fits in ((18, True), (19, False)):
            book = self.book(unit(1, words="\n".join(f"w{i} | thing | *Em muốn w{i}.*" for i in range(number))))
            book.level = "B1"
            self.assertEqual(not [x for x in method.report(book)[0] if "a unit has" in x], fits)

    def test_words_that_do_not_come_again(self):
        faults, look = method.report(self.book(unit(1, story="Minh có trà.", items="1. Ask.\n= 1. *Em muốn sữa.*").replace(" | *Em muốn ghế.*", "")))
        self.has(faults, "ghế does not come again")
        self.has(look, "bia: 1 times, only in words, never as an answer")

    def test_words_that_look_alike_and_full_sets(self):
        words = "\n".join(f"{w} | {m}" for w, m in (("muối", "salt"), ("muỗi", "mosquito"), ("một", "one"), ("hai", "two"), ("ba", "three"), ("bốn", "four"), ("năm", "five")))
        look = method.report(self.book(unit(1, words=words)))[1]
        self.has(look, "muối and muỗi look or sound alike")
        self.has(look, "5 numbers are new at one time")
        self.assertFalse(method.near("ba", "bò"))
        self.assertTrue(method.near("kitchen", "kitchens"))

    def test_choosing_is_not_producing(self):
        text = unit(1).replace("::: exercise Ask for it\n", "::: exercise Ask for it\nbank: a / b\n").replace("::: exercise All together\n", "::: exercise All together\nChoose one.\n")
        self.has(method.report(self.book(text))[1], "0 of 3 exercises")

    def test_answers_and_the_line_to_get_faster(self):
        text = unit(1).replace("= 1. An.\n", "= 1. An.\n= 2. Minh.\n").replace("Say the talk again, faster, without the page.", "Say the talk.")
        faults, look = method.report(self.book(text))
        self.has(faults, "1 items and 2 answers")
        self.has(look, "getting faster")

    def test_the_line_to_get_faster_in_spanish(self):
        line = "Say the talk again, faster, without the page."
        for text, found in (("Léela otra vez en dos minutos.", True), ("Dilo diez veces, cada vez más rápido.", True), ("Lee la historia otra vez.", False), ("Di *rápido*.", False)):
            look = method.report(self.book(unit(1).replace(line, text), target="es", level="B2"))[1]
            self.assertEqual(found, not any("getting faster" in x for x in look), text)

    def test_the_line_to_get_faster_is_in_the_language_of_the_book(self):
        line = "Say the talk again, faster, without the page."
        for text, found in (("이야기를 2분 안에 다시 읽으세요.", True), ("이야기를 빨리 읽으세요.", True), ("이야기를 다시 읽으세요.", False), ("*빨리* 읽으세요.", False)):
            look = method.report(self.book(unit(1).replace(line, text), target="ko", level="B2"))[1]
            self.assertEqual(found, not any("getting faster" in x for x in look), text)

    def test_no_photos_and_no_promises(self):
        text = unit(1).replace("::: story Minh | Minh", "::: story Minh | Minh | a-photo").replace("Ask for a drink.\n", "Look at the photo. This fits your learning style.\n")
        faults, look = method.report(self.book(text))
        self.has(faults, "no photos")
        self.has(faults, "we never write this: learning style")
        self.has(look, "speaks of a picture")

    def test_the_word_is_found_with_another_end(self):
        for word, target, text in (("caseus", "la", "Da mihi caseum."), ("līber, lībera", "la", "Hilara lībera est."), ("a / an", "en", "It is an egg."), ("nuevo", "es", "Soy nueva."), ("novo", "pt", "Ela é nova."), ("o pão", "pt", "Eu quero pão."), ("a rede", "pt", "Estou na rede."), ("vert", "fr", "La porte est verte."), ("l'eau", "fr", "Un verre d'eau, s'il vous plaît."), ("nuovo", "it", "Sono nuova."), ("come ti chiami?", "it", "Ciao! Come ti chiami?"), ("¿cómo te llamas?", "es", "¿Cómo te llamas?"), ("飲む", "ja", "お茶を飲みます。"), ("和", "zh", "茶和水"), ("학생", "ko", "저는 학생이에요."),
                                   ("लड़का", "hi", "दो लड़के हैं।"), ("लड़की", "hi", "तीन लड़कियाँ"), ("अच्छा", "hi", "अच्छी चाय"), ("किताब", "hi", "मेरी किताबें"), ("पढ़ना", "hi", "मैं पढ़ता हूँ।"), ("पढ़ना", "hi", "वह पढ़ेगी"), ("करना", "hi", "क्या किया?"),
                                   ("जाना", "hi", "वह गई।"), ("काम करना", "hi", "मैं काम करूँगा"), ("होना", "hi", "वे हैं"), ("तुम", "hi", "तुम!"), ("ចង់\u200bបាន", "km", "ខ្ញុំ\u200bចង់បាន\u200bតែ។"), ("ផ្ទះបាយ", "km", "នៅ\u200bផ្ទះ\u200bបាយ"), ("ធំ", "km", "ធំៗ")):
            self.assertTrue(method.finder(word, target).search(text), word)
        for word, text in (("devil's advocate", "I play devil's advocate."), ("in layman's terms", "Say it in layman's terms!"), ("ladies' night", "It is ladies' night."), ("boss's office", "the boss's office"), ("let's go", "Now let's go!"), ("don't", "I don't."), ("the devil", "The devil's here.")):
            for a, b in ((word, text), (word.replace("'", "’"), text), (word, text.replace("'", "’")), (word.replace("'", "’"), text.replace("'", "’"))):
                self.assertTrue(method.finder(a, "en").search(b), (a, b))
        self.assertFalse(method.finder("devil's advocate", "en").search("The devil is an advocate."))
        self.assertFalse(method.finder("an", "vi").search("Anh ăn bánh."))
        self.assertFalse(method.finder("이", "ko").search("아이"))
        for word, target, text in (("काला", "hi", "यह काल है"), ("है", "hi", "हैरान"), ("कल", "hi", "कला"), ("क्या", "hi", "क्यों"), ("जाना", "hi", "वह जानता है"), ("ក", "km", "កា"), ("បាន", "km", "ចង់បាន")):
            self.assertFalse(method.finder(word, target).search(text), word)
        self.assertTrue(method.finder("-은, -는", "ko").search("이름은 마이예요."))
        self.assertFalse(method.finder("-은, -는", "ko").search("은행이에요."))

    def test_a_noun_is_found_with_another_article(self):
        for word, target, text in (("el limón", "es", "Quiero un limón."), ("el limón", "es", "Aquí está mi limón."), ("el niño, la niña", "es", "Es una niña."), ("un momento", "es", "¿Tiene el momento?"), ("le livre", "fr", "C'est un livre."), ("une amie", "fr", "Voilà l'amie de Vy."), ("du pain", "fr", "Où est le pain ?"), ("the apple", "en", "I have an apple."), ("il libro", "it", "Ho un libro."), ("lo studente", "it", "Sono uno studente."), ("l'amico", "it", "È un amico."), ("l’amica", "it", "Dove sono le amiche?"), ("un'amica", "it", "Ecco l'amica di Wen."), ("la domo", "eo", "Mi havas domon.")):
            self.assertTrue(method.finder(word, target).search(text), word)
        self.assertFalse(method.finder("el limón", "es").search("Quiero el pan."))
        self.assertFalse(method.finder("el, la", "es").search("un limón"))
        self.assertFalse(method.finder("l'amico", "it").search("Ecco l'acqua."))
        self.assertFalse(method.finder("il libro", "it").search("Ecco il cappello."))
        self.assertFalse(method.finder("le café", "fr").search("Le thé, s'il vous plaît."))
        self.assertFalse(method.finder("a / an", "en").search("the apple"))

    def test_the_command(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(method.main([self.book(unit(1)).folder]), 0)
            self.assertEqual(method.main(["no-such-folder"]), 1)
        self.assertIn("method: 0 faults", out.getvalue())


if __name__ == "__main__":
    unittest.main()
