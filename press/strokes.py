"""How to write a sign, stroke by stroke. The data are in press/signs/, and docs/strokes.md describes them.

sign() gives {"name", "kind", "strokes", "box"}. The kind is zh, ja, ko or tengwar. Each stroke has a shape (an SVG path), a centre line (points in the direction of the hand) and a place for its number. A sign stands in a square of 1000 units, and y goes down. The box is the part of the square that a picture shows. A tengwar letter also has its width for the words, and the two lines on which it stands, "base" and "mean". "under" is a pale letter below a mark that stands alone.
"""

import functools
import itertools
import json
import math
import pathlib
import re
import unicodedata

from .lesson import plain

HERE = pathlib.Path(__file__).parent / "signs"
SIGN = re.compile(r"[\u3041-\u3096\u309b-\u309e\u30a1-\u30fa\u30fc-\u30fe\u3131-\u3163\u3005\u3400-\u9fff]")
SCALE, BASE, SPACE = 0.86, 665, 46      # the size of a tengwar letter in the square, its baseline, and the space between two letters
SAME = {        # other names of the letters and the vowel marks
    "suule": "thule", "sule": "thule", "aha": "harma", "anto-dh": "anto", "ngoldo": "noldo", "ngwalme": "nwalme", "oore": "ore", "vilja": "vilya", "wilya": "vilya",
    "roomen": "romen", "aaze": "esse", "aze": "esse", "are": "esse", "are-nuquerna": "esse-nuquerna", "uure": "ure", "short-carrier": "telco", "long-carrier": "ara", "aara": "ara", "thuule": "thule", "nuumen": "numen",
    "line-above": "nasal", "line-below": "double", "line-inside": "inside", "line": "nasal",
}

LOCAL = [(r"^dau |^符号", "the mark for "), (r"^gach tren$|^上横线$", "the line above"), (r" voi |加", " with ")]     # Vietnamese without its accents, and Chinese

SPACE_BETWEEN = {"name": " ", "kind": "tengwar", "strokes": [], "box": [0, 321, 0, BASE], "width": 130, "left": 0, "base": BASE, "mean": 321}


class Missing(ValueError):
    """A sign with no data."""


@functools.cache
def data(kind):
    file = HERE / f"{kind}.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def kind_of(target):
    return "tengwar" if target == "sjn" else target


def names(text):
    """The letters of a word with their marks: [["malta"], ["lambe", "e", "inside"], ["numen", "o"]].

    There are two forms: "malta, lambe with e and the line inside, númen with o" and "malta lambe+e+inside númen+o". Capitals and accents do not count. A sign may also have its Vietnamese or Chinese name: "dấu e", "gạch trên", "anna với a", "符号e", "上横线", "anna加a".
    """
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).lower().strip()
    for a, b in LOCAL:
        text = re.sub(a, b, text)
    if "," in text or " " in text and "+" not in text and re.search(r"\b(with|the)\b", text):
        tokens = [[re.sub(r"^(the |a )?(mark for |mark )?(the )?", "", x.strip()).replace(" ", "-") for x in re.split(r" with | and ", token)] for token in text.split(",") if token.strip()]
    else:
        tokens = [token.split("+") for token in re.sub(r"\b(hwesta|silme|esse|short|long|line) (sindarinwa|nuquerna|carrier|above|below|inside)\b", r"\1-\2", text).split()]
    return [[SAME.get(x, x) for x in token] for token in tokens]


def sign(name, target):
    """The data of one sign. For Tengwar the name is a letter, with its marks after a plus sign: numen+a."""
    kind = kind_of(target)
    if kind != "tengwar":
        if name not in data(kind):
            raise Missing(name)
        return {"name": name, "kind": kind, "strokes": data(kind)[name], "box": [0, 0, 1000, 1000]}
    parts = names(name)
    if len(parts) != 1:
        raise Missing(name)
    return tengwa(parts[0])


@functools.cache
def _tengwa(parts):
    d = data("tengwar")
    alone = bool(d) and parts[0] in d["marks"]
    letter, *marks = (("lambe" if parts[0] == "inside" else "telco"), *parts) if alone else parts      # a mark alone stands on a pale letter
    if not d or letter not in d["letters"] or any(m not in d["marks"] for m in marks):
        raise Missing("+".join(parts))
    v = d["letters"][letter]
    left, right = v["left"], v["right"]
    dx, dy = 500 / SCALE - (left + right) / 2, BASE / SCALE
    strokes = [move(s, dx, dy) for s in v["strokes"]]
    # A mark stands over the letter. When the stem is tall, it stands over the bows at the side of the stem.
    side = v["over"]
    middle = (left + right) / 2 if side is None else side
    y = (min(v["top"], -400) if side is None else -400) - 46
    out = []
    for m in sorted(marks, key=lambda m: m not in ("nasal", "inside", "double")):
        if m == "inside":
            place = (middle + 10, 70 if letter == "lambe" else 0)
        elif m == "double":
            place = (middle, max(0, v["foot"]))
        else:
            place = (middle, y)
            y -= 80 if m == "nasal" else 180
        out += [move(s, place[0] + dx, place[1] + dy) for s in d["marks"][m]]
    shown = strokes + out
    xy = [[int(n) for n in re.findall(r"-?\d+", s["shape"])] for s in shown]
    mean = round(BASE - 400 * SCALE)
    box = [min(min(p[::2]) for p in xy), min(mean, *(min(p[1::2]) for p in xy)), max(max(p[::2]) for p in xy), max(BASE, *(max(p[1::2]) for p in xy))]
    sign = {"name": "+".join(parts), "kind": "tengwar", "strokes": out if alone else shown, "box": box, "width": box[2] - box[0], "left": box[0], "base": BASE, "mean": mean}
    return sign | ({"under": strokes} if alone else {})


def tengwa(parts):
    return _tengwa(tuple(parts))


def move(stroke, dx, dy):
    def at(x, y):
        return [round((x + dx) * SCALE), round((y + dy) * SCALE)]
    n = iter(re.findall(r"-?\d+|[MLZ]", stroke["shape"]))
    shape = "".join(c if c in "MLZ" else "{} {}".format(*at(int(c), int(next(n)))) for c in n)
    return {"shape": shape, "line": [at(*p) for p in stroke["line"]], "number": at(*stroke["number"])}


def word(text, letters, target):
    """The signs of a word. For Tengwar the letters come by name, because the text is in Latin letters, and ` / ` stands between two words."""
    if kind_of(target) != "tengwar":
        return [sign(x, target) for x in SIGN.findall(text)]
    out = []
    for part in letters.split(" / "):
        out += ([SPACE_BETWEEN] if out else []) + spaced([tengwa(x) for x in names(part)])
    return out


def edges(sign):
    """The left and the right edge of a letter in each band of 20 units: {band: (left, right)}."""
    out = {}
    for s in sign.get("under", []) + sign["strokes"]:
        for ring in re.findall(r"M[^M]+", s["shape"]):
            n = [int(x) for x in re.findall(r"-?\d+", ring)]
            points = list(zip(n[::2], n[1::2], strict=True))
            for (x, y), (p, q) in zip(points, points[1:] + points[:1], strict=True):
                steps = abs(q - y) // 10 + 1
                for i in range(steps + 1):
                    a, band = x + (p - x) * i / steps, round((y + (q - y) * i / steps) / 20)
                    left, right = out.get(band, (a, a))
                    out[band] = (min(left, a), max(right, a))
    return out


def spaced(signs):
    """The letters of a word with a width such that the smallest space between two letters is always the same. A letter goes at most a third below the one before it."""
    out = []
    for a, b in itertools.pairwise(signs):
        one, two = edges(a), edges(b)
        near = max((one[k][1] - two[j][0] for k in one for j in range(k - 1, k + 2) if j in two), default=0) + a["left"] * -1 + b["left"]
        out.append(a | {"width": round(max(near + SPACE, (a["box"][2] - a["box"][0]) * 0.67))})
    return out + signs[-1:]


def block(lines, target):
    """The lines of a strokes block: the signs [(name, sound, meaning, help, example)] and the words [(kind, word, reading, meaning, letters)]. The kind is "word" for a word to trace and "hand" for a text as a hand writes it. For Tengwar the letters are the last field, and the reading and the meaning may be missing."""
    def parts(line):        # an empty part can be ` | | `
        return [x.strip() for x in re.split(r" \|(?= |$)", line)]

    signs, words = [], []
    for line in lines:
        if m := re.match(r"(word|hand): (.+)", line):
            text, *rest = parts(m[2])
            letters = rest.pop() if target == "sjn" and rest else ""
            reading, meaning = rest if len(rest) == 2 else ("", *rest, "")[:2]
            words.append((m[1], text, reading, meaning, letters))
        elif line.strip():
            signs.append(tuple([*parts(line), "", "", "", ""][:5]))
    return signs, words


def faults(lines, target):
    """All faults of a block, as text."""
    if target not in ("zh", "ja", "ko", "sjn"):
        yield "a strokes block is only for Chinese, Japanese, Korean and Sindarin"
        return
    signs, words = block(lines, target)
    hint = "no tengwar letter and no mark has the name {}" if target == "sjn" else "{} has no stroke data in press/signs; docs/strokes.md says how to make them"
    if not 2 <= len(signs) <= 6:
        yield f"a strokes block has 2 to 6 signs, and this one has {len(signs)}"
    for name, sound, meaning, about, _ in signs:
        if not (sound or target == "ko" and meaning):       # ㅇ at the start of a syllable has no sound
            yield f"{name} has no sound"
        if len(plain(about).split()) > 8:
            yield f"the help for {name} has more than 8 words"
        try:
            sign(name, target)
        except Missing as e:
            yield hint.format(e)
    for kind, text, _, _, letters in words:
        if target == "sjn" and not letters:
            yield f"{text} needs the names of its letters"
        elif target == "sjn" or kind == "word":
            try:
                if any(x.get("under") for x in word(text, letters, target)):
                    yield f"in {text} a mark has no letter"
            except Missing as e:
                yield hint.format(e)


# SVG for the EPUB

LINE, DONE, NEXT, PALE = "#d5dade", "#77797d", "#e4e7ea", "#dfe2e5"


def guides(kind):
    """The quiet lines of a practice square: a star for Chinese, a cross for Japanese and Korean, and two lines for Tengwar."""
    if kind == "tengwar":
        return f'<path d="M-900 {BASE}H1900M-900 {round(BASE - 400 * SCALE)}H1900" stroke="{LINE}" stroke-width="7" fill="none"/>'
    d = "M500 0V1000M0 500H1000" + ("M0 0L1000 1000M1000 0L0 1000" if kind == "zh" else "")
    return f'<path d="{d}" stroke="{LINE}" stroke-width="7" stroke-dasharray="24 20" fill="none"/><path d="M4 4H996V996H4Z" stroke="{LINE}" stroke-width="8" fill="none"/>'


def view(sign, edge):
    """The part of the square that a picture of the sign shows."""
    if sign["kind"] != "tengwar":
        return "0 0 1000 1000"
    x0, y0, x1, y1 = sign["box"]
    return f"{x0 - edge} {y0 - edge} {x1 - x0 + 2 * edge} {y1 - y0 + 2 * edge}"


def head(line, size, tip=0.6):
    """The point of an arrow at the end of a line, as an SVG path."""
    x, y = line[-1]
    left, back = size * 0.8, line[0]
    for a, b in zip(line[-2::-1], line[:0:-1]):
        d = math.dist(a, b) or 1
        if d >= left:
            back = (b[0] + (a[0] - b[0]) * left / d, b[1] + (a[1] - b[1]) * left / d)
            break
        left -= d
    d = math.dist(back, line[-1]) or 1
    p, q = (x - back[0]) / d * size, (y - back[1]) / d * size
    return "M" + "L".join(f"{x + p * f - q * g:.0f} {y + q * f + p * g:.0f}" for f, g in ((tip, 0), (-0.5, 0.55), (-0.5, -0.55))) + "Z"


def svg(sign, body, edge, name, label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view(sign, edge)}" class="{name}" role="img" aria-label="{label}">{guides(sign["kind"])}{body}</svg>'


def svg_model(sign, label):
    """The finished sign with a number at the start of each stroke."""
    under = "".join(f'<path d="{s["shape"]}" fill="{PALE}"/>' for s in sign.get("under", ()))
    shapes = "".join(f'<path d="{s["shape"]}"/>' for s in sign["strokes"])
    numbers = "".join(f'<text x="{s["number"][0]}" y="{s["number"][1] + 24}">{i}</text>' for i, s in enumerate(sign["strokes"], 1))
    return svg(sign, f'{under}<g fill="currentColor">{shapes}</g><g fill="#66686d" font-size="70" font-weight="700" text-anchor="middle">{numbers}</g>', 105, "model", label)


def svg_step(sign, n, color, label):
    """The sign at the stroke n. The new stroke has the colour, a ring where the pen starts and the point of an arrow."""
    strokes, new = sign["strokes"], sign["strokes"][n - 1]
    small = min(1, math.dist(new["line"][0], new["line"][-1]) / 170 + 0.25) if len(new["line"]) < 6 else 1
    back = [(s, PALE) for s in sign.get("under", ())] + [(s, NEXT) for s in strokes[n:]] + [(s, DONE) for s in strokes[:n - 1]]
    x, y = new["line"][0]
    point = head(new["line"], 100 * small)
    body = "".join(f'<path d="{s["shape"]}" fill="{c}"/>' for s, c in [*back, (new, color)])
    edge = head(new["line"], 100 * small, 1.3) if sign["kind"] == "tengwar" else point      # hides the thin end of the pen stroke
    body += f'<path d="{edge}" fill="#fff" stroke="#fff" stroke-width="40" stroke-linejoin="round"/><path d="{point}" fill="{color}"/><circle cx="{x}" cy="{y}" r="{33 * small:.0f}" fill="#fff" stroke="{color}" stroke-width="22"/>'
    return svg(sign, body, 60, "stroke", label)


def svg_word(signs, label):
    """A word in tengwar, without guide lines."""
    x, out = 0, []
    for d in signs:
        out.append(f'<path transform="translate({x - d["left"]} 0)" d="{"".join(s["shape"] for s in d["strokes"])}"/>')
        x += d["width"]
    top, foot = min(d["box"][1] for d in signs) - 20, max(d["box"][3] for d in signs) + 20
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 {top} {x + 80} {foot - top}" class="tengwar" role="img" aria-label="{label}"><g fill="currentColor">{"".join(out)}</g></svg>'


# The tables of a script. An empty text is an empty cell.

VOWELS = "a i u e o".split()
ROWS = [("あいうえお", ""), ("かきくけこ", "k"), ("さしすせそ", "s"), ("たちつてと", "t"), ("なにぬねの", "n"), ("はひふへほ", "h"), ("まみむめも", "m"), ("や ゆ よ", "y"), ("らりるれろ", "r"), ("わゐ ゑを", "w"), ("ん", "n")]
VOICED = [("がぎぐげご", "g"), ("ざじずぜぞ", "z"), ("だぢづでど", "d"), ("ばびぶべぼ", "b"), ("ぱぴぷぺぽ", "p")]
SMALL = [("ぁぃぅぇぉ", ""), ("ゃ ゅ ょ", "y")]
LATIN = {"し": "shi", "ち": "chi", "つ": "tsu", "ふ": "fu", "じ": "ji", "ぢ": "ji", "づ": "zu", "を": "o", "ん": "n", "ゐ": "(i)", "ゑ": "(e)", "っ": "tsu", "ゔ": "vu", "゛": "", "゜": "", "ー": ""}


def chart(kind):
    """The table of the hiragana or of the katakana: two columns of groups, and a group is a list of rows of (sign, sound). The old signs ゐ and ゑ have their sound in brackets."""
    if kind not in ("hiragana", "katakana"):
        raise ValueError(f"no chart has the name {kind}")

    def turn(c):
        return chr(ord(c) + 96) if kind == "katakana" and "\u3041" <= c <= "\u3096" else c

    def rows(group):
        return [[(turn(c), LATIN.get(c, k + VOWELS[i])) if c != " " else None for i, c in enumerate(row)] for row, k in group]
    more = "っゔ゛゜ー" if kind == "katakana" else "っ゛゜"
    return [[rows(ROWS)], [rows(VOICED), rows(SMALL) + [[(turn(c), LATIN[c]) for c in more]]]]
