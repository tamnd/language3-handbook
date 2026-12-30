// How to write a sign, stroke by stroke. This file needs no other file: the caller gives the colours and the fonts.
//
// The data of a sign come from press/strokes.py: (name, kind, strokes: ((shape, line, arrow, number), ...)) in a square of 1000 units.
// sign(data)      the finished sign with a number at the start of each stroke
// steps(data)     one small square for each stroke
// trace(data)     practice squares: some with a pale sign, then empty ones
// strokes(items)  the whole block

#let guide = rgb("#d3cfc7")
#let frame = rgb("#c2beb5")
#let done = rgb("#a9a7a2")
#let pale = rgb("#d9d6cf")
#let ink = rgb("#161616")

#let tag(n, ..a) = {
  "<" + n
  for (k, v) in a.named() { " " + k + "=\"" + str(v) + "\"" }
  "/>"
}
#let svg(body, box: "0 0 1000 1000") = bytes("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"" + box + "\">" + body + "</svg>")
#let shape(s, color) = tag("path", d: s.shape, fill: color.to-hex())

// The quiet lines: a star for Chinese, a cross for Japanese, the two lines of the small letters for Tengwar. `mm` is the size of the square, so that the lines are the same in each size.
#let guides(kind, mm, base: 665, mean: 321) = {
  let u = 1000 / mm       // one millimetre
  let line(d, color, w, ..a) = tag("path", d: d, stroke: color.to-hex(), stroke-width: w * u, fill: "none", ..a)
  let dash = ("stroke-dasharray": str(0.7 * u) + " " + str(0.6 * u))
  if kind == "tengwar" {
    line("M0 " + str(base) + "H1000M0 " + str(mean) + "H1000", guide, 0.18)
  } else {
    if kind == "zh" { line("M0 0L1000 1000M1000 0L0 1000", guide, 0.12, ..dash) }
    line("M500 0V1000M0 500H1000", guide, 0.14, ..dash)
    let e = 0.1 * u
    line("M" + str(e) + " " + str(e) + "H" + str(1000 - e) + "V" + str(1000 - e) + "H" + str(e) + "Z", frame, 0.2)
  }
}

#let arrow(points, color, mm) = {
  if points.len() < 2 { return "" }
  let u = 1000 / mm
  let (x, y) = points.last()
  let from = points.rev().find(p => calc.abs(p.at(0) - x) + calc.abs(p.at(1) - y) > 0.55 * u)
  if from == none { from = points.first() }
  let (dx, dy) = (x - from.at(0), y - from.at(1))
  let d = calc.max(calc.sqrt(dx * dx + dy * dy), 1)
  let (a, b) = (dx / d * u, dy / d * u)
  let at(f, g) = str(calc.round(x + a * f - b * g)) + " " + str(calc.round(y + b * f + a * g))
  tag("polyline", points: points.map(p => str(p.at(0)) + "," + str(p.at(1))).join(" "), stroke: color.to-hex(), stroke-width: 0.22 * u, fill: "none", stroke-linejoin: "round")
  tag("path", d: "M" + at(0.55, 0) + "L" + at(-0.5, 0.48) + "L" + at(-0.5, -0.48) + "Z", fill: color.to-hex())
}

#let square(data, size, body, alt: none) = image(svg(guides(data.kind, size / 1mm) + body), format: "svg", width: size, height: size, alt: if alt == none { data.name } else { alt })

// A vowel mark that stands alone has a pale letter below it, which is not a part of the strokes.
#let under(data) = data.at("under", default: ()).map(s => shape(s, pale)).join("", default: "")

/// The finished sign, large, with small numbers in the colour at the start of each stroke.
#let sign(data, size: 26mm, color: rgb("#D22F78"), dark: ink, font: ("Commissioner",)) = {
  let n = data.strokes.len()
  let em = if n > 12 { 0.068 } else if n > 7 { 0.076 } else { 0.084 }
  em = calc.max(em * size / 1pt, 4.6) * 1pt
  box(width: size, height: size, {
    place(square(data, size, under(data) + data.strokes.map(s => shape(s, dark)).join()))
    for (i, s) in data.strokes.enumerate() {
      let (x, y) = s.number
      let t(..a) = text(font: font, size: em, weight: 700, fill: color, top-edge: "cap-height", bottom-edge: "baseline", lang: "en", ..a, str(i + 1))
      place(dx: x / 1000 * size - 5mm, dy: y / 1000 * size - 5mm, box(width: 10mm, height: 10mm, {
        place(center + horizon, t(stroke: 1.5pt + white))     // a white edge, for a number that must stand on a stroke
        place(center + horizon, t())
      }))
    }
  })
}

/// The sign after the stroke n. The new stroke has the colour and an arrow.
#let step(data, n, size, color) = square(data, size, alt: data.name + " " + str(n), {
  under(data)
  for s in data.strokes.slice(0, n - 1) { shape(s, done) }
  shape(data.strokes.at(n - 1), color)
  arrow(data.strokes.at(n - 1).arrow, color, size / 1mm)
})

/// One small square for each stroke. Without `columns` a row is as long as the space permits.
#let steps(data, size: 10mm, color: rgb("#D22F78"), columns: auto, gutter: 0.6mm) = {
  let cells = range(1, data.strokes.len() + 1).map(n => step(data, n, size, color))
  if columns == auto {
    layout(space => grid(columns: (size,) * calc.max(1, calc.min(cells.len(), int((space.width + gutter + 0.01mm) / (size + gutter)))), gutter: gutter, ..cells))
  } else { grid(columns: (size,) * columns, gutter: gutter, ..cells) }
}

// Tengwar letters stand on a line, so their practice row is one long pair of lines.
#let strip(signs, width, size, count, times, color) = {
  let k = 1000 / (size / 1mm)
  let long = width / 1mm * k
  let gap = 150
  let one = signs.map(d => d.width).sum() + gap
  let total = if count == auto { calc.max(1, calc.floor((long - 60) / one)) } else { count }
  let body = ""
  let x = 60
  for i in range(calc.min(times, total)) {
    for d in signs {
      body += "<g transform=\"translate(" + str(calc.round(x - d.left)) + ",0)\">" + under(d) + d.strokes.map(s => shape(s, color)).join() + "</g>"
      x += d.width
    }
    x += gap
  }
  let d = signs.first()
  let lines = tag("path", d: "M0 " + str(d.base) + "H" + str(long) + "M0 " + str(d.mean) + "H" + str(long), stroke: frame.to-hex(), stroke-width: 0.18 * k, fill: "none")
  image(svg(lines + body, box: "0 0 " + str(long) + " 1000"), format: "svg", width: width, height: size, alt: signs.map(d => d.name).join(" "))
}

/// A word in tengwar, with no guide lines. `size` is the height of the square of one letter.
#let written(signs, size: 16mm, color: ink) = {
  let body = ""
  let x = 40
  for d in signs {
    body += "<g transform=\"translate(" + str(x - d.left) + ",0)\">" + d.strokes.map(s => shape(s, color)).join() + "</g>"
    x += d.width
  }
  image(svg(body, box: "0 0 " + str(x) + " 1000"), format: "svg", width: x / 1000 * size, height: size, alt: signs.map(d => d.name).join(" "))
}

/// Practice squares. `data` is a sign or a list of signs (a word). The first squares have a pale sign, `pales` times, and the others only the guide lines.
#let trace(data, size: 13mm, count: 6, pales: 2, color: pale, width: 100%) = {
  let signs = if type(data) == array { data } else { (data,) }
  if signs.first().kind == "tengwar" {
    return layout(space => strip(signs, if type(width) == ratio { space.width * width } else { width }, size, auto, pales, color))
  }
  grid(columns: (size,) * count, ..range(count).map(i => {
    let d = signs.at(calc.rem(i, signs.len()))
    square(d, size, alt: if i < pales * signs.len() { d.name } else { "" }, if i < pales * signs.len() { d.strokes.map(s => shape(s, color)).join() } else { "" })
  }))
}

// The steps and their small squares: (squares in a row, size of a square). The last row of a long sign is not short.
#let plan(n, room, size, gutter) = {
  let most = int(calc.floor((room + gutter) / (size + gutter)))
  let row = if n > most and n <= most + 2 and most >= 7 { n } else { calc.min(n, most) }
  (row, calc.min(size, (room - gutter * (row - 1)) / row))
}

/// The parts of the block, one for the title and the first sign, and one for each other sign and each word. A part does not break over a page.
/// An item is (data, name, sound, meaning, help), and a word is (text, reading, meaning, data: (sign, ...)).
/// fonts: `sans` for the text, `title` for the title, and `sign` for the words in large letters.
/// color: a colour, or auto for the state "accent" of the book.
#let stroke-parts(items: (), words: (), title: none, color: auto, fonts: (:), pales: 2) = {
  let sans = fonts.at("sans", default: ("Source Sans 3",))
  let heads = fonts.at("title", default: sans)
  let own = fonts.at("sign", default: sans)
  let gutter = 0.6mm
  let part(body) = block(width: 100%, breakable: false, spacing: 0pt, {
    set par(justify: false, leading: 0.45em, spacing: 0.6em, first-line-indent: 0pt)
    set text(font: sans)
    context {
      let color = if color == auto { state("accent", rgb("#C42169")).get() } else { color }
      layout(space => body(color, space.width, space.width > 120mm))
    }
  })
  let rows = ()
  for it in items {
    let d = it.data
    let n = d.strokes.len()
    rows.push((color, width, wide) => {
      let model = if wide { 31mm } else { 25mm }
      let gap = if wide { 5mm } else { 4mm }
      let right = width - model - gap
      let beside = wide or n <= 5       // the steps stand at the right of the model when there is space
      let (row, small) = plan(n, if beside { right } else { width }, if wide { 11mm } else if beside { 9.8mm } else { 10.3mm }, gutter)
      let about = {
        set par(leading: 0.4em)
        let name = it.at("name", default: [])       // the name of a tengwar letter
        text(size: if wide { 17pt } else { 15pt }, weight: 700, fill: color, if name != [] { name } else { it.sound })
        if name != [] { h(2.4mm, weak: true); text(size: if wide { 13pt } else { 11.5pt }, weight: 700, it.sound) }
        if it.meaning != [] { h(2.4mm, weak: true); text(size: if wide { 11pt } else { 10pt }, weight: 600, it.meaning) }
        if it.help != [] { block(above: if wide { 2mm } else { 1.8mm }, below: 0mm, text(size: if wide { 9.4pt } else { 8.6pt }, fill: rgb("#55575c"), it.help)) }
      }
      let line = steps(d, size: small, color: color, columns: row, gutter: gutter)
      grid(columns: (model, 1fr), column-gutter: gap,
        sign(d, size: model, color: color, font: sans),
        if beside { grid(rows: (auto, auto), row-gutter: 2.4mm, about, line) } else { about })
      if not beside { block(above: 1.6mm, below: 0mm, line) }
      let count = if wide { 14 } else { 7 }
      block(above: 1.6mm, below: 0mm, trace(d, size: width / count, count: count, pales: pales))
    })
  }
  for w in words {
    let n = w.data.len()
    rows.push((color, width, wide) => {
      let count = if wide { 14 } else { 7 }
      let head = {
        if w.reading != [] { text(size: if wide { 13pt } else { 11pt }, weight: 700, fill: color, w.reading); h(2mm, weak: true) }
        text(size: if wide { 11pt } else { 10pt }, weight: 500, w.meaning)
      }
      let large = if w.data.first().kind == "tengwar" { written(w.data, size: if wide { 21mm } else { 18mm }) } else { text(font: own, size: if wide { 30pt } else { 25pt }, fallback: false, w.text) }
      let cell = calc.min(width / count, width / n)
      let line(pales, data: w.data, count: count) = if w.data.first().kind == "tengwar" { trace(data, size: cell * 1.12, pales: pales) } else { trace(data, size: cell, count: count, pales: pales) }
      let many = calc.floor(width / cell + 0.001)
      if wide and w.data.first().kind != "tengwar" and n <= 5 {
        // The word stands at the left of its squares.
        let k = calc.floor((width - 62mm) / cell / n) * n
        grid(columns: (1fr, cell * k), align: horizon, { large; h(4mm, weak: true); box(head) }, line(1, count: k))
      } else {
        grid(columns: (auto, 1fr), column-gutter: 4mm, align: horizon, large, head)
        block(above: 1.4mm, below: 0mm, line(1, count: if n * 2 <= many { calc.floor(many / n) * n } else { n }))
        if n * 2 > many and w.data.first().kind != "tengwar" { block(above: 1mm, below: 0mm, line(0, count: n)) }
      }
    })
  }
  for (i, r) in rows.enumerate() {
    (part((color, width, wide) => {
      if i == 0 and title not in (none, []) { block(above: 0mm, below: 3mm, text(font: heads, size: 13.5pt, weight: 800, fill: color, hyphenate: false, title)) }
      r(color, width, wide)
    }),)
  }
}

/// The whole block in one piece of text.
#let strokes(gap: 6.5mm, ..args) = stroke-parts(..args).join(v(gap, weak: false))
