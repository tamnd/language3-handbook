"""Write a book as Typst source."""

import json
import re

import segno

from . import strokes
from .book import AUTHOR
from .lesson import blocks, changes, closed, fields, glosses, inline, pattern_rows, plain, plain_parts, real_parts, short_answers, small, song_parts, task_parts, write_parts
from .puzzle import square
from .script import TALL


def s(text):
    return json.dumps(text, ensure_ascii=False)


# The marks „ and “ around German words. In Chinese, “ opens a quote, and in a Chinese book the typesetter breaks the line before this sign and never after it.
GERMAN = re.compile(r"(?<=‚)([^‚‘’]*)(‘)"), re.compile(r"(?<=„)([^„“”]*)(“)")
GOES_ON = re.compile(r"[*_]*(?:\s|[^\W_]|[（(„‚“‘])")


def german(text):
    """The closing mark of a German quote stays at its word (U+2060), and the line can end after it (U+200B)."""
    for quote in GERMAN:
        text = quote.sub(lambda m: f"{m[1]}\u2060{m[2]}" + ("\u200b" if GOES_ON.match(m.string, m.end()) else ""), text)
    return text


# The blocks for the sounds.
SOUNDS = ("say", "tones", "pitch")
# The blocks that a sentence before them leads to.
LEADS_TO = ("role", "real", "say", "tones", "pitch", "pattern", "ladder", "examples", "table", "signs", "strokes")
# The blocks that give parts of a page and not one field.
PARTS = ("words", "step", "talk", "story", "exercise", "culture", "task", "signs", "strokes")
WIDE = ("role",)
# The blocks on the first page of a unit.
OPEN = ("first", "recall")


class Writer:
    def __init__(self, book):
        self.book, self.labels = book, book.labels
        self.key = []       # (unit, title, answers)

    # Text inside a block

    def parts(self, parts):
        out = []
        parts = closed(parts) if self.book.target in TALL else parts
        for i, (kind, v) in enumerate(parts):
            if i and parts[i - 1][0] == "blank" and re.match(r"[.,;:!?)。，！？、।॥។៕]", plain_parts([(kind, v)])):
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
                out.append(f"#rb({s(v[0])}, {s(v[1])}{f', after: {s(v[2])}' if v[2:] else ''})")
            elif kind == "blank":
                out.append(f"#blank({v})")
        return "".join(out)

    def text(self, text):
        return self.parts(inline(german(text) if self.book.learner == "zh" else text))

    def x(self, text):
        return "[" + self.text(text) + "]"

    def target(self, text):
        """A line that is only the language of the book."""
        return f"[#text(lang: {s(self.book.tag)})[{self.own(self.text(text))}]]"

    def own(self, text):
        """Japanese and Chinese share signs, but each has its own shapes."""
        return f"#kana[{text}]" if self.book.target == "ja" and self.book.learner == "zh" else text

    def list(self, xs):
        return "(" + "".join(x + ", " for x in xs) + ")"

    def notes(self, text):
        return self.list(f"({self.target(a) if a else '[]'}, {self.x(b)})" for a, b in glosses(text))

    def drawing(self, name):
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
        return self.text(b.lines[0]) + "\n"

    def b_ul(self, b, u):
        return "\n".join("- " + self.text(x) for x in b.lines) + "\n"

    def b_ol(self, b, u):
        return "#items(" + ", ".join(self.x(x) for x in b.lines) + ")\n"

    def b_table(self, b, u):
        rows = b.lines if any(b.lines[0]) else b.lines[1:] or b.lines       # a table without a head
        return f"#plaintable(head: {'true' if rows is b.lines else 'false'}, rows: {self.list(self.list(self.x(c) for c in r) for r in rows)})"

    def flow(self, lines, u):
        return "\n".join(self.block(x, u) for x in blocks(lines))

    def items(self, bs, u):
        """The blocks as the parts that the function `flow` puts on the pages."""
        out, before = [], None
        end = [b.kind for b in bs[-3:]] == ["task", "can", "next"] and not any(x.kind in PARTS for x in blocks(bs[-3].lines))
        for b, after in zip(bs, [*bs[1:], None]):
            if end and b is bs[-3]:
                out.append(self.ending(*bs[-3:], u))
                break
            text = self.block(b, u)
            if not text.strip():
                continue
            if b.kind in PARTS:
                out.append(text)
            else:
                wide = b.kind in WIDE
                near = "7mm" if b.kind == "h3" else {"h3": "2.4mm", "p": "2.6mm"}.get(before, "5.6mm")
                follows = after.kind if after else None
                glue = b.kind in ("h2", "h3") or b.kind == "p" and before not in SOUNDS and follows in (*LEADS_TO, "talk", "song") or b.kind in ("ul", "tones", "pitch") and follows == "say"
                glue = glue or b.kind in SOUNDS and follows == "p"       # a line after the sounds is about them, and not about the next thing
                out.append(f"{'w' if wide else 'a' if b.kind in ('pattern', 'song') else 'n'}([{text}], gap: {near}, glue: {'true' if glue else 'false'})")
            before = b.kind
        return " + ".join(out) or "()"

    def ending(self, task, can, after, u):
        """The task, the check and the next unit in one band."""
        head = f"step(unit: {u}, n: 0, skill: \"task\", name: {self.x(self.labels['task'])}, title: {self.x(task.title)})"
        return head + f" + w([#ending(task: [{self.flow(task.lines, u)}], can: [{self.block(can, u)}], next: [{self.block(after, u)}])])"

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
        return f"(n: {n}, name: {self.x(p['name'])}, face: {self.drawing('face-' + who)})"

    def b_step(self, b, u):
        self.at += 1
        skill = b.args[0]
        return f"step(unit: {u}, n: {self.at}, skill: {s(skill)}, name: {self.x(self.labels[skill])}, title: {self.x(b.title)})"

    def b_talk(self, b, u):
        lines, meaning = [], []
        people = list(dict.fromkeys(x.partition(": ")[0] for x in b.lines if x.strip()))
        for line in b.lines:
            if not line.strip():
                continue
            who, _, rest = line.partition(": ")
            target, mean, notes = fields(rest, 3)[:3]
            lines.append(f"(person: {people.index(who)}, target: {self.target(target)}, notes: {self.notes(notes)})")
            if mean:
                meaning.append(f"#text(weight: 700)[{self.text(self.book.people[who]['name'])}] {self.text(mean)}")
        head = f"#label({self.x(self.labels['translation'])}) #linebreak()"
        return (f"talk(title: {self.target(b.title) if b.args and b.args[0] == 'target' else self.x(b.title)}, qr: {self.qr(b)}, people: {self.list(self.person(x) for x in people)}, lines: {self.list(lines)}, "
                + (f"translation: [{head}\n{' #linebreak() '.join(meaning)}])" if meaning else "translation: [])"))

    def b_role(self, b, u):
        cards = []
        for line in b.lines:
            if line.startswith("- "):
                cards[-1][1].append(line)
            elif line.strip():
                cards.append((line, []))
        return "#role(items: " + self.list(f"({self.x(a)}, [{self.flow(rest, u)}])" for a, rest in cards) + ")"

    def b_real(self, b, u):
        kind, title, rows = real_parts(b)
        return f"#real(kind: {s(kind)}, title: {self.target(title) if title else '[]'}, rows: {self.list(f'({self.target(a)}, {self.target(c) if c else chr(91) + chr(93)}, {self.notes(n)})' for a, c, n in rows)})"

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
        return f"#puzzle(title: {self.x(b.title)}, hint: {self.x(hint)}, grid-rows: {self.list(self.list(self.target(c) for c in r) for r in grid)}, words: {self.list(self.x(m) for _, m in rows)}{', tall: true' if self.book.target in TALL else ''})"

    def b_smile(self, b, u):
        return f"#smile(title: {self.x(b.title)})[{self.flow(b.lines, u)}]"

    def b_big(self, b, u):
        return f"#big(lines: {self.list(self.x(x) for x in b.lines if x.strip())})"

    def b_words(self, b, u):
        return f"wordrows(title: {self.x(b.title)}, qr: {self.qr(b)}, items: {self.list(self.row(*self.book.word(x)) for x in b.lines if x.strip())})"

    def row(self, word, reading, meaning, example, pic):
        long = max(plain(word).split(), key=len, default="")
        return f"(word: {self.target(word)}, long: {s(long if len(long) > 11 else '')}, icon: {self.drawing(pic)}, wide: {str(self.book.wide(pic)).lower()}, reading: {self.x(reading) if reading else '[]'}, meaning: {self.x(meaning)}, example: {self.x(example) if example else '[]'})"

    def more(self, p, u):
        """The word page of a unit, or none."""
        if not p:
            return "none"
        self.key.append((u, self.labels["more"], [f"*{a}*" for _, _, a in p.items]))
        groups = self.list(f"(title: {self.target(g.title)}, gloss: {self.x(g.gloss)}, phrases: {self.list(self.target(x) for _, x in g.phrases)}, items: {self.list(self.row(*self.book.more_word(w)) for w in g.words)})" for g in p.groups)
        return f"more-page(unit: {u}, color: rgb({s(self.book.colour)}), name: {self.x(self.labels['more'])}, title: {self.target(p.title)}, gloss: {self.x(p.gloss)}, groups: {groups}, ask: {self.x(self.labels['more_' + p.kind])}, xs: {self.list(self.target(x) for _, x, _ in p.items)})"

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
        return f"practice(n: {self.count}, heard: {'true' if task_parts(b.lines)[4] else 'false'}, short: {'true' if short_answers(b.lines) else 'false'}, title: {self.x(b.title)}, qr: {self.qr(b)}, before: {f'[{text}]' if text else 'none'}, xs: {self.list(items)}, bank: {self.list(bank)})"

    def b_pattern(self, b, u):
        rows = pattern_rows(b.lines)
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
        return f"#say(qr: {self.qr(b)}, intro: {self.x(intro) if intro else '[]'}, items: " + self.list("(" + ", ".join(self.target(x) for x in line.split(" | ")) + ",)" for line in rows) + ")"

    def b_pitch(self, b, u):
        out = []
        for line in b.lines:
            if line.strip():
                word, meaning, morae, heights = fields(line, 4)[:4]
                out.append(f"(word: {self.target(word)}, meaning: {self.x(meaning)}, morae: {self.list(s(x) for x in morae.split())}, high: {self.list('true' if x == 'H' else 'false' for x in heights)})")
        return f"#pitch(qr: {self.qr(b)}, items: {self.list(out)})"

    def with_words(self, text):
        """The words with a sign, `word = meaning`. The meaning is in the language of the learner, so it has the font of that language."""
        word, _, meaning = text.partition(" = ")
        return "[" + (f"#{self.target(word)}" if word else "") + (f" = #{self.x(meaning)}" if meaning else "") + "]"

    def b_signs(self, b, u):
        out = []
        for line in b.lines:
            if line.strip():
                sign, reading, meaning, about, more = fields(line, 5)[:5]
                out.append(f"(sign: {self.target(sign)}, {'khmer: true, ' if self.book.target == 'km' else ''}reading: {self.x(reading)}, meaning: {self.x(meaning)}, about: {self.x(about) if about else '[]'}, small: {'true' if small(sign) else 'false'}, more: {self.with_words(more)})")
        return (f"n([#h3({self.x(b.title)})], gap: 7mm, glue: true) + " if b.title else "") + f"signs({self.list(out)}).flatten()"

    def b_strokes(self, b, u):
        """One part for each sign and for each word, so that the block can go over a page."""
        target, sjn = self.book.target, self.book.target == "sjn"
        signs, words = strokes.block(b.lines, target)
        items = self.list(f"(data: json(bytes({s(json.dumps(strokes.sign(a, target)))})), name: {self.target(a) if sjn else '[]'}, sound: {self.x(r)}, meaning: {self.x(m)}, help: {self.x(h)}, more: {self.with_words(e) if e else '[]'})" for a, r, m, h, e in signs)
        rows = self.list(f"(kind: {s(kind)}, text: {self.target(a)}, reading: {self.x(r)}, meaning: {self.x(m)}, "
                         f"data: {'json(bytes(' + s(json.dumps(strokes.word(a, letters, target))) + '))' if sjn or kind == 'word' else '()'})" for kind, a, r, m, letters in words)
        fonts = "(sans: (\"Source Sans 3\", cjk), hand: (" + s({"zh": "Long Cang", "ja": "Zen Kurenaido"}.get(target, "Source Sans 3")) + ", cjk))"
        return (f"n([#h3({self.x(b.title)})], gap: 7mm, glue: true) + " if b.title else "") + f"stroke-parts(items: {items}, words: {rows}, fonts: {fonts}).map(x => n(x.body, large: x.large, chain: \"strokes\", gap: 5.4mm)).flatten()"

    def b_sources(self, b, u):
        return ""       # the small print says where they are

    def b_story(self, b, u):
        translation = b.args[0] if b.args else ""
        paras = []
        for line in b.lines:
            if line.strip():
                target, notes = fields(line, 2)[:2]
                paras.append(f"(target: {self.target(target)}, notes: {self.notes(notes)})")
        return f"story(title: {self.target(b.title)}, translation: {self.x(translation)}, qr: {self.qr(b)}, paras: {self.list(paras)})"

    def b_song(self, b, u):
        verses, by = song_parts(b.lines)
        return (f"#song(title: {self.target(b.title)}, translation: {self.x(b.args[0]) if b.args else '[]'}, qr: {self.qr(b)}, by: {self.x(by)}, "
                f"verses: {self.list(self.list(f'({self.target(a)}, {self.x(m)})' for a, m in v) for v in verses)})")

    def b_culture(self, b, u):
        head = f"step(unit: {u}, n: 0, skill: \"culture\", name: {self.x(self.labels['culture'])}, title: {self.x(b.title)})"
        return head + " + " + self.items(blocks(b.lines), u)

    def b_task(self, b, u):
        return f"step(unit: {u}, n: 0, skill: \"task\", name: {self.x(self.labels['task'])}, title: {self.x(b.title)}) + " + self.items(blocks(b.lines), u)

    def b_can(self, b, u):
        """The learner does each line without looking, today and two more times. The examples are in the key."""
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        self.key.append((u, self.labels["can"], [f"*{e.strip('*')}*" for _, e in rows]))
        return f"#can(head: {self.x(self.labels['can'])}, about: {self.x(self.labels['can_about'])}, times: {self.list(self.x(t) for t in self.labels['times'])}, items: {self.list(self.x(a) for a, _ in rows)})"

    # The book

    def unit(self, n):
        """Unit 1, Bài 1 or 第 1 课."""
        return f"{self.labels['unit']} {n}{self.labels.get('unit_end', '')}"

    def crowd(self, who):
        """The drawings of people who stand on a page."""
        return self.list(self.drawing("body-" + x) for x in who if self.book.picture("body-" + x))

    def cover(self):
        b = self.book
        many = {"A1": 1, "F1": 1, "A2": 2, "F2": 2}.get(b.level, 3)
        return (f'#import "book.typ": *\n#import "strokes.typ": stroke-parts, script-chart\n#show: book.with(lang: {s(b.learner)}, {f'target: {s(b.target)}, ' if b.target in TALL else ''}title: {s(b.full_title)}, author: {s(AUTHOR)}, color: rgb({s(b.colour)}))\n'
                f"#cover(name: {self.target(b.own_name)}, title: {self.x(b.title)}, subtitle: {self.x(b.subtitle)}, "
                f"level: {s(b.level)}, volume: {s(b.volume)}, author: {s(AUTHOR)}, people: {self.crowd(list(b.people)[:many])}, color: rgb({s(b.colour)}))")

    def write(self):
        b, l = self.book, self.labels
        out = [self.cover()]
        units = self.list(f'(unit: {x.head["unit"]}, title: {self.target(x.head["title"])}, subtitle: {self.x(x.head["subtitle"])}, goals: {self.list(self.x(g) for g in x.head["goals"])})' for x in b.lessons)
        people = self.list(f"(name: {self.target(p['name'])}, age: {s(str(p.get('age', '')))}, about: {self.x(p['about'])}, face: {self.drawing('face-' + k)})" for k, p in b.people.items() if p.get("about"))
        at = len(out)      # the front pages come last, because the small print names the drawings of all units
        front = lambda: f"#front(contents: {self.x(l['contents'])}, people: {self.x(l['people'])}, units: {units}, items: {people}, small: {self.list('[' + self.parts(inline(x)) + ']' for x in b.imprint())})"
        out.append("#pagebreak()")
        for lesson in b.lessons:
            h = lesson.head
            u = h["unit"]
            self.at = self.count = 0
            steps = self.list(f"(skill: {s(x.args[0])}, name: {self.x(l[x.args[0]])}, title: {self.x(x.title)})" for x in lesson.steps())
            first = "\n#v(3mm)\n".join(self.block(x, u) for x in lesson.blocks if x.kind in OPEN)
            here = list(dict.fromkeys(line.partition(": ")[0] for x in lesson.blocks if x.kind == "talk" for line in x.lines if line.strip()))
            out.append(f"#paint(rgb({s(b.colour)}))")
            out.append(f"#opener(first: {f'[{first}]' if first else 'none'}, people: {self.crowd(here[:3])}, steps: {steps}, unit: {u}, name: {self.x(self.unit(u))}, title: {self.target(h['title'])}, subtitle: {self.x(h['subtitle'])}, goals: {self.list(self.x(g) for g in h['goals'])}, goals-label: {self.x(l['goals'])}, "
                       f"running: {self.target(h['title'])})")
            items = self.items([x for x in lesson.blocks if x.kind not in OPEN], u)
            out.append(f"#flow(unit: {s(str(u))}, own: {self.x(l['own'])}, extra: {self.more(lesson.more, u)}, running: {self.target(h['title'])}, {items})")
            out.append("#pagebreak(weak: true)")
        out.append(f"#paint(rgb({s(b.colour)}))\n#conf.update(c => (:))")
        part = lambda name, *about: f"[#conf.update(c => c + (running: {self.x(l[name])}))\n#part({self.x(l[name])})\n{' '.join(self.text(x) for x in about)}]"
        answers, last = [], None
        for u, title, xs in self.key:
            body = f"answers(title: {self.x(title)}, items: {self.list(self.x(re.sub(r'^[0-9]+[.] ', '', a)) for a in xs)})"
            answers.append(f"(3.6mm, {body})" if u == last else f"(6mm, [#h3({self.x(self.unit(u))})#{body}])")
            last = u
        words = (f"({self.target(w)}, {self.x(r) if r else '[]'}, {self.list(f'({self.x(m)}, {s(str(u))})' for m, u in ms)})" for w, r, ms in b.wordlist())
        out.append(f"#back-pages(key: {part('key', l['key_about'], l['other'])}, answers: {self.list(answers)}, words: {part('allwords', l['wordlist_about'])}, items: {self.list(words)})" + ("\n#pagebreak(weak: true)" if b.head.get("charts") else ""))
        for c in b.head.get("charts", []):
            columns = self.list(self.list(self.list(self.list("none" if x is None else f"(data: json(bytes({s(json.dumps(strokes.sign(x[0], b.target)))})), name: {self.x(x[1])})" for x in row) for row in rows) for rows in groups) for groups in strokes.chart(c["kind"]))
            out.append(f"#conf.update(c => c + (running: {self.x(c['title'])}))\n#part({self.x(c['title'])})\n{self.parts(inline(c['about']))}\n#v(3mm)\n#script-chart(columns: {columns})\n#pagebreak(weak: true)")
        out.insert(at, front())
        return "\n".join(out)
