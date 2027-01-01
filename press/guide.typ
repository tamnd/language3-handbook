// The design of the book "How to learn a language". The same family as the course books, but a book to read: one idea on a page, a narrow rail at the left for the signs, and a text column that the eye can hold.
#import "book.typ": W, H, ink, quiet, sun, orange, pen, soft, line-grey, icon, pale, tight-type as big-type, display, hand, sans, tall, crowd, crowd-in, cover, deva, hangul, rb, blank

#let SIDE = 20mm
#let RAIL = 34mm
#let GAP = 7mm
#let WIDE = W - 2 * SIDE
#let TEXT = WIDE - RAIL - GAP
#let HEAD = 17mm
#let FOOT = 20mm

// kind: (the flat colour, the ink on white paper, the colour on the flat colour, the icon, the number of the step)
#let kinds = (
  front: (rgb("#0F7C78"), rgb("#0F7C78"), white, "book-open-text", none),
  idea: (rgb("#1d1d1f"), rgb("#1d1d1f"), white, "lightbulb-filament", none),
  notice: (rgb("#1769D2"), rgb("#1769D2"), white, "ear", 1),
  understand: (rgb("#6B3FB5"), rgb("#6B3FB5"), white, "puzzle-piece", 2),
  remember: (rgb("#FFC21A"), rgb("#9A5B00"), rgb("#2b1d00"), "cards-three", 3),
  use: (rgb("#E5482D"), rgb("#CE3518"), white, "chats-circle", 4),
  again: (rgb("#12855A"), rgb("#12855A"), white, "arrows-clockwise", 5),
  plan: (rgb("#0F7C78"), rgb("#0F7C78"), white, "calendar-check", none),
  language: (rgb("#1d1d1f"), rgb("#1d1d1f"), white, "globe-hemisphere-east", none),      // the sheet gives the colour of the language
)
#let rows = (
  try: (orange, "hand-pointing"),
  why: (none, "lightbulb-filament"),
  tonight: (pen, "moon-stars"),
  easy: (none, "smiley-wink"),
  hard: (none, "magnifying-glass"),
  say: (none, "speaker-high"),
  week: (none, "calendar-check"),
)
#let color = state("guide-color", (ink, ink, white))
#let foreign(lang, body) = text(lang: lang, font: if lang == "ja" { ("Source Sans 3", "Klee One") } else { sans }, body)
#let target(lang, body) = context text(weight: 700, fill: color.get().at(1), foreign(lang, body))
#let note(n) = super(typographic: false, size: 0.62em, baseline: -0.5em, context { let sign = text(fill: quiet, weight: 600, [#h(0.1em)#n]); if query(label("source-" + n)) != () { link(label("source-" + n), sign) } else { sign } })
#let our = box(width: 1.1em, height: 0.6em, place(bottom + left, dx: 0.15em, dy: 0.15em, icon("pencil-line", orange, size: 0.95em)))

#let prose(lang, body) = {
  set text(font: sans, size: 13pt, lang: lang, fill: ink, number-type: "lining")
  set par(leading: 0.64em, spacing: 1.05em, justify: false)
  set list(marker: context text(fill: color.get().at(1), weight: 700, [•]), body-indent: 0.6em, spacing: 0.8em)
  show regex("[\u{AC00}-\u{D7A3}]+[.,?!]*"): box
  body
}
#let setup(lang: "en", title: "", author: "", body) = {
  set document(title: title, author: author)
  set page(width: W, height: H, margin: (x: SIDE, top: HEAD, bottom: FOOT), footer-descent: 0pt, footer: context {
    set text(size: 8.6pt, fill: quiet)
    place(left + top, dy: 8mm, title)
    place(right + top, dy: 7.4mm, big-type(11pt, fill: color.get().at(1), counter(page).display()))
  })
  prose(lang, body)
}

#let small(body) = text(size: 9.4pt, fill: quiet, body)

// ---- A page

#let tile(size, fill, on, name) = box(width: size, height: size, fill: fill, align(center + horizon, icon(name, on, size: size * 0.68)))

// The sign of the page hangs from its upper edge like the ribbon of a book.
#let ribbon(k) = {
  place(top + left, dy: -HEAD, block(width: 25mm, height: HEAD + 15mm, fill: k.at(0), {
    set align(center + bottom)
    if k.at(4) != none { place(top + center, dy: 7mm, big-type(23pt, fill: k.at(2), str(k.at(4)))) }
    pad(bottom: 2.6mm, icon(k.at(3), k.at(2), size: 13mm))
  }))
}

#let sheet(kind: "idea", id: "", title: [], lead: none, hue: none, body) = {
  let k = kinds.at(kind); if hue != none { k.at(0) = hue; k.at(1) = hue; k.at(2) = white }
  pagebreak(weak: true)
  color.update((k.at(0), k.at(1), k.at(2)))
  context [#metadata((id, here().page())) <at>]
  let whole = {
    ribbon(k)
    pad(left: RAIL + GAP, block(spacing: 0pt, width: TEXT, {
      v(2mm)
      { set par(leading: 0.22em, spacing: 0pt); [#show heading: it => { set par(leading: if text.lang == "vi" { 0.4em } else { 0.22em }); big-type(if kind == "language" { 28.5pt } else { 33pt }, fill: k.at(1), it.body) }
        #heading(level: 1, title) #label("page-" + id)] }
      if lead != none { v(5.6mm); set par(leading: 0.5em); text(size: 18pt, weight: 500, lead) } else { v(9mm) }
    }))
    v(8mm)
    set text(size: 11.4pt) if kind == "language"
    body
  }
  let high = H - HEAD - FOOT - 0.2mm
  block(height: high, width: 100%, spacing: 0pt, breakable: false, whole)
  context [#metadata((id, (measure(block(width: WIDE, whole)).height - high).mm())) <over>]
}

#let flowing(xs) = for (i, x) in xs.enumerate() { if i > 0 { v(5.2mm, weak: false) }; block(spacing: 0pt, width: 100%, x) }

// A row: the sign and its name in the rail, the text beside it.
#let row(kind, name, title, ..xs) = context {
  let (c, sign) = rows.at(kind); let on = white
  if c == none { (c, _, on) = color.get() }
  let shade = if rows.at(kind).at(0) == none { color.get().at(1) } else { c }
  let night = kind == "tonight"
  if night { v(0.01fr) }
  block(spacing: 0pt, width: 100%, stroke: (top: 0.6pt + line-grey), inset: (top: 4.6mm), grid(columns: (RAIL, TEXT), column-gutter: GAP,
    grid(columns: (8.4mm, 1fr), column-gutter: 2.6mm, align: horizon, tile(8.4mm, c, on, sign), { set par(leading: 0.3em); big-type(12.4pt, fill: shade, name) }),
    {
      if title != [] { block(spacing: 0pt, below: 4.8mm, above: 1.2mm, { set par(leading: 0.3em); big-type(18.5pt, fill: shade, title) }) }
      if night { set text(font: hand, size: 12pt, fill: pen); set par(leading: 0.75em); v(1.1mm); flowing(xs.pos()) } else { flowing(xs.pos()) }
    }))
  if kind != "tonight" and kind != "week" { v(if kind == "say" { 4.4mm } else { 6mm }); v(1fr) }
}
#let plain-row(..xs) = { pad(left: RAIL + GAP, flowing(xs.pos())); v(7mm); v(0.6fr) }
// Two parts beside each other: the gift of a language, and its hard point.
#let halves(..xs) = context {
  let (c, shade, on) = color.get()
  block(spacing: 0pt, width: 100%, stroke: (top: 0.6pt + line-grey), inset: (top: 4.6mm), grid(columns: (1fr, 1fr), column-gutter: 9mm, ..xs.pos().map(((kind, name, title, body)) => {
    grid(columns: (8.4mm, 1fr), column-gutter: 2.6mm, align: horizon, tile(8.4mm, c, on, rows.at(kind).at(1)), { set par(leading: 0.3em, spacing: 0pt); block(spacing: 0pt, small(name)); v(if text.lang == "vi" { 2.3mm } else { 1.5mm }); block(spacing: 0pt, big-type(14.5pt, fill: shade, title)) })
    v(3.4mm)
    flowing(body)
  })))
  v(4.4mm); v(1fr)
}
#let full-row(x) = { block(spacing: 0pt, width: 100%, x); v(8mm) }

// Somebody of our course books says something.
#let says(who, body) = context {
  let fill = pale(color.get().at(0), 11%)
  grid(columns: (31mm, 3mm, auto), align: (bottom + center, horizon, horizon),
    box(width: 31mm, height: 32mm, clip: true, align(center + bottom, image(who, height: 32mm, fit: "contain"))),
    polygon(fill: fill, (3.1mm, 0mm), (3.1mm, 5mm), (0mm, 2.5mm)),
    block(fill: fill, inset: (x: 4mm, y: 3.4mm), { set par(leading: 0.55em); text(font: hand, size: 12.4pt, body) }))
}

// ---- Drawings. Each one gets its lines as a list of cells, and a cell has `s`, the text as it stands in the file, and `b`, the text with its marks.

#let tune(points, w, h, c) = {
  let ys = points.split(" ").filter(x => x != "").map(float)
  let one(p) = h - (p - 1) / 4 * h
  box(width: w, height: h, {
    for i in range(5) { place(top + left, dy: i * h / 4, line(length: w, stroke: 0.4pt + line-grey)) }
    let pad = w * 0.12
    let pts = ys.enumerate().map(((i, y)) => (pad + (w - 2 * pad) * i / calc.max(1, ys.len() - 1), one(y)))
    let (first, ..rest) = pts
    place(top + left, curve(stroke: (paint: c, thickness: 3pt, cap: "round", join: "round"), curve.move(first), ..rest.map(p => curve.line(p))))
  })
}


// The strength of each syllable: O is a strong one, o a weak one.
#let beats(points, c) = box(height: 9mm, align(horizon, stack(dir: ltr, spacing: 1mm, ..points.clusters().map(x => circle(radius: if x == "O" { 2.7mm } else { 1.1mm }, fill: c)))))

// One sentence with four layers. The first row has | kind | name | note | word : its tune, or its beats like Oo ; ... |. In the second row, `coffee : 2` is a meaning for two words. The last row has two people, each with the word for this person.
#let draw-layers(rows, lang) = context {
  let hue = (kinds.notice, kinds.remember, kinds.understand, kinds.use)
  let pairs(r) = r.at(3).s.split(" ; ").map(x => x.split(" : ").map(y => y.trim()))
  let words = pairs(rows.at(0)); let flat = words.at(0).at(1).match(regex("^[oO]+$")) != none
  let wide(size) = words.map(x => calc.max(measure(big-type(size, x.at(0))).width, if flat { 6mm } else { 15mm }) + 4.4mm)
  let size = (27pt, 25pt, 23pt, 21pt, 19pt, 17pt).find(x => wide(x).sum() <= TEXT + 4mm)
  let column = wide(size)
  block(width: 100%, {
    pad(left: RAIL + GAP, grid(columns: column, ..words.map(x => big-type(size, x.at(0)))))
    v(3mm)
    for (i, r) in rows.enumerate() {
      let k = hue.at(i)
      block(spacing: 0pt, width: 100%, stroke: (top: 0.6pt + line-grey), inset: (y: 4.4mm), grid(columns: (RAIL, TEXT), column-gutter: GAP, align: horizon,
        grid(columns: (8.4mm, 1fr), column-gutter: 2.6mm, align: horizon, tile(8.4mm, k.at(0), k.at(2), k.at(3)), big-type(12.4pt, fill: k.at(1), r.at(1).b)),
        {
          if i == 0 { grid(columns: column, ..words.map(x => if flat { beats(x.at(1), k.at(0)) } else { tune(x.at(1), 15mm, 9mm, k.at(0)) })) }
          if i == 1 {
            grid(columns: column, ..pairs(r).map(x => grid.cell(colspan: int(x.at(1, default: "1")), pad(right: 4.4mm, block(width: 100%, stroke: (top: 2pt + k.at(0)), inset: (top: 1.6mm), { set par(leading: 0.4em); text(size: 11pt, weight: 600, fill: k.at(1), x.at(0)) })))))
          }
          if i == 2 {
            grid(columns: (78mm, auto), align: horizon, box(width: 74mm, fill: pale(k.at(0), 13%), inset: (x: 3mm, y: 2.2mm), text(size: 13pt, weight: 600, r.at(3).b)),
              stack(spacing: 1.4mm, ..r.slice(4).map(x => box(fill: k.at(0), inset: (x: 3mm, y: 1.6mm), text(size: 12pt, weight: 700, fill: white, x.s.trim("*"))))))
          }
          if i == 3 {
            let ((a, one), (b, two)) = pairs(r)
            let who(x) = image("pictures/" + x.replace("/", "/body-") + ".svg", height: 32mm)
            grid(columns: (auto, 34mm, auto), column-gutter: 1mm, align: bottom, who(a),
              { set align(center); set text(size: 17pt, weight: 700, fill: k.at(1)); block(spacing: 0pt, width: 100%, grid(columns: (1fr, 1fr), align(left, one), align(right, two))); v(2.4mm); box(width: 34mm, height: 3mm, { place(left + horizon, line(length: 32mm, stroke: 1.6pt + k.at(0))); place(right + horizon, polygon(fill: k.at(0), (0mm, 0mm), (3mm, 1.6mm), (0mm, 3.2mm))) }); v(9mm) }, who(b))
          }
          v(3.4mm)
          small(r.at(2).b)
        }))
    }
  })
}

#let steps = ("notice", "understand", "remember", "use", "again")
#let draw-stairs(rows, lang) = {
  let w = WIDE / 5; let rise = 13mm; let th = 19mm
  let high = 4 * rise + th + 32mm
  block(width: WIDE, height: high, {
    place(bottom + left, line(length: WIDE, stroke: 1.2pt + ink))
    for (i, r) in rows.enumerate() {
      let k = kinds.at(r.at(0).s); let y = high - 32mm - th - i * rise + 6mm
      place(top + left, dx: i * w, dy: y, block(width: w, height: high - y, stroke: (left: 1.2pt + k.at(0)), {
        block(width: 100%, height: th, fill: k.at(0), inset: (x: 2.6mm, y: 2.4mm), spacing: 0pt, { place(top + left, icon(k.at(3), k.at(2), size: 7.6mm)); place(top + right, big-type(15pt, fill: k.at(2), str(i + 1))); place(bottom + left, big-type(12.4pt, fill: k.at(2), r.at(1).b)) })
        block(spacing: 0pt, inset: (x: 2.6mm, top: 2.6mm), { set par(leading: 0.55em); text(font: hand, size: 9.4pt, r.at(2).b) })
      }))
    }
    place(top + left, dx: 1mm, dy: high - 32mm - th + 6mm - 30mm, image("pictures/ja/body-emma.svg", height: 30mm))
  })
}

#let picture(x, size) = image("pictures/ja/" + x + ".svg", width: size)
#let draw-cards(rows, lang) = context grid(columns: (1fr,) * 5, column-gutter: 3mm, ..rows.map(r => block(width: 100%, stroke: (top: 2pt + color.get().at(1)), inset: (top: 3mm), align(center, { picture(r.at(0).s, 19mm); v(3.4mm); big-type(18pt, foreign(lang, r.at(1).b)); v(2.6mm); small(r.at(2).b) }))))
#let draw-recall(rows, lang) = grid(columns: (1fr,) * 5, column-gutter: 5mm, ..rows.map(r => align(center, { if r.at(0).s.starts-with("word-") { picture(r.at(0).s, 21mm) } else { box(height: 11mm, context big-type(if text.lang == "zh" { 16pt } else { 18pt }, foreign(lang, r.at(0).b))) }; for i in range(if r.at(0).s.starts-with("word-") { 2 } else { 1 }) { v(13mm); line(length: 100%, stroke: 0.7pt + quiet) } })))

#let draw-tunes(rows, lang) = context grid(columns: (1fr,) * rows.len(), column-gutter: 6mm, ..rows.map(r => { tune(r.at(2).s, 100%, 31mm, color.get().at(0)); v(4mm); big-type(27pt, fill: color.get().at(1), r.at(0).b); v(2.6mm); small(r.at(1).b) }))

#let draw-stories(rows, lang) = grid(columns: (1fr, 1fr), column-gutter: 7mm, ..rows.map(r => context block(width: 100%, stroke: (top: 2pt + color.get().at(1)), inset: (top: 3mm), { small(r.at(0).b); v(3.4mm); set par(leading: 0.66em); text(size: 14.4pt, r.at(1).b) })))

#let draw-pairs(rows, lang) = context {
  let (f, c, on) = color.get()
  let gap = box(width: 24mm, height: 5mm, stroke: (bottom: 0.7pt + quiet))
  let cut(x) = if x == "?" { gap } else if x.starts-with("mal") { box(fill: f, outset: (y: 0.7mm, x: 0.5mm), text(fill: on, "mal")) + h(0.6mm) + x.slice(3) } else { x }
  grid(columns: (26mm, 26mm, 36mm, 1fr), stroke: (bottom: 0.6pt + line-grey), inset: (y: if rows.len() > 4 and lang == "sjn" { 1.9mm } else { 3.5mm }), align: horizon,
    ..rows.map(r => (text(size: 14pt, weight: 700, r.at(0).b), small(r.at(1).b), text(size: 14pt, weight: 700, if r.at(2).s.contains("*") { r.at(2).b } else { cut(r.at(2).s) }), small(r.at(3).b))).flatten())
}

#let draw-week(rows, lang) = context {
  let c = color.get()
  let days = rows.at(0); let name = rows.at(1).at(0).b
  for xs in (days, days.rev()) {
    let many = xs.len() > 7           // then the line for the seconds stands below the words
    let cells = xs.map(d => block(width: 100%, height: if many { 13mm } else { 18mm }, fill: pale(c.at(0), 13%), align(center + horizon, text(size: if many { 10pt } else { 13pt }, weight: 700, fill: c.at(1), d.b))))
    let time = grid(columns: (1fr, auto), column-gutter: 1.6mm, align: bottom, line(length: 100%, stroke: 0.7pt + quiet), small(name))
    if many { grid(columns: (1fr,) * xs.len(), column-gutter: 1.2mm, ..cells); v(5mm); align(right, box(width: 30mm, time)) } else { grid(columns: (1fr,) * xs.len() + (26mm,), column-gutter: 1.6mm, align: horizon, ..cells, time) }
    v(4mm)
  }
}

// The same dialogue four times: a number, a sign and what to do.
#let draw-passes(rows, lang) = context {
  let (f, c, on) = color.get()
  grid(columns: (1fr,) * rows.len(), column-gutter: 4mm, ..rows.enumerate().map(((i, r)) => block(width: 100%, stroke: (top: 2pt + f), inset: (top: 3.4mm), {
    grid(columns: (auto, 1fr), big-type(24pt, fill: c, str(i + 1)), align(right, stack(dir: ltr, spacing: 1mm, ..r.at(0).s.split(" ").map(x => icon(x, c, size: 10mm)))))
    v(4mm); set par(leading: 0.3em); big-type(13pt, r.at(1).b); v(2.4mm); set par(leading: 0.55em); text(size: 11pt, r.at(2).b)
  })))
}

// The letters of Hangul, and the block that they make: | sign | sound | sign | sound | block | sound. A question mark is an empty square. A row of three, | ? | ? | meaning, is a word of two blocks to write.
#let draw-blocks(rows, lang) = context {
  let (f, c, on) = color.get()
  let square(x, strong) = box(width: 14mm, height: 14mm, fill: if strong { f } else { pale(f, 24%) }, if x.s != "?" { align(center + horizon, text(size: 26pt, fill: if strong { on } else { ink }, foreign("ko", x.b))) })
  let part(a, b, strong) = align(center, { square(a, strong); v(1.4mm); small(if b.s == "?" { box(width: 14mm, height: 3mm, stroke: (bottom: 0.7pt + quiet)) } else { b.b }) })
  let sign(x) = pad(top: 4mm, big-type(17pt, fill: quiet, x))
  let empty = box(width: 14mm, height: 14mm, fill: pale(f, 24%))
  grid(columns: (1fr, 1fr), row-gutter: 4mm, ..rows.map(r => if r.len() == 3 {
    grid(columns: (14mm, 14mm), column-gutter: 1mm, empty, empty); v(1.4mm); small(r.at(2).b)
  } else {
    grid(columns: (14mm, 7mm, 14mm, 7mm, 14mm), align: center + top, part(r.at(0), r.at(1), false), sign("+"), part(r.at(2), r.at(3), false), sign("="), part(r.at(4), r.at(5), r.at(4).s != "?"))
  }))
}

// The idea of forgetting: | word for today | first review | second review | the end | with reviews | without. The curve has no data, and the text says so.
#let draw-curve(rows, lang) = context {
  let (f, c, on) = color.get()
  let names = rows.at(0).map(x => x.b)
  let w = TEXT; let h = 44mm
  v(3mm)
  let at = (0.0, 0.17, 0.52, 1.0)                     // today, two reviews, the end of the picture
  let fall(from, to, slow) = range(0, 25).map(i => { let x = from + (to - from) * i / 24; (x * w, h - h * 0.94 * calc.exp(-(x - from) * slow)) })
  let path(points, paint, dash: "solid", thick: 3pt) = { let (first, ..rest) = points; place(top + left, curve(stroke: (paint: paint, thickness: thick, dash: dash, cap: "round", join: "round"), curve.move(first), ..rest.map(p => curve.line(p)))) }
  block(width: w, height: h + 12mm, {
    path(fall(0, 1, 5.2), quiet, dash: "dashed", thick: 1.6pt)
    let slow = (5.2, 1.7, 0.5)
    for i in range(3) { path(fall(at.at(i), at.at(i + 1), slow.at(i)), f) }
    for i in (1, 2) {
      let low = h * 0.94 * calc.exp(-(at.at(i) - at.at(i - 1)) * slow.at(i - 1))
      place(top + left, dx: at.at(i) * w, line(start: (0mm, h - low), end: (0mm, h * 0.06), stroke: (paint: f, thickness: 1.6pt, dash: "dotted")))
      place(top + left, dx: at.at(i) * w - 4.5mm, dy: h * 0.06 - 4.5mm, circle(radius: 4.5mm, fill: f, inset: 0mm, align(center + horizon, icon("arrows-clockwise", on, size: 6mm))))
    }
    place(top + left, dy: h, line(length: w, stroke: 1.2pt + ink))
    for i in range(3) { place(top + left, dx: if i == 0 { 0mm } else { at.at(i) * w - 14mm }, dy: h + 2.6mm, box(width: 28mm, align(if i == 0 { left } else { center }, text(size: 10.4pt, weight: 600, names.at(i))))) }
    place(top + right, dy: h + 2.6mm, text(size: 10.4pt, weight: 600, names.at(3)))
    place(top + right, dy: 3mm, text(size: 11pt, weight: 700, fill: c, names.at(4)))
    place(bottom + right, dy: -15mm, text(size: 11pt, weight: 600, fill: quiet, names.at(5)))
  })
}

// Minutes as pieces of a round clock: | kind | minutes | what to do
#let draw-clock(rows, lang) = {
  let total = rows.map(r => float(r.at(1).s)).sum(); let r0 = 34mm; let at = 0.0
  let point(share, r) = (r0 + r * calc.sin(share * 360deg), r0 - r * calc.cos(share * 360deg))
  grid(columns: (2 * r0, 1fr), column-gutter: 9mm, align: horizon,
    box(width: 2 * r0, height: 2 * r0, {
      for r in rows {
        let k = kinds.at(r.at(0).s); let share = float(r.at(1).s) / total
        place(top + left, polygon(fill: k.at(0), stroke: 1.6pt + white, (r0, r0), ..range(0, 41).map(i => point(at + share * i / 40, r0))))
        let (x, y) = point(at + share / 2, r0 * 0.68)
        place(top + left, dx: x - 6mm, dy: y - 5mm, box(width: 12mm, height: 10mm, align(center + horizon, big-type(21pt, fill: k.at(2), r.at(1).s))))
        at += share
      }
    }),
    grid(columns: (9mm, 1fr), column-gutter: 3mm, row-gutter: 5mm, align: horizon, ..rows.map(r => { let k = kinds.at(r.at(0).s); (tile(9mm, k.at(0), k.at(2), k.at(3)), r.at(2).b) }).flatten()))
}

// Hours of class as roads: | languages | from | to | the word for hours. A number can have a point or a comma: 1.100
#let hours(x) = float(x.s.replace(regex("[.,]"), ""))
#let draw-scale(rows, lang) = context {
  let (f, c, on) = color.get(); let most = calc.max(..rows.map(r => hours(r.at(2))))
  let long(x) = 112mm * hours(x) / most
  for r in rows {
    grid(columns: (57mm, 1fr), align: horizon, { set par(leading: 0.42em); text(weight: 700, r.at(0).b) }, {
      grid(columns: (auto, auto), column-gutter: 0mm, align: horizon, box(width: long(r.at(2)), height: 12mm, { place(left + horizon, rect(width: long(r.at(2)), height: 5mm, fill: pale(f, 40%))); place(left + horizon, rect(width: long(r.at(1)), height: 5mm, fill: f)); place(left + horizon, dy: -6mm, box(width: 70mm, big-type(13pt, fill: c, (if r.at(1).s == r.at(2).s { r.at(1).s } else { r.at(1).s + " – " + r.at(2).s }) + " " + r.at(3).s))) }))
    })
    v(2.6mm)
  }
}

#let draw-myths(rows, lang) = for (i, r) in rows.enumerate() {
  block(width: 100%, stroke: (top: 0.6pt + line-grey), inset: (y: 4mm), grid(columns: (43mm, 1fr), column-gutter: 7mm, { set par(leading: 0.6em); text(font: hand, size: 13pt, fill: pen, r.at(0).b) }, text(size: 12pt, r.at(1).b)))
}

// People with their age, and a line to write on: | picture | name | age
#let draw-faces(rows, lang) = grid(columns: (1fr,) * rows.len(), column-gutter: 5mm, ..rows.map(r => align(center, { box(height: 25mm, clip: true, image("pictures/" + r.at(0).s + ".svg", height: 25mm, fit: "contain")); v(2mm); text(weight: 700, r.at(1).b); v(1.6mm); small(r.at(2).b); v(6mm); line(length: 100%, stroke: 0.7pt + quiet) })))

// A sentence of Japanese with a colour for each of its three scripts, then words to sort: | sign, sign, ... | ; | name of a script | what it is for | ; | word | word
#let script-of(x) = if x.match(regex("[\u{3041}-\u{309f}]")) != none { 0 } else if x.match(regex("[\u{30a0}-\u{30ff}]")) != none { 1 } else { 2 }
#let draw-scripts(rows, lang) = context {
  let hue = (rgb("#1769D2"), rgb("#E5482D"), rgb("#1d1d1f"))
  grid(columns: rows.at(0).at(0).s.clusters().len() * (auto,), column-gutter: 1.2mm, ..rows.at(0).at(0).s.clusters().map(x => if x == "。" { pad(left: -2mm, text(size: 27pt, foreign("ja", x))) } else { let h = hue.at(script-of(x)); block(stroke: (bottom: 2.4pt + h), inset: (bottom: 2.4mm), text(size: 27pt, fill: h, foreign("ja", x))) }))
  v(4mm)
  grid(columns: (1fr,) * 3, column-gutter: 5mm, ..rows.slice(1, 4).enumerate().map(((i, r)) => { text(weight: 700, fill: hue.at(i), r.at(0).b); v(1.8mm); set par(leading: 0.5em); text(size: 10.4pt, r.at(1).b) }))
  v(6mm)
  grid(columns: (1fr,) * rows.at(4).len(), column-gutter: 2mm, ..rows.at(4).map(x => align(center, { text(size: 13pt, foreign("ja", x.b)); v(6mm); line(length: 90%, stroke: 0.7pt + quiet) })))
}

// Words as the waggons of a train: | word = meaning | word = meaning | ... In German the last waggon has the dark colour, because it says what the thing is, and in Japanese, because it is the verb. A cell with > gives the meaning of the row, and without it there is a line to write on.
#let draw-trains(rows, lang) = context {
  let (f, c, on) = color.get()
  for whole in rows {
    let r = whole.filter(x => not x.s.starts-with("> "))
    let told = whole.filter(x => x.s.starts-with("> "))
    grid(columns: (auto,) * r.len() + (1fr,), column-gutter: 0.8mm, align: horizon, ..r.enumerate().map(((i, x)) => { let last = i == r.len() - 1 and lang in ("de", "ja"); let (a, b) = x.s.split(" = ")
      block(fill: if last { f } else { pale(f, 24%) }, inset: (x: 3.4mm, y: 2.2mm), { text(size: 14pt, weight: 700, fill: if last { on } else { ink }, foreign(lang, a)); v(1.4mm); text(size: 9.4pt, fill: if last { on } else { quiet }, b) }) }),
      if told != () { pad(left: 4mm, text(size: 11pt, told.at(0).s.slice(2))) } else { pad(left: 4mm, top: 5mm, line(length: 100%, stroke: 0.7pt + quiet)) })
    v(2.6mm)
  }
}

// The first ten sentences: | sentence | meaning | reading. Khmer signs hang far below the line, so they get more room.
#let draw-sentences(rows, lang) = context {
  let c = color.get().at(1); let half = calc.ceil(rows.len() / 2)
  let cell(r) = block(width: 100%, stroke: (bottom: 0.6pt + line-grey), inset: (y: 1.5mm), breakable: false, { set par(leading: 0.42em); text(size: if lang == "km" { 12.4pt } else { 13.4pt }, weight: 700, fill: c, foreign(lang, r.at(0).b)); v(if lang == "km" { 2.7mm } else { 1.7mm }); if r.len() > 2 { small(emph(r.at(2).b) + h(1.6mm)) }; text(size: 9.8pt, r.at(1).b) })
  grid(columns: (1fr, 1fr), column-gutter: 7mm, ..range(half).map(i => (cell(rows.at(i)), if i + half < rows.len() { cell(rows.at(i + half)) })).flatten())
}
// Lines of a plan: | day | what to do
#let draw-days(rows, lang) = context grid(columns: (if text.lang == "vi" { 19.5mm } else if text.lang == "zh" { 21.5mm } else { 17mm }, 1fr), row-gutter: 2.4mm, ..rows.map(r => (text(weight: 700, fill: color.get().at(1), r.at(0).b), r.at(1).b)).flatten())

// Big signs or words with small lines below each: | sign | line | line. A question mark in the place of a line is an empty line.
#let draw-letters(rows, lang) = context {
  let size = if calc.max(..rows.map(r => r.at(0).s.clusters().len())) > 5 { 18pt } else if lang == "km" { 22pt } else { 25pt }
  grid(columns: (1fr,) * ("6": 3, "8": 4).at(str(rows.len()), default: calc.min(5, rows.len())), column-gutter: 4mm, row-gutter: 5mm, ..rows.map(r => block(width: 100%, stroke: (top: 2pt + color.get().at(0)), inset: (top: 3mm), align(center, { text(size: size, weight: 600, foreign(lang, r.at(0).b)); for (i, x) in r.slice(1).enumerate() { v(if lang == "km" and i == 0 { 3.8mm } else { 2.6mm }); if x.s == "?" { v(4mm); line(length: 80%, stroke: 0.7pt + quiet) } else { small(x.b) } } }))))
}

// Words with their ending in colour, two beside each other: | stem | ending | meaning | ?
#let draw-tails(rows, lang) = context {
  let (f, c, on) = color.get()
  grid(columns: (1fr, 1fr), column-gutter: 7mm, row-gutter: 3.4mm, ..rows.map(r => grid(columns: (auto, 1fr), column-gutter: 3.4mm, align: bottom,
    { text(size: 17pt, weight: 700, foreign(lang, r.at(0).s)); h(0.6mm); box(fill: f, outset: (y: 1.1mm), inset: (x: 0.8mm), text(size: 17pt, weight: 700, fill: on, foreign(lang, r.at(1).s))) },
    if r.last().s == "?" { stack(spacing: 1.2mm, if r.len() > 3 { small(r.at(2).b) + v(3.6mm) }, line(length: 100%, stroke: 0.7pt + quiet)) } else { small(r.at(2).b) })))
}

// A meaning and two signs, and the reader circles one: | meaning | sign | sign
#let draw-choose(rows, lang) = context grid(columns: (1fr,) * rows.len(), column-gutter: 5mm, ..rows.map(r => block(width: 100%, stroke: (top: 2pt + color.get().at(0)), inset: (top: 3mm), align(center, { text(weight: 700, r.at(0).b); v(3.4mm); grid(columns: (1fr, 1fr), ..r.slice(1).map(x => text(size: 34pt, foreign(lang, x.b)))) }))))

// Pairs that sound almost the same: | word | word, or | word = meaning | word = meaning
#let draw-twins(rows, lang) = context for r in rows {
  block(width: 100%, stroke: (bottom: 0.6pt + line-grey), inset: (y: if r.at(0).s.contains(" = ") { 2.6mm } else { 4mm }), grid(columns: (1fr, 1fr), column-gutter: 6mm, ..r.map(x => { let (a, ..b) = x.s.split(" = "); big-type(21pt, fill: color.get().at(1), if b == () { x.b } else { a }); if b != () { h(3mm); small(b.at(0)) } })))
}

// Thirty days to mark: | day | step | what to do
#let draw-grid(rows, lang) = grid(columns: (1fr,) * 5, column-gutter: 4mm, row-gutter: 0mm, ..rows.enumerate().map(((i, r)) => { let k = kinds.at(r.at(0).s)
  block(width: 100%, height: 34.5mm, stroke: (top: 2pt + k.at(0)), inset: (top: 2.6mm), { grid(columns: (1fr, 6.4mm), align: top, big-type(19pt, fill: k.at(1), str(i + 1)), box(width: 6.4mm, height: 6.4mm, stroke: 0.7pt + quiet)); v(2mm); set par(leading: 0.5em); text(size: 11pt, r.at(1).b) }) }))

// Empty lines to write on: the first row is the head of the table, the second one is an example.
#let draw-lines(rows, lang) = {
  let wide = (1fr, 48mm, 34mm)
  grid(columns: wide, column-gutter: 6mm, ..rows.at(0).map(x => text(weight: 700, x.b)))
  v(2mm)
  for i in range(17) { block(width: 100%, height: 11.8mm, stroke: (top: if i == 0 { 1.2pt + ink } else { 0.6pt + line-grey }), inset: (top: 3.6mm), if i < rows.len() - 1 { grid(columns: wide, column-gutter: 6mm, ..rows.at(i + 1).map(x => text(font: hand, size: 12pt, fill: pen, x.b))) }) }
}

// The six levels: | level | the sentence
#let draw-stand(rows, lang) = context for (i, r) in rows.enumerate() {
  let (f, c, on) = color.get()
  block(width: 100%, stroke: (top: 0.6pt + line-grey), inset: (y: 5.6mm), grid(columns: (RAIL, 1fr, 8mm), column-gutter: GAP, align: horizon, box(width: RAIL * (0.42 + 0.116 * i), height: 13mm, fill: f, align(center + horizon, big-type(17pt, fill: on, r.at(0).s))), r.at(1).b, box(width: 6.4mm, height: 6.4mm, stroke: 0.7pt + quiet)))
}

// What you do tonight, as five tiles: | kind | a word in a foreign language | what you do
#let draw-deeds(rows, lang) = grid(columns: (1fr,) * rows.len(), column-gutter: 3mm, ..rows.map(r => { let k = kinds.at(r.at(0).s)
  block(width: 100%, height: 27mm, fill: k.at(0), align(center + horizon, big-type(25pt, fill: k.at(2), foreign("ko", r.at(1).b))))
  v(3mm); set par(leading: 0.55em); text(font: hand, size: 11pt, r.at(2).b) }))

#let contents(parts) = {
  set text(size: 11.4pt)
  let list(parts) = for (i, (name, pages)) in parts.enumerate() {
    if i > 0 { v(4.6mm) }
    block(above: 0pt, below: 2mm, text(weight: 700, name))
    for (id, title, kind) in pages { let k = kinds.at(kind)
      block(spacing: 0pt, below: 1.3mm, link(label("page-" + id), grid(columns: (5mm, 1fr, auto), column-gutter: 2.4mm, align: horizon, tile(4.6mm, k.at(0), k.at(2), k.at(3)), title, context text(weight: 600, str(counter(page).at(label("page-" + id)).first()))))) }
  }
  grid(columns: (1fr, 1fr), column-gutter: 10mm, list(parts.slice(0, 1)), list(parts.slice(1)))
}
#let page-of(id) = context { let xs = query(label("page-" + id)); link(label("page-" + id), str(if xs == () { 0 } else { counter(page).at(xs.first().location()).first() })) }

#let page-of-key(id) = context { let xs = query(label("key-" + id)); if xs != () { str(counter(page).at(xs.first().location()).first()) } }
#let tight(f) = (rows, lang) => { set par(spacing: 0pt); set block(spacing: 0pt); f(rows, lang) }
#let drawings = (twins: tight(draw-twins), deeds: tight(draw-deeds), layers: tight(draw-layers), stairs: tight(draw-stairs), cards: tight(draw-cards), recall: tight(draw-recall), tunes: tight(draw-tunes), stories: tight(draw-stories), pairs: tight(draw-pairs), week: tight(draw-week), passes: tight(draw-passes), blocks: tight(draw-blocks), curve: tight(draw-curve), clock: tight(draw-clock), scale: tight(draw-scale), myths: tight(draw-myths), faces: tight(draw-faces), scripts: tight(draw-scripts), trains: tight(draw-trains), sentences: tight(draw-sentences), days: tight(draw-days), letters: tight(draw-letters), tails: tight(draw-tails), choose: tight(draw-choose), grid: tight(draw-grid), lines: tight(draw-lines), stand: tight(draw-stand))
#let full = ("layers", "stairs", "scale", "grid", "lines", "stand", "answers", "sources", "contents", "deeds")      // these take the full width of the page

#let paint-kind(kind, hue) = { let k = kinds.at(kind); color.update(if hue != none { (hue, hue, white) } else { (k.at(0), k.at(1), k.at(2)) }) }
#let signs(rows) = grid(columns: (9mm, 1fr), row-gutter: 3mm, ..rows.map(r => (align(right + top, pad(right: 3mm, text(size: 15pt, r.at(0)))), r.at(1))).flatten())
#let to-key(id, name) = small(link(label("key-" + id), name))

// ---- The end of the book

// Two columns of the same height for pieces of text.
#let halved(gutter, gap, xs) = layout(size => {
  let w = (size.width - gutter) / 2
  let high = xs.map(x => measure(block(width: w, x)).height + gap)
  let all = high.sum(default: 0pt); let n = 0; let sum = 0pt
  while n < xs.len() and sum + high.at(n) / 2 < all / 2 { sum += high.at(n); n += 1 }
  let pile(ys) = for y in ys { block(spacing: 0pt, below: gap, breakable: false, y) }
  grid(columns: (1fr, 1fr), column-gutter: gutter, pile(xs.slice(0, n)), pile(xs.slice(n)))
})
#let answers(rows) = { set text(size: 11.4pt); halved(9mm, 4.6mm, rows.map(((id, title, xs)) => [#block(spacing: 0pt, below: 1.8mm, { set par(leading: 0.3em); link(label("page-" + id), big-type(12.4pt, title)) }) #label("key-" + id) #flowing(xs)])) }
#let sources(rows) = { set text(size: 8.8pt); set par(leading: 0.5em); halved(8mm, 2.2mm, rows.map(((n, what, name, url)) => [#block(spacing: 0pt, grid(columns: (6mm, 1fr), text(weight: 700, fill: quiet, n), { what; [ ]; link(url, text(fill: quiet, name)) })) #label("source-" + n)])) }
