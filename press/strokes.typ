// How to write a sign, stroke by stroke. This file needs no other file: the caller gives the colours and the fonts.
//
// The data of a sign come from press/strokes.py: (name, kind, strokes: ((shape, line, number), ...), box) in a square of 1000 units.
// sign(data)          the finished sign with a number at the start of each stroke
// steps(data)         one small picture for each stroke: the new stroke has the colour
// trace(data)         practice squares: some with a pale sign, then empty ones
// stroke-parts(...)   the block as an array: (body, large) for each sign and for each word
// strokes(...)        the whole block in one piece

#let grey = rgb("#d5dade")      // the lines
#let done = rgb("#77797d")      // a stroke that is there
#let next = rgb("#e4e7ea")      // a stroke that still comes
#let pale = rgb("#d3d7db")      // a sign to trace
#let ink = rgb("#1d1d1f")
#let quiet = rgb("#66686d")
#let PINK = rgb("#C42169")

// A number for SVG. str() gives a real minus sign, which SVG does not read.
#let num(x) = str(x).replace("\u{2212}", "-")

#let tag(n, ..a) = {
  "<" + n
  for (k, v) in a.named() { " " + k + "=\"" + if type(v) in (int, float) { num(v) } else { v } + "\"" }
  "/>"
}
#let shape(s, color) = tag("path", d: s.shape, fill: color.to-hex())

// The part of the square that a picture shows: all of it for a Chinese or Japanese sign, and only the letter for Tengwar. (x, y, width, height)
#let view(data, edge) = {
  if data.kind != "tengwar" { return (0, 0, 1000, 1000) }
  let (x0, y0, x1, y1) = data.box
  (x0 - edge, y0 - edge, x1 - x0 + 2 * edge, y1 - y0 + 2 * edge)
}

// The quiet lines: a star for Chinese, a cross for Japanese, the two lines of the small letters for Tengwar. `u` is one millimetre.
#let guides(data, v, u) = {
  let line(d, w, ..a) = tag("path", d: d, stroke: grey.to-hex(), stroke-width: w * u, fill: "none", ..a)
  let dash = ("stroke-dasharray": num(0.7 * u) + " " + num(0.6 * u))
  if data.kind == "tengwar" {
    let h = num(v.at(0)) + " "
    let r = "H" + num(v.at(0) + v.at(2))
    return line("M" + h + num(data.base) + r + "M" + h + num(data.mean) + r, 0.2)
  }
  if data.kind == "zh" { line("M0 0L1000 1000M1000 0L0 1000", 0.14, ..dash) }
  line("M500 0V1000M0 500H1000", 0.16, ..dash)
  let (a, b) = (num(0.1 * u), num(1000 - 0.1 * u))
  line("M" + a + " " + a + "H" + b + "V" + b + "H" + a + "Z", 0.2)
}

// A picture of a sign that is not larger than (width, height).
#let picture(data, width, height, edge, body, alt: none) = {
  let v = view(data, edge)
  let w = calc.min(width, height * v.at(2) / v.at(3))
  let u = v.at(2) / (w / 1mm)
  image(bytes("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"" + v.map(num).join(" ") + "\">" + guides(data, v, u) + body(u) + "</svg>"), format: "svg", width: w, height: w * v.at(3) / v.at(2), alt: if alt == none { data.name } else { alt })
}

// A vowel mark that stands alone has a pale letter below it, which is not a part of the strokes.
#let under(data) = data.at("under", default: ()).map(s => shape(s, pale)).join("", default: "")

/// The finished sign, large, with a small number at the start of each stroke.
#let sign(data, size: 26mm, color: quiet, dark: ink, font: ("Source Sans 3",)) = {
  let v = view(data, 105)
  let scale = calc.min(size / v.at(2), size / v.at(3))
  let em = calc.max(if data.strokes.len() > 12 { 0.066 } else if data.strokes.len() > 7 { 0.074 } else { 0.082 } * size / 1pt, 5) * 1pt
  box(width: v.at(2) * scale, height: v.at(3) * scale, {
    place(picture(data, size, size, 105, u => under(data) + data.strokes.map(s => shape(s, dark)).join()))
    for (i, s) in data.strokes.enumerate() {
      let (x, y) = s.number
      let t(..a) = text(font: font, size: em, weight: 700, fill: color, top-edge: "cap-height", bottom-edge: "baseline", lang: "en", ..a, str(i + 1))
      place(dx: (x - v.at(0)) * scale - 5mm, dy: (y - v.at(1)) * scale - 5mm, box(width: 10mm, height: 10mm, {
        place(center + horizon, t(stroke: 1.5pt + white))     // a white edge, for a number that must stand on a stroke
        place(center + horizon, t())
      }))
    }
  })
}

// The point of an arrow at the end of a line. The white edge has a longer tip for Tengwar, to hide the thin end of the pen stroke.
#let head(line, size, tip: 0.6) = {
  let (x, y) = line.last()
  let left = size * 0.8
  let back = line.first()
  for i in range(line.len() - 1, 0, step: -1) {
    let (a, b) = (line.at(i - 1), line.at(i))
    let d = calc.max(calc.sqrt(calc.pow(a.at(0) - b.at(0), 2) + calc.pow(a.at(1) - b.at(1), 2)), 1)
    if d >= left { back = (b.at(0) + (a.at(0) - b.at(0)) * left / d, b.at(1) + (a.at(1) - b.at(1)) * left / d); break }
    left -= d
  }
  let (dx, dy) = (x - back.at(0), y - back.at(1))
  let d = calc.max(calc.sqrt(dx * dx + dy * dy), 1)
  let (p, q) = (dx / d * size, dy / d * size)
  let at(f, g) = num(calc.round(x + p * f - q * g)) + " " + num(calc.round(y + q * f + p * g))
  "M" + at(tip, 0) + "L" + at(-0.5, 0.55) + "L" + at(-0.5, -0.55) + "Z"
}

/// The sign at the stroke n: the strokes before it are dark grey and the strokes after it are very pale. The new stroke has the colour, a ring where the pen starts, and the point of an arrow where it ends.
#let step(data, n, width, height, color) = picture(data, width, height, 60, alt: data.name + " " + str(n), u => {
  let new = data.strokes.at(n - 1)
  let long = new.line.windows(2).map(((a, b)) => calc.sqrt(calc.pow(a.at(0) - b.at(0), 2) + calc.pow(a.at(1) - b.at(1), 2))).sum(default: 0)
  let small = calc.clamp(long / u / 2.4, 0.55, 1)      // a short stroke has a small arrow
  under(data)
  for s in data.strokes.slice(n) { shape(s, next) }
  for s in data.strokes.slice(0, n - 1) { shape(s, done) }
  shape(new, color)
  let point = head(new.line, 1.15 * u * small)
  tag("path", d: if data.kind == "tengwar" { head(new.line, 1.15 * u * small, tip: 1.3) } else { point }, fill: "#fff", stroke: "#fff", stroke-width: 0.44 * u, stroke-linejoin: "round")
  tag("path", d: point, fill: color.to-hex())
  tag("circle", cx: new.line.first().at(0), cy: new.line.first().at(1), r: 0.36 * u * small, fill: "#fff", stroke: color.to-hex(), stroke-width: 0.24 * u)
})

/// One small picture for each stroke, not larger than (width, height).
#let steps(data, width: 11mm, height: 11mm, color: PINK, columns: auto, gutter: 0.8mm) = {
  let cells = range(1, data.strokes.len() + 1).map(n => step(data, n, width, height, color))
  if columns == auto { cells.map(box).join(h(gutter, weak: true)) } else { grid(columns: columns, gutter: gutter, ..cells) }
}

// The pictures of some tengwar beside each other: (body, width in units, top, foot).
#let written-body(signs, color, x: 0) = {
  let body = ""
  for d in signs {
    body += "<g transform=\"translate(" + num(x - d.left) + ",0)\">" + under(d) + d.strokes.map(s => shape(s, color)).join("", default: "") + "</g>"
    x += d.width
  }
  (body, x, calc.min(..signs.map(d => d.box.at(1))) - 15, calc.max(..signs.map(d => d.box.at(3))) + 15)
}

/// Words in tengwar, with no guide lines. `size` is the height of the square of a letter.
#let written(signs, size: 16mm, color: ink) = {
  let (body, x, top, foot) = written-body(signs, color, x: 0)
  image(bytes("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 " + num(top) + " " + num(x) + " " + num(foot - top) + "\">" + body + "</svg>"), format: "svg", width: x / 1000 * size, height: (foot - top) / 1000 * size, alt: signs.map(d => d.name).join(" "))
}

// Tengwar letters stand on a line, so their practice row is one long pair of lines.
#let strip(signs, width, size, times, color) = {
  let k = 1000 / (size / 1mm)
  let long = width / 1mm * k
  let (_, one, top, foot) = written-body(signs, color)
  let body = range(calc.clamp(calc.floor((long - 40) / (one + 130)), 1, times)).map(i => written-body(signs, color, x: 40 + i * (one + 130)).at(0)).join()
  let d = signs.first()
  let line(y) = "M0 " + num(y) + "H" + num(long)
  image(bytes("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 " + num(top) + " " + num(long) + " " + num(foot - top) + "\">" + tag("path", d: line(d.base) + line(d.mean), stroke: rgb("#b9c0c6").to-hex(), stroke-width: 0.2 * k, fill: "none") + body + "</svg>"), format: "svg", width: width, height: (foot - top) / k * 1mm, alt: signs.map(d => d.name).join(" "))
}

/// Practice squares. `data` is a sign or a list of signs (a word). The first squares have a pale sign, `pales` times, and the others only the guide lines.
#let trace(data, size: 13mm, count: 6, pales: 2, color: pale, width: 100%) = {
  let signs = if type(data) == array { data } else { (data,) }
  if signs.first().kind == "tengwar" {
    return layout(space => strip(signs, if type(width) == ratio { space.width * width } else { width }, size, pales, color))
  }
  grid(columns: (size,) * count, ..range(count).map(i => {
    let d = signs.at(calc.rem(i, signs.len()))
    let filled = i < pales * signs.len()
    picture(d, size, size, 0, alt: if filled { d.name } else { "" }, u => if filled { d.strokes.map(s => shape(s, color)).join() } else { "" })
  }))
}

// The steps beside the model or below it: (columns, width of a cell). The cells of a letter are as wide as the letter.
#let plan(data, room, high, gutter) = {
  let v = view(data, 60)
  let n = data.strokes.len()
  let w = high * v.at(2) / v.at(3)
  if data.kind == "tengwar" { return (n, calc.min(w, (room - gutter * (n - 1)) / n)) }
  let most = int(calc.floor((room + gutter + 0.01mm) / (high + gutter)))
  (calc.min(n, most), high)
}

/// The parts of the block: (body, large) for each sign and for each word. `body` is low, and `large` is the form for a page with much room. A part does not break over a page.
/// An item is (data, name, sound, meaning, help, more). A word is (kind, text, reading, meaning, data): "word" is a word to trace, and "hand" is a text as a hand writes it.
/// fonts: `sans` for the text, and `hand` for the words.
/// color: a colour, or auto for the state "accent" of the book.
#let stroke-parts(items: (), words: (), color: auto, fonts: (:), pales: 2) = {
  let sans = fonts.at("sans", default: ("Source Sans 3",))
  let hand = fonts.at("hand", default: sans)
  let gutter = 0.8mm
  let part(body) = block(width: 100%, breakable: false, spacing: 0pt, {
    set par(justify: false, leading: 0.42em, spacing: 0.6em, first-line-indent: 0pt)
    set text(font: sans, fill: ink)
    context {
      let color = if color == auto { state("accent", PINK).get() } else { color }
      layout(space => body(color, space.width, space.width > 120mm))
    }
  })
  // The practice line: seven squares in a column of the page, fourteen over both.
  let practice(data, width, wide, n: 1) = {
    let count = if wide { 14 } else { 7 }
    let tengwar = data.first().kind == "tengwar"
    let k = if n <= count { calc.quo(count, n) * n } else { n }
    if tengwar { trace(data, size: 17mm, pales: if n > 1 { 1 } else { pales }) }
    else { trace(data, size: calc.min(width / count, width / n), count: k, pales: if n > 1 { 1 } else { pales }) }
  }
  let has(x) = x != none and x != []
  // The sound, the meaning, the help and an example.
  let about(it, size) = {
    let name = it.at("name", default: [])       // the name of a tengwar letter
    text(size: size, weight: 700, if name != [] { name } else { it.sound })
    if name != [] { h(2mm, weak: true); text(size: size, it.sound) }
    let more = has(it.at("more", default: none))
    let example = text(size: 9.6pt, weight: 600, it.at("more", default: []))
    if it.meaning != [] { h(2mm, weak: true); text(size: 10.5pt, it.meaning) } else if more { h(2.6mm, weak: true); example }      // without a meaning the example takes its place
    if it.help != [] { block(above: 1.8mm, below: 0mm, text(size: 8.8pt, fill: quiet, it.help)) }
    if more and it.meaning != [] { block(above: 1.9mm, below: 0mm, example) }
  }
  for it in items {
    let d = it.data
    let tengwar = d.kind == "tengwar"
    // The low form: beside the sign stand the text, the steps, and practice squares in the same row.
    let low = part((color, width, wide) => {
      let model = 19mm
      let gap = 3.4mm
      let room = width - model - gap
      let most = if wide { 12 } else { 6 }
      let cell = calc.min((room - gutter * (most - 1)) / most, 9.6mm)
      grid(columns: (model, 1fr), column-gutter: gap,
        align(center, sign(d, size: model, font: sans)),
        {
          about(it, 11.5pt)
          block(above: 2.2mm, below: 0mm, if tengwar {
            let (columns, one) = plan(d, room * 0.62, 11mm, gutter)
            grid(columns: (auto, 1fr), column-gutter: 3mm, align: horizon, steps(d, width: one, height: 12mm, color: color, columns: columns, gutter: gutter), trace(d, size: 14mm, pales: 1))
          } else {
            let n = d.strokes.len()
            let free = calc.ceil((n + 2) / most) * most - n
            grid(columns: most, gutter: gutter, ..range(1, n + 1).map(i => step(d, i, cell, cell, color)), ..range(free).map(i => {
              let filled = i < calc.min(pales, free - 1)
              picture(d, cell, cell, 0, alt: if filled { d.name } else { "" }, u => if filled { d.strokes.map(s => shape(s, pale)).join() } else { "" })
            }))
          })
        })
    })
    let large = part((color, width, wide) => {
      let model = if wide { 30mm } else { 26mm }
      let gap = if wide { 5mm } else { 4mm }
      let room = width - model - gap
      let high = if wide { 11.4mm } else { 10.75mm }
      let (columns, cell) = plan(d, room, if tengwar { 15mm } else { high }, gutter)
      let beside = tengwar or d.strokes.len() <= if has(it.at("more", default: none)) { columns } else { 2 * columns }
      grid(columns: (model, 1fr), column-gutter: gap,
        align(center, sign(d, size: model, font: sans)),
        { about(it, 13pt); if beside { block(above: 2.6mm, below: 0mm, steps(d, width: cell, height: 16mm, color: color, columns: columns, gutter: gutter)) } })
      if not beside {
        let (columns, cell) = plan(d, width, if wide { 11.4mm } else { 11.7mm }, gutter)
        block(above: 1.6mm, below: 0mm, steps(d, width: cell, height: cell, color: color, columns: columns, gutter: gutter))
      }
      block(above: 1.8mm, below: 0mm, practice((d,), width, wide))
    })
    ((body: low, large: large),)
  }
  for w in words {
    let row = part((color, width, wide) => {
      let tengwar = w.data.len() > 0 and w.data.first().kind == "tengwar"
      if tengwar { layout(space => { let one = written-body(w.data, ink).at(1); written(w.data, size: calc.min(24mm, space.width / one * 960)) }) }
      else { text(font: hand, size: if w.kind == "hand" { 24pt } else { 30pt }, top-edge: "ascender", bottom-edge: "descender", w.text) }
      block(above: 1.6mm, below: 0mm, {
        if tengwar { text(size: 11pt, weight: 700, w.text); h(2mm, weak: true) }
        if w.reading != [] { text(size: 11pt, weight: 700, w.reading); h(2mm, weak: true) }
        text(size: 10.5pt, w.meaning)
      })
      if w.kind == "word" { block(above: 2.2mm, below: 0mm, practice(w.data, width, wide, n: w.data.len())) }
      else { block(above: 9mm, below: 0mm, line(length: 100%, stroke: 0.5pt + rgb("#b9c0c6"))) }      // a line to copy the text
    })
    ((body: row, large: row),)
  }
}

/// The whole block in one piece of text.
#let strokes(gap: 6.5mm, ..args) = stroke-parts(..args).map(x => x.large).join(v(gap, weak: false))

/// The table of a script on one page: `columns` is a list of groups, and a group is a list of rows of (data, name). An empty cell is `none`.
#let script-chart(columns: (), size: 16mm, gutter: 1.6mm, font: ("Source Sans 3",)) = grid(columns: columns.map(_ => auto), column-gutter: 1fr, ..columns.map(groups => stack(dir: ttb, spacing: 5mm, ..groups.map(rows => grid(columns: (size,) * calc.max(..rows.map(r => r.len())), column-gutter: gutter, row-gutter: gutter,
  ..rows.map(r => r + (none,) * (calc.max(..rows.map(r => r.len())) - r.len())).flatten().map(c => if c != none and "data" in c {
    set par(leading: 0.3em, spacing: 0pt)
    box(width: size, height: size, { picture(c.data, size, size, 0, u => ""); place(top + left, sign(c.data, size: size, font: font)) })
    align(center, block(above: 0.9mm, below: 0mm, text(font: font, size: 8pt, weight: 700, c.name)))
  }))))))
