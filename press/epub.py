"""Write a book as EPUB 3, with the sound inside."""

import html
import io
import pathlib
import re
import uuid
import zipfile

from . import strokes
from .book import AUTHOR
from .lesson import blocks, changes, closed, fields, glosses, inline, pattern_rows, plain, real_parts, small, song_parts, task_parts, write_parts
from .puzzle import square
from .script import TALL
from .tongue import Tongue
from .tracks import SITE

HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{0}" xml:lang="{0}"><head><title>{1}</title><link rel="stylesheet" href="book.css"/></head><body{3}>{2}</body></html>'
MEDIA = {"jpg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml", "m4a": "audio/mp4", "ttf": "font/ttf", "css": "text/css", "xhtml": "application/xhtml+xml"}
HERE = pathlib.Path(__file__).parent
# The fonts of a script that the other books do not need, and the room for its lines.
OWN = {"hi": {"own-400.ttf": "NotoSansDevanagari-Regular.ttf", "own-700.ttf": "NotoSansDevanagari-Bold.ttf"}, "km": {"own-km-400.ttf": "NotoSansKhmer-Regular.ttf", "own-km-700.ttf": "NotoSansKhmer-Bold.ttf"}}
OWN_CSS = """:lang(hi) { line-height: 1.6; } :lang(km) { line-height: 1.8; }
ruby .base { display: inline-block; line-height: 1.6; } :lang(km) ruby .base { line-height: 1.7; } ruby rt { padding: 0 .3em; } .line .who:has(+ p ruby) { padding-bottom: 1em; }
"""
ICONS = {"listen": "ear", "words": "cards-three", "build": "puzzle-piece", "speak": "chats-circle", "read": "book-open-text", "write": "pencil-line"}
e = html.escape


CHANGE = ' class="change"'
SKILLS = {"listen": ("#1769d2", "#1769d2", "#fff"), "words": ("#ffc21a", "#8f5b00", "#2b1d00"), "build": ("#6b3fb5", "#6b3fb5", "#fff"),
          "speak": ("#e5482d", "#ce3518", "#fff"), "read": ("#12855a", "#12855a", "#fff"), "write": ("#d22f78", "#c42169", "#fff")}      # the same colours as in book.typ


def own_css(css, *targets):
    """The style with the font of each of these scripts. Each script has a family of its own, because the guide shows more than one."""
    faces = "".join(f'@font-face {{ font-family: "Own3 {t}"; src: url(fonts/{n}); font-weight: {n[-7:-4]}; }}\n' for t in targets for n in OWN[t])
    return css.replace("Sans3, sans-serif", "Sans3, " + "".join(f'"Own3 {t}", ' for t in targets) + "sans-serif") + faces + OWN_CSS


def skill_lines(css):
    """A line of the style sheet about SKILL becomes one line for each skill."""
    out = []
    for line in css.split("\n"):
        if "SKILL" in line and not line.startswith("/*"):
            out += [line.replace("SKILL", k).replace("STRONG", a).replace("INK", b).replace("PALE", mix(b, .13)).replace("ON;", f"{c};") for k, (a, b, c) in SKILLS.items()]
        else:
            out.append(line)
    return "\n".join(out)


def mix(colour, part):
    """The colour on white, with this part of it. As a see-through colour it is good on a dark page too."""
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r}, {g}, {b}, {part})"


class Epub:
    def __init__(self, book):
        self.book, self.labels, self.key, self.files, self.tongue = book, book.labels, [], {}, Tongue(book)

    # Text inside a block

    def parts(self, parts):
        out = []
        for kind, v in closed(parts) if self.book.target in TALL else parts:
            if kind == "text":
                out.append(e(v, False))
            elif kind == "target":
                out.append(f'<span class="t" {self.lang}>{self.parts(v)}</span>')
            elif kind in ("strong", "em"):
                out.append(f"<{kind}>{self.parts(v)}</{kind}>")
            elif kind == "key":
                out.append(f"<kbd>{e(v)}</kbd>")
            elif kind == "link":
                out.append(f'<a href="{e(v[1])}">{e(v[0], False)}</a>')
            elif kind == "ruby":
                base = f'<span class="base">{e("".join((v[0], *v[2:])))}</span>' if self.book.target in OWN else e(v[0])      # one box: a reader does not pull a mark off its letter
                out.append(f"<ruby>{base}<rt>{e(v[1])}</rt></ruby>")
            elif kind == "blank":
                out.append("_" * max(6, v))
        return "".join(out)

    @property
    def lang(self):
        tag = self.book.target
        return f'lang="{tag}" xml:lang="{tag}"'

    def raw(self, text):
        """A text in a place that has the mark of its language already."""
        return self.parts(inline(text))

    def x(self, text):
        """A text in the language of the learner, or an instruction without stars in the language of the book. A reader that speaks needs to know which."""
        return f"<span {self.lang}>{self.raw(text)}</span>" if self.tongue.taught_in(text) else self.raw(text)

    def t(self, text):
        return f'<span class="t" {self.lang}>{self.raw(text)}</span>'

    def notes(self, text):
        found = glosses(text)
        return '<p class="gloss">' + "; ".join((f"{self.t(a)} " if a else "") + self.raw(b) for a, b in found) + "</p>" if found else ""

    def sound(self, block):
        path = self.book.sound(block.track)
        if not path:
            return ""
        name = f"audio/{block.track}.m4a"
        self.files[name] = path.read_bytes()
        url = self.book.tracks[block.track]["url"]
        return f'<audio controls="controls" src="{name}"><p><a href="{url}">{e(self.labels["listen"])}</a></p></audio>'

    def drawing(self, name, kind, alt=None):
        """A line drawing as SVG. Without `alt`, the text beside it says the same."""
        path = self.book.picture(name) if name else None
        if not path:
            return ""
        out = f"images/{pathlib.Path(path).name}"
        self.files[out] = (self.book.pictures / path.removeprefix("pictures/")).read_bytes()
        alt = self.book.record(name)[1].get("alt", {}).get(self.book.learner, "") if alt is None else alt
        return f'<img class="{kind}" src="{out}" alt="{e(alt)}"/>'

    def face(self, who, kind="face"):
        """The face of a person, or a quiet outline if there is no drawing of the person yet."""
        found = self.drawing("face-" + who, kind, "")
        if found:
            return found
        self.files["images/person.svg"] = (HERE / "icons" / "person.svg").read_bytes()
        return f'<img class="{kind}" src="images/person.svg" alt=""/>'

    # Blocks

    def flow(self, lines, u):
        return "".join(self.block(b, u) for b in blocks(lines))

    def block(self, b, u):
        return getattr(self, "b_" + b.kind)(b, u)

    def b_h2(self, b, u):
        return f"<h2>{self.x(b.title)}</h2>"

    def b_h3(self, b, u):
        return f"<h3>{self.x(b.title)}</h3>"

    def b_p(self, b, u):
        return f"<p>{self.x(b.lines[0])}</p>"

    def b_ul(self, b, u):
        return "<ul>" + "".join(f"<li>{self.x(x)}</li>" for x in b.lines) + "</ul>"

    def b_ol(self, b, u):
        return "<ol>" + "".join(f"<li>{self.x(x)}</li>" for x in b.lines) + "</ol>"

    def b_table(self, b, u):
        head, *rows = b.lines
        top = "<thead><tr>" + "".join(f"<th>{self.x(c)}</th>" for c in head) + "</tr></thead>" if any(head) else ""       # a table without a head has a row of empty cells
        return f"<table>{top}<tbody>" + "".join("<tr>" + "".join(f"<td>{self.x(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"

    def lab(self, text):
        return f'<p class="lab">{self.x(text)}</p>'

    def b_first(self, b, u):
        return f'<div class="recall"><h4>{self.x(self.labels["first"])}</h4>{self.flow(b.lines, u)}</div>'

    def b_recall(self, b, u):
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        head = self.labels["recall"]
        return f'<div class="recall"><h4>{self.x(head)}</h4><p class="m">{self.x(self.labels["recall_about"])}</p><ol>' + "".join(f"<li>{self.x(q)}</li>" for q, _ in rows) + "</ol>" + self.answers(u, head, [f"*{a.strip('*')}*" for _, a in rows]) + "</div>"

    def b_next(self, b, u):
        return self.lab(self.labels["next"]) + self.flow(b.lines, u)

    def b_sources(self, b, u):
        return ""       # the small print says where they are

    def b_step(self, b, u):
        self.at += 1
        skill = b.args[0]
        svg = (HERE / "icons" / f"{ICONS[skill]}.svg").read_text(encoding="utf-8").replace("<svg ", '<svg aria-hidden="true" class="icon" ').replace("<path", '<path fill="currentColor"')
        return f'</div><div class="{skill}"><div class="step" id="s{self.at}"><div class="tile">{svg}</div><p>{self.at} {e(self.labels[skill])}</p><h2>{self.x(b.title)}</h2></div>'

    def b_talk(self, b, u):
        out, meaning = [], []
        people = list(self.book.people)
        first = next(x for x in b.lines if x.strip()).partition(": ")[0]
        for line in filter(str.strip, b.lines):
            who, _, rest = line.partition(": ")
            target, mean, notes = fields(rest, 3)[:3]
            name = self.raw(self.book.people[who]["name"])
            side = "" if who == first else " other"
            out.append(f'<div class="line p{people.index(who) % 6}{side}">{self.face(who)}<div class="says"><p class="who">{name}</p><p class="say3">{self.t(target)}</p></div>{self.notes(notes)}</div>')
            if mean:
                meaning.append(f"<p><strong>{name}</strong> {self.raw(mean)}</p>")
        title = self.t(b.title) if b.args and b.args[0] == "target" else self.x(b.title)
        below = f'<div class="meaning">{self.lab(self.labels["translation"])}{"".join(meaning)}</div>' if meaning else ""
        return f'<h3>{title}</h3>{self.sound(b)}{"".join(out)}{below}'

    def b_role(self, b, u):
        cards = []
        for line in b.lines:
            if line.startswith("- "):
                cards[-1][1].append(line)
            elif line.strip():
                cards.append((line, []))
        return "".join(f'<div class="card p{i}"><h4>{self.x(a)}</h4>{self.flow(rest, u)}</div>' for i, (a, rest) in enumerate(cards))

    def b_real(self, b, u):
        kind, title, rows = real_parts(b)
        head = f"<h4>{self.t(title)}</h4>" if title else ""
        if kind == "chat":
            body = "".join(f'<p class="{"mine" if c else "yours"}"><span>{self.t(a)}</span></p>{self.notes(n)}' for a, c, n in rows)
        else:
            body = "".join(f"<p>{self.t(a)}" + (f' <span class="price" {self.lang}>{self.raw(c)}</span>' if c else "") + f"</p>{self.notes(n)}" for a, c, n in rows)
        return f'<div class="real {kind}">{head}{body}</div>'

    def b_write(self, b, u):
        text, start, answer, _ = write_parts(b.lines)
        out = f"<h3>{self.x(b.title)}</h3>{self.flow(text, u)}" + (f'<p class="start">{self.t(start)}</p>' if start else "")
        return out + self.answers(u, b.title, answer)

    def b_puzzle(self, b, u):
        rows = [fields(x, 2)[:2] for x in b.lines if " | " in x]
        grid, places = square([plain(a) for a, _ in rows])
        l = self.labels
        hint = " ".join(x for x in b.lines if x.strip() and " | " not in x)
        table = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in grid)
        out = f'<h3>{self.x(b.title)}</h3><p>{self.x(hint)}</p><table class="square" {self.lang}><tbody>{table}</tbody></table><ul>' + "".join(f"<li>{self.raw(m)}</li>" for _, m in rows) + "</ul>"
        return out + self.answers(u, b.title, [f"*{a}*: {l['row']} {y}, {l['column']} {x}, {l[way]}" for (a, _), (y, x, way) in zip(rows, places)])

    def b_smile(self, b, u):
        return f'<div class="smile"><h4>{self.x(b.title)}</h4>{self.flow(b.lines, u)}</div>'

    def b_big(self, b, u):
        lines = [x for x in b.lines if x.strip()]
        last = lines.pop() if len(lines) > 1 else None
        return '<div class="splash">' + "".join(f'<p class="big">{self.x(x)}</p>' for x in lines) + (f'<p class="after">{self.x(last)}</p>' if last else "") + "</div>"

    def b_words(self, b, u):
        return self.lab(b.title) + self.sound(b) + self.words(self.book.word(x) for x in b.lines if x.strip())

    def words(self, rows):
        items = []
        for word, reading, meaning, example, pic in rows:
            wide = self.book.wide(pic)
            items.append(f"<dt>{'' if wide else self.drawing(pic, 'pic', '')}{self.t(word)}" + (f' <span class="r">{self.raw(reading)}</span>' if reading else "") + f"</dt><dd>{self.raw(meaning)}" + (f'<br/><span class="x">{self.x(example)}</span>' if example else "") + (f"<br/>{self.drawing(pic, 'longpic', '')}" if wide else "") + "</dd>")
        return f'<dl>{"".join(items)}</dl>'

    def more(self, p, u):
        """The word page of a unit."""
        if not p:
            return ""
        out = f'<div class="more">{self.lab(self.labels["more"])}<h2>{self.t(p.title)} <span class="r">{self.raw(p.gloss)}</span></h2>'
        for g in p.groups:
            out += f'<h3>{self.t(g.title)} <span class="r">{self.raw(g.gloss)}</span></h3>' + "".join(f"<p>{self.t(x)}</p>" for _, x in g.phrases) + self.words(map(self.book.more_word, g.words))
        out += f'<h4>{self.x(self.labels["more_" + p.kind])}</h4><ol>' + "".join(f"<li><span {self.lang}>{self.raw(x)}</span></li>" for _, x, _ in p.items) + "</ol>"
        return out + self.answers(u, self.labels["more"], [f"*{a}*" for _, _, a in p.items]) + "</div>"

    def b_note(self, b, u):
        return f'<div class="note"><h4>{self.x(b.title)}</h4>{self.flow(b.lines, u)}</div>'

    def b_ladder(self, b, u):
        rows = [fields(x, 3) for x in b.lines if x.strip()]
        return '<table class="ladder"><tbody>' + "".join(f'<tr><td class="rung">{self.x(a)}</td><td>{self.raw(m)}<br/><span class="m">{self.raw(n)}</span></td></tr>' for a, m, n in (r[:3] for r in rows)) + "</tbody></table>"

    def tasks(self, b, u, title):
        intro, items, answers, bank, _ = task_parts(b.lines)
        out = self.flow(intro, u)
        if items:
            out += "<ol>" + "".join(f"<li>{self.x(x)}</li>" for x in items) + "</ol>"
        if bank:
            out += '<p class="bank">' + " ".join(f"<span {self.lang}>{self.raw(x)}</span>" for x in bank) + "</p>"
        return out + self.answers(u, title, answers)

    def answers(self, u, title, answers):
        if not answers:
            return ""
        n = len(self.key) + 1
        self.key.append((u, title, answers))
        return f'<p class="tokey"><a id="q{n}" href="key.xhtml#k{n}">{e(self.labels["key"])}</a></p>'

    def b_try(self, b, u):
        title = b.title or self.labels["try"]
        return f'<div class="panel"><h4>{self.x(title)}</h4>{self.sound(b)}{self.tasks(b, u, title)}</div>'

    def b_exercise(self, b, u):
        self.count += 1
        return f'<h3><span class="n">{self.count}</span> {self.x(b.title)}</h3>{self.sound(b)}{self.tasks(b, u, b.title)}'

    def b_pattern(self, b, u):
        rows = pattern_rows(b.lines)
        change = changes(rows)
        out = []
        for i, r in enumerate(rows):
            cls = ' class="head"' if i == 0 else ' class="g"' if i == 1 else ""
            tag = "" if i == 1 else " " + self.lang
            out.append(f"<tr{cls}>" + "".join(f'<td{CHANGE if change[k] and i != 1 else ""}{tag}>{self.raw(c)}</td>' for k, c in enumerate(r)) + "</tr>")
        return f'<table class="pattern"><tbody>{"".join(out)}</tbody></table>'

    def b_mistake(self, b, u):
        v = dict(x.split(": ", 1) for x in b.lines if x.strip())
        return f'<p class="no">{self.t(v["no"])}</p><p class="yes">{self.t(v["yes"])}</p><p class="why">{self.x(v["why"])}</p>'

    def b_examples(self, b, u):
        return self.sound(b) + "".join(f'<p>{self.t(a)}<br/><span class="m">{self.raw(m)}</span></p>' for a, m in (fields(x, 2)[:2] for x in b.lines if x.strip()))

    def b_tones(self, b, u):
        out = []
        for line in filter(str.strip, b.lines):
            word, meaning, name, points = fields(line, 4)[:4]
            ys = [54 - (float(p) - 1) * 12 for p in points.split()]
            step = 104 / max(1, len(ys) - 1)
            grid = "".join(f'<path d="M0 {y}H120" stroke="{mix(self.book.colour, .3)}" stroke-width=".6"/>' for y in (6, 18, 30, 42, 54))
            curve = " ".join(f"{8 + i * step:.1f},{y:.1f}" for i, y in enumerate(ys))
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 60" role="img" aria-label="{e(name)}">{grid}<polyline points="{curve}" fill="none" stroke="{self.book.colour}" stroke-width="5" stroke-linejoin="round"/></svg>'
            out.append(f'<div class="tone">{svg}{self.t(word)} <span class="r">{self.raw(name)}</span><br/><span class="m">{self.raw(meaning)}</span></div>')
        return self.sound(b) + "<div>" + "".join(out) + "</div>"

    def b_pitch(self, b, u):
        out = []
        for line in filter(str.strip, b.lines):
            word, meaning, morae, heights = fields(line, 4)[:4]
            heights = heights.replace(" ", "")
            cells = "".join(f'<span class="mora{" hi" if h == "H" else ""}{" fall" if heights[i:i + 2] == "HL" else ""}">{e(m)}</span>' for i, (m, h) in enumerate(zip(morae.split(), heights)))
            out.append(f'<p><span {self.lang}>{cells}</span><br/>{self.t(word)} <span class="m">{self.raw(meaning)}</span></p>')
        return self.sound(b) + "".join(out)

    def b_signs(self, b, u):
        out = []
        for line in filter(str.strip, b.lines):
            sign, reading, meaning, about, more = fields(line, 5)[:5]
            word, _, means = more.partition(" = ")
            out.append(f'<div class="line"><p class="sign{" small" if small(sign) else ""}" {self.lang}>{self.raw(sign)}</p><p><strong>{self.raw(reading)}</strong> {self.raw(meaning)}</p>' + (f'<p class="m">{self.raw(about)}</p>' if about else "") + (f"<p>{self.t(word)}{' = ' + self.raw(means) if means else ''}</p>" if word else "") + "</div>")
        return (self.lab(b.title) if b.title else "") + "".join(out)

    def b_strokes(self, b, u):
        target, sjn = self.book.target, self.book.target == "sjn"
        signs, words = strokes.block(b.lines, target)
        out = [self.lab(b.title) if b.title else ""]
        for name, sound, meaning, about, more in signs:
            d = strokes.sign(name, target)
            steps = "".join(strokes.svg_step(d, n, self.book.colour, f"{e(name)} {n}") for n in range(1, len(d["strokes"]) + 1))
            word, _, means = more.partition(" = ")
            out.append(f'<div class="line strokes">{strokes.svg_model(d, e(name))}<p>' + (f"<strong>{self.t(name)}</strong> " if sjn else "") + f'<strong>{self.raw(sound)}</strong> {self.raw(meaning)}</p>' + (f'<p class="m">{self.raw(about)}</p>' if about else "") + (f"<p>{self.t(word)}{' = ' + self.raw(means) if means else ''}</p>" if word else "") + f'<p class="steps">{steps}</p></div>')
        for _, text, reading, meaning, letters in words:
            shown = strokes.svg_word(strokes.word(text, letters, target), e(plain(text))) + f"<p><strong>{self.t(text)}</strong> " if sjn else f'<p class="hand" {self.lang}>{self.raw(text)}</p><p>'
            out.append(f'<div class="line strokes">{shown}' + (f"<strong>{self.raw(reading)}</strong> " if reading else "") + f"{self.raw(meaning)}</p></div>")
        return "".join(out)

    def b_say(self, b, u):
        intro = " ".join(x for x in b.lines if x.strip() and " | " not in x)
        return (f"<p>{self.x(intro)}</p>" if intro else "") + self.sound(b) + '<ul class="pairs">' + "".join("<li>" + " / ".join(self.t(x) for x in line.split(" | ")) + "</li>" for line in b.lines if " | " in line) + "</ul>"

    def b_story(self, b, u):
        translation = f'<p class="m">{self.raw(b.args[0])}</p>' if b.args else ""
        paras = "".join(f'<div class="line"><p class="say3">{self.t(a)}</p>{self.notes(n)}</div>' for a, n in (fields(x, 2)[:2] for x in b.lines if x.strip()))
        return f'<h2 {self.lang}>{self.raw(b.title)}</h2>{translation}{self.sound(b)}<div class="story">{paras}</div>'

    def b_song(self, b, u):
        verses, by = song_parts(b.lines)
        text = "".join('<div class="verse">' + "".join(f'<p>{self.t(a)}<br/><span class="m">{self.raw(m)}</span></p>' for a, m in v) + "</div>" for v in verses)
        return f'<h3 {self.lang}>{self.raw(b.title)}</h3><p class="m">{self.x(b.args[0] if b.args else "")}</p>{self.sound(b)}<div class="song">{text}<p class="credits">{self.raw(by)}</p></div>'

    def b_culture(self, b, u):
        return f"</div><div class=\"life\">{self.lab(self.labels['culture'])}<h2>{self.x(b.title)}</h2>{self.flow(b.lines, u)}"

    def b_task(self, b, u):
        return f'<div class="turn">{self.lab(self.labels["task"])}<h2>{self.x(b.title)}</h2>{self.flow(b.lines, u)}</div>'

    def b_can(self, b, u):
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        head, times = self.labels["can"], self.labels["times"]
        table = "<tr><th></th>" + "".join(f"<th>{self.x(x)}</th>" for x in times) + "</tr>" + "".join(f"<tr><td>{self.x(a)}</td>" + "<td>\u2610</td>" * len(times) + "</tr>" for a, _ in rows)
        return self.lab(head) + f'<p>{self.x(self.labels["can_about"])}</p><table class="can"><tbody>{table}</tbody></table>' + self.answers(u, head, [f"*{m.strip('*')}*" for _, m in rows if m])

    # The book

    def write(self, out, cover, fonts):
        """`cover` is the first page of the PDF as JPEG. `fonts` gives a small font with the signs that the text has."""
        b, l = self.book, self.labels
        pages = [("cover", b.title, '<div class="cover"><img src="images/cover-page.jpg" alt="' + e(f"{b.full_title}. {AUTHOR}") + '"/></div>', ' class="cover"')]
        self.files["images/cover-page.jpg"] = cover
        people = "".join(f'<div class="who2">{self.face(k, "face big2")}<h3>{self.t(p["name"])} <span class="r">{p.get("age", "")}</span></h3><p>{self.raw(p["about"])}</p></div>' for k, p in b.people.items() if p.get("about"))
        pages.append(("people", l["people"], f'<h1>{e(l["people"])}</h1>{people}', ""))
        for x in b.lessons:
            h = x.head
            self.at = self.count = 0
            unit = f'{l["unit"]} {h["unit"]}{l.get("unit_end", "")}'
            text = f'<p class="unit">{unit}</p><h1 {self.lang}>{self.raw(h["title"])}</h1><p class="sub">{self.x(h["subtitle"])}</p>'
            text += self.lab(l["goals"]) + '<ul class="goals">' + "".join(f"<li>{self.x(g)}</li>" for g in h["goals"]) + "</ul>"
            text += '<div class="map">' + "".join(f'<p class="{y.args[0]}"><a href="#s{i}"><strong>{i} {e(l[y.args[0]])}</strong> {self.x(y.title)}</a></p>' for i, y in enumerate(x.steps(), 1)) + "</div>"
            pages.append((f'unit-{h["unit"]:02}', f'{h["unit"]}. {plain(h["title"])}', text + "<div>" + "".join(self.block(y, h["unit"]) for y in x.blocks) + self.more(x.more, h["unit"]) + "</div>", ""))
        key, last = [f'<h1>{e(l["key"])}</h1><p>{self.x(l["key_about"])} {self.x(l["other"])}</p>'], None
        for n, (u, title, answers) in enumerate(self.key, 1):
            if u != last:
                key.append(f'<h2>{l["unit"]} {u}{l.get("unit_end", "")}</h2>')
                last = u
            key.append(f'<h3 id="k{n}"><a href="unit-{u:02}.xhtml#q{n}">{self.x(title)}</a></h3><ol>' + "".join(f"<li>{self.x(re.sub('^[0-9]+[.] ', '', a))}</li>" for a in answers) + "</ol>")
        pages.append(("key", l["key"], "".join(key), ""))
        words = "".join(f"<dt>{self.t(w)}" + (f' <span class="r">{self.raw(r)}</span>' if r else "") + "</dt><dd>" + "; ".join(f'{self.raw(m)} <a href="unit-{u:02}.xhtml">{u}</a>' for m, u in ms) + "</dd>" for w, r, ms in b.wordlist())
        pages.append(("words", l["allwords"], f'<h1>{e(l["allwords"])}</h1><p>{self.x(l["wordlist_about"])}</p><dl>{words}</dl>', ""))
        for i, c in enumerate(b.head.get("charts", []), 1):
            tables = "".join('<table class="script"><tbody>' + "".join("<tr>" + "".join("<td>" + (f"{strokes.svg_model(strokes.sign(x[0], b.target), e(x[0]))}<br/>{e(x[1])}" if x else "") + "</td>" for x in row) + "</tr>" for row in rows) + "</tbody></table>" for groups in strokes.chart(c["kind"]) for rows in groups)
            pages.append((f"chart-{i}", plain(c["title"]), f'<h1>{self.x(c["title"])}</h1><p>{self.x(c["about"])}</p>{tables}', ""))
        pages[1] = (*pages[1][:2], pages[1][2] + '<div class="credits">' + "".join(f"<p>{self.raw(x)}</p>" for x in b.imprint()) + "</div>", "")

        files = {f"{n}.xhtml": HEAD.format(b.learner, e(title), text, cls).encode() for n, title, text, cls in pages}
        nav = "".join(f'<li><a href="{n}.xhtml">{e(title)}</a></li>' for n, title, _, _ in pages[1:])
        files["nav.xhtml"] = HEAD.format(b.learner, e(l["contents"]), f'<nav epub:type="toc" id="toc"><h1>{e(l["contents"])}</h1><ol>{nav}</ol></nav>', "").encode()
        css = (HERE / "book.css").read_text(encoding="utf-8")
        if b.target in OWN:
            css = own_css(css, b.target)
        files["book.css"] = skill_lines(css).replace("ACCENT", b.colour).replace("TINT", mix(b.colour, .1)).encode()
        text = "".join(re.sub(r"<[^>]+>", "", p[2]) for p in pages) + "".join(p[1] for p in pages)
        files |= {f"fonts/{n}": data for n, data in fonts(text).items()} | self.files
        ids = {name: re.sub(r"[^a-z0-9]", "-", "f-" + name) for name in files}
        items = "".join(f'<item id="{ids[n]}" href="{n}" media-type="{MEDIA[n.rsplit(".", 1)[1]]}"' + (' properties="nav"' if n == "nav.xhtml" else ' properties="cover-image"' if n == "images/cover-page.jpg" else ' properties="svg"' if n.endswith("xhtml") and b"<svg" in files[n] else "") + "/>" for n in files)
        spine = "".join(f'<itemref idref="{ids[n + ".xhtml"]}"/>' for n, *_ in pages[:1]) + f'<itemref idref="{ids["nav.xhtml"]}"/>' + "".join(f'<itemref idref="{ids[n + ".xhtml"]}"/>' for n, *_ in pages[1:])
        uid = uuid.uuid5(uuid.NAMESPACE_URL, f"{SITE}/{b.name}")
        meta = (f'<dc:identifier id="uid">urn:uuid:{uid}</dc:identifier><dc:title>{e(b.full_title)}</dc:title><dc:language>{b.learner}</dc:language><dc:language>{b.target}</dc:language><dc:creator>{AUTHOR}</dc:creator>'
                f'<dc:rights>CC BY-SA 4.0</dc:rights><meta property="dcterms:modified">{b.date or "2026-01-01"}T00:00:00Z</meta><meta property="schema:accessMode">textual</meta><meta property="schema:accessMode">visual</meta>'
                '<meta property="schema:accessModeSufficient">textual</meta><meta property="schema:accessibilityFeature">tableOfContents</meta><meta property="schema:accessibilityFeature">alternativeText</meta><meta property="schema:accessibilityHazard">none</meta>')
        opf = f'<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="{b.learner}"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">{meta}</metadata><manifest>{items}</manifest><spine>{spine}</spine></package>'
        box = '<?xml version="1.0"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="book/book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'
        with zipfile.ZipFile(out, "w") as z:
            def add(name, data, kind=zipfile.ZIP_DEFLATED):
                info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.compress_type, info.external_attr = kind, 0o644 << 16
                z.writestr(info, data)
            add("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
            add("META-INF/container.xml", box)
            add("book/book.opf", opf)
            for n, data in files.items():
                add("book/" + n, data, zipfile.ZIP_STORED if n.endswith(("jpg", "m4a")) else zipfile.ZIP_DEFLATED)
