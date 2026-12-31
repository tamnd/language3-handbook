"""The order of the words in the list at the end of a book, as a dictionary of that language has it."""

import re
import unicodedata

from .lesson import inline, plain
from .script import TALL, sounds

VI = {c: i for i, c in enumerate("aăâbcdđeêfghijklmnoôơpqrstuưvwxyz")}
VI_TONES = {c: i for i, c in enumerate("\u0300\u0309\u0303\u0301\u0323", 1)}      # huyền, hỏi, ngã, sắc, nặng
EO = {c: i for i, c in enumerate("abcĉdefgĝhĥijĵklmnoprsŝtuŭvz")}
ES = {c: i for i, c in enumerate("abcdefghijklmnñopqrstuvwxyz")}
ZH_TONES = {c: i for i, c in enumerate("\u0304\u0301\u030c\u0300", 1)}
SYLLABLE = re.compile(r"(?:[zcs]h|[bpmfdtnlgkhjqxrzcsyw])?[aeiouvê]+(?:(?:ng|n|r)(?![aeiouvê]))?|[a-zê]+")      # v is ü
VOWELS = {v: row for v, row in zip("あいうえお", ("あかさたなはまやらわ", "いきしちにひみり", "うくすつぬふむゆる", "えけせてねへめれ", "おこそとのほもよろを"))}
HI_MARKS = {"\u0902": 1, "\u0901": 2, "\u093c": 3}      # ं, ँ and the dot below
KM = {c: i for i, c in enumerate("កខគឃងចឆជឈញដឋឌឍណតថទធនបផពភមយរឫឬលឭឮវឝឞសហឡអ")}
KM_VOWELS = ["\u17b6", *map(chr, range(0x17b7, 0x17c6)), "\u17bb\u17c6", "\u17c6", "\u17b6\u17c6", "\u17c7", "\u17b7\u17c7", "\u17bb\u17c7", "\u17c1\u17c7", "\u17c4\u17c7", "\u17d2"]      # the consonant below comes after all vowels
KM |= {v: len(KM) + i for i, v in enumerate(KM_VOWELS)}
KM_PARTS = re.compile("|".join(sorted(KM, key=len, reverse=True)) + "|.", re.S)
KM_ALONE = str.maketrans({"ឣ": "អ", "ឤ": "អា", "ឥ": "អិ", "ឦ": "អី", "ឧ": "អុ", "ឨ": "អុក", "ឩ": "អូ", "ឪ": "អូវ", "ឯ": "អែ", "ឰ": "អៃ", "ឱ": "អោ", "ឲ": "អោ", "ឳ": "អៅ"})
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


def hindi(word):
    """Letter by letter, as the Oxford dictionary: कं and कँ, then क with a letter after it, then का, कि and all vowels, then क्य. A dot below counts only if all else is the same."""
    text = unicodedata.normalize("NFD", word).replace("\u0901", "\u0902")
    return [0 if c == " " else ord(c) for c in text if (c == " " or sounds(c)) and c != "\u093c"], [HI_MARKS.get(c, 0) for c in unicodedata.normalize("NFD", word)]


def khmer(word):
    """Consonant, then vowel, then the consonant below, as the dictionary of Chuon Nath and CLDR: កក, កា, កុំ, កះ, ក្រ. A vowel that stands alone counts as អ with this vowel, and the small signs above count only if all else is the same."""
    text = re.sub("([ក-អ])\u17cc", "រ\u17d2\\1", word).translate(KM_ALONE)
    signs = "\u17b4\u17b5\u17c8-\u17d1\u17d3\u17dd"
    letters = "".join(c for c in re.sub(f"[{signs}]", "", text) if c == " " or sounds(c))
    return [-1 if x == " " else KM.get(x, len(KM) + ord(x[0])) for x in KM_PARTS.findall(letters)], re.sub(f"[^{signs}]", "", text)


def key(word, reading, target):
    """What `sorted` compares."""
    text = unicodedata.normalize("NFC", plain(word)).lower()
    if target == "vi":
        return vietnamese(text), text
    if target == "zh" and reading:
        return chinese(plain(reading)), text
    if target == "ja":
        return japanese(word), text
    if target in TALL:
        return (hindi if target == "hi" else khmer)(text), text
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
    if target == "de":      # "der Teig" stands under t. ß counts as ss, and ä as a
        text = re.sub(r"^(?:der|die|das|ein|eine) (?=\w)", "", text).replace("ß", "ss")
    letters = "".join(c for c in unicodedata.normalize("NFD", text) if c.isalpha() or c == " ")      # a macron or an accent does not count
    return letters.strip(), text
