// The design of the course books. Two voices in type: the language that you learn is always in the sans (Commissioner), and the explanation is in the serif (Literata).
// A unit has steps, and each step trains one skill. A skill has one colour and one icon in all books. The cover and the opener have the colour of the language.
// Small notes and glosses hang in the left column. Flat colours, no lines around things, no round corners.

#let W = 190mm
#let H = 250mm
#let L = 58mm       // where the text starts
#let R = 18mm
#let SIDE = 37mm    // the width of the left column
#let GAP = 6mm

#let ink = rgb("#161616")
#let quiet = rgb("#6a6a6a")
// skill: (the flat colour, the ink on white paper, the colour of text on the flat colour)
#let skills = (
  listen: (rgb("#1769D2"), rgb("#1769D2"), white, "ear"),
  words: (rgb("#FFC21A"), rgb("#8F5B00"), rgb("#2b1d00"), "cards-three"),
  build: (rgb("#6B3FB5"), rgb("#6B3FB5"), white, "puzzle-piece"),
  speak: (rgb("#E5482D"), rgb("#CE3518"), white, "chats-circle"),
  read: (rgb("#12855A"), rgb("#12855A"), white, "book-open-text"),
  write: (rgb("#D22F78"), rgb("#C42169"), white, "pencil-line"),
)
#let wheel = (rgb("#1769D2"), rgb("#E5482D"), rgb("#12855A"), rgb("#B87700"), rgb("#6B3FB5"), rgb("#D22F78"))
#let icon(name, color, size: 5mm) = box(width: size, height: size, baseline: 18%, image(bytes(read("icons/" + name + ".svg").replace("<path", "<path fill=\"" + color.to-hex() + "\"")), format: "svg", width: size, height: size))
#let accent = state("accent", rgb("#0A6C63"))
#let conf = state("conf", (:))
// CJK is the font for Chinese and Japanese signs. The writer puts the font of the learner here, or the font of the target if the learner does not read signs.
#let cjk = "CJK"
#let sans = ("Commissioner", cjk, "Klee One", "LXGW WenKai GB")
#let display = ("Commissioner Display", cjk, "Klee One", "LXGW WenKai GB")
#let serif = ("Literata", cjk, "Klee One", "LXGW WenKai GB")
#let kana(body) = text(font: "Klee One", body)   // Japanese in a book for people who read Chinese

#let pale(c, p) = color.mix((c, p), (white, 100% - p), space: rgb)

#let book(lang: "en", title: "", author: "", color: rgb("#0A6C63"), tfont: (), body) = {
  set document(title: title, author: author)
  set page(width: W, height: H, margin: (left: L, right: R, top: 20mm, bottom: 21mm), footer: context {
    let here = conf.get()
    set text(font: sans, size: 8pt, fill: quiet)
    place(left + top, dx: -(SIDE + GAP), dy: 5mm, box(width: SIDE, text(weight: 700, fill: color, size: 9pt, counter(page).display())))
    place(left + top, dy: 5mm, here.at("running", default: ""))
    let steps = here.at("steps", default: ())
    if steps != () { place(right + top, dy: 5mm, stack(dir: ltr, spacing: 1.2mm, ..steps.enumerate().map(((i, k)) => box(width: 5mm, height: 2.4mm, fill: if i + 1 == here.at("step", default: 0) { skills.at(k).at(0) } else { rgb("#e4e4e4") })))) }
  })
  set text(font: serif, size: 9.8pt, lang: lang, fill: ink, number-type: "lining")
  set par(leading: 0.72em, spacing: 1.25em, justify: false)
  set list(marker: text(fill: color, [–]), indent: 0pt, body-indent: 0.6em, spacing: 0.7em)
  accent.update(color)
  body
}

#let t(body) = text(font: sans, weight: 600, body)
#let key(body) = box(fill: rgb("#eeeeee"), inset: (x: 2.5pt), outset: (y: 2.5pt), text(font: sans, size: 0.92em, body))
#let blank(n) = box(width: n * 1.9mm + 9mm, height: 0.8em, stroke: (bottom: 0.6pt + quiet))
#let writeline = block(width: 100%, height: 5mm, stroke: (bottom: 0.6pt + quiet))
#let rb(base, reading) = context {
  let r = text(font: sans, size: 0.56em, weight: 500, reading)
  let w = calc.max(measure(r).width, measure(base).width)
  box(width: w, inset: (top: 0.62em), { place(top + center, dy: -0.7em, r); align(center, base) })
}

#let aside(dy: 0pt, body) = place(top + left, dx: -(SIDE + GAP), dy: dy, block(width: SIDE, {
  set text(font: sans, size: 7.9pt)
  set par(leading: 0.55em, spacing: 0.6em)
  body
}))
#let wide(body) = pad(left: -(SIDE + GAP), body)
#let label(body, fill: none) = context text(font: sans, size: 8pt, weight: 700, fill: if fill == none { accent.get() } else { fill }, body)

#let h2(body, qr: none) = {
  v(9mm, weak: true)
  block(sticky: true, below: 4.5mm, above: 0mm, {
    if qr != none { aside(qr) }
    set par(leading: 0.4em)
    context text(font: display, size: 21pt, weight: 700, tracking: -0.3pt, fill: accent.get(), hyphenate: false, body)
  })
}
#let h3(body) = block(sticky: true, above: 7mm, below: 3mm, text(font: sans, size: 12.5pt, weight: 700, hyphenate: false, body))

#let cover(photo: none, focus: 50%, name: "", title: "", subtitle: "", level: "", state: "", color: black, size: 78pt) = page(margin: 0pt, footer: none, {
  let top-height = 166mm
  if photo != none { place(top + left, box(width: W, height: top-height, clip: true, image(photo, width: W, height: top-height, fit: "cover"))) }
  else { place(top + left, rect(width: W, height: top-height, fill: color)) }
  place(top + left, dy: top-height, block(width: W, height: H - top-height, fill: white, inset: (x: 15mm, top: 13mm, bottom: 9mm), {
    set par(leading: 0.35em, spacing: 0pt)
    text(font: display, size: size, weight: 800, tracking: -2pt, fill: color, name)
    v(10mm)
    text(font: sans, size: 15pt, weight: 600, title)
    v(2.6mm)
    text(font: sans, size: 11pt, fill: quiet, subtitle)
    place(bottom + left, text(font: sans, size: 9pt, weight: 600)[Language 3.0])
    place(bottom + right, text(font: sans, size: 9pt, weight: 600, level + state))
  }))
})

#let label-of(unit, n) = std.label("u" + str(unit) + "-" + str(n))
#let opener(steps: (), unit: 1, name: [], title: [], plain-title: "", subtitle: [], goals: (), goals-label: "", photo: none, credit: [], running: "") = {
  conf.update(c => c + (running: running, steps: steps.map(x => x.skill), step: 0))
  page(margin: 0pt, footer: none, context {
    let c = accent.get()
    if photo != none { image(photo, width: W, height: H, fit: "cover") } else { rect(width: W, height: H, fill: c) }
    place(bottom + left, dx: 0mm, block(fill: white, width: 128mm, inset: (left: 15mm, right: 8mm, top: 8mm, bottom: 11mm), {
      set par(leading: 0.42em, spacing: 0pt)
      text(font: sans, size: 10pt, weight: 700, fill: c)[#name]
      v(4mm)
      show heading: it => text(font: display, size: 37pt, weight: 800, tracking: -0.8pt, fill: c, hyphenate: false, it.body)
      heading(level: 1, title)
      v(4mm)
      text(font: sans, size: 13pt, weight: 500, subtitle)
    }))
  })
  aside(label(goals-label))
  {
    set text(font: sans, size: 13.5pt, weight: 600)
    set par(leading: 0.5em)
    context for g in goals { block(below: 3.8mm, grid(columns: (8mm, 1fr), icon("check-fat", accent.get(), size: 5mm), g)) }
  }
  if steps != () {
    v(7mm)
    wide(grid(columns: (1fr,) * 3, gutter: 2.4mm, ..steps.enumerate().map(((i, x)) => {
      let k = skills.at(x.skill)
      link(x.at("to", default: label-of(unit, i + 1)), block(width: 100%, height: 37mm, fill: k.at(0), inset: 4mm, {
        set text(fill: k.at(2), font: sans); set par(leading: 0.42em, spacing: 0pt)
        place(top + right, icon(k.at(3), k.at(2), size: 11mm))
        place(top + left, text(font: display, size: 25pt, weight: 800, str(i + 1)))
        place(bottom + left, { text(size: 8pt, weight: 700, x.name); v(1.4mm); text(font: display, size: 13pt, weight: 700, x.title) })
      }))
    })))
  }
  v(7mm)
}

// The start of a step: a flat field at the head of a new page, with the icon of the skill, and a photo if there is one.
#let step(unit: 1, n: 1, skill: "listen", name: [], title: [], photo: none) = {
  pagebreak(weak: true)
  let k = skills.at(skill)
  conf.update(c => c + (step: n))
  accent.update(k.at(1))
  let high = 46mm
  let pic = 62mm
  place(top + left, dx: -L, dy: -20mm, block(width: W, height: high, fill: k.at(0), {
    set text(fill: k.at(2)); set par(leading: 0.36em, spacing: 0pt)
    if photo != none { place(top + right, box(width: pic, height: high, clip: true, image(photo, width: pic, height: high, fit: "cover"))) }
    place(left + horizon, dx: L - SIDE - GAP, icon(skills.at(skill).at(3), k.at(2), size: 24mm))
    place(left + horizon, dx: L, block(width: W - L - if photo != none { pic + 6mm } else { R }, {
      text(font: sans, size: 10pt, weight: 700)[#n #h(1.4mm) #name]
      v(3mm)
      text(font: display, size: 24pt, weight: 800, tracking: -0.4pt, hyphenate: false, title)
    }))
  }))
  [#metadata(none) #label-of(unit, n)]
  v(high - 20mm + 4mm)
}

#let first(head: [], body) = block(width: 100%, { aside(label(head)); body })
#let nextup(head: [], body) = { v(8mm); block(breakable: false, { aside(label(head)); set text(font: sans, size: 11pt, weight: 500); body }) }

// A dialogue. Each line: (who, target, notes, meaning). The notes stand beside the line that needs them.
#let face(p, size: 14mm, flip: false) = {
  let c = wheel.at(calc.rem(p.n, wheel.len()))
  block(width: size, height: size, fill: pale(c, 30%), clip: true, if p.face != none { scale(x: if flip { -100% } else { 100% }, image(p.face, width: size, height: size, fit: "cover")) } else { align(center + horizon, text(font: display, size: size * 0.62, weight: 800, fill: c, p.initial)) })
}
#let talk(title: [], qr: none, translation: [], lines: (), people: ()) = {
  block(above: 6mm, below: 4mm, sticky: true, { if qr != none { aside(qr) }; text(font: sans, size: 12.5pt, weight: 700, title) })
  let first = if lines.len() > 0 { lines.at(0).person } else { 0 }
  for l in lines {
    let p = people.at(l.person)
    let c = wheel.at(calc.rem(p.n, wheel.len()))
    let left-side = l.person == first
    let notes = { set text(font: sans, size: 7.9pt); set par(leading: 0.55em, spacing: 0.45em); for n in l.notes [#text(weight: 700, n.at(0)) #h(1mm) #text(fill: quiet, n.at(1)) #parbreak()] }
    block(breakable: false, width: 100%, above: 2.6mm, below: 0mm, {
      if l.notes.len() > 0 { aside(dy: 2mm, notes) }
      context {
        let say = block(fill: pale(c, 13%), inset: (x: 4mm, y: 3mm), { text(font: sans, size: 7.6pt, weight: 700, fill: c, p.name); block(above: 1.8mm, text(font: sans, size: 13.2pt, weight: 500, par(leading: 0.5em, l.target))) })
        let tail = polygon(fill: pale(c, 13%), ..if left-side { ((3mm, 0mm), (3mm, 4.5mm), (0mm, 1.2mm)) } else { ((0mm, 0mm), (0mm, 4.5mm), (3mm, 1.2mm)) })
        let w = calc.min(measure(say).width, 93mm)
        let row = if left-side { grid(columns: (14mm, 3mm, w), column-gutter: (1.4mm, 0mm), face(p), move(dy: 3mm, tail), say) } else { align(right, grid(columns: (w, 3mm, 14mm), column-gutter: (0mm, 1.4mm), align: left, say, move(dy: 3mm, tail), face(p, flip: true))) }
        let need = if l.notes.len() > 0 { measure(block(width: SIDE, notes)).height + 2mm } else { 0mm }
        block(height: calc.max(measure(block(width: W - L - R, row)).height, need), width: 100%, row)
      }
    })
  }
  v(5mm)
  if translation != [] { block(width: 100%, breakable: false, fill: rgb("#f3f3f1"), inset: (x: 4.5mm, y: 4mm), { set text(size: 8.8pt); set par(leading: 0.62em); translation }) }
}

#let words(title: [], qr: none, items: ()) = block(above: 6mm, below: 5mm, {
  aside({ block(below: 2.4mm, label(title)); qr })
  let entry(x) = block(breakable: false, width: 100%, below: 0pt, {
    set par(leading: 0.5em, spacing: 0.55em)
    context text(font: sans, size: 13pt, weight: 700, fill: accent.get(), x.word)
    if x.reading != [] { h(2mm); text(font: sans, size: 8.5pt, fill: quiet, x.reading) }
    linebreak()
    text(size: 8.9pt, x.meaning)
    if x.example != [] { linebreak(); text(size: 8.6pt, fill: quiet, x.example) }
  })
  grid(columns: (1fr, 1fr), column-gutter: 7mm, row-gutter: 5mm, ..items.map(entry))
})

#let wordpics(title: [], items: ()) = block(above: 6mm, below: 6mm, wide({
  grid(columns: (1fr,) * calc.min(4, items.len()), column-gutter: 3mm, row-gutter: 5mm, ..items.map(x => block(breakable: false, {
    box(width: 100%, height: 33mm, clip: true, image(x.photo, width: 100%, height: 33mm, fit: "cover"))
    v(-1.2mm)
    text(font: sans, size: 11.5pt, weight: 700, x.word); linebreak()
    text(size: 8.6pt, fill: quiet, x.meaning)
  })))
}))

#let panel(body, p: 9%) = context block(width: 100%, breakable: false, above: 6mm, below: 6mm, fill: pale(accent.get(), p), inset: (x: 5mm, y: 4.6mm), body)
#let note(title: [], body) = block(width: 100%, breakable: false, above: 6mm, below: 6mm, fill: rgb("#FFF3CF"), inset: (x: 5mm, y: 4.6mm), grid(columns: (11mm, 1fr), icon("lightbulb-filament", rgb("#D98E00"), size: 8mm), { block(below: 2.6mm, text(font: sans, size: 11pt, weight: 700, title)); body }))
#let big(lines: ()) = block(above: 8mm, below: 8mm, breakable: false, context {
  let c = accent.get()
  pad(left: -L, right: -R, block(width: 100%, fill: rgb("#FFC21A"), inset: (left: L, right: R, y: 7mm), {
    set text(fill: rgb("#2b1d00")); set par(leading: 0.4em, spacing: 0pt)
    for (i, l) in lines.enumerate() {
      if i + 1 < lines.len() or lines.len() == 1 { block(below: 2.6mm, text(font: display, size: 31pt, weight: 800, tracking: -0.6pt, l)) }
      else { block(above: 4mm, text(font: sans, size: 11pt, weight: 600, l)) }
    }
  }))
})

// The sentence as blocks. Under each part its meaning, and below it other parts that can stand there.
// The same colour is the same place in the sentence.
#let pattern(target: (), gloss: (), more: ()) = {
  let c(i) = wheel.at(calc.rem(i, wheel.len()))
  let n = target.len()
  block(above: 5.5mm, below: 6mm, breakable: false, {
    grid(columns: target.map(x => auto), column-gutter: 1.2mm,
      ..target.enumerate().map(((i, x)) => grid.cell(fill: c(i), inset: (x: 3.8mm, y: 3.3mm), text(font: sans, size: 15pt, weight: 700, fill: white, x))),
      ..gloss.enumerate().map(((i, x)) => grid.cell(fill: pale(c(i), 14%), inset: (x: 3.8mm, y: 1.9mm), text(font: sans, size: 8pt, x))),
      ..more.map(row => row.enumerate().map(((i, x)) => grid.cell(inset: (x: 3.8mm, top: 2.2mm, bottom: 0.4mm), text(font: sans, size: 12pt, weight: 600, fill: c(i), x)))).flatten())
  })
}

#let ladder(items: ()) = block(above: 5.5mm, below: 6mm, breakable: false, context {
  let c = accent.get(); let n = items.len()
  for (i, x) in items.enumerate() {
    block(spacing: 0.9mm, grid(columns: (34mm + (n - 1 - i) * 5mm, 1fr), column-gutter: 4mm, align: horizon,
      block(width: 100%, fill: pale(c, 100% - i * 22%), inset: (x: 3.6mm, y: 2.8mm), text(font: sans, size: 13pt, weight: 700, fill: if i < 3 { white } else { ink }, x.at(0))),
      { set par(leading: 0.5em); text(size: 9pt, x.at(1)); linebreak(); text(size: 9pt, fill: quiet, x.at(2)) }))
  }
})

#let mistake(no: [], why: [], yes: []) = block(above: 5mm, below: 5mm, breakable: false, {
  set par(leading: 0.6em)
  grid(columns: (6mm, 1fr), row-gutter: 2.4mm,
    text(font: sans, weight: 700, fill: rgb("#b3261e"), size: 12pt, sym.times), text(font: sans, size: 12pt, weight: 500, fill: rgb("#8a8a8a"), strike(stroke: 0.7pt + rgb("#b3261e"), no)),
    text(font: sans, weight: 700, fill: rgb("#08703a"), size: 11pt, sym.checkmark), text(font: sans, size: 12pt, weight: 700, yes),
    [], text(size: 9pt, why))
})
#let examples(qr: none, items: ()) = block(above: 4.5mm, below: 5mm, { if qr != none { aside(qr) }; for x in items { block(breakable: false, above: 2.6mm, below: 0mm, { set par(leading: 0.5em, spacing: 0.5em); text(font: sans, size: 11.5pt, weight: 600, x.at(0)); linebreak(); text(size: 9pt, fill: quiet, x.at(1)) }) } })

// The tune of a syllable on five heights.
#let tones(qr: none, items: ()) = block(above: 5.5mm, below: 6mm, breakable: false, context {
  if qr != none { aside(qr) }
  let c = accent.get(); let n = items.len(); let cols = if n > 4 { 3 } else { n }
  grid(columns: (1fr,) * cols, column-gutter: 3mm, row-gutter: 5mm, ..items.map(x => {
    box(width: 100%, height: 27mm, fill: pale(c, 8%), layout(size => {
      let pts = x.points; let m = pts.len()
      let place-of(i) = (6mm + (size.width - 12mm) * i / calc.max(1, m - 1), 24mm - (pts.at(i) - 1) / 4 * 21mm)
      for g in range(5) { place(top + left, dx: 0mm, dy: 24mm - g / 4 * 21mm, line(length: size.width, stroke: 0.4pt + pale(c, 22%))) }
      let steps = (curve.move(place-of(0)),)
      for i in range(1, m) {
        let (x0, y0) = place-of(i - 1); let (x1, y1) = place-of(i)
        let d = (x1 - x0) / 2.4
        let s0 = if i > 1 { (y1 - place-of(i - 2).at(1)) / 2.4 / 2 } else { (y1 - y0) / 2.4 }
        let s1 = if i + 1 < m { (place-of(i + 1).at(1) - y0) / 2.4 / 2 } else { (y1 - y0) / 2.4 }
        steps.push(curve.cubic((x0 + d, y0 + s0), (x1 - d, y1 - s1), (x1, y1)))
      }
      place(top + left, curve(stroke: (paint: c, thickness: 2.4mm, cap: "butt"), ..steps))
    }))
    v(-1.4mm)
    text(font: sans, size: 14pt, weight: 700, x.word); h(2mm); text(font: sans, size: 8.5pt, fill: quiet, x.name); linebreak()
    text(size: 8.8pt, x.meaning)
  }))
})

#let say(qr: none, intro: [], items: ()) = block(above: 5mm, below: 6mm, breakable: false, { if qr != none { aside(qr) }; if intro != [] { block(below: 4mm, intro) }; context grid(columns: (1fr,) * 3, column-gutter: 3mm, row-gutter: 3.4mm, ..items.map(p => text(font: sans, size: 13pt, weight: 600, p.join(text(fill: accent.get(), weight: 400)[#h(1.6mm)/#h(1.6mm)])))) })

#let practice(n: 1, heard: false, title: [], qr: none, body) = block(width: 100%, above: 8mm, below: 5mm, {
  if qr != none { aside(dy: 0.3mm, qr) }
  context block(sticky: true, below: 3.4mm, { let c = accent.get(); box(fill: c, inset: (x: 2mm, y: 1.5mm), baseline: 1.5mm, text(font: sans, size: 10.5pt, weight: 700, fill: white, str(n))); h(2.4mm); if heard { icon("speaker-high", c, size: 4.6mm); h(1.6mm) }; text(font: sans, size: 12pt, weight: 700, title) })
  body
})
#let ask(head: [], body) = panel(p: 9%, { block(below: 2.6mm, label(head)); body })
#let items(..xs) = context {
  let c = accent.get()
  for (i, x) in xs.pos().enumerate() { block(above: 2.7mm, below: 0mm, breakable: false, grid(columns: (6.5mm, 1fr), text(font: sans, size: 9.5pt, weight: 700, fill: c, str(i + 1)), x)) }
}
#let bankrow(..xs) = block(above: 4mm, below: 4mm, context { set text(font: sans, size: 10.5pt, weight: 600); set par(leading: 1.35em); for x in xs.pos() { box(fill: pale(accent.get(), 11%), outset: (y: 1.7mm), inset: (x: 2.8mm), x); h(1.6mm, weak: false); sym.zws } })

#let story(title: [], translation: [], head: [], qr: none, photo: none, paras: ()) = {
  if photo != none { block(above: 9mm, below: 7mm, breakable: false, wide(box(width: 100%, height: 74mm, clip: true, image(photo, width: 100%, height: 74mm, fit: "cover")))) }
  block(sticky: true, above: 6mm, below: 5mm, { if qr != none { aside(qr) }; context text(font: display, size: 19pt, weight: 700, fill: accent.get(), title); linebreak(); text(size: 9.5pt, fill: quiet, translation) })
  for p in paras {
    block(breakable: false, width: 100%, above: 3.9mm, below: 0mm, {
      if p.notes.len() > 0 { aside(dy: 1mm, { for n in p.notes [#text(weight: 700, n.at(0)) #h(1mm) #text(fill: quiet, n.at(1)) #parbreak()] }) }
      context {
        let body = text(font: sans, size: 12.8pt, weight: 450, par(leading: 0.66em, p.target))
        let notes = block(width: SIDE, { set text(font: sans, size: 7.9pt); set par(leading: 0.55em, spacing: 0.6em); for n in p.notes [#text(weight: 700, n.at(0)) #h(1mm) #n.at(1) #parbreak()] })
        block(spacing: 0pt, height: calc.max(measure(body, width: W - L - R).height, if p.notes.len() > 0 { measure(notes).height } else { 0pt }), body)
      }
    })
  }
  v(5mm)
}

#let culture(title: [], head: [], photo: none, body) = {
  pagebreak(weak: true)
  conf.update(c => c + (step: 0))
  accent.update(rgb("#B04A00"))
  place(top + left, dx: -L, dy: -20mm, rect(width: W, height: H, fill: rgb("#FFF4DE")))
  if photo != none { place(top + left, dx: -L, dy: -20mm, box(width: W, height: 92mm, clip: true, image(photo, width: W, height: 92mm, fit: "cover"))); v(80mm) }
  block(below: 5mm, { aside(context { icon("globe-hemisphere-east", accent.get(), size: 13mm); v(1.5mm); label(head) }); context text(font: display, size: 25pt, weight: 800, tracking: -0.3pt, fill: accent.get(), title) })
  body
}
#let task(title: [], head: [], body) = { pagebreak(weak: true); accent.update(white); pad(left: -L, right: -R, top: -20mm, block(breakable: false, width: 100%, fill: rgb("#12805C"), inset: (left: L, right: R, top: 20mm, bottom: 12mm), { set text(fill: white, size: 10.5pt); aside(icon("flag-pennant", white, size: 24mm)); block(below: 2.4mm, text(font: sans, size: 9pt, weight: 700, head)); block(below: 6mm, text(font: display, size: 27pt, weight: 800, title)); body })) }
#let after-task(c) = accent.update(c)
#let can(head: [], items: ()) = block(breakable: false, above: 9mm, below: 5mm, { aside(label(head)); for x in items { block(above: 0mm, below: 4mm, grid(columns: (8mm, 1fr), box(width: 4mm, height: 4mm, fill: pale(rgb("#12805C"), 28%)), { x.at(0); if x.at(1) != [] { linebreak(); text(font: sans, weight: 600, x.at(1)) } })) } })

#let photo(path, height: 70mm, caption: [], full: true) = block(above: 7mm, below: 6mm, breakable: false, { let b = { box(width: 100%, height: height, clip: true, image(path, width: 100%, height: height, fit: "cover")); if caption != [] { v(-1mm); text(size: 8.6pt, fill: quiet, caption) } }; if full { wide(b) } else { b } })
#let photos(items: (), height: 46mm) = block(above: 7mm, below: 6mm, breakable: false, wide(grid(columns: (1fr,) * items.len(), column-gutter: 3mm, ..items.map(x => { box(width: 100%, height: height, clip: true, image(x.photo, width: 100%, height: height, fit: "cover")); v(-1mm); text(size: 8.6pt, fill: quiet, x.caption) }))))
#let plaintable(rows: ()) = block(above: 5mm, below: 6mm, { set text(size: 9.2pt); set par(leading: 0.5em); context table(columns: rows.at(0).len(), stroke: none, inset: (x: 2.4mm, y: 2mm), fill: (x, y) => if y > 0 and calc.odd(y) { pale(accent.get(), 7%) } else { none }, ..rows.enumerate().map(((i, r)) => r.map(c => if i == 0 { text(font: sans, size: 8.5pt, weight: 700, fill: accent.get(), c) } else { c })).flatten()) })
#let qrcode(svg, url, body) = link(url, { image(bytes(svg), format: "svg", width: 14mm); v(-0.6mm); text(size: 7.4pt, fill: quiet, body) })
#let toc() = context { for h in query(heading.where(level: 1)) { let p = h.location(); block(above: 3.6mm, below: 0mm, link(p, grid(columns: (1fr, auto), text(font: sans, size: 13pt, weight: 600, h.body), text(font: sans, size: 10pt, fill: quiet, counter(page).at(p).map(str).join())))) } }
#let cast(items: ()) = grid(columns: (1fr, 1fr), column-gutter: 8mm, row-gutter: 6mm, ..items.map(p => block({ set par(leading: 0.55em); context text(font: display, size: 16pt, weight: 700, fill: accent.get(), p.name); if p.age != "" { h(2mm); text(font: sans, size: 9pt, fill: quiet, p.age) }; linebreak(); text(size: 9.2pt, p.about) })))
#let part(body) = { show heading: it => context text(font: display, size: 27pt, weight: 800, tracking: -0.5pt, fill: accent.get(), it.body); block(below: 6mm, heading(level: 1, body)) }
#let answers(title: [], items: ()) = block(breakable: false, above: 5mm, below: 0mm, { text(font: sans, weight: 700, title); for (i, x) in items.enumerate() { block(above: 1.8mm, below: 0mm, grid(columns: (6mm, 1fr), context text(font: sans, weight: 700, fill: accent.get(), str(i + 1)), { set par(leading: 0.55em); x })) } })
#let wordlist(items: ()) = wide({
  set text(size: 8.4pt); set par(leading: 0.5em)
  let n = calc.max(1, calc.ceil(items.len() / 3))
  let entry(x) = block(above: 0mm, below: 2.3mm, breakable: false, { text(font: sans, weight: 700, size: 9.4pt, x.at(0)); if x.at(1) != [] { h(1mm); text(fill: quiet, x.at(1)) }; h(1.4mm); x.at(2); h(1.4mm); context text(font: sans, size: 7.4pt, weight: 700, fill: accent.get(), x.at(3)) })
  if items.len() < 90 { grid(columns: (1fr,) * 3, column-gutter: 6mm, ..items.chunks(n).map(c => c.map(entry).join())) }
  else { columns(3, gutter: 6mm, items.map(entry).join()) }
})

// Japanese pitch: a line over the parts of the word that are high, and a step where the voice falls.
#let pitch(qr: none, items: ()) = block(above: 5.5mm, below: 6mm, breakable: false, context {
  if qr != none { aside(qr) }
  let c = accent.get()
  grid(columns: (1fr,) * 3, column-gutter: 5mm, row-gutter: 6mm, ..items.map(x => {
    let n = x.morae.len()
    box(inset: (top: 2mm), grid(columns: n, ..range(n).map(i => {
      let high = x.high.at(i); let next = if i + 1 < x.high.len() { x.high.at(i + 1) } else { high }
      box(inset: (x: 0.7mm, top: 2mm, bottom: 1mm), stroke: (top: if high { 1.2pt + c } else { none }, bottom: if high { none } else { 1.2pt + c }, right: if next != high { 1.2pt + c } else { none }), text(font: sans, size: 14pt, weight: 600, x.morae.at(i)))
    })))
    v(-1.5mm)
    text(font: sans, size: 10pt, weight: 600, x.word); h(1.6mm); text(size: 8.8pt, fill: quiet, x.meaning)
  }))
})

// Characters. The sign is large, and beside it the sound, the meaning, a help for the memory and words with it.
#let signs(title: [], items: ()) = block(above: 6mm, below: 6mm, {
  if title != [] { aside(label(title)) }
  grid(columns: (1fr, 1fr), column-gutter: 7mm, row-gutter: 6mm, ..items.map(x => block(breakable: false, grid(columns: (21mm, 1fr), column-gutter: 4mm,
    context box(width: 21mm, height: 21mm, fill: pale(accent.get(), 9%), align(center + horizon, text(font: sans, size: 40pt, fill: accent.get(), top-edge: "bounds", bottom-edge: "bounds", x.sign))),
    { set par(leading: 0.5em, spacing: 0.6em); text(font: sans, size: 11.5pt, weight: 700, x.reading); h(1.6mm); text(size: 9pt, x.meaning); if x.about != [] { parbreak(); text(size: 8.6pt, fill: quiet, x.about) }; if x.more != [] { parbreak(); text(font: sans, size: 9.4pt, weight: 500, x.more) } }))))
})
#let sources(head: [], body) = { v(6mm); block(width: 100%, { aside(label(head)); set text(size: 8.4pt, fill: quiet); set par(leading: 0.55em, spacing: 0.7em); body }) }

// Two cards for two people. Each one sees only one side.
#let role(items: ()) = block(above: 6mm, below: 6mm, breakable: false, grid(columns: (1fr,) * calc.min(2, items.len()), gutter: 3mm, ..items.enumerate().map(((i, x)) => { let c = wheel.at(i); block(width: 100%, fill: pale(c, 14%), { block(width: 100%, fill: c, inset: (x: 4.5mm, y: 3mm), below: 0mm, text(font: sans, size: 12pt, weight: 700, fill: white, x.at(0))); block(inset: 4.5mm, { set par(leading: 0.6em); x.at(1) }) }) })))

// Things from life: a sign, a menu, a ticket, a message on a phone.
#let real(kind: "sign", title: [], rows: ()) = block(above: 7mm, below: 7mm, breakable: false, align(center, {
  set text(font: sans); set par(leading: 0.5em, spacing: 0.7em)
  if kind == "sign" { block(fill: rgb("#0B5CAD"), inset: (x: 11mm, y: 8mm), { set text(fill: white); for r in rows { block(below: 3mm, text(size: 20pt, weight: 700, r.at(0))) } }) }
  else if kind == "menu" { block(width: 86mm, fill: rgb("#23201c"), inset: 8mm, align(left, { set text(fill: rgb("#fff6e3")); block(below: 5mm, text(font: display, size: 20pt, weight: 800, fill: rgb("#FFC21A"), title)); for r in rows { block(below: 3mm, grid(columns: (1fr, auto), text(size: 12.5pt, weight: 600, r.at(0)), text(size: 12.5pt, fill: rgb("#FFC21A"), r.at(1, default: [])))) } })) }
  else if kind == "chat" { block(width: 92mm, fill: rgb("#E8EEF5"), inset: 6mm, align(left, { block(below: 4mm, text(size: 9pt, weight: 700, fill: quiet, title)); for r in rows { let mine = r.at(1, default: []) != []; align(if mine { right } else { left }, block(below: 2.4mm, fill: if mine { rgb("#1769D2") } else { white }, inset: (x: 3.6mm, y: 2.6mm), text(size: 11.5pt, weight: 500, fill: if mine { white } else { ink }, align(left, r.at(0))))) } })) }
  else { block(width: 86mm, fill: rgb("#FFF0A8"), inset: 8mm, align(left, { if title != [] { block(below: 4mm, text(size: 13pt, weight: 700, title)) }; for r in rows { block(below: 3mm, grid(columns: (1fr, auto), text(size: 12pt, weight: 500, r.at(0)), text(size: 12pt, r.at(1, default: [])))) } })) }
}))

// Lines to write on. The start of the text helps.
#let writing(title: [], start: [], lines: 5, body) = block(above: 7mm, below: 6mm, breakable: false, width: 100%, {
  block(below: 3mm, text(font: sans, size: 12.5pt, weight: 700, title)); body
  context block(width: 100%, above: 5mm, fill: pale(accent.get(), 8%), inset: (x: 6mm, top: 5mm, bottom: 7mm), { if start != [] { text(font: sans, size: 13pt, weight: 500, start) }; for i in range(lines) { block(above: 0mm, below: 0mm, width: 100%, height: 9.5mm, stroke: (bottom: 0.7pt + pale(accent.get(), 45%))) } })
})

#let puzzle(title: [], hint: [], grid-rows: (), words: ()) = block(above: 7mm, below: 6mm, breakable: false, context {
  let c = accent.get(); let n = grid-rows.at(0).len(); let cell = calc.min(7.4mm, 74mm / n)
  block(below: 4mm, { icon("smiley-wink", c, size: 6mm); h(2mm); text(font: sans, size: 12.5pt, weight: 700, title) })
  if hint != [] { block(below: 4.5mm, hint) }
  grid(columns: (auto, 1fr), column-gutter: 8mm,
    grid(columns: (cell,) * n, rows: cell, align: center + horizon, fill: (x, y) => if calc.even(x + y) { pale(c, 17%) } else { pale(c, 8%) }, ..grid-rows.flatten().map(x => text(font: sans, size: 11pt, weight: 600, x))),
    { set par(leading: 0.5em); for w in words { block(above: 0mm, below: 3mm, grid(columns: (6mm, 1fr), box(width: 3.4mm, height: 3.4mm, fill: pale(c, 40%)), text(font: sans, size: 10.5pt, weight: 500, w))) } })
})

#let smile(title: [], body) = block(above: 8mm, below: 6mm, breakable: false, width: 100%, fill: rgb("#FFE3EE"), inset: 5.5mm, grid(columns: (15mm, 1fr), icon("smiley-wink", rgb("#D22F78"), size: 11mm), { if title != [] { block(below: 3mm, text(font: sans, size: 11pt, weight: 700, title)) }; body }))
