"""The order of the words in the list at the end of a book, as a dictionary of that language has it."""

import re
import unicodedata

from .lesson import inline, plain

VI = {c: i for i, c in enumerate("aăâbcdđeêfghijklmnoôơpqrstuưvwxyz")}
VI_TONES = {c: i for i, c in enumerate("\u0300\u0309\u0303\u0301\u0323", 1)}      # huyền, hỏi, ngã, sắc, nặng
EO = {c: i for i, c in enumerate("abcĉdefgĝhĥijĵklmnoprsŝtuŭvz")}
ES = {c: i for i, c in enumerate("abcdefghijklmnñopqrstuvwxyz")}
ZH_TONES = {c: i for i, c in enumerate("\u0304\u0301\u030c\u0300", 1)}
SYLLABLE = re.compile(r"(?:[zcs]h|[bpmfdtnlgkhjqxrzcsyw])?[aeiouvê]+(?:(?:ng|n|r)(?![aeiouvê]))?|[a-zê]+")      # v is ü
VOWELS = {v: row for v, row in zip("あいうえお", ("あかさたなはまやらわ", "いきしちにひみり", "うくすつぬふむゆる", "えけせてねへめれ", "おこそとのほもよろを"))}
SMALL = str.maketrans("ぁぃぅぇぉっゃゅょゎ", "あいうえおつやゆよわ")


def split(text, marks):
    """The text without these marks, and the marks."""
    text = unicodedata.normalize("NFD", text)
    return unicodedata.normalize("NFC", "".join(c for c in text if c not in marks)), "".join(c for c in text if c in marks)


def alphabet(text, letters):
    return [letters.get(c, len(letters) + ord(c)) for c in text]


def vietnamese(word):
    """One syllable after the other: first its letters, then its tone."""
    pairs = [split(x, VI_TONES) for x in re.findall(r"\w+", word)]
    return [(alphabet(a, VI), VI_TONES.get(tone[:1], 0)) for a, tone in pairs]


def chinese(pinyin):
    """One syllable after the other: first its letters, then its tone. The light tone is the last."""
    text = unicodedata.normalize("NFD", pinyin.lower()).replace("u\u0308", "v")
    out = []
    for part in re.findall(r"[a-z\u0300-\u036f]+", text):
        bare = [c for c in part if c not in ZH_TONES]
        tones = {len([c for c in part[:i] if c not in ZH_TONES]) - 1: ZH_TONES[t] for i, t in enumerate(part) if t in ZH_TONES}
        for m in SYLLABLE.finditer("".join(bare)):
            out.append((m[0].replace("v", "u\u0308"), next((tones[i] for i in range(*m.span()) if i in tones), 5)))
    return out


def japanese(word):
    """The kana of the word: `{日本|にほん}` gives にほん. A long line counts as the vowel before it."""
    def kana(parts):
        return "".join(v[1] if k == "ruby" else v if k in ("text", "key") else kana(v) if k in ("target", "strong", "em") else "" for k, v in parts)
    text = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in kana(inline(word)) if c.isalnum() or c == "ー")
    out = ""
    for c in text:
        base = split(out[-1:], "\u3099\u309a")[0].translate(SMALL)
        out += next((v for v, row in VOWELS.items() if base and base in row), "") if c == "ー" else c
    return split(out.translate(SMALL), "\u3099\u309a")[0], unicodedata.normalize("NFD", out)


def key(word, reading, target):
    """What `sorted` compares."""
    text = unicodedata.normalize("NFC", plain(word)).lower()
    if target == "vi":
        return vietnamese(text), text
    if target == "zh" and reading:
        return chinese(plain(reading)), text
    if target == "ja":
        return japanese(word), text
    if target == "eo":
        return alphabet("".join(c for c in text if c.isalpha() or c == " "), {" ": -1} | EO), text
    if target == "es":      # ñ is a letter of its own, and an accent does not count
        bare = "".join(c if c == "ñ" else unicodedata.normalize("NFD", c)[0] for c in text if c.isalpha() or c == " ")
        return alphabet(bare, {" ": -1} | ES), text
    if target == "pt":      # "a rede" stands under r. ç counts as c, and ã as a
        text = re.sub(r"^[oa]s? (?=\w)", "", text)
    if target == "fr":      # "le livre" stands under l and "l'eau" under e. œ counts as oe
        text = re.sub(r"^(?:l['’]|(?:le|la|les|un|une|des|du) )(?=\w)", "", text).replace("œ", "oe").replace("æ", "ae")
    if target == "it":      # "il libro" stands under l, and "l'amico" under a
        text = re.sub(r"^(?:(?:il|lo|la|i|gli|le|un|uno|una) (?=\w)|(?:l|un)['’](?=\w))", "", text)
    letters = "".join(c for c in unicodedata.normalize("NFD", text) if c.isalpha() or c == " ")      # a macron or an accent does not count
    return letters.strip(), text
