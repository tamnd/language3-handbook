"""Make the book "How to learn a language": one PDF and one EPUB for each folder.

usage: python3 -m press.guide general/how-to-learn/en [--out dist]

A folder has book.yaml and some Markdown files. The format is small:

    === KIND ID [LANGUAGE]       a new page, for example `=== notice notice vi`. *x* on this page is a word of LANGUAGE
    # Title                      the title of the page
    > Lead                       one or two larger sentences below it
    ::: try Title                a part with a sign at the left: try, why, tonight, say, week. `easy` and `hard` stand beside each other, the gift and the hard point of a language. `signs` is a small table. Text that stands alone needs no part
    !drawing: What it shows      a drawing of guide.typ, with the text for people who do not see it. Its lines follow: `| one cell | the next cell`
    @anna: What she says         a person of the course books
    = Answer                     an answer. It goes to the answers at the end
    [^kim]                       the study `kim` in the list `!sources`
    (~)                          our own view
    [[id]]                       the page with this id
"""

import argparse
import html
import io
import json
import pathlib
import re
import shutil
import uuid
import zipfile

import yaml

from .book import AUTHOR, COLOURS
from .epub import HEAD, MEDIA, OWN, mix, own_css
from .lesson import fields, inline, plain
from .tracks import SITE

HERE = pathlib.Path(__file__).parent
MARKS = re.compile(r"\[\^(?P<note>[\w, ]+)\]|(?P<our>\(~\))|\[\[(?P<page>[\w-]+)\]\]")
PARTS = ("try", "why", "tonight", "easy", "hard", "say", "week", "signs")
# These lists of lines are text and not a drawing, so the EPUB writes them as text.
TEXTS = ("contents", "answers", "sources", "stories", "pairs", "week", "myths", "sentences", "days", "grid", "lines", "stand")
e = html.escape


class Fault(ValueError):
    pass


def s(text):
    """The text as a string of Typst."""
    return json.dumps(text, ensure_ascii=False)


class Page:
    def __init__(self, kind, id, lang):
        self.kind, self.id, self.lang, self.title, self.lead, self.parts = kind, id, lang, "", "", []


def read(path):
    """The pages of a file."""
    pages, part, loose = [], None, False        # `loose` is a part that the file does not open with :::

    def fail(text):
        raise Fault(f"{path}:{at}: {text}")

    drawing = None
    for at, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if line.startswith("=== "):
            kind, id, lang = [*line[4:].split(), ""][:3]
            pages.append(Page(kind, id, lang))
            part, loose, drawing = None, False, None
        elif not line.strip():
            drawing = None
        elif not pages:
            fail("a file starts with a page: === KIND ID")
        elif drawing is not None and line.startswith("| "):
            drawing.append([x.strip() for x in line[2:].split(" | ")])
        elif line.startswith("# "):
            pages[-1].title = line[2:]
        elif line.startswith("> "):
            pages[-1].lead = line[2:]
        elif line.startswith("::: "):
            kind, _, title = line[4:].partition(" ")
            if kind not in PARTS:
                fail(f"no part has the name {kind}")
            part, loose = (kind, title, []), False
            pages[-1].parts.append(part)
        elif line == ":::":
            part = None
        else:
            if m := re.match(r"!([\w-]+)(?:: (.+))?$", line):
                drawing = []
                block = ("draw", m[1], m[2] or "", drawing)
            elif m := re.match(r"@(\w+): (.+)", line):
                block = ("says", m[1], m[2])
            elif line.startswith("= "):
                block = ("answer", line[2:])
            elif line.startswith("- "):
                items = part and part[2]
                if items and items[-1][0] == "list":
                    items[-1][1].append(line[2:])
                    continue
                block = ("list", [line[2:]])
            else:
                block = ("p", line)
            if block[0] == "draw" and (not part or loose):
                part, loose = None, False
                pages[-1].parts.append(("draw", "", [block]))
            elif part:
                part[2].append(block)
            else:       # text that stands in no part
                part, loose = ("text", "", [block]), True
                pages[-1].parts.append(part)
    return pages


class Guide:
    def __init__(self, folder, edition="", date=""):
        self.folder = pathlib.Path(folder)
        self.head = yaml.safe_load((self.folder / "book.yaml").read_text(encoding="utf-8"))
        h = self.head
        self.name, self.title, self.lang, self.labels, self.people = h["name"], h["title"], h["language"], h["labels"], h["people"]
        self.edition, self.date = edition, date
        self.files = [(p.stem, read(p)) for p in sorted(self.folder.glob("[0-9]*.md"))]
        self.pages = [x for _, xs in self.files for x in xs]
        self.byid = {p.id: p for p in self.pages}
        if len(self.byid) < len(self.pages):
            raise Fault(f"{folder}: two pages have the same id")
        text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(self.folder.glob("[0-9]*.md")))
        used = list(dict.fromkeys(x.strip() for m in MARKS.finditer(text) if m["note"] for x in m["note"].split(",")))
        self.numbers = {k: i for i, k in enumerate(used, 1)}
        self.answers = [(p, [b[1] for _, _, xs in p.parts for b in xs if b[0] == "answer"]) for p in self.pages]
        self.answers = [x for x in self.answers if x[1]]
        self.sources = {c[0]: c[1:] for p in self.pages for _, _, xs in p.parts for b in xs if b[:2] == ("draw", "sources") for c in b[3]}
        for m in MARKS.finditer(text):
            if m["page"] and m["page"] not in self.byid:
                raise Fault(f"{folder}: no page has the id {m['page']}")
        if self.sources and (wrong := set(self.numbers) ^ set(self.sources)):
            raise Fault(f"{folder}: a source without a sentence, or a sentence without a source: {', '.join(sorted(wrong))}")

    def own(self):
        """The languages of its pages with a font of their own in the EPUB."""
        return [x for x in OWN if any(p.lang == x for p in self.pages)]

    def drawings(self):
        """Each drawing that the EPUB needs as a picture."""
        return [(p, b) for p in self.pages for _, _, xs in p.parts for b in xs if b[0] == "draw" and b[1] not in TEXTS]

    def listed(self):
        """The contents: each part of the book with its pages."""
        return [(self.head["parts"].get(stem, ""), [p for p in pages if p.id != "start"]) for stem, pages in self.files]


# ---- PDF

class Typ:
    def __init__(self, guide):
        self.g, self.page = guide, None

    def inline(self, text):
        return self.parts(inline(text))

    def parts(self, parts):
        out = []
        for kind, v in parts:
            if kind == "text":
                out.append("#" + s(v) + ";")
            elif kind == "target":
                word = f"#target({s(self.page.lang or self.g.lang)}, [{self.parts(v)}])"
                tail = len(v) == 1 and v[0][0] == "text" and re.fullmatch(r"-\w+", v[0][1])
                out.append(f"#box[{word}]" if tail else word)     # an ending as -as stays in one line
            elif kind in ("strong", "em"):
                out.append(f"#{ {'strong': 'strong', 'em': 'emph'}[kind] }[{self.parts(v)}]")
            elif kind == "link":
                out.append(f"#link({s(v[1])})[#{s(v[0])};]")
            elif kind == "ruby":
                out.append(f"#rb({s(v[0])}, {s(v[1])})")
            elif kind == "blank":
                out.append(f"#blank({v})")
        return "".join(out)

    def x(self, text):
        out, at = [], 0
        for m in MARKS.finditer(text):
            out.append(self.inline(text[at:m.start()]))
            if m["note"]:
                out.append("".join(f"#note({s(str(self.g.numbers[k.strip()]))});" for k in m["note"].split(",")))
            elif m["our"]:
                out.append("#our;")
            else:
                out.append(self.g.labels["page"].replace("{n}", f"#page-of({s(m['page'])});"))
            at = m.end()
        return "[" + "".join(out) + self.inline(text[at:]) + "]"

    def cells(self, rows):
        return "(" + "".join("(" + "".join(f"(s: {s(c)}, b: {self.x(c)}), " for c in r) + "), " for r in rows) + ")"

    def drawing(self, name, rows):
        return f"(drawings.{name})({self.cells(rows)}, {s(self.page.lang or self.g.lang)})"

    def block(self, b):
        kind = b[0]
        if kind == "p":
            return self.x(b[1])
        if kind == "says":
            return f"says({s(self.picture(b[1]))}, {self.x(b[2])})"
        if kind == "list":
            return "list(" + ", ".join(self.x(x) for x in b[1]) + ")"
        if kind == "draw" and b[1] == "contents":
            parts = "".join(f"({s(name)}, (" + "".join(f"({s(p.id)}, {self.x(p.title)}, {s(p.kind)}), " for p in pages) + ")), " for name, pages in self.g.listed())
            return f"contents(({parts}))"
        if kind == "draw" and b[1] == "answers":
            return "answers((" + "".join(f"({s(p.id)}, {self.x(p.title)}, ({''.join(self.answer(p, a) for a in xs)})), " for p, xs in self.g.answers) + "))"
        if kind == "draw" and b[1] == "sources":
            rows = sorted(self.g.sources.items(), key=lambda x: self.g.numbers[x[0]])
            return "sources((" + "".join(f"({s(str(self.g.numbers[k]))}, {self.x(c[0])}, {self.x(c[1])}, {s(c[2])}), " for k, c in rows) + "))"
        if kind == "draw":
            return self.drawing(b[1], b[3])
        raise Fault(f"no way to write {kind}")

    def answer(self, page, text):
        here, self.page = self.page, page
        out = self.x(text) + ", "
        self.page = here
        return out

    def picture(self, who):
        folder, _, name = self.g.people[who].partition("/")
        return f"pictures/{folder}/body-{name}.svg"

    def sheet(self, p):
        self.page = p
        out, half = [], []
        for kind, title, xs in p.parts:
            body = ", ".join(self.block(b) for b in xs if b[0] != "answer")
            if kind in ("easy", "hard"):
                half.append(f"({s(kind)}, {s(self.g.labels[kind])}, {self.x(title)}, ({body},))")
                if kind == "hard":
                    out.append(f"  halves({', '.join(half)})")
                continue
            if kind == "draw":
                out.append(f"  (if {s(xs[0][1])} in full {{ full-row }} else {{ plain-row }})({body})")
            elif kind == "text":
                out.append(f"  plain-row({body})")
            elif kind == "signs":
                rows = [b[1] for b in xs if b[0] == "list"][0]
                rest = ", ".join(self.block(b) for b in xs if b[0] != "list")
                out.append("  plain-row(signs((" + "".join("(" + ", ".join(self.x(c) for c in fields(r, 2)) + "), " for r in rows) + f")), {rest})")
            else:
                key = f", to-key({s(p.id)}, [{self.g.labels['answer'].replace('{n}', f'#page-of-key({s(p.id)});')}])" if any(b[0] == "answer" for b in xs) else ""
                out.append(f"  row({s(kind)}, {s(self.g.labels[kind])}, {self.x(title) if title else '[]'}, {body}{key})")
        hue = f"rgb({s(COLOURS[p.lang])})" if p.kind == "language" else "none"
        lead = self.x(p.lead) if p.lead else "none"
        return f"#sheet(kind: {s(p.kind)}, id: {s(p.id)}, title: {self.x(p.title)}, lead: {lead}, hue: {hue}, {{\n" + "\n".join(out) + "\n})"

    def cover(self):
        g = self.g
        people = "(" + "".join(s(self.picture(k)) + ", " for k in g.head["cover"]) + ")"
        return f"#cover(people: {people}, name: {s(g.title)}, title: {s(g.head['subtitle'])}, subtitle: {s(g.head['about'])}, author: {s(AUTHOR)}, color: rgb(\"#0F7C78\"), gap: 0.02)"

    def write(self):
        g = self.g
        return "\n".join(['#import "guide.typ": *', f"#show: setup.with(lang: {s(g.lang)}, title: {s(g.title)}, author: {s(AUTHOR)})", self.cover(), *map(self.sheet, g.pages)])

    def alone(self, page, b):
        """One drawing on a page of its own size, for the EPUB."""
        self.page = page
        hue = f"rgb({s(COLOURS[page.lang])})" if page.kind == "language" else "none"
        return "\n".join(['#import "guide.typ": *', f"#set page(width: (if {s(b[1])} in full {{ WIDE }} else {{ TEXT }}) + 6mm, height: auto, margin: 3mm, fill: white)", f"#show: prose.with({s(self.g.lang)})",
                          f"#paint-kind({s(page.kind)}, {hue})", f"#{self.drawing(b[1], b[3])}"])


# ---- EPUB

class Web:
    def __init__(self, guide, pictures):
        self.g, self.page, self.pictures, self.files = guide, None, pathlib.Path(pictures), {}

    def tag(self, lang):
        return f'lang="{lang}" xml:lang="{lang}"'

    def parts(self, parts):
        out = []
        for kind, v in parts:
            if kind == "text":
                out.append(e(v, False))
            elif kind == "target":
                out.append(f'<span class="t" {self.tag(self.page.lang or self.g.lang)}>{self.parts(v)}</span>')
            elif kind in ("strong", "em"):
                out.append(f"<{kind}>{self.parts(v)}</{kind}>")
            elif kind == "link":
                out.append(f'<a href="{e(v[1])}">{e(v[0], False)}</a>')
            elif kind == "ruby":
                out.append(f"<ruby>{e(v[0])}<rt>{e(v[1])}</rt></ruby>")
            elif kind == "blank":
                out.append("_" * max(6, v))
        return "".join(out)

    def x(self, text):
        out, at = [], 0
        for m in MARKS.finditer(text):
            out.append(self.parts(inline(text[at:m.start()])))
            if m["note"]:
                for k in m["note"].split(","):
                    n = self.g.numbers[k.strip()]
                    out.append(f'<sup><a epub:type="noteref" href="{self.where("sources")}#source-{n}">{n}</a></sup>')
            elif m["our"]:
                out.append(self.icon("pencil-line", "ours", self.g.labels["ours"]))
            else:
                p = self.g.byid[m["page"]]
                out.append(self.g.labels["page_title"].replace("{title}", f'<a href="{p.id}.xhtml">{e(plain(p.title), False)}</a>'))
            at = m.end()
        return "".join(out) + self.parts(inline(text[at:]))

    def where(self, drawing):
        """The page that has this drawing, for example the list of the sources."""
        return next((f"{p.id}.xhtml" for p in self.g.pages for _, _, xs in p.parts for b in xs if b[:2] == ("draw", drawing)), "nav.xhtml")

    def icon(self, name, cls, label=""):
        svg = (HERE / "icons" / f"{name}.svg").read_text(encoding="utf-8")
        head = f'role="img" aria-label="{e(label)}"' if label else 'aria-hidden="true"'
        return svg.replace("<svg ", f'<svg {head} class="{cls}" ').replace("<path", '<path fill="currentColor"')

    def block(self, b):
        kind = b[0]
        if kind == "p":
            return f"<p>{self.x(b[1])}</p>"
        if kind == "says":
            folder, _, name = self.g.people[b[1]].partition("/")
            out = f"images/face-{folder}-{name}.svg"
            self.files[out] = (self.pictures / folder / f"face-{name}.svg").read_bytes()
            return f'<div class="line"><img class="face" src="{out}" alt=""/><div class="says"><p>{self.x(b[2])}</p></div></div>'
        if kind == "list":
            return "<ul>" + "".join(f"<li>{self.x(x)}</li>" for x in b[1]) + "</ul>"
        if kind == "answer":
            return f'<p class="tokey"><a href="{self.where("answers")}#key-{self.page.id}">{e(self.g.labels["key"])}</a></p>'
        name, alt, rows = b[1:]
        if name in TEXTS:
            return getattr(self, "t_" + name)(rows)
        out = f"images/{self.page.id}-{name}.svg"
        return f'<p class="drawing"><img src="{out}" alt="{e(plain(alt))}"/></p>'

    def t_contents(self, rows):
        return "".join(f"<h3>{e(name)}</h3><ul class=\"pages\">" + "".join(f'<li><a href="{p.id}.xhtml">{self.x(p.title)}</a></li>' for p in pages) + "</ul>" for name, pages in self.g.listed())

    def t_answers(self, rows):
        out, here = [], self.page
        for p, xs in self.g.answers:
            self.page = p
            out.append(f'<h3 id="key-{p.id}"><a href="{p.id}.xhtml">{self.x(p.title)}</a></h3>' + "".join(f"<p>{self.x(a)}</p>" for a in xs))
        self.page = here
        return "".join(out)

    def t_sources(self, rows):
        n = self.g.numbers
        return '<ol class="credits">' + "".join(f'<li id="source-{n[k]}">{self.x(c[0])} <a href="{e(c[2])}">{self.x(c[1])}</a></li>' for k, c in sorted(self.g.sources.items(), key=lambda x: n[x[0]])) + "</ol>"

    def t_stories(self, rows):
        return "".join(f'<h4>{self.x(a)}</h4><p>{self.x(b)}</p>' for a, b in rows)

    def table(self, rows, targets=()):
        return "<table><tbody>" + "".join("<tr>" + "".join(f'<td class="t" {self.tag(self.page.lang or self.g.lang)}>{self.x(c)}</td>' if i in targets else f"<td>{self.x(c)}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table>"

    def t_pairs(self, rows):
        return self.table(rows, (0, 2))

    def t_week(self, rows):
        return "".join(f'<p>{" ".join(self.x(d) for d in xs)}<br/>______ {self.x(rows[1][0])}</p>' for xs in (rows[0], rows[0][::-1]))

    def t_sentences(self, rows):
        tag = f'class="t" {self.tag(self.page.lang or self.g.lang)}'
        return '<table><tbody>' + "".join(f"<tr><td><span {tag}><strong>{self.x(r[0].strip('*'))}</strong></span>" + (f"<br/><em>{self.x(r[2])}</em>" if len(r) > 2 else "") + f"</td><td>{self.x(r[1])}</td></tr>" for r in rows) + "</tbody></table>"

    def t_days(self, rows):
        return "".join(f"<p><strong>{self.x(a)}</strong> {self.x(b)}</p>" for a, b in rows)

    t_myths = t_stand = t_days

    def t_grid(self, rows):
        return "<ol>" + "".join(f"<li>{self.x(b)}</li>" for _, b in rows) + "</ol>"

    def t_lines(self, rows):
        return self.table(rows)

    def sheet(self, p):
        self.page = p
        icon, step = LOOK[p.kind]
        colour = COLOURS[p.lang] if p.kind == "language" else COLOUR[p.kind]
        out = [f'<div class="head" style="color: {colour}">{self.icon(icon, "sign")}' + (f"<p>{step}</p>" if step else "") + f'<h1 style="color: {colour}">{self.x(p.title)}</h1></div>', f'<p class="lead">{self.x(p.lead)}</p>' if p.lead else ""]
        for kind, title, xs in p.parts:
            body = "".join(self.block(b) for b in xs)
            if kind == "signs":
                rows = [b[1] for b in xs if b[0] == "list"][0]
                body = "<table><tbody>" + "".join(f"<tr><td>{self.x(a)}</td><td>{self.x(b)}</td></tr>" for a, b in (fields(r, 2)[:2] for r in rows)) + "</tbody></table>" + "".join(self.block(b) for b in xs if b[0] != "list")
            elif kind not in ("draw", "text"):
                body = f'<p class="lab">{e(self.g.labels[kind])}</p>' + (f"<h2>{self.x(title)}</h2>" if title else "") + body
            out.append(f'<div class="{kind}">{body}</div>')
        return "".join(out)

    def write(self, out, cover, drawings, fonts):
        g = self.g
        pages = [("cover", g.title, f'<div class="cover"><img src="images/cover-page.jpg" alt="{e(f"{g.title}. {AUTHOR}")}"/></div>', ' class="cover"')]
        pages += [(p.id, plain(p.title), self.sheet(p), "") for p in g.pages]
        about = "".join(f"<p>{self.x(x)}</p>" for x in (f"{g.labels['edition']} {g.edition or '0'}, {g.date}" if g.date else "", g.head["licence"]) if x)
        pages[-1] = (*pages[-1][:2], pages[-1][2] + f'<div class="credits">{about}</div>', "")
        files = {f"{n}.xhtml": HEAD.format(g.lang, e(title), text, cls).encode() for n, title, text, cls in pages}
        nav = "".join(f'<li><span>{e(name)}</span><ol>' + "".join(f'<li><a href="{p.id}.xhtml">{e(plain(p.title))}</a></li>' for p in xs) + "</ol></li>" for name, xs in g.listed())
        files["nav.xhtml"] = HEAD.format(g.lang, e(g.labels["contents"]), f'<nav epub:type="toc" id="toc"><h1>{e(g.labels["contents"])}</h1><ol>{nav}</ol></nav>', "").encode()
        text = "".join(re.sub(r"<[^>]+>", "", p[2]) for p in pages) + "".join(p[1] for p in pages) + g.labels["contents"]
        css = (HERE / "book.css").read_text(encoding="utf-8")
        css = "\n".join(x for x in css.split("\n") if "SKILL" not in x or x.startswith("/*")) + (HERE / "guide.css").read_text(encoding="utf-8")
        if own := self.g.own():
            css = own_css(css, *own)
        files["book.css"] = css.replace("ACCENT", "#0f7c78").replace("TINT", mix("#0f7c78", .1)).encode()
        files["images/cover-page.jpg"] = cover
        files |= {f"fonts/{n}": x for n, x in fonts(text).items()} | {f"images/{n}": x for n, x in drawings.items()} | self.files
        pack(out, g, [n for n, *_ in pages], files)


def pack(out, g, order, files):
    """Write the files as one EPUB. The order is: the cover, the contents, and then the pages."""
    ids = {name: re.sub(r"[^a-z0-9]", "-", "f-" + name) for name in files}
    special = {"nav.xhtml": ' properties="nav"', "images/cover-page.jpg": ' properties="cover-image"'}
    items = "".join(f'<item id="{ids[n]}" href="{n}" media-type="{MEDIA[n.rsplit(".", 1)[1]]}"' + special.get(n, ' properties="svg"' if n.endswith("xhtml") and b"<svg" in files[n] else "") + "/>" for n in files)
    spine = "".join(f'<itemref idref="{ids[n + ".xhtml"]}"/>' for n in (order[0], "nav", *order[1:]))
    meta = (f'<dc:identifier id="uid">urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, f"{SITE}/{g.name}")}</dc:identifier><dc:title>{e(g.title)}</dc:title><dc:language>{g.lang}</dc:language><dc:creator>{AUTHOR}</dc:creator>'
            f'<dc:rights>{e(plain(g.head["licence"]))}</dc:rights><meta property="dcterms:modified">{g.date or "2026-01-01"}T00:00:00Z</meta><meta property="schema:accessMode">textual</meta><meta property="schema:accessMode">visual</meta>'
            '<meta property="schema:accessModeSufficient">textual</meta><meta property="schema:accessibilityFeature">tableOfContents</meta><meta property="schema:accessibilityFeature">alternativeText</meta><meta property="schema:accessibilityHazard">none</meta>')
    opf = f'<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="{g.lang}"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">{meta}</metadata><manifest>{items}</manifest><spine>{spine}</spine></package>'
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
            add("book/" + n, data, zipfile.ZIP_STORED if n.endswith("jpg") else zipfile.ZIP_DEFLATED)


# The icon and the colour of each kind of page, as in guide.typ, and the number of the step.
LOOK = {"front": ("book-open-text", ""), "idea": ("lightbulb-filament", ""), "notice": ("ear", "1"), "understand": ("puzzle-piece", "2"), "remember": ("cards-three", "3"), "use": ("chats-circle", "4"),
        "again": ("arrows-clockwise", "5"), "plan": ("calendar-check", ""), "language": ("globe-hemisphere-east", "")}
COLOUR = {"front": "#0f7c78", "idea": "inherit", "notice": "#1769d2", "understand": "#6b3fb5", "remember": "#9a5b00", "use": "#ce3518", "again": "#12855a", "plan": "#0f7c78"}


def make(folder, a):
    import typst
    from PIL import Image

    from .__main__ import cause_first, small_fonts

    g = Guide(folder, a.edition, a.date)
    root = pathlib.Path("build/press") / g.name
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    cjk = "LXGW WenKai GB"
    for name in ("book.typ", "guide.typ"):
        (root / name).write_text((HERE / name).read_text(encoding="utf-8").replace('"CJK"', f'"{cjk}"'), encoding="utf-8")
    shutil.copytree(HERE / "icons", root / "icons")
    (root / "pictures").symlink_to(a.pictures.resolve())
    given = {"root": "/", "font_paths": [a.fonts], "ignore_system_fonts": True}
    typ = Typ(g)

    def build(name, text, **more):
        (root / name).write_text(text, encoding="utf-8")
        try:
            return typst.compile(root / name, **given, **more)
        except typst.TypstError as error:
            raise SystemExit(f"{g.name}: {cause_first(error.diagnostic)}")

    build("main.typ", typ.write(), output=a.out / f"{g.name}.pdf", timestamp=0)
    ends = [x["value"] for x in yaml.safe_load(typst.query(root / "main.typ", "<over>", **given))]
    if long := [f"{id} by {x:.1f} mm" for id, x in ends if x > 0]:
        raise SystemExit(f"{g.name}: too long are {', '.join(long)}")
    found = [x["value"] for x in yaml.safe_load(typst.query(root / "main.typ", "<at>", **given))]
    for n, (id, at) in enumerate(found, 2):      # the cover is page 1
        if at != n:
            raise SystemExit(f"{g.name}: the page before {id} is longer than one sheet")
    if a.epub:
        png = build("cover.typ", '#import "guide.typ": *\n' + typ.cover(), format="png", ppi=150)
        buf = io.BytesIO()
        Image.open(io.BytesIO(png[0] if isinstance(png, list) else png)).convert("RGB").save(buf, "JPEG", quality=85)
        drawings = {f"{p.id}-{b[1]}.svg": build("drawing.typ", typ.alone(p, b), format="svg") for p, b in g.drawings()}
        Web(g, a.pictures).write(a.out / f"{g.name}.epub", buf.getvalue(), drawings, small_fonts(a.fonts, *g.own()))
    return g.name


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="+", type=pathlib.Path)
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path("dist"))
    p.add_argument("--pictures", type=pathlib.Path, default=pathlib.Path("pictures"))
    p.add_argument("--fonts", type=pathlib.Path, default=pathlib.Path("build/fonts"))
    p.add_argument("--edition", default="")
    p.add_argument("--date", default="")
    p.add_argument("--no-epub", dest="epub", action="store_false")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for folder in a.folder:
        print(make(folder, a), flush=True)


if __name__ == "__main__":
    main()
