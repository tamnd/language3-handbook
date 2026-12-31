"""One book: its lessons, its pictures, its sound and its words."""

import pathlib
import re

import yaml

from . import lesson
from .tracks import tracks

HERE = pathlib.Path(__file__).parent
COLOURS = {"vi": "#0A6C63", "en": "#1455C0", "zh": "#C3272B", "ja": "#2F3E8F", "eo": "#23802A", "la": "#7A2250", "sjn": "#4C6272"}
# The sources of the drawings that show how to write a sign, with their licence.
ARPHIC = "[Arphic Public License](https://github.com/tamnd/language3-handbook/blob/main/press/signs/ARPHICPL.TXT), © 1999 Arphic Technology Co., Ltd."
STROKES = {"zh": f"[Make Me a Hanzi](https://github.com/skishore/makemeahanzi), {ARPHIC}", "ja": f"[AnimCJK](https://github.com/parsimonhi/animCJK), {ARPHIC}", "sjn": "Language 3.0, CC BY-SA 4.0. The sounds are from the [Tengwar Handbook](https://www.tecendil.com/tengwar-handbook/) of Tecendil, and the names from [Amanye Tenceli](https://at.boktypografen.se/teng_names.htm). No text of Tolkien gives the order of the strokes. Ours follows a page about [calligraphy](https://at.boktypografen.se/teng_calligraphy.htm) there. For the letters that it does not show, the order is our own."}
TAGS = {"zh": "zh", "sjn": "en"}


class Book:
    def __init__(self, folder, pictures="pictures", audio="audio", edition="", date=""):
        self.folder = pathlib.Path(folder)
        self.head = yaml.safe_load((self.folder / "book.yaml").read_text(encoding="utf-8"))
        h = self.head
        self.name, self.target, self.learner = h["name"], h["target"], h["learner"]
        self.title, self.subtitle, self.own_name, self.level, self.people = h["title"], h["subtitle"], h["own_name"], h["level"], h["people"]
        self.colour, self.tag = COLOURS[self.target], TAGS.get(self.target, self.target)
        self.labels = yaml.safe_load((HERE / "labels.yaml").read_text(encoding="utf-8"))[self.learner]
        self.lessons = [lesson.read(p) for p in sorted(self.folder.glob("[0-9][0-9].md"))]
        self.pictures, self.used = pathlib.Path(pictures), []
        self.audio = pathlib.Path(audio) / self.name
        self.tracks = {t["id"]: t for x in self.lessons for t in tracks(x, self)}
        self.edition, self.date = edition, date

    def record(self, name):
        """The record of a picture: first of this language, and then of all."""
        for folder in (self.target, "all"):
            path = self.pictures / folder / f"{name}.yaml"
            if path.exists():
                return folder, yaml.safe_load(path.read_text(encoding="utf-8"))
        return None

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

    def wordlist(self):
        seen, out = set(), []
        for x in self.lessons:
            for b in x.blocks:
                if b.kind == "words":
                    for line in filter(str.strip, b.lines):
                        word, reading, meaning, _, _ = self.word(line)
                        if lesson.plain(word) not in seen:
                            seen.add(lesson.plain(word))
                            out.append((word, reading, meaning, x.head["unit"]))
        return sorted(out, key=lambda x: (x[1] or lesson.plain(x[0])).lower())

    def about(self):
        l = self.labels
        out = [f"**{l['draft']}**" if self.head.get("state") == "draft" else "", f"{l['edition']} {self.edition or '0'}, {self.date}" if self.date else "", self.head.get("about", ""),
               f"Language 3.0, [github.com/tamnd/language3-handbook](https://github.com/tamnd/language3-handbook). [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).", l["voices"] if any(self.sound(x) for x in self.tracks) else "",
               l["strokes"].format(STROKES.get(self.target, "")) if any(b.kind == "strokes" for x in self.lessons for b in x.blocks) else ""]
        return [x for x in out if x]

    def credits(self):
        """One line for each set of drawings that the book uses."""
        out = []
        for name in self.used:
            r = self.record(name)[1]
            source = r["source"]
            site = re.sub("^https?://(www[.])?", "", source).split("/")[0]
            where = f" [{site}]({source})." if source.startswith("http") else ""
            line = f"{r['title'].partition(': ')[0]}. {r['author']}. [{r['licence']}]({r['licence_url']}).{where}"
            if line not in out:
                out.append(line)
        return out
