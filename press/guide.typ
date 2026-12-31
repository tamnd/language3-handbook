// The design of the book "How to learn a language". The same family as the course books, but a book to read: one idea on a page, a narrow rail at the left for the signs, and a text column that the eye can hold.
#import "book.typ": W, H, ink, quiet, sun, orange, pen, soft, line-grey, icon, pale, big-type, display, hand, sans, tall, crowd, crowd-in, cover, deva, hangul, rb, blank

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
)
#let rows = (
  try: (orange, "hand-pointing"),
  why: (none, "lightbulb-filament"),
  tonight: (pen, "moon-stars"),
)
#let color = state("guide-color", (ink, ink, white))
#let foreign(lang, body) = text(lang: lang, font: if lang == "ja" { ("Source Sans 3", "Klee One") } else { sans }, body)
#let target(lang, body) = context text(weight: 700, fill: color.get().at(1), foreign(lang, body))
#let note(n) = super(typographic: false, size: 0.62em, baseline: -0.5em, context { let sign = text(fill: quiet, weight: 600, [#h(0.1em)#n]); if query(label("source-" + n)) != () { link(label("source-" + n), sign) } else { sign } })
#let our = box(baseline: 12%, h(0.15em) + icon("pencil-line", orange, size: 0.95em))

#let prose(lang, body) = {
  set text(font: sans, size: 12.2pt, lang: lang, fill: ink, number-type: "lining")
  set par(leading: 0.66em, spacing: 1.05em, justify: false)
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
  block(height: H - HEAD - FOOT - 0.2mm, width: 100%, spacing: 0pt, {
    ribbon(k)
    pad(left: RAIL + GAP, block(spacing: 0pt, width: TEXT, {
      v(2mm)
      { set par(leading: 0.22em, spacing: 0pt); [#show heading: it => big-type(33pt, fill: k.at(1), it.body)
        #heading(level: 1, title) #label("page-" + id)] }
      if lead != none { v(5.6mm); set par(leading: 0.5em); text(size: 17pt, weight: 500, lead) } else { v(9mm) }
    }))
    v(8mm)
    body
  })
}

#let flowing(xs) = for (i, x) in xs.enumerate() { if i > 0 { v(5.2mm, weak: false) }; block(spacing: 0pt, width: 100%, x) }

// A row: the sign and its name in the rail, the text beside it.
#let row(kind, name, title, ..xs) = context {
  let (c, sign) = rows.at(kind); let on = white
  if c == none { (c, _, on) = color.get() }
  let shade = if kind == "why" { color.get().at(1) } else { c }
  let night = kind == "tonight"
  if night { v(0.01fr) }
  block(spacing: 0pt, width: 100%, stroke: (top: 0.6pt + line-grey), inset: (top: 4.6mm), grid(columns: (RAIL, TEXT), column-gutter: GAP,
    grid(columns: (8.4mm, 1fr), column-gutter: 2.6mm, align: horizon, tile(8.4mm, c, on, sign), { set par(leading: 0.3em); big-type(12.4pt, fill: shade, name) }),
    {
      if title != [] { block(spacing: 0pt, below: 4.8mm, above: 1.2mm, { set par(leading: 0.3em); big-type(18.5pt, fill: shade, title) }) }
      if night { set text(font: hand, size: 12pt, fill: pen); set par(leading: 0.75em); v(1.1mm); flowing(xs.pos()) } else { flowing(xs.pos()) }
    }))
  if not night { v(7mm); v(1fr) }
}
#let plain-row(..xs) = { pad(left: RAIL + GAP, flowing(xs.pos())); v(7mm); v(0.6fr) }
#let full-row(x) = { block(spacing: 0pt, width: 100%, x); v(8mm) }

// Somebody of our course books says something.
#let says(who, body) = context {
  let fill = pale(color.get().at(0), 11%)
  grid(columns: (24mm, 3mm, auto), align: (bottom + center, horizon, horizon),
    box(width: 24mm, height: 25mm, clip: true, align(center + bottom, image(who, height: 25mm, fit: "contain"))),
    polygon(fill: fill, (3.1mm, 0mm), (3.1mm, 5mm), (0mm, 2.5mm)),
    block(fill: fill, inset: (x: 4mm, y: 3.4mm), { set par(leading: 0.55em); text(font: hand, size: 11.6pt, body) }))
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

#let small(body) = text(size: 9pt, fill: quiet, body)

#let draw-layers(rows, lang) = context {
  let hue = (kinds.notice, kinds.remember, kinds.understand, kinds.use)
  let column = (19.5mm, 19.5mm, 24mm, 17mm, 20mm, 24mm)
  let word = ("Cho", "em", "một", "ly", "cà", "phê")
  block(width: 100%, {
    pad(left: RAIL + GAP, grid(columns: column, ..rows.at(0).at(3).s.split(" ; ").map(x => big-type(27pt, x.split(" : ").at(0).trim()))))
    v(3mm)
    for (i, r) in rows.enumerate() {
      let k = hue.at(i)
      block(spacing: 0pt, width: 100%, stroke: (top: 0.6pt + line-grey), inset: (y: 4.4mm), grid(columns: (RAIL, TEXT), column-gutter: GAP, align: horizon,
        grid(columns: (8.4mm, 1fr), column-gutter: 2.6mm, align: horizon, tile(8.4mm, k.at(0), k.at(2), k.at(3)), big-type(12.4pt, fill: k.at(1), r.at(1).b)),
        {
          if i == 0 { grid(columns: column, ..r.at(3).s.split(" ; ").map(x => tune(x.split(" : ").at(1), 15mm, 9mm, k.at(0)))) }
          if i == 1 {
            let xs = r.at(3).s.split(" ; ")
            grid(columns: column, ..xs.enumerate().map(((j, x)) => grid.cell(colspan: if j == 4 { 2 } else { 1 }, block(width: if j == 4 { 36mm } else { 15mm }, stroke: (top: 2pt + k.at(0)), inset: (top: 1.6mm), text(size: 11pt, weight: 600, fill: k.at(1), x)))))
          }
          if i == 2 {
            grid(columns: (78mm, auto), align: horizon, box(width: 74mm, fill: pale(k.at(0), 13%), inset: (x: 3mm, y: 2.2mm), text(size: 13pt, weight: 600, r.at(3).b)),
              stack(spacing: 1.4mm, ..r.slice(4).map(x => box(fill: k.at(0), inset: (x: 3mm, y: 1.6mm), text(size: 12pt, weight: 700, fill: white, x.s.trim("*"))))))
          }
          if i == 3 {
            grid(columns: (20mm, 1fr, 20mm), column-gutter: 2mm, align: bottom, image("pictures/vi/body-anna.svg", width: 20mm),
              { set align(center); text(size: 12pt, weight: 600, fill: k.at(1), [em #h(1mm) #sym.arrow.r.long #h(1mm) anh]); v(3mm) }, image("pictures/vi/body-minh.svg", width: 20mm))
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
#let draw-cards(rows, lang) = context grid(columns: (1fr,) * 5, column-gutter: 3mm, ..rows.map(r => block(width: 100%, stroke: (top: 2pt + color.get().at(1)), inset: (top: 3mm), align(center, { picture(r.at(0).s, 15mm); v(2.4mm); big-type(16pt, foreign(lang, r.at(1).b)); v(2.6mm); small(r.at(2).b) }))))
#let draw-recall(rows, lang) = grid(columns: (1fr,) * 5, column-gutter: 5mm, ..rows.map(r => align(center, { picture(r.at(0).s, 17mm); v(9mm); line(length: 100%, stroke: 0.7pt + quiet) })))

#let draw-tunes(rows, lang) = context grid(columns: (1fr,) * rows.len(), column-gutter: 6mm, ..rows.map(r => { tune(r.at(2).s, 100%, 17mm, color.get().at(0)); v(3mm); big-type(19pt, fill: color.get().at(1), r.at(0).b); v(2.4mm); small(r.at(1).b) }))

#let draw-stories(rows, lang) = grid(columns: (1fr, 1fr), column-gutter: 7mm, ..rows.map(r => context block(width: 100%, stroke: (top: 2pt + color.get().at(1)), inset: (top: 3mm), { small(r.at(0).b); v(3.4mm); set par(leading: 0.66em); text(size: 11.8pt, r.at(1).b) })))

#let draw-pairs(rows, lang) = context {
  let (f, c, on) = color.get()
  let gap = box(width: 24mm, height: 5mm, stroke: (bottom: 0.7pt + quiet))
  let cut(x) = if x == "?" { gap } else if x.starts-with("mal") { box(fill: f, outset: (y: 0.7mm, x: 0.5mm), text(fill: on, "mal")) + h(0.6mm) + x.slice(3) } else { x }
  grid(columns: (26mm, 26mm, 36mm, 1fr), stroke: (bottom: 0.6pt + line-grey), inset: (y: 2.5mm), align: horizon,
    ..rows.map(r => (text(size: 14pt, weight: 700, r.at(0).b), small(r.at(1).b), text(size: 14pt, weight: 700, cut(r.at(2).s)), small(r.at(3).b))).flatten())
}

#let draw-week(rows, lang) = context {
  let c = color.get()
  let days = rows.at(0); let name = rows.at(1).at(0).b
  for xs in (days, days.rev()) {
    grid(columns: (1fr,) * 7 + (26mm,), column-gutter: 1.6mm, align: horizon, ..xs.map(d => block(width: 100%, height: 9mm, fill: pale(c.at(0), 13%), align(center + horizon, text(weight: 700, fill: c.at(1), d.b)))),
      grid(columns: (1fr, auto), column-gutter: 1.6mm, align: bottom, line(length: 100%, stroke: 0.7pt + quiet), small(name)))
    v(2mm)
  }
}

#let contents(parts) = {
  set text(size: 11.4pt)
  for (i, (name, pages)) in parts.enumerate() {
    if i > 0 { v(3.4mm) }
    block(above: 0pt, below: 2mm, text(weight: 700, name))
    for (id, title, kind) in pages { let k = kinds.at(kind)
      block(spacing: 0pt, below: 1.5mm, link(label("page-" + id), grid(columns: (5mm, 1fr, auto), column-gutter: 2.4mm, align: horizon, tile(4.6mm, k.at(0), k.at(2), k.at(3)), title, context text(weight: 600, str(counter(page).at(label("page-" + id)).first()))))) }
  }
}
#let page-of(id) = context { let xs = query(label("page-" + id)); link(label("page-" + id), str(if xs == () { 0 } else { counter(page).at(xs.first().location()).first() })) }

#let page-of-key(id) = context { let xs = query(label("key-" + id)); if xs != () { str(counter(page).at(xs.first().location()).first()) } }
#let tight(f) = (rows, lang) => { set par(spacing: 0pt); set block(spacing: 0pt); f(rows, lang) }
#let drawings = (layers: tight(draw-layers), stairs: tight(draw-stairs), cards: tight(draw-cards), recall: tight(draw-recall), tunes: tight(draw-tunes), stories: tight(draw-stories), pairs: tight(draw-pairs), week: tight(draw-week))
#let full = ("layers", "stairs", "answers", "sources")      // these take the full width of the page

#let paint-kind(kind, hue) = { let k = kinds.at(kind); color.update(if hue != none { (hue, hue, white) } else { (k.at(0), k.at(1), k.at(2)) }) }
#let signs(rows) = grid(columns: (9mm, 1fr), row-gutter: 3mm, ..rows.map(r => (align(right + top, pad(right: 3mm, text(size: 15pt, r.at(0)))), r.at(1))).flatten())
#let to-key(id, name) = small(link(label("key-" + id), name))

// ---- The end of the book

#let answers(rows) = columns(2, gutter: 9mm, { set text(size: 11.4pt); for (id, title, xs) in rows { block(breakable: false, spacing: 0pt, below: 5mm, { [#block(spacing: 0pt, below: 2.2mm, { set par(leading: 0.3em); link(label("page-" + id), big-type(12.4pt, title)) }) #label("key-" + id)]; flowing(xs) }) } })
#let sources(rows) = columns(2, gutter: 8mm, { set text(size: 8.6pt); set par(leading: 0.5em); for (n, what, name, url) in rows { [#block(breakable: false, spacing: 0pt, below: 2.5mm, grid(columns: (6mm, 1fr), text(weight: 700, fill: quiet, n), { what; [ ]; link(url, text(fill: quiet, name)) })) #label("source-" + n)] } })
