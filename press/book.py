"""One book: its lessons, its pictures, its sound and its words."""

import pathlib
import re

from . import edition as editions
from . import lesson, more, order
from .data import load
from .tracks import tracks

HERE = pathlib.Path(__file__).parent
COLOURS = {"vi": "#0A6C63", "en": "#1455C0", "es": "#8A6A00", "fr": "#0F5E8C", "pt": "#8230A4", "it": "#4F6B00", "zh": "#C3272B", "ja": "#2F3E8F", "ko": "#9A4A1C", "eo": "#23802A", "la": "#7A2250", "sjn": "#4C6272", "hi": "#B3400E", "km": "#A3195B", "de": "#5A4A42"}
AUTHOR = "Duc-Tam Nguyen"
REPO = "https://github.com/tamnd/language3-handbook"
# The sources of the drawings that show how to write a sign, with their licence. docs/strokes.md says more.
ARPHIC = f"([Arphic Public License]({REPO}/blob/main/press/signs/ARPHICPL.TXT), © 1999 Arphic Technology Co., Ltd.)"
STROKES = {"zh": f"[Make Me a Hanzi](https://github.com/skishore/makemeahanzi) {ARPHIC}", "ja": f"[AnimCJK](https://github.com/parsimonhi/animCJK) {ARPHIC}",
           "sjn": "[Tengwar Handbook](https://www.tecendil.com/tengwar-handbook/), [Amanye Tenceli](https://at.boktypografen.se/teng_names.htm)"}
TAGS = {"zh": "zh", "sjn": "en"}


def translated(level, head):
    """If each line of a dialogue needs its translation. From B2 and F3 on, and in a book with `lines: target`, only the new words have a meaning."""
    return level not in lesson.LATER_LEVELS and head.get("lines") != "target"


class Book:
    def __init__(self, folder, pictures="pictures", audio="audio", edition="", date=""):
        self.folder = pathlib.Path(folder)
        self.head = editions.head_of(self.folder)
        h = self.head
        self.name, self.target, self.learner = h["name"], h["target"], h["learner"]
        self.title, self.subtitle, self.own_name, self.level, self.people = h["title"], h["subtitle"], h["own_name"], h["level"], h["people"]
        self.translated = translated(self.level, h)
        self.colour, self.tag = COLOURS.get(self.target, "#3F5566"), TAGS.get(self.target, self.target)
        labels = load(HERE / "labels.yaml")
        self.labels = labels[self.learner] | {"own": labels["own"][self.learner]}
        number = re.search(r"-[a-c][12]-(\d)$", self.name)      # B1 and higher have two books
        self.volume = self.labels["volume"].format(number[1]) if number else ""
        self.full_title = f"{self.own_name} {' '.join(filter(None, [self.level, self.volume]))}. {self.title}"
        self.lessons = editions.units(self.folder)
        for x in self.lessons:
            x.more = more.page(self.folder, self.learner, x.head["unit"])
        self.pictures, self.used = pathlib.Path(pictures), []
        self.audio = pathlib.Path(audio) / self.name
        self.tracks = {t["id"]: t for x in self.lessons for t in tracks(x, self)}
        self.edition, self.date = edition, date

    def record(self, name):
        """The record of a picture: first of this language, and then of all."""
        for folder in (self.target, "all"):
            path = self.pictures / folder / f"{name}.yaml"
            if path.exists():
                return folder, load(path)
        return None

    def wide(self, name):
        """A picture of a whole line, with `role: line`, is too small beside a word: it stands below it."""
        return bool(name) and (self.record(name) or ("", {}))[1].get("role") == "line"

    def picture(self, name):
        found = self.record(name) if name else None
        if not found:
            return None
        if name not in self.used:
            self.used.append(name)
        return f"pictures/{found[0]}/{found[1]['file']}"

    def sound(self, track):
        """The sound file of a track, if somebody made it."""
        path = self.audio / f"{track}.m4a"
        return path if track and path.exists() else None

    def word(self, line):
        """`word | meaning | example | picture`. A word can have a reading: `你好 (nǐ hǎo) | hello`."""
        word, meaning, example, pic = lesson.fields(line, 4)[:4]
        m = re.fullmatch(r"(.+?) \((.+)\)", word)
        return (m[1], m[2], meaning, example, pic) if m else (word, "", meaning, example, pic)

    def more_word(self, w):
        """A word of a word page with the same parts as `word`. The sound of an English word stands before its meaning, as in the lists of the units."""
        sound = w.reading.startswith("/")
        return w.word, "" if sound else w.reading, f"{w.reading} {w.gloss}" if sound else w.gloss, f"*{w.phrase.replace('*', '')}*" if w.phrase else "", ""

    def wordlist(self, more=True):
        """Each new word with its reading and its meanings, and the unit of each meaning. Without `more`, only the words of the lists in the units and not those of the word pages."""
        seen = {}
        for x in self.lessons:
            words = [self.word(line) for b in x.blocks if b.kind == "words" for line in filter(str.strip, b.lines)]
            for word, reading, meaning, _, _ in words + [self.more_word(w) for w in (x.more.words if more and x.more else ())]:
                meanings = seen.setdefault((lesson.plain(word), lesson.plain(reading)), (word, reading, []))[2]
                if meaning not in [m for m, _ in meanings]:
                    meanings.append((meaning, x.head["unit"]))
        return sorted(seen.values(), key=lambda x: order.key(x[0], x[1], self.target))

    def imprint(self):
        """The small print at the foot of the front pages: the edition, the state, the licence, the drawings and where the sources are. Call it after the units, because they say which drawings the book uses."""
        l = self.labels
        folder = f"{REPO}/tree/main/books/{'/'.join((editions.core_of(self.folder) or self.folder).parts[-3:])}"
        drawings = "; ".join(filter(None, [*self.credits(), STROKES.get(self.target, "") if any(b.kind == "strokes" for x in self.lessons for b in x.blocks) else ""]))
        out = [f"{AUTHOR}. Language 3.0. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). " + (f"{l['edition']} {self.edition or '0'}, {self.date}." if self.date else ""),
               self.head.get("about", "") if self.target == "sjn" else "",        # who owns the language, and what the star means
               l["draft"] if self.head.get("state") == "draft" else "",
               f"{l['drawings']}: {drawings}." if drawings else "",
               f"{l['sources']}: [{folder.partition('//')[2]}]({folder}).", l["voices"] if any(self.sound(x) for x in self.tracks) else ""]
        return [x.strip() for x in out if x]

    def credits(self):
        """The makers of the drawings that the book uses, each one time, with the licence."""
        records = [self.record(name)[1] for name in self.used]
        return list(dict.fromkeys(f"[{r['author']}]({r['source']}) ([{r['licence']}]({r['licence_url']}))" for r in records if r["source"].startswith("http") and r["author"] != "Language 3.0"))
