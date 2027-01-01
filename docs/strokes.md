# How to write a sign, stroke by stroke

The block `strokes` of a lesson draws signs from the files in `press/signs/`. [lesson-format.md](lesson-format.md) shows how to write the block. This page is about the data, which a web page can use too.

| File | Signs | Source | Licence |
| --- | --- | --- | --- |
| `zh.json` | the Chinese characters of the lessons | [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) | Arphic Public License |
| `ja.json` | all kana, and the kanji of the lessons | [AnimCJK](https://github.com/parsimonhi/animCJK) | Arphic Public License |
| `ko.json` | the 40 letters of Hangul | our own drawing | CC BY-SA 4.0 |
| `tengwar.json` | the letters and the vowel marks for Sindarin | our own drawing | CC BY-SA 4.0 |

Japanese and Chinese have different shapes and sometimes a different order for one character, so each language has its own file. Do not put them together. `press/signs/ARPHICPL.TXT` is the text of the Arphic Public License. It must stay beside the data.

## The form of the data

`zh.json`, `ja.json` and `ko.json` have one key for each sign. Its value is the list of the strokes in the order of the hand:

```json
{"一": [{"shape": "M506 506Q559 503 608 499...Z", "line": [[118, 495], [168, 512], [898, 487]], "number": [47, 476]}]}
```

| Field | What it is |
| --- | --- |
| `shape` | the outline of the stroke, an SVG path to fill |
| `line` | the points that the pen goes through, from the start to the end |
| `number` | the middle of the small number that stands at the start of the stroke |

All points are in a square of 1000 units, and y goes down.

`tengwar.json` has `letters` and `marks`. A letter has the list `strokes` with the same three fields, and `left`, `right`, `top` and `foot`, which are the edges of the letter. The origin is on the baseline at the first stem, and a small letter is 400 units high. `over` is the place of a mark above a letter with a tall stem, or `null`. A mark is a list of strokes around its own origin. `press/strokes.py` puts letters and marks together: `sign("numen+a", "sjn")` gives a letter in the square of 1000 units, and `word()` gives a word.

## Strokes that move on a web page

Clip a thick line along `line` with `shape`, and move the dash of the line:

```html
<svg viewBox="0 0 1000 1000">
  <clipPath id="s1"><path d="SHAPE"/></clipPath>
  <polyline points="LINE" clip-path="url(#s1)" pathLength="1" fill="none" stroke="currentColor" stroke-width="200" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1" stroke-dashoffset="1">
    <animate attributeName="stroke-dashoffset" to="0" dur="0.6s" fill="freeze"/>
  </polyline>
</svg>
```

## Add a sign

The tool `tools/strokes` in [language3-agent](https://github.com/tamnd/language3-agent) reads the lessons and makes the four files again. It takes each source from one fixed version and checks its hash. It also compares the number and the order of the strokes with a second source, and stops if they differ. For the kana and the kanji this is [KanjiVG](https://github.com/KanjiVG/kanjivg), with the direction of each stroke. For Chinese it is [Conway Stroke Data](https://github.com/stroke-input/stroke-input-data), which knows only the kind of each stroke: so the tool does not see it when two strokes of the same kind change places.

```sh
uv run tools/strokes/strokes.py ../language3-handbook/books --out ../language3-handbook/press/signs
```

## Hangul

The letters are our own drawing. The order of the strokes follows two Korean pages, [geulssibang.com](https://geulssibang.com/hangul/order/) and [sandpia.com](https://sandpia.com/my-ganada/ko/stroke-order), which agree on the 24 basic letters. For the double letters the first page gives the rule: first the left or the upper part.

## Tengwar

There is no official source for the order of the strokes in Tengwar. J.R.R. Tolkien described the letters in Appendix E of The Lord of the Rings, but not how the hand moves. The order here is our choice: first the stem from the top down, then the bows, then the bar. The shape of a stroke is the area that a flat pen covers when it moves along the line with a constant angle of 40 degrees.

The values are those of the mode for Sindarin that writes vowels as marks over the next consonant. A word names its letters, with the marks after `with`: `malta, lambe with e and the line inside, númen with o`. The short form is `malta lambe+e+inside numen+o`. Accents and capitals do not count. For a sign that the reader sees, the name can also be Vietnamese or Chinese: `dấu e`, `gạch trên`, `anna với a`, `符号e`, `上横线`, `anna加a`.

| Letters | Sound in Sindarin |
| --- | --- |
| `tinco`, `parma`, `quesse` | t, p, c |
| `ando`, `umbar`, `ungwe` | d, b, g |
| `thule`, `formen`, `hwesta` | th, f, ch |
| `anto`, `ampa` | dh, v |
| `numen`, `malta`, `nwalme` | n, m, ng at the start of a word |
| `ore`, `romen`, `arda` | r at the end, r, rh |
| `lambe`, `alda` | l, lh |
| `silme`, `esse` | s, ss. `silme-nuquerna` and `esse-nuquerna` are the same letters turned round, with space for a mark above |
| `hyarmen`, `hwesta-sindarinwa` | h, hw |
| `anna`, `vala`, `yanta` | the second part of ai, ei and ui; of au; of ae and oe |
| `telco`, `ara` | the short stem and the long stem that carry a mark |

The file also has `calma`, `anga`, `harma`, `anca`, `unque`, `noldo`, `vilya` and `ure`, which complete the system. The lessons must say which rule they follow where sources differ.

The vowel marks are `a`, `e`, `i`, `o`, `u` and `y`. `the line above` (`nasal`) is an n or an m before the consonant. `the line below` (`double`) and `the line inside` (`inside`) make the consonant double, and `the line inside` is for lambe.
