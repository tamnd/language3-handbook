"""How to write a sign, stroke by stroke. The data are in press/signs/, and scripts/strokes.py makes them.

A sign is {"name", "kind", "strokes"}. The kind is zh, ja or tengwar. Each stroke has a shape (an SVG path), a centre line and an arrow (points in the direction of the hand) and a place for its number. A sign stands in a square of 1000 units, and y goes down. A tengwar letter also has its width for the words. "base" and "mean" are the two lines on which it stands, and "under" is a pale letter below a mark that stands alone.
"""

import functools
import json
import pathlib
import re
import unicodedata

HERE = pathlib.Path(__file__).parent / "signs"
SIGN = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u30fc\u3005\u3400-\u9fff]")
SCALE, BASE, SPACE = 0.86, 665, 84      # the size of a tengwar letter in the square, its baseline, and the space after a letter
SAME = {        # other names of the letters and the vowel marks
    "suule": "thule", "sule": "thule", "aha": "harma", "anto-dh": "anto", "ngoldo": "noldo", "ngwalme": "nwalme", "oore": "ore", "vilja": "vilya", "wilya": "vilya",
    "roomen": "romen", "aaze": "esse", "aze": "esse", "are": "esse", "are-nuquerna": "esse-nuquerna", "uure": "ure", "short-carrier": "telco", "long-carrier": "ara", "aara": "ara", "thuule": "thule", "nuumen": "numen",
    "line-above": "nasal", "line-below": "double", "line-inside": "inside", "line": "nasal",
}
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

    There are two forms: "malta, lambe with e and the line inside, númen with o" and "malta lambe+e+inside númen+o". Capitals and accents do not count.
    """
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).lower().strip()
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
        return {"name": name, "kind": kind, "strokes": data(kind)[name]}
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
    # A mark stands over the letter. When the stem is tall, it stands over the bow at the side of the stem.
    middle, tall = (left + right) / 2, v["top"] < -560 and letter not in ("silme", "esse", "hyarmen")
    if tall:
        middle = 170 if right > -left and letter != "hwesta-sindarinwa" else -170
        if "bows" in v and v["bows"] == 2:
            middle *= 1.8
    y = (-400 if tall else min(v["top"], -400)) - 46
    low = 210 if letter in ("romen", "arda", "ara") else 110 if letter in ("lambe", "alda", "esse") else 0
    out = []
    for m in sorted(marks, key=lambda m: m not in ("nasal", "inside", "double")):
        if m in ("inside", "double"):
            place = (middle + 10, 70 if letter == "lambe" else 0) if m == "inside" else (middle, low)
        else:
            place = (middle, y)
            y -= 90 if m == "nasal" else 180
        out += [move(s, place[0] + dx, place[1] + dy) for s in d["marks"][m]]
    sign = {"name": "+".join(parts), "kind": "tengwar", "strokes": out if alone else strokes + out, "width": round((right - left + SPACE) * SCALE), "left": round((left + dx) * SCALE), "base": BASE, "mean": round(BASE - 400 * SCALE)}
    return sign | ({"under": strokes} if alone else {})


def tengwa(parts):
    return _tengwa(tuple(parts))


def move(stroke, dx, dy):
    def at(x, y):
        return [round((x + dx) * SCALE), round((y + dy) * SCALE)]
    n = iter(re.findall(r"-?\d+|[MLZ]", stroke["shape"]))
    shape = "".join(c if c in "MLZ" else "{} {}".format(*at(int(c), int(next(n)))) for c in n)
    return {"shape": shape, "line": [at(*p) for p in stroke["line"]], "arrow": [at(*p) for p in stroke["arrow"]], "number": at(*stroke["number"])}


def word(text, letters, target):
    """The signs of a word. For Tengwar the letters come by name, because the text is in Latin letters."""
    if kind_of(target) == "tengwar":
        return [tengwa(x) for x in names(letters)]
    return [sign(x, target) for x in SIGN.findall(text)]


def block(lines, target):
    """The lines of a strokes block: the signs [(name, sound, meaning, help)] and the words [(word, reading, meaning, letters)]. For Tengwar the letters are the last field of a word, and the reading and the meaning may be missing."""
    from .lesson import fields
    signs, words = [], []
    for line in lines:
        if line.startswith("word:"):
            word = [x.strip() for x in line[5:].split(" | ")]
            letters = word.pop() if target == "sjn" and len(word) > 1 else ""
            reading, meaning = (word[1:] + ["", ""])[:2] if len(word) != 2 else ("", word[1])
            words.append((word[0], reading, meaning, letters))
        elif line.strip():
            signs.append(tuple(fields(line, 4)[:4]))
    return signs, words


def faults(lines, target):
    """All faults of a block, as text."""
    if target not in ("zh", "ja", "sjn"):
        yield "a strokes block is only for Chinese, Japanese and Sindarin"
        return
    signs, words = block(lines, target)
    if not 2 <= len(signs) <= 6:
        yield f"a strokes block has 2 to 6 signs, and this one has {len(signs)}"
    for name, *_ in signs:
        try:
            sign(name, target)
        except Missing as e:
            yield f"no stroke data for {e}: run scripts/strokes.py" if target != "sjn" else f"no tengwar letter or mark has the name {e}"
    for text, _, _, letters in words:
        if target == "sjn" and not letters:
            yield f"the word {text} needs the names of its letters"
        try:
            if any(x.get("under") for x in word(text, letters, target)):
                yield f"in the word {text} a mark has no letter"
        except Missing as e:
            yield f"no stroke data for {e} in the word {text}: run scripts/strokes.py" if target != "sjn" else f"no tengwar letter or mark has the name {e}"


# SVG for the EPUB

QUIET, PALE = "#d6d3cc", "#c4c1ba"


def guides(kind):
    """The quiet lines of a practice square: a star for Chinese, a cross for Japanese, and two lines for Tengwar."""
    if kind == "tengwar":
        lines = [f"M0 {y}H1000" for y in (BASE, round(BASE - 400 * SCALE))]
        return f'<path d="{"".join(lines)}" stroke="{QUIET}" stroke-width="7" fill="none"/>'
    d = "M500 0V1000M0 500H1000" + ("M0 0L1000 1000M1000 0L0 1000" if kind == "zh" else "")
    return f'<path d="{d}" stroke="{QUIET}" stroke-width="6" stroke-dasharray="24 20" fill="none"/><path d="M4 4H996V996H4Z" stroke="{QUIET}" stroke-width="8" fill="none"/>'


def head(points, size):
    """The point of an arrow, as an SVG path."""
    (x1, y1), (x0, y0) = points[-1], next(((x, y) for x, y in reversed(points[:-1]) if abs(x - points[-1][0]) + abs(y - points[-1][1]) > size * 0.6), points[0])
    d = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 or 1
    a, b = (x1 - x0) / d * size, (y1 - y0) / d * size
    return f"M{x1 + a * .6:.0f} {y1 + b * .6:.0f}L{x1 - a * .5 - b * .6:.0f} {y1 - b * .5 + a * .6:.0f}L{x1 - a * .5 + b * .6:.0f} {y1 - b * .5 - a * .6:.0f}Z"


def svg_model(sign, color, label):
    """The finished sign with a number at the start of each stroke."""
    under = "".join(s["shape"] for s in sign.get("under", ()))
    shapes = "".join(f'<path d="{s["shape"]}"/>' for s in sign["strokes"])
    numbers = "".join(f'<text x="{s["number"][0]}" y="{s["number"][1] + 26}">{i}</text>' for i, s in enumerate(sign["strokes"], 1))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" class="model" role="img" aria-label="{label}">{guides(sign["kind"])}<path d="{under}" fill="{PALE}"/>'
            f'<g fill="currentColor">{shapes}</g><g fill="{color}" font-size="74" font-weight="700" text-anchor="middle">{numbers}</g></svg>')


def svg_step(sign, n, color, label):
    """The sign after the stroke n. The new stroke has the colour and an arrow."""
    s = sign["strokes"][n - 1]
    old = "".join(x["shape"] for x in [*sign.get("under", ()), *sign["strokes"][:n - 1]])
    way = f'<polyline points="{" ".join(f"{x},{y}" for x, y in s["arrow"])}" fill="none" stroke="{color}" stroke-width="20"/><path d="{head(s["arrow"], 80)}" fill="{color}"/>' if s["arrow"] else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" class="step" role="img" aria-label="{label}">{guides(sign["kind"])}'
            f'<path d="{old}" fill="#a8a6a1"/><path d="{s["shape"]}" fill="{color}"/>{way}</svg>')


def svg_word(signs, label):
    """A word in tengwar, without guide lines."""
    x, out = 0, []
    for d in signs:
        out.append(f'<path transform="translate({x - d["left"]} 0)" d="{"".join(s["shape"] for s in d["strokes"])}"/>')
        x += d["width"]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -20 {x + 80} 960" class="tengwar" role="img" aria-label="{label}"><g fill="currentColor">{"".join(out)}</g></svg>'
