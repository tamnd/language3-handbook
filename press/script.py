"""Devanagari and Khmer. What the eye sees as one sign is often two to five signs in the file: a consonant, the consonants under or beside it, and the vowels around it."""

import re
import unicodedata

TALL = ("hi", "km")      # the languages of these two scripts
BREAK = "\u200b"      # a line can end here. It stands between two Khmer words, and nobody sees it
NAGARI, NAGARI_MARKS = "[\u0904-\u0939\u093d\u0950\u0958-\u0961\u0972-\u097f]", "[\u0900-\u0903\u093a-\u093c\u093e-\u094c\u094e\u094f\u0951-\u0957\u0962\u0963]"
KHMER, KHMER_MARKS = "[\u1780-\u17b3]", "[\u17b4-\u17d1\u17d3\u17dd]"
CLUSTER = re.compile(f"{NAGARI}{NAGARI_MARKS}*(?:\u094d\u200d?{NAGARI}{NAGARI_MARKS}*)*(?:\u094d[\u200c\u200d]?)?|{KHMER}(?:\u17d2{KHMER}|{KHMER_MARKS}|\u200c)*|.", re.S)
LONG = 9      # no Khmer word of the first books has more signs
# How a text goes wrong when somebody types it. The page looks almost right, but the search, the order and the voice do not find the word.
ALONE = "a vowel sign has no consonant before it; to show the sign alone, write a hyphen before it, as -%s"
WRONG = {
    "hi": ((re.compile(f"(?<!^)(?<!{NAGARI[:-1]}{NAGARI_MARKS[1:-1]}-])(?:{NAGARI_MARKS}|\u094d)"), ALONE % "\u093e"),
           (re.compile("\u0905[\u093e-\u094c]|\u090f[\u0947\u0948]"), "a vowel at the start of a syllable is one letter, as आ and ऐ, and not अ or ए with a sign"),
           (re.compile(f"{NAGARI_MARKS[:-1]}{NAGARI[1:]}[|]"), "the sentence ends with ।, and | is for the parts of a line")),
    "km": ((re.compile(f"(?<!^)(?<!{KHMER[:-1]}{KHMER_MARKS[1:-1]}\u200c-])(?:{KHMER_MARKS}|\u17d2)"), ALONE % "\u17b6"),
           (re.compile("\u17c1[\u17b6\u17b8]"), "the vowels \u17be and \u17c4 are one sign each, and not two"),
           (re.compile("\u17c6[\u17b6-\u17c5]"), "the sign \u17c6 comes after the vowel"),
           (re.compile("[\u17b6-\u17c8][\u17c9\u17ca\u17d2]"), "the consonant below and the signs \u17c9 and \u17ca come before the vowel"),
           (re.compile(f"^{BREAK}|{BREAK}$|\\s{BREAK}|{BREAK}[\\s{BREAK}.,?!៕។ៗ]|\u17d2{BREAK}|{BREAK}(?:{KHMER_MARKS}|\u17d2)"), "a break (U+200B) stands between two words, one time, and not beside a space or before a mark of the sentence")),
}


def clusters(text):
    """The text as a list of whole written signs: हिन्दी has the two signs हि and न्दी. Breaks go away."""
    return CLUSTER.findall(unicodedata.normalize("NFC", text).replace(BREAK, ""))


def sounds(text):
    """The letters and their marks, without spaces and punctuation. In Devanagari and Khmer the vowels are marks."""
    return "".join(c for c in text if c.isalnum() or unicodedata.category(c)[0] == "M")


def faults(text, target):
    """What is wrong in the way a text is typed."""
    text = re.sub(r"\{([^{}|]*)\|[^{}]*\}", r"\1", text)      # {word|reading}
    out = [message for pattern, message in WRONG.get(target, ()) if pattern.search(text)]
    if target == "km":
        out += [f"{len(clusters(run))} Khmer signs without a break; put U+200B between the words" for run in re.findall(f"(?:{KHMER}|{KHMER_MARKS}|\u17d2)+", text) if len(clusters(run)) > LONG]
    return out
