"""Write a book as EPUB 3, with the sound inside."""

import html
import io
import pathlib
import re
import uuid
import zipfile

from . import strokes
from .lesson import blocks, changes, fields, glosses, inline, plain, sounds, task_parts, write_parts
from .puzzle import square
from .tracks import SITE

HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{0}" xml:lang="{0}"><head><title>{1}</title><link rel="stylesheet" href="book.css"/></head><body{3}>{2}</body></html>'
MEDIA = {"jpg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml", "m4a": "audio/mp4", "ttf": "font/ttf", "css": "text/css", "xhtml": "application/xhtml+xml"}
HERE = pathlib.Path(__file__).parent
ICONS = {"listen": "ear", "words": "cards-three", "build": "puzzle-piece", "speak": "chats-circle", "read": "book-open-text", "write": "pencil-line"}
e = html.escape


CHANGE = ' class="change"'
SKILLS = {"listen": ("#1769d2", "#1769d2", "#fff"), "words": ("#ffc21a", "#8f5b00", "#2b1d00"), "build": ("#6b3fb5", "#6b3fb5", "#fff"),
          "speak": ("#e5482d", "#ce3518", "#fff"), "read": ("#12855a", "#12855a", "#fff"), "write": ("#d22f78", "#c42169", "#fff")}      # the same colours as in book.typ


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
        self.book, self.labels, self.key, self.files = book, book.labels, [], {}

    # Text inside a block

    def parts(self, parts):
        out = []
        for kind, v in parts:
            if kind == "text":
                out.append("".join(f'<span class="ipa">{e(x)}</span>' if is_ipa else e(x, False) for is_ipa, x in sounds(v)))
            elif kind == "target":
                out.append(f'<span class="t" {self.lang}>{self.parts(v)}</span>')
            elif kind in ("strong", "em"):
                out.append(f"<{kind}>{self.parts(v)}</{kind}>")
            elif kind == "key":
                out.append(f"<kbd>{e(v)}</kbd>")
            elif kind == "link":
                out.append(f'<a href="{e(v[1])}">{e(v[0], False)}</a>')
            elif kind == "ruby":
                out.append(f"<ruby>{e(v[0])}<rt>{e(v[1])}</rt></ruby>")
            elif kind == "blank":
                out.append("_" * max(6, v))
        return "".join(out)

    @property
    def lang(self):
        tag = self.book.target
        return f'lang="{tag}" xml:lang="{tag}"'

    def x(self, text):
        return self.parts(inline(text))

    def t(self, text):
        return f'<span class="t" {self.lang}>{self.x(text)}</span>'

    def notes(self, text):
        found = glosses(text)
        return '<p class="gloss">' + "; ".join((f"{self.t(a)} " if a else "") + self.x(b) for a, b in found) + "</p>" if found else ""

    def sound(self, block):
        path = self.book.sound(block.track)
        if not path:
            return ""
        name = f"audio/{block.track}.m4a"
        self.files[name] = path.read_bytes()
        url = self.book.tracks[block.track]["url"]
        return f'<audio controls="controls" src="{name}"><p><a href="{url}">{e(self.labels["listen"])}</a></p></audio>'

    def image(self, name, alt=""):
        """A picture for the EPUB: at most 1400 pixels wide, as JPEG."""
        path = self.book.picture(name) if name else None
        if not path:
            return ""
        out = f"images/{name}.jpg"
        if out not in self.files:
            from PIL import Image
            img = Image.open(self.book.pictures / path.removeprefix("pictures/")).convert("RGB")
            img.thumbnail((1400, 1400))
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
            self.files[out] = buf.getvalue()
        alt = alt or self.book.record(name)[1].get("alt", "")
        return f'<img src="{out}" alt="{e(alt)}"/>'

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
        return "<table><thead><tr>" + "".join(f"<th>{self.x(c)}</th>" for c in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{self.x(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"

    def lab(self, text):
        return f'<p class="lab">{self.x(text)}</p>'

    def b_first(self, b, u):
        return self.lab(self.labels["first"]) + self.flow(b.lines, u)

    def b_recall(self, b, u):
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        return (self.lab(self.labels["recall"]) + f"<p>{self.x(self.labels['recall_about'])}</p><ol>"
                + "".join(f"<li>{self.x(q)}</li>" for q, _ in rows) + "</ol>" + "<details><summary>" + self.x(self.labels["key"]) + "</summary><ol>" + "".join(f"<li>{self.x(a)}</li>" for _, a in rows) + "</ol></details>")

    def b_next(self, b, u):
        return self.lab(self.labels["next"]) + self.flow(b.lines, u)

    def b_sources(self, b, u):
        return self.lab(self.labels["sources"]) + f'<div class="credits">{self.flow(b.lines, u)}</div>'

    def b_step(self, b, u):
        self.at += 1
        skill, *pic = b.args
        svg = (HERE / "icons" / f"{ICONS[skill]}.svg").read_text(encoding="utf-8").replace("<svg ", '<svg aria-hidden="true" class="icon" ').replace("<path", '<path fill="currentColor"')
        image = self.image(pic[0]) if pic else ""
        return f'</div><div class="{skill}"><div class="step" id="s{self.at}">{svg}<p>{self.at} {e(self.labels[skill])}</p><h2>{self.x(b.title)}</h2></div>' + (f'<div class="full">{image}</div>' if image else "")

    def b_talk(self, b, u):
        out, meaning = [], []
        people = list(self.book.people)
        first = next(x for x in b.lines if x.strip()).partition(": ")[0]
        for line in filter(str.strip, b.lines):
            who, _, rest = line.partition(": ")
            target, mean, notes = fields(rest, 3)[:3]
            name = self.x(self.book.people[who]["name"])
            side = "" if who == first else " other"
            out.append(f'<div class="line p{people.index(who) % 6}{side}"><div class="says"><p class="who">{name}</p><p class="say3">{self.t(target)}</p></div>{self.notes(notes)}</div>')
            meaning.append(f"<p><strong>{name}</strong> {self.x(mean)}</p>")
        title = self.t(b.title) if b.args and b.args[0] == "target" else self.x(b.title)
        return f'<h3>{title}</h3>{self.sound(b)}{"".join(out)}<div class="meaning">{self.lab(self.labels["translation"])}{"".join(meaning)}</div>'

    def b_role(self, b, u):
        cards = []
        for line in b.lines:
            if line.startswith("- "):
                cards[-1][1].append(line)
            elif line.strip():
                cards.append((line, []))
        return "".join(f'<div class="card p{i}"><h4>{self.x(a)}</h4>{self.flow(rest, u)}</div>' for i, (a, rest) in enumerate(cards))

    def b_real(self, b, u):
        kind, title = (b.title, b.args[0]) if b.args else (b.title, "")
        rows = [fields(x, 2)[:2] for x in b.lines if x.strip()]
        head = f"<h4>{self.t(title)}</h4>" if title else ""
        if kind == "chat":
            body = "".join(f'<p class="{"mine" if c else "yours"}"><span>{self.t(a)}</span></p>' for a, c in rows)
        else:
            body = "".join(f"<p>{self.t(a)}" + (f' <span class="price">{self.x(c)}</span>' if c else "") + "</p>" for a, c in rows)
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
        out = f'<h3>{self.x(b.title)}</h3><p>{self.x(hint)}</p><table class="square" {self.lang}><tbody>{table}</tbody></table><ul>' + "".join(f"<li>{self.x(m)}</li>" for _, m in rows) + "</ul>"
        return out + self.answers(u, b.title, [f"*{a}*: {l['row']} {y}, {l['column']} {x}, {l[way]}" for (a, _), (y, x, way) in zip(rows, places)])

    def b_smile(self, b, u):
        return f'<div class="smile"><h4>{self.x(b.title)}</h4>{self.flow(b.lines, u)}</div>'

    def b_big(self, b, u):
        lines = [x for x in b.lines if x.strip()]
        last = lines.pop() if len(lines) > 1 else None
        return '<div class="splash">' + "".join(f'<p class="big">{self.x(x)}</p>' for x in lines) + (f'<p class="after">{self.x(last)}</p>' if last else "") + "</div>"

    def b_words(self, b, u):
        items, pics = [], []
        for line in filter(str.strip, b.lines):
            word, reading, meaning, example, pic = self.book.word(line)
            if image := self.image(pic, plain(meaning)):
                pics.append(f'<div>{image}{self.t(word)}<br/><span class="m">{self.x(meaning)}</span></div>')
            else:
                items.append(f"<dt>{self.t(word)}" + (f' <span class="r">{self.x(reading)}</span>' if reading else "") + f"</dt><dd>{self.x(meaning)}" + (f'<br/><span class="x">{self.x(example)}</span>' if example else "") + "</dd>")
        return self.lab(b.title) + self.sound(b) + (f'<dl>{"".join(items)}</dl>' if items else "") + (f'<div class="pics">{"".join(pics)}</div>' if pics else "")

    def b_note(self, b, u):
        return f'<div class="note"><h4>{self.x(b.title)}</h4>{self.flow(b.lines, u)}</div>'

    def b_ladder(self, b, u):
        rows = [fields(x, 3) for x in b.lines if x.strip()]
        return '<table class="ladder"><tbody>' + "".join(f'<tr><td class="rung">{self.x(a)}</td><td>{self.x(m)}<br/><span class="m">{self.x(n)}</span></td></tr>' for a, m, n in (r[:3] for r in rows)) + "</tbody></table>"

    def tasks(self, b, u, title):
        intro, items, answers, bank, _ = task_parts(b.lines)
        out = self.flow(intro, u)
        if items:
            out += "<ol>" + "".join(f"<li>{self.x(x)}</li>" for x in items) + "</ol>"
        if bank:
            out += '<p class="bank">' + " ".join(f"<span {self.lang}>{self.x(x)}</span>" for x in bank) + "</p>"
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
        rows = [[x.strip() for x in line.lstrip("+ ").split(" | ")] for line in b.lines if line.strip()]
        n = len(rows[0])
        rows = [r + [""] * (n - len(r)) for r in rows]
        change = changes(rows)
        out = []
        for i, r in enumerate(rows):
            cls = ' class="head"' if i == 0 else ' class="g"' if i == 1 else ""
            tag = "" if i == 1 else " " + self.lang
            out.append(f"<tr{cls}>" + "".join(f'<td{CHANGE if change[k] and i != 1 else ""}{tag}>{self.x(c)}</td>' for k, c in enumerate(r)) + "</tr>")
        return f'<table class="pattern"><tbody>{"".join(out)}</tbody></table>'

    def b_mistake(self, b, u):
        v = dict(x.split(": ", 1) for x in b.lines if x.strip())
        return f'<p class="no">{self.t(v["no"])}</p><p class="yes">{self.t(v["yes"])}</p><p class="why">{self.x(v["why"])}</p>'

    def b_examples(self, b, u):
        return self.sound(b) + "".join(f'<p>{self.t(a)}<br/><span class="m">{self.x(m)}</span></p>' for a, m in (fields(x, 2)[:2] for x in b.lines if x.strip()))

    def b_tones(self, b, u):
        out = []
        for line in filter(str.strip, b.lines):
            word, meaning, name, points = fields(line, 4)[:4]
            ys = [54 - (float(p) - 1) * 12 for p in points.split()]
            step = 104 / max(1, len(ys) - 1)
            grid = "".join(f'<path d="M0 {y}H120" stroke="{mix(self.book.colour, .3)}" stroke-width=".6"/>' for y in (6, 18, 30, 42, 54))
            curve = " ".join(f"{8 + i * step:.1f},{y:.1f}" for i, y in enumerate(ys))
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 60" role="img" aria-label="{e(name)}">{grid}<polyline points="{curve}" fill="none" stroke="{self.book.colour}" stroke-width="5" stroke-linejoin="round"/></svg>'
            out.append(f'<div class="tone">{svg}{self.t(word)} <span class="r">{self.x(name)}</span><br/><span class="m">{self.x(meaning)}</span></div>')
        return self.sound(b) + "<div>" + "".join(out) + "</div>"

    def b_pitch(self, b, u):
        out = []
        for line in filter(str.strip, b.lines):
            word, meaning, morae, heights = fields(line, 4)[:4]
            heights = heights.replace(" ", "")
            cells = "".join(f'<span class="mora{" hi" if h == "H" else ""}{" fall" if heights[i:i + 2] == "HL" else ""}">{e(m)}</span>' for i, (m, h) in enumerate(zip(morae.split(), heights)))
            out.append(f'<p><span {self.lang}>{cells}</span><br/>{self.t(word)} <span class="m">{self.x(meaning)}</span></p>')
        return self.sound(b) + "".join(out)

    def b_signs(self, b, u):
        out = []
        for line in filter(str.strip, b.lines):
            sign, reading, meaning, about, more = fields(line, 5)[:5]
            out.append(f'<div class="line"><p class="sign" {self.lang}>{self.x(sign)}</p><p><strong>{self.x(reading)}</strong> {self.x(meaning)}</p>' + (f'<p class="m">{self.x(about)}</p>' if about else "") + (f"<p>{self.t(more)}</p>" if more else "") + "</div>")
        return (self.lab(b.title) if b.title else "") + "".join(out)

    def b_strokes(self, b, u):
        target, sjn = self.book.target, self.book.target == "sjn"
        signs, words = strokes.block(b.lines, target)
        out = [self.lab(b.title) if b.title else ""]
        for name, sound, meaning, about in signs:
            d = strokes.sign(name, target)
            steps = "".join(strokes.svg_step(d, n, self.book.colour, f"{e(name)} {n}") for n in range(1, len(d["strokes"]) + 1))
            out.append(f'<div class="line strokes">{strokes.svg_model(d, e(name))}<p>' + (f"<strong>{self.t(name)}</strong> " if sjn else "") + f'<strong>{self.x(sound)}</strong> {self.x(meaning)}</p>' + (f'<p class="m">{self.x(about)}</p>' if about else "") + f'<p class="steps">{steps}</p></div>')
        for _, text, reading, meaning, letters in words:
            shown = strokes.svg_word(strokes.word(text, letters, target), e(plain(text))) + f"<p><strong>{self.t(text)}</strong> " if sjn else f'<p class="hand" {self.lang}>{self.x(text)}</p><p>'
            out.append(f'<div class="line strokes">{shown}' + (f"<strong>{self.x(reading)}</strong> " if reading else "") + f"{self.x(meaning)}</p></div>")
        return "".join(out)

    def b_say(self, b, u):
        intro = " ".join(x for x in b.lines if x.strip() and " | " not in x)
        return (f"<p>{self.x(intro)}</p>" if intro else "") + self.sound(b) + '<ul class="pairs">' + "".join("<li>" + " / ".join(self.t(x) for x in line.split(" | ")) + "</li>" for line in b.lines if " | " in line) + "</ul>"

    def b_story(self, b, u):
        translation, pic = (b.args + ["", ""])[:2]
        paras = "".join(f'<div class="line"><p class="say3">{self.t(a)}</p>{self.notes(n)}</div>' for a, n in (fields(x, 2)[:2] for x in b.lines if x.strip()))
        image = self.image(pic)
        return (f'<div class="full">{image}</div>' if image else "") + f'<h2 {self.lang}>{self.x(b.title)}</h2><p class="m">{self.x(translation)}</p>{self.sound(b)}<div class="story">{paras}</div>'

    def b_culture(self, b, u):
        image = self.image(b.args[0] if b.args else "")
        return '</div><div class="life">' + (f'<div class="full">{image}</div>' if image else "") + self.lab(self.labels["culture"]) + f"<h2>{self.x(b.title)}</h2>{self.flow(b.lines, u)}"

    def b_task(self, b, u):
        return f'<div class="turn">{self.lab(self.labels["task"])}<h2>{self.x(b.title)}</h2>{self.flow(b.lines, u)}</div>'

    def b_can(self, b, u):
        return self.lab(self.labels["can"]) + '<ul class="can">' + "".join(f"<li>{self.x(a)}" + (f"<br/>{self.t(m)}" if m else "") + "</li>" for a, m in (fields(x, 2)[:2] for x in b.lines if x.strip())) + "</ul>"

    def b_picture(self, b, u):
        image = self.image(b.title)
        return f"<figure>{image}" + (f"<figcaption>{self.x(b.args[0])}</figcaption>" if b.args else "") + "</figure>" if image else ""

    def b_pictures(self, b, u):
        items = [(self.image(p, plain(c)), c) for p, c in (fields(x, 2)[:2] for x in b.lines if x.strip())]
        return '<div class="pics">' + "".join(f'<div>{i}<span class="m">{self.x(c)}</span></div>' for i, c in items if i) + "</div>" if any(i for i, _ in items) else ""

    # The book

    def write(self, out, cover, fonts):
        """`cover` is the first page of the PDF as JPEG. `fonts` gives a small font with the signs that the text has."""
        b, l = self.book, self.labels
        pages = [("cover", b.title, '<div class="cover"><img src="images/cover-page.jpg" alt="' + e(f"{b.own_name}. {b.title}") + '"/></div>', ' class="cover"')]
        self.files["images/cover-page.jpg"] = cover
        people = "".join(f'<h3>{self.t(p["name"])} <span class="r">{p.get("age", "")}</span></h3><p>{self.x(p["about"])}</p>' for p in b.people.values() if p.get("about"))
        pages.append(("people", l["people"], f'<h1>{e(l["people"])}</h1>{people}', ""))
        for x in b.lessons:
            h = x.head
            self.at = self.count = 0
            image = self.image(h.get("picture"))
            unit = f'{l["unit"]} {h["unit"]}{l.get("unit_end", "")}'
            text = (f'<div class="full">{image}</div>' if image else "") + f'<p class="unit">{unit}</p><h1 {self.lang}>{self.x(h["title"])}</h1><p class="sub">{self.x(h["subtitle"])}</p>'
            text += self.lab(l["goals"]) + '<ul class="goals">' + "".join(f"<li>{self.x(g)}</li>" for g in h["goals"]) + "</ul>"
            text += '<div class="map">' + "".join(f'<p class="{y.args[0]}"><a href="#s{i}"><strong>{i} {e(l[y.args[0]])}</strong> {self.x(y.title)}</a></p>' for i, y in enumerate(x.steps(), 1)) + "</div>"
            pages.append((f'unit-{h["unit"]:02}', f'{h["unit"]}. {plain(h["title"])}', text + "<div>" + "".join(self.block(y, h["unit"]) for y in x.blocks) + "</div>", ""))
        key, last = [f'<h1>{e(l["key"])}</h1><p>{self.x(l["key_about"])} {self.x(l["other"])}</p>'], None
        for n, (u, title, answers) in enumerate(self.key, 1):
            if u != last:
                key.append(f'<h2>{l["unit"]} {u}{l.get("unit_end", "")}</h2>')
                last = u
            key.append(f'<h3 id="k{n}"><a href="unit-{u:02}.xhtml#q{n}">{self.x(title)}</a></h3><ol>' + "".join(f"<li>{self.x(re.sub('^[0-9]+[.] ', '', a))}</li>" for a in answers) + "</ol>")
        pages.append(("key", l["key"], "".join(key), ""))
        words = "".join(f"<dt>{self.t(w)}" + (f' <span class="r">{self.x(r)}</span>' if r else "") + f'</dt><dd>{self.x(m)} <a href="unit-{u:02}.xhtml">{u}</a></dd>' for w, r, m, u in b.wordlist())
        pages.append(("words", l["allwords"], f'<h1>{e(l["allwords"])}</h1><p>{self.x(l["wordlist_about"])}</p><dl>{words}</dl>', ""))
        credits = f'<h2>{e(l["pictures"])}</h2><div class="credits">' + "".join(f"<p>{self.x(c)}</p>" for c in b.credits()) + "</div>" if b.used else ""
        pages.append(("about", l["about"], f'<h1>{e(l["about"])}</h1>' + "".join(f"<p>{self.x(x)}</p>" for x in b.about()) + credits, ""))

        files = {f"{n}.xhtml": HEAD.format(b.learner, e(title), text, cls).encode() for n, title, text, cls in pages}
        nav = "".join(f'<li><a href="{n}.xhtml">{e(title)}</a></li>' for n, title, _, _ in pages[1:])
        files["nav.xhtml"] = HEAD.format(b.learner, e(l["contents"]), f'<nav epub:type="toc" id="toc"><h1>{e(l["contents"])}</h1><ol>{nav}</ol></nav>', "").encode()
        css = (HERE / "book.css").read_text(encoding="utf-8")
        files["book.css"] = skill_lines(css).replace("ACCENT", b.colour).replace("TINT", mix(b.colour, .1)).encode()
        text = "".join(re.sub(r"<[^>]+>", "", p[2]) for p in pages) + "".join(p[1] for p in pages)
        files |= {f"fonts/{n}": data for n, data in fonts(text).items()} | self.files
        if "fonts/ipa.ttf" not in files:
            files["book.css"] = b"\n".join(x for x in files["book.css"].split(b"\n") if b"ipa.ttf" not in x)
        ids = {name: re.sub(r"[^a-z0-9]", "-", "f-" + name) for name in files}
        items = "".join(f'<item id="{ids[n]}" href="{n}" media-type="{MEDIA[n.rsplit(".", 1)[1]]}"' + (' properties="nav"' if n == "nav.xhtml" else ' properties="cover-image"' if n == "images/cover-page.jpg" else ' properties="svg"' if n.endswith("xhtml") and b"<svg" in files[n] else "") + "/>" for n in files)
        spine = "".join(f'<itemref idref="{ids[n + ".xhtml"]}"/>' for n, *_ in pages[:1]) + f'<itemref idref="{ids["nav.xhtml"]}"/>' + "".join(f'<itemref idref="{ids[n + ".xhtml"]}"/>' for n, *_ in pages[1:])
        uid = uuid.uuid5(uuid.NAMESPACE_URL, f"{SITE}/{b.name}")
        meta = (f'<dc:identifier id="uid">urn:uuid:{uid}</dc:identifier><dc:title>{e(b.own_name)}. {e(b.title)}</dc:title><dc:language>{b.learner}</dc:language><dc:language>{b.target}</dc:language><dc:creator>Language 3.0</dc:creator>'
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
