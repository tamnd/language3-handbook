"""Write a book as Typst source."""

import json
import re

import segno

from . import strokes
from .lesson import blocks, changes, fields, glosses, inline, plain, plain_parts, task_parts, write_parts
from .puzzle import square


def s(text):
    return json.dumps(text, ensure_ascii=False)


# The blocks that a sentence before them leads to.
LEADS_TO = ("role", "real", "say", "tones", "pitch", "pattern", "ladder", "examples", "table", "signs", "strokes")
# The blocks that give parts of a page and not one field.
PARTS = ("step", "talk", "story", "exercise", "culture", "task", "signs", "strokes")
WIDE = ("role", "pictures")


class Writer:
    def __init__(self, book):
        self.book, self.labels = book, book.labels
        self.key = []       # (unit, title, answers)
        self.sources = []   # (unit, lines)

    # Text inside a block

    def parts(self, parts):
        out = []
        for i, (kind, v) in enumerate(parts):
            if i and parts[i - 1][0] == "blank" and re.match(r"[.,;:!?)。，！？、]", plain_parts([(kind, v)])):
                out.append("#sym.wj;")      # a gap and the mark after it stay on one line
            if kind == "text":
                out.append("#" + s(v) + ";")
            elif kind == "target":
                out.append(f"#t[{self.own(self.parts(v))}]")
            elif kind == "strong":
                out.append(f"#strong[{self.parts(v)}]")
            elif kind == "em":
                out.append(f"#emph[{self.parts(v)}]")
            elif kind == "key":
                out.append(f"#key({s(v)})")
            elif kind == "link":
                out.append(f"#link({s(v[1])})[#{s(v[0])};]")
            elif kind == "ruby":
                out.append(f"#rb({s(v[0])}, {s(v[1])})")
            elif kind == "blank":
                out.append(f"#blank({v})")
        return "".join(out)

    def x(self, text):
        return "[" + self.parts(inline(text)) + "]"

    def target(self, text):
        """A line that is only the language of the book."""
        return f"[#text(lang: {s(self.book.tag)})[{self.own(self.parts(inline(text)))}]]"

    def own(self, text):
        """Japanese and Chinese share signs, but each has its own shapes."""
        return f"#kana[{text}]" if self.book.target == "ja" and self.book.learner == "zh" else text

    def list(self, xs):
        return "(" + "".join(x + ", " for x in xs) + ")"

    def notes(self, text):
        return self.list(f"({self.target(a) if a else '[]'}, {self.x(b)})" for a, b in glosses(text))

    def photo(self, name):
        found = self.book.picture(name) if name else None
        return s(found) if found else "none"

    def qr(self, block):
        """The code that opens the track of a block on the website."""
        if not self.book.sound(block.track):
            return "none"
        url = self.book.tracks[block.track]["url"]
        svg = segno.make(url, error="m", micro=False).svg_inline(scale=4, border=0, dark="#161616")
        return f"qrcode({s(svg)}, {s(url)}, [#{s(self.labels['listen'])};])"

    # Blocks

    def block(self, b, unit):
        f = getattr(self, "b_" + b.kind, None)
        if not f:
            raise ValueError(f"typ: no way to write {b.kind}")
        return f(b, unit)

    def b_h2(self, b, u):
        return f"#h2({self.x(b.title)})"

    def b_h3(self, b, u):
        return f"#h3({self.x(b.title)})"

    def b_p(self, b, u):
        return self.parts(inline(b.lines[0])) + "\n"

    def b_ul(self, b, u):
        return "\n".join("- " + self.parts(inline(x)) for x in b.lines) + "\n"

    def b_ol(self, b, u):
        return "#items(" + ", ".join(self.x(x) for x in b.lines) + ")\n"

    def b_table(self, b, u):
        return f"#plaintable(rows: {self.list(self.list(self.x(c) for c in r) for r in b.lines)})"

    def flow(self, lines, u):
        return "\n".join(self.block(x, u) for x in blocks(lines))

    def items(self, bs, u):
        """The blocks as the parts that the function `flow` puts on the pages."""
        out, before = [], None
        for b, after in zip(bs, [*bs[1:], None]):
            text = self.block(b, u)
            if not text.strip():
                continue
            if b.kind in PARTS or b.kind == "words" and not self.many_pictures(b):
                out.append(text)
            else:
                wide = b.kind in WIDE or b.kind == "words" and self.many_pictures(b)
                near = "7mm" if b.kind == "h3" else {"h3": "2.4mm", "p": "2.6mm"}.get(before, "5.6mm")
                glue = b.kind in ("h2", "h3") or b.kind == "p" and after and after.kind in LEADS_TO
                out.append(f"{'w' if wide else 'a' if b.kind == 'pattern' else 'n'}([{text}], gap: {near}, glue: {'true' if glue else 'false'})")
            before = b.kind
        return " + ".join(out) or "()"

    def many_pictures(self, b):
        return sum(bool(self.book.picture(self.book.word(x)[4])) for x in b.lines if x.strip()) > 4

    def b_first(self, b, u):
        return f"#first(head: {self.x(self.labels['first'])})[{self.flow(b.lines, u)}]"

    def b_recall(self, b, u):
        """Questions about older units. The answers are in the key."""
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        self.key.append((u, self.labels["recall"], [f"*{a.strip('*')}*" for _, a in rows]))
        return f"#recall(head: {self.x(self.labels['recall'])}, about: {self.x(self.labels['recall_about'])}, items: {self.list(self.x(q) for q, _ in rows)})"

    def b_next(self, b, u):
        return f"#nextup(head: {self.x(self.labels['next'])})[{self.flow(b.lines, u)}]"

    def person(self, who):
        """A person of the book with a colour and a face."""
        n = list(self.book.people).index(who)
        p = self.book.people[who]
        return f"(n: {n}, name: {self.x(p['name'])}, initial: {s(plain(p['name'])[0])}, face: {self.photo('face-' + who)})"

    def b_step(self, b, u):
        self.at += 1
        skill, *pic = b.args
        return f"step(unit: {u}, n: {self.at}, skill: {s(skill)}, name: {self.x(self.labels[skill])}, title: {self.x(b.title)}, photo: {self.photo(pic[0]) if pic else 'none'})"

    def b_talk(self, b, u):
        lines, meaning = [], []
        people = list(dict.fromkeys(x.partition(": ")[0] for x in b.lines if x.strip()))
        for line in b.lines:
            if not line.strip():
                continue
            who, _, rest = line.partition(": ")
            target, mean, notes = fields(rest, 3)[:3]
            lines.append(f"(person: {people.index(who)}, target: {self.target(target)}, notes: {self.notes(notes)})")
            meaning.append(f"#text(weight: 700)[{self.parts(inline(self.book.people[who]['name']))}] {self.parts(inline(mean))}")
        head = f"#label({self.x(self.labels['translation'])}) #linebreak()"
        return (f"talk(title: {self.target(b.title) if b.args and b.args[0] == 'target' else self.x(b.title)}, qr: {self.qr(b)}, people: {self.list(self.person(x) for x in people)}, lines: {self.list(lines)}, "
                f"translation: [{head}\n{' #linebreak() '.join(meaning)}])")

    def b_role(self, b, u):
        cards = []
        for line in b.lines:
            if line.startswith("- "):
                cards[-1][1].append(line)
            elif line.strip():
                cards.append((line, []))
        return "#role(items: " + self.list(f"({self.x(a)}, [{self.flow(rest, u)}])" for a, rest in cards) + ")"

    def b_real(self, b, u):
        kind, title = (b.title, b.args[0]) if b.args else (b.title, "")
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        return f"#real(kind: {s(kind)}, title: {self.target(title) if title else '[]'}, rows: {self.list(f'({self.target(a)}, {self.target(c) if c else chr(91) + chr(93)})' for a, c in rows)})"

    def b_write(self, b, u):
        text, start, answer, n = write_parts(b.lines)
        if answer:
            self.key.append((u, b.title, answer))
        return f"#writing(title: {self.x(b.title)}, start: {self.target(start) if start else '[]'}, lines: {n})[{self.flow(text, u)}]"

    def b_puzzle(self, b, u):
        rows = [fields(x, 2)[:2] for x in b.lines if " | " in x]
        grid, places = square([plain(a) for a, _ in rows])
        self.key.append((u, b.title, [f"*{a}*: {self.labels['row']} {y}, {self.labels['column']} {x}, {self.labels[way]}" for (a, _), (y, x, way) in zip(rows, places)]))
        hint = " ".join(x for x in b.lines if x.strip() and " | " not in x)
        return f"#puzzle(title: {self.x(b.title)}, hint: {self.x(hint)}, grid-rows: {self.list(self.list(s(c) for c in r) for r in grid)}, words: {self.list(self.x(m) for _, m in rows)})"

    def b_smile(self, b, u):
        return f"#smile(title: {self.x(b.title)})[{self.flow(b.lines, u)}]"

    def b_big(self, b, u):
        return f"#big(lines: {self.list(self.x(x) for x in b.lines if x.strip())})"

    def b_words(self, b, u):
        items, pics = [], []
        for line in b.lines:
            if not line.strip():
                continue
            word, reading, meaning, example, pic = self.book.word(line)
            if pic and self.book.picture(pic):
                pics.append(f"(word: {self.target(word)}, meaning: {self.x(meaning)}, photo: {self.photo(pic)})")
            else:
                items.append(f"(word: {self.target(word)}, reading: {self.x(reading) if reading else '[]'}, meaning: {self.x(meaning)}, example: {self.x(example) if example else '[]'})")
        args = f"(title: {self.x(b.title)}, qr: {self.qr(b)}, items: {self.list(items)})"
        if self.many_pictures(b):
            return (f"#words{args}\n" if items else "") + f"#wordpics(items: {self.list(pics)})"
        return " + ".join(([f"wordrows{args}"] if items else []) + ([f"n([#wordpics(items: {self.list(pics)})], gap: 3.4mm)"] if pics else []))

    def b_note(self, b, u):
        return f"#note(title: {self.x(b.title)})[{self.flow(b.lines, u)}]"

    def b_ladder(self, b, u):
        return "#ladder(items: " + self.list("(" + ", ".join(self.x(x) for x in fields(line, 3)[:3]) + ")" for line in b.lines if line.strip()) + ")"

    def b_try(self, b, u):
        head = b.title or self.labels["try"]
        text, items, bank = self.tasks(b, u, head)
        return f"#ask(head: {self.x(head)})[{text}" + (f"\n#bankrow({', '.join(bank)})" if bank else "") + (f"\n#items({', '.join(items)})" if items else "") + "]"

    def tasks(self, b, u, title):
        """An exercise: the text before it, its items and its bank of words."""
        intro, items, answers, bank, _ = task_parts(b.lines)
        if answers:
            self.key.append((u, title, answers))
        return self.flow(intro, u), ["writeline" if re.fullmatch(r"\**_{3,}\**", x) else self.x(x) for x in items], [self.target(x) for x in bank]

    def b_exercise(self, b, u):
        self.count += 1
        text, items, bank = self.tasks(b, u, b.title)
        return f"practice(n: {self.count}, heard: {'true' if task_parts(b.lines)[4] else 'false'}, title: {self.x(b.title)}, qr: {self.qr(b)}, before: {f'[{text}]' if text else 'none'}, xs: {self.list(items)}, bank: {self.list(bank)})"

    def b_pattern(self, b, u):
        rows = [[x.strip() for x in line.lstrip("+ ").split(" | ")] for line in b.lines if line.strip()]
        n = len(rows[0])
        rows = [r + [""] * (n - len(r)) for r in rows]
        change = changes(rows)
        return (f"#pattern(target: {self.list(self.target(x) for x in rows[0])}, gloss: {self.list(self.x(x) for x in rows[1])}, "
                f"more: {self.list(self.list(self.target(x) for x in r) for r in rows[2:])}, change: {self.list('true' if x else 'false' for x in change)})")

    def b_mistake(self, b, u):
        v = dict(line.split(": ", 1) for line in b.lines if line.strip())
        return f"#mistake(no: {self.target(v['no'])}, why: {self.x(v['why'])}, yes: {self.target(v['yes'])})"

    def b_examples(self, b, u):
        return f"#examples(qr: {self.qr(b)}, items: " + self.list(f"({self.target(a)}, {self.x(m)})" for a, m in (fields(x, 2)[:2] for x in b.lines if x.strip())) + ")"

    def b_tones(self, b, u):
        out = []
        for line in b.lines:
            if line.strip():
                word, meaning, name, points = fields(line, 4)[:4]
                out.append(f"(word: {self.target(word)}, meaning: {self.x(meaning)}, name: {self.x(name)}, points: ({', '.join(points.split())}))")
        return f"#tones(qr: {self.qr(b)}, items: {self.list(out)})"

    def b_say(self, b, u):
        intro = " ".join(x for x in b.lines if x.strip() and " | " not in x)
        rows = [x for x in b.lines if " | " in x]
        longest = max((len(plain(x)) for x in rows), default=0)
        columns = 3 if longest < 15 else 2 if longest < 26 else 1
        return f"#say(columns: {columns}, qr: {self.qr(b)}, intro: {self.x(intro) if intro else '[]'}, items: " + self.list("(" + ", ".join(self.target(x) for x in line.split(" | ")) + ",)" for line in rows) + ")"

    def b_pitch(self, b, u):
        out = []
        for line in b.lines:
            if line.strip():
                word, meaning, morae, heights = fields(line, 4)[:4]
                out.append(f"(word: {self.target(word)}, meaning: {self.x(meaning)}, morae: {self.list(s(x) for x in morae.split())}, high: {self.list('true' if x == 'H' else 'false' for x in heights)})")
        return f"#pitch(qr: {self.qr(b)}, items: {self.list(out)})"

    def b_signs(self, b, u):
        out = []
        for line in b.lines:
            if line.strip():
                sign, reading, meaning, about, more = fields(line, 5)[:5]
                out.append(f"(sign: {self.target(sign)}, reading: {self.x(reading)}, meaning: {self.x(meaning)}, about: {self.x(about) if about else '[]'}, more: {self.target(more) if more else '[]'})")
        return (f"n([#h3({self.x(b.title)})], gap: 7mm, glue: true) + " if b.title else "") + f"signs({self.list(out)}).flatten()"

    def b_strokes(self, b, u):
        """One part for each sign and for each word, so that the block can go over a page."""
        target, sjn = self.book.target, self.book.target == "sjn"
        signs, words = strokes.block(b.lines, target)
        items = self.list(f"(data: json(bytes({s(json.dumps(strokes.sign(a, target)))})), name: {self.target(a) if sjn else '[]'}, sound: {self.x(r)}, meaning: {self.x(m)}, help: {self.x(h)})" for a, r, m, h in signs)
        rows = self.list(f"(kind: {s(kind)}, text: {self.target(a)}, reading: {self.x(r)}, meaning: {self.x(m)}, "
                         f"data: {'json(bytes(' + s(json.dumps(strokes.word(a, letters, target))) + '))' if sjn or kind == 'word' else '()'})" for kind, a, r, m, letters in words)
        fonts = "(sans: (\"Source Sans 3\", cjk), hand: (" + s({"zh": "Long Cang", "ja": "Zen Kurenaido"}.get(target, "Source Sans 3")) + ", cjk))"
        return (f"n([#h3({self.x(b.title)})], gap: 7mm, glue: true) + " if b.title else "") + f"stroke-parts(items: {items}, words: {rows}, fonts: {fonts}).map(x => n(x, gap: 6.5mm)).flatten()"

    def b_sources(self, b, u):
        self.sources.append((u, b.lines))       # they stand at the end of the book
        return ""

    def b_story(self, b, u):
        translation, pic = (b.args + ["", ""])[:2]
        paras = []
        for line in b.lines:
            if line.strip():
                target, notes = fields(line, 2)[:2]
                paras.append(f"(target: {self.target(target)}, notes: {self.notes(notes)})")
        return f"story(title: {self.target(b.title)}, translation: {self.x(translation)}, qr: {self.qr(b)}, photo: {self.photo(pic)}, paras: {self.list(paras)})"

    def b_culture(self, b, u):
        pic = self.photo(b.args[0] if b.args else "")
        head = f"step(unit: {u}, n: 0, skill: \"culture\", name: {self.x(self.labels['culture'])}, title: {self.x(b.title)})"
        return head + (f" + w(photo({pic}, height: 62mm), hold: true)" if pic != "none" else "") + " + " + self.items(blocks(b.lines), u)

    def b_task(self, b, u):
        return f"step(unit: {u}, n: 0, skill: \"task\", name: {self.x(self.labels['task'])}, title: {self.x(b.title)}) + " + self.items(blocks(b.lines), u)

    def b_can(self, b, u):
        """The learner does each line without looking, today and two more times. The examples are in the key."""
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        self.key.append((u, self.labels["can"], [f"*{e.strip('*')}*" for _, e in rows]))
        return f"#can(head: {self.x(self.labels['can'])}, about: {self.x(self.labels['can_about'])}, times: {self.list(self.x(t) for t in self.labels['times'])}, items: {self.list(self.x(a) for a, _ in rows)})"

    def b_picture(self, b, u):
        if not self.book.picture(b.title):
            return ""
        return f"#photo({self.photo(b.title)}, caption: {self.x(b.args[0]) if b.args else '[]'})"

    def b_pictures(self, b, u):
        items = [(p, c) for p, c in (fields(x, 2)[:2] for x in b.lines if x.strip()) if self.book.picture(p)]
        return "#photos(items: " + self.list(f"(photo: {self.photo(p)}, caption: {self.x(c)})" for p, c in items) + ")" if items else ""

    # The book

    def unit(self, n):
        """Unit 1, Bài 1 or 第 1 课."""
        return f"{self.labels['unit']} {n}{self.labels.get('unit_end', '')}"

    def crowd(self, who):
        """The drawings of people who stand on a page."""
        return self.list(self.photo("body-" + x) for x in who if self.book.picture("body-" + x))

    def cover(self):
        b = self.book
        return (f'#import "book.typ": *\n#import "strokes.typ": stroke-parts\n#show: book.with(lang: {s(b.learner)}, title: {s(b.title)}, author: "Language 3.0", color: rgb({s(b.colour)}))\n'
                f"#cover(name: {self.target(b.own_name)}, title: {self.x(b.title)}, subtitle: {self.x(b.subtitle)}, "
                f"level: {s(b.level)}, people: {self.crowd(list(b.people)[:3])}, color: rgb({s(b.colour)}), size: {b.head.get('cover_size', 78)}pt)")

    def write(self):
        b, l = self.book, self.labels
        out = [self.cover()]
        out.append(f"#h2({self.x(l['contents'])})\n#toc({self.list(f'(unit: {x.head["unit"]}, title: {self.target(x.head["title"])}, subtitle: {self.x(x.head["subtitle"])}, goals: {self.list(self.x(g) for g in x.head["goals"])})' for x in b.lessons)})")
        out.append(f"#h2({self.x(l['people'])})\n#cast(items: " + self.list(f"(name: {self.target(p['name'])}, age: {s(str(p.get('age', '')))}, about: {self.x(p['about'])}, initial: {s(plain(p['name'])[0])}, face: {self.photo('face-' + k)})" for k, p in b.people.items() if p.get("about")) + ")")
        out.append("#pagebreak()")
        for lesson in b.lessons:
            h = lesson.head
            u = h["unit"]
            self.at = self.count = 0
            steps = self.list(f"(skill: {s(x.args[0])}, name: {self.x(l[x.args[0]])}, title: {self.x(x.title)})" for x in lesson.steps())
            first = next((self.block(x, u) for x in lesson.blocks if x.kind in ("first", "recall")), "")
            here = list(dict.fromkeys(line.partition(": ")[0] for x in lesson.blocks if x.kind == "talk" for line in x.lines if line.strip()))
            out.append(f"#paint(rgb({s(b.colour)}))")
            out.append(f"#opener(first: {f'[{first}]' if first else 'none'}, people: {self.crowd(here[:3])}, steps: {steps}, unit: {u}, name: {self.x(self.unit(u))}, title: {self.target(h['title'])}, subtitle: {self.x(h['subtitle'])}, goals: {self.list(self.x(g) for g in h['goals'])}, goals-label: {self.x(l['goals'])}, "
                       f"running: {self.target(h['title'])})")
            out.append(f"#flow(unit: {s(str(u))}, running: {self.target(h['title'])}, {self.items([x for x in lesson.blocks if x.kind not in ('first', 'recall')], u)})")
            out.append("#pagebreak(weak: true)")
        out.append(f"#paint(rgb({s(b.colour)}))\n#conf.update(c => (:))")
        out.append("#conf.update(c => c + (running: " + self.x(l["key"]) + f"))\n#part({self.x(l['key'])})\n{self.parts(inline(l['key_about']))} {self.parts(inline(l['other']))}\n")
        out.append("#set text(size: 8.6pt)\n#columns(3, gutter: 6mm)[")
        last = None
        for u, title, answers in self.key:
            if u != last:
                out.append(f"#h3({self.x(self.unit(u))})")
                last = u
            out.append(f"#answers(title: {self.x(title)}, items: {self.list(self.x(re.sub(r'^[0-9]+[.] ', '', a)) for a in answers)})")
        out.append("]\n#pagebreak(weak: true)")
        out.append(f"#conf.update(c => c + (running: {self.x(l['allwords'])}))\n#part({self.x(l['allwords'])})\n{self.parts(inline(l['wordlist_about']))}\n#wordlist(items: " +
                   self.list(f"({self.target(w)}, {self.x(r) if r else '[]'}, {self.x(m)}, {s(str(u))})" for w, r, m, u in b.wordlist()) + ")\n#pagebreak(weak: true)")
        out.append(f"#conf.update(c => c + (running: {self.x(l['about'])}))\n#part({self.x(l['about'])})\n" + "\n\n".join(self.parts(inline(x)) for x in b.about()))
        if self.sources:
            out.append(f"\n#h3({self.x(l['sources'])})\n#set text(size: 8pt)\n#set par(leading: 0.5em, spacing: 0.7em)\n" + "\n\n".join(f"*{self.unit(u)}.* " + self.flow(lines, u) for u, lines in self.sources))
        if b.used:
            out.append(f"\n#h3({self.x(l['pictures'])})\n#set text(size: 8pt)\n#set par(leading: 0.5em, spacing: 0.7em)\n" + "\n\n".join(self.parts(inline(x)) for x in b.credits()))
        return "\n".join(out)
