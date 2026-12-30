// The design of the course books, on A4 paper. The model is a modern course book: two columns, small text, a strong field of colour at the head of each step, speech bubbles, boxes, and answers in handwriting.
// Three voices in type: Source Sans 3 for the text, Baloo 2 for titles, and Playpen Sans for what a hand writes.
// Each colour has one job. A step has the colour of its skill. Orange is a note, yellow is a marker or a question for you, blue handwriting is a model answer.
// The function `flow` sets the pages. It measures each part and puts it into the first or the second column, or over both.

#let W = 210mm
#let H = 297mm
#let L = 14mm
#let R = 14mm
#let TOP = 20mm
#let BOT = 17mm
#let FULL = W - L - R
#let GUT = 8mm
#let COL = (FULL - GUT) / 2
#let AREA = H - TOP - BOT

#let ink = rgb("#1d1d1f")
#let quiet = rgb("#66686d")
#let sun = rgb("#FFD02E")
#let cream = rgb("#FFF6D8")
#let orange = rgb("#E8590C")
#let pen = rgb("#1F3FA6")
#let soft = rgb("#EDF1F4")
// skill: (the flat colour, the ink on white paper, the colour of text on the flat colour, the icon)
#let skills = (
  listen: (rgb("#1769D2"), rgb("#1769D2"), white, "ear"),
  words: (rgb("#FFC21A"), rgb("#9A5B00"), rgb("#2b1d00"), "cards-three"),
  build: (rgb("#6B3FB5"), rgb("#6B3FB5"), white, "puzzle-piece"),
  speak: (rgb("#E5482D"), rgb("#CE3518"), white, "chats-circle"),
  read: (rgb("#12855A"), rgb("#12855A"), white, "book-open-text"),
  write: (rgb("#D22F78"), rgb("#C42169"), white, "pencil-line"),
  culture: (rgb("#B04A00"), rgb("#B04A00"), white, "globe-hemisphere-east"),
  task: (rgb("#0F7C78"), rgb("#0F7C78"), white, "flag-pennant"),
)
#let icon(name, color, size: 5mm) = box(width: size, height: size, baseline: 18%, image(bytes(read("icons/" + name + ".svg").replace("<path", "<path fill=\"" + color.to-hex() + "\"")), format: "svg", width: size, height: size))
#let accent = state("accent", rgb("#0A6C63"))
#let flat = state("flat", (rgb("#0A6C63"), white))      // the colour of a field and of the text on it
#let paint(c, on: white) = { accent.update(c); flat.update((c, on)) }
#let conf = state("conf", (:))
// CJK is the font for Chinese and Japanese signs. The writer puts the font of the learner here, or the font of the target if the learner does not read signs.
#let cjk = "CJK"
#let sans = ("Source Sans 3", cjk, "Klee One", "LXGW WenKai GB")
#let display = ("Baloo 2", cjk, "Klee One", "LXGW WenKai GB")
#let hand = ("Playpen Sans", cjk, "Klee One", "LXGW WenKai GB")
#let kana(body) = text(font: "Klee One", body)   // Japanese in a book for people who read Chinese

#let pale(c, p) = color.mix((c, p), (white, 100% - p), space: rgb)
#let big-type(size, fill: ink, body) = text(font: display, size: size, weight: 800, fill: fill, hyphenate: false, body)
#let small(body) = text(size: 7.9pt, body)

#let book(lang: "en", title: "", author: "", color: rgb("#0A6C63"), tfont: (), body) = {
  set document(title: title, author: author)
  set page(width: W, height: H, margin: (left: L, right: R, top: TOP, bottom: BOT), footer-descent: 0pt, footer: context {
    let here = conf.get(); let c = accent.get()
    set text(size: 8pt, fill: quiet)
    place(left + top, dy: 5mm, { big-type(11pt, fill: c, counter(page).display()); h(3mm); here.at("running", default: "") })
    let steps = here.at("steps", default: ())
    if steps != () { place(right + top, dy: 5mm, stack(dir: ltr, spacing: 1.2mm, ..steps.enumerate().map(((i, k)) => box(width: 6mm, height: 2.6mm, fill: if i + 1 == here.at("step", default: 0) { skills.at(k).at(0) } else { rgb("#e2e4e6") })))) }
  })
  set text(font: sans, size: 9.7pt, lang: lang, fill: ink, number-type: "lining")
  set par(leading: 0.58em, spacing: 0.95em, justify: false)
  set list(marker: context text(fill: accent.get(), weight: 700, [•]), indent: 0pt, body-indent: 0.5em, spacing: 0.6em)
  paint(color)
  body
}

#let t(body) = text(weight: 600, body)
#let key(body) = box(fill: soft, inset: (x: 2.5pt), outset: (y: 2.5pt), text(size: 0.94em, body))
#let blank(n) = box(width: n * 1.6mm + 8mm, height: 0.8em, stroke: (bottom: 0.7pt + quiet))
#let writeline = block(width: 100%, height: 4.6mm, stroke: (bottom: 0.7pt + quiet))
#let rb(base, reading) = context {
  let r = text(font: sans, size: 0.58em, weight: 500, reading)
  let w = calc.max(measure(r).width + 0.28em.to-absolute(), measure(base).width)     // two readings do not touch
  box(width: w, inset: (top: 0.62em), { place(top + center, dy: -0.7em, r); align(center, base) })
}
#let ipa(body) = body
#let label(body, fill: none) = context text(size: 8.2pt, weight: 700, fill: if fill == none { accent.get() } else { fill }, body)
#let qrcode(svg, url, body) = link(url, box(width: 11mm, image(bytes(svg), format: "svg", width: 11mm)))
// A title with the code for the sound at its right side.
#let headline(qr, body) = if qr == none { body } else { grid(columns: (1fr, 11mm), column-gutter: 3mm, align: horizon, body, qr) }

#let h2(body, qr: none) = block(sticky: true, above: 8mm, below: 4mm, context big-type(20pt, fill: accent.get(), body))
#let h3(body) = block(sticky: true, above: 5mm, below: 2.4mm, { set par(leading: 0.3em); context big-type(13.5pt, fill: accent.get(), body) })

// ---- The parts of a page

#let n(body, glue: false, gap: 5.6mm, parts: none, alone: false) = ((kind: "n", body: body, glue: glue, gap: gap, parts: parts, alone: alone),)
// `hold` keeps a wide part on the page of the columns after it.
#let w(body, glue: false, gap: 5.6mm, hold: false) = ((kind: "w", body: body, glue: glue, gap: gap, parts: none, alone: false, hold: hold),)
#let a(body, glue: false, gap: 5.6mm) = ((kind: "a", body: body, glue: glue, gap: gap, parts: none, alone: false),)
#let narrow = n   // for functions that have their own n
#let label-of(unit, n) = std.label("u" + str(unit) + "-" + str(n))
#let step(unit: 1, n: 0, skill: "listen", name: [], title: [], photo: none) = ((kind: "step", unit: unit, n: n, skill: skill, name: name, title: title, photo: photo),)

// The head of a step: a field of colour over the full width, with a cut edge.
#let band(s, high, top: false) = {
  let k = skills.at(s.skill)
  conf.update(c => c + (step: s.n)); accent.update(k.at(1)); flat.update((k.at(0), k.at(2)))
  [#metadata(none) #label-of(s.unit, if s.n > 0 { str(s.n) } else { s.skill })]
  place(std.top + left, dx: -L, block(width: W, height: high, {
    set text(fill: k.at(2)); set par(leading: 0.3em, spacing: 0pt)
    let pic = if s.photo != none { 58mm } else { 0mm }
    if s.photo != none { place(std.top + right, box(width: pic + 10mm, height: high, clip: true, image(s.photo, width: pic + 10mm, height: high, fit: "cover"))) }
    place(std.top + left, polygon(fill: k.at(0), (0mm, 0mm), (W - pic, 0mm), (W - pic - if pic > 0mm { 9mm } else { 0mm }, high), (0mm, high)))
    place(std.top + left, polygon(fill: pale(k.at(0), 78%), (0mm, 0mm), (36mm, 0mm), (29mm, high), (0mm, high)))
    let mid = if top { (high + 4mm) / 2 } else { high / 2 }
    place(std.top + left, dx: L - 1mm, dy: mid - 7mm, icon(k.at(3), k.at(2), size: 14mm))
    place(std.top + left, dx: 41mm, block(width: W - 41mm - pic - 16mm, height: 2 * mid, align(horizon, {
      text(size: 9pt, weight: 700, if s.n > 0 [#s.n #h(1mm) #s.name] else { s.name })
      v(2.6mm)
      big-type(19pt, fill: k.at(2), s.title)
    })))
  }))
}

// Sets the parts of a unit on pages.
#let flow(unit: "", running: [], items) = context {
  let high(body, width) = measure(block(width: width, body)).height
  // 1. A very long exercise becomes parts. Things that must stay together become one group.
  let list = ()
  for x in items {
    if x.kind == "n" and x.parts != none and high(x.body, COL) > 105mm { list += x.parts } else { list.push(x) }
  }
  let segs = ()       // step, wide, or a run of groups for two columns
  let pending = ()
  for (i, x) in list.enumerate() {
    if x.kind == "step" { segs.push(x); continue }
    if x.kind == "a" { x.kind = if measure(x.body).width > COL { "w" } else { "n" } }
    pending.push(x)
    if x.glue and i + 1 < list.len() and list.at(i + 1).kind != "step" { continue }
    let wide = pending.any(p => p.kind == "w")
    let body = for (j, p) in pending.enumerate() { if j > 0 { v(p.gap, weak: false) }; block(spacing: 0pt, width: 100%, p.body) }
    let g = (kind: if wide { "w" } else { "n" }, body: body, gap: pending.first().gap, alone: pending.last().alone, hold: pending.last().at("hold", default: false), h: high(body, if wide { FULL } else { COL }))
    pending = ()
    if wide { segs.push(g) } else if segs.len() > 0 and segs.last().kind == "run" { let r = segs.pop(); r.groups.push(g); segs.push(r) } else { segs.push((kind: "run", groups: (g,))) }
  }
  // 2. The pages.
  let pages = (); let cur = (); let y = 0mm
  let total(gs) = { let s = 0mm; for (i, g) in gs.enumerate() { s += g.h + if i > 0 { g.gap } else { 0mm } }; s }
  let column(gs, x, y, extra) = { let out = (); let at = y; for (i, g) in gs.enumerate() { if i > 0 { at += g.gap + if g.gap > 0mm { extra } else { 0mm } }; out.push((x: x, y: at, w: COL, body: g.body)); at += g.h }; out }
  // The room that a part needs for a good start on a page.
  let least(i) = {
    if i >= segs.len() { return 0mm }
    let s = segs.at(i)
    if s.kind == "step" { return 0mm }
    if s.kind == "w" { return s.gap + s.h + if s.hold { least(i + 1) } else { 0mm } }
    let whole = calc.min(..range(1, s.groups.len() + 1).map(k => calc.max(total(s.groups.slice(0, k)), total(s.groups.slice(k)))))
    5.6mm + calc.min(whole, calc.max(60mm, s.groups.first().h))
  }
  for (i, s) in segs.enumerate() {
    if s.kind == "step" {
      if y > 0mm and y + 30mm + least(i + 1) > AREA { pages.push(cur); cur = (); y = 0mm }
      if y == 0mm { cur.push((x: 0mm, y: -TOP, w: FULL, body: band(s, 31mm, top: true), head: true)); y = 31mm - TOP }
      else { y += 8mm; cur.push((x: 0mm, y: y, w: FULL, body: band(s, 22mm))); y += 22mm }
    } else if s.kind == "w" {
      let gap = if y == 0mm { 0mm } else { s.gap }
      if y > 0mm and y + gap + s.h + (if s.hold { least(i + 1) } else { 0mm }) > AREA { pages.push(cur); cur = (); y = 0mm; gap = 0mm }
      cur.push((x: 0mm, y: y + gap, w: FULL, body: s.body)); y += gap + s.h
    } else {
      let gs = s.groups
      if gs.len() == 1 and gs.first().alone {
        let g = gs.first(); let h = high(g.body, FULL); let gap = if y == 0mm { 0mm } else { g.gap }
        if y > 0mm and y + gap + h > AREA { pages.push(cur); cur = (); y = 0mm; gap = 0mm }
        cur.push((x: 0mm, y: y + gap, w: FULL, body: g.body)); y += gap + h
        continue
      }
      while gs.len() > 0 {
        let gap = if y == 0mm { 0mm } else { calc.max(5.6mm, gs.first().gap) }
        let room = AREA - y - gap
        let best = none
        for k in range(1, gs.len() + 1) {
          let m = calc.max(total(gs.slice(0, k)), total(gs.slice(k)))
          if m <= room and (best == none or m < best.at(1)) { best = (k, m) }
        }
        if best != none {
          cur += column(gs.slice(0, best.at(0)), 0mm, y + gap, 0mm) + column(gs.slice(best.at(0)), COL + GUT, y + gap, 0mm)
          y += gap + best.at(1); gs = ()
        } else {
          let k = 0
          while k < gs.len() and total(gs.slice(0, k + 1)) <= room { k += 1 }
          if k == 0 or (room < 55mm and y > 0mm) { if y > 0mm { pages.push(cur); cur = (); y = 0mm; continue }; k = 1 }
          let m = k
          while m < gs.len() and total(gs.slice(k, m + 1)) <= room { m += 1 }
          let loose(xs) = { let k = xs.slice(1).filter(g => g.gap > 0mm).len(); if k == 0 { 0mm } else { calc.min(2.4mm, calc.max(0mm, (room - total(xs)) / k)) } }
          cur += column(gs.slice(0, k), 0mm, y + gap, loose(gs.slice(0, k))) + column(gs.slice(k, m), COL + GUT, y + gap, loose(gs.slice(k, m)))
          gs = gs.slice(m); pages.push(cur); cur = (); y = 0mm
        }
      }
    }
  }
  if cur.len() > 0 { pages.push(cur) }
  for (i, p) in pages.enumerate() {
    if i > 0 { pagebreak() }
    block(width: FULL, height: AREA - 0.2mm, spacing: 0pt, {
      if not p.first().at("head", default: false) {
        // The head of a page that continues a step.
        context {
          let (c, on) = flat.get()
          place(top + left, dx: -L, dy: -TOP, polygon(fill: c, (0mm, 0mm), (L + 9mm, 0mm), (L + 6mm, 12mm), (0mm, 12mm)))
          place(top + left, dx: -L, dy: -TOP, rect(width: W, height: 2.2mm, fill: c))
          place(top + left, dx: 0mm, dy: -TOP + 4.6mm, big-type(13pt, fill: on, unit))
          place(top + left, dx: 12mm, dy: -TOP + 6.2mm, text(size: 8.4pt, weight: 600, fill: quiet, running))
        }
      }
      for x in p { place(top + left, dx: x.x, dy: x.y, block(width: x.w, x.body)) }
    })
  }
}

// ---- Cover and opener

// People who stand on a line.
// All drawings of people have the same scale, so a bird or a child stays small.
#let tall(p) = float(read(p).match(regex("viewBox=\"\S+ \S+ \S+ ([\d.]+)\"")).captures.at(0))
#let crowd(people, high) = { let most = calc.max(..people.map(tall)); box(height: high, stack(dir: ltr, spacing: 3mm, ..people.map(p => box(height: high, align(bottom, image(p, height: high * (tall(p) / most))))))) }

#let cover(photo: none, focus: 50%, people: (), name: "", title: "", subtitle: "", level: "", state: "", color: black, size: 78pt) = page(margin: 0pt, footer: none, {
  let top-height = 196mm
  place(top + left, rect(width: W, height: H, fill: color))
  if photo != none { place(top + left, box(width: W, height: top-height, clip: true, image(photo, width: W, height: top-height, fit: "cover"))) }
  else { for (i, r) in (150mm, 115mm, 80mm).enumerate() { place(top + left, dx: W * 0.62 - r, dy: 92mm - r, circle(radius: r, fill: pale(color, 90% - i * 9%))) } }
  if people != () { place(top + right, dx: -10mm, dy: top-height - 126mm, crowd(people, 126mm)) }
  place(top + left, dy: top-height - 14mm, polygon(fill: color, (0mm, 14mm), (W, 0mm), (W, H - top-height + 14mm), (0mm, H - top-height + 14mm)))
  place(top + left, dx: L, dy: L, block(fill: sun, inset: (x: 4mm, y: 3mm), big-type(17pt, fill: rgb("#2b1d00"), level + state)))
  place(top + left, dx: L, dy: top-height + 17mm, block(width: FULL, {
    set par(leading: 0.3em, spacing: 0pt); set text(fill: white)
    big-type(size, fill: white, name)
    v(10mm)
    text(size: 18pt, weight: 700, title)
    v(3.4mm)
    text(size: 12.5pt, subtitle)
  }))
  place(bottom + left, dx: L, dy: -10mm, text(size: 10pt, weight: 700, fill: white)[Language 3.0])
})

#let opener(steps: (), unit: 1, name: [], title: [], subtitle: [], goals: (), goals-label: "", first: none, photo: none, people: (), running: "") = {
  conf.update(c => c + (running: running, steps: steps.map(x => x.skill), step: 0))
  page(margin: 0pt, footer: none, context {
    let c = accent.get()
    let high = 158mm
    if photo != none { place(top + left, box(width: W, height: high, clip: true, image(photo, width: W, height: high, fit: "cover"))) }
    else {
      place(top + left, box(width: W, height: high, fill: pale(c, 24%), clip: true, {
        place(top + left, dx: 60mm, dy: -30mm, circle(radius: 95mm, fill: pale(c, 34%)))
        place(top + left, dx: 95mm, dy: 5mm, circle(radius: 60mm, fill: pale(c, 46%)))
      }))
    }
    if people != () { place(top + right, dx: -9mm, dy: high - 106mm, crowd(people, 104mm)) }
    place(top + left, dy: high - 46mm, polygon(fill: c, (0mm, 0mm), (118mm, 9mm), (110mm, 58mm), (0mm, 52mm)))
    place(top + left, dx: L, dy: high - 34mm, block(width: 92mm, {
      set par(leading: 0.28em, spacing: 0pt)
      show heading: it => big-type(32pt, fill: white, it.body)
      heading(level: 1, title)
      v(4mm)
      text(size: 12pt, weight: 600, fill: white, subtitle)
    }))
    place(top + left, dx: L, dy: high - 53mm, block(fill: sun, inset: (x: 3.6mm, y: 2.6mm), big-type(14pt, fill: rgb("#2b1d00"), name)))
    place(top + left, dx: L, dy: high + 17mm, block(width: FULL, {
      grid(columns: (COL, COL), column-gutter: GUT,
        {
          block(below: 3.4mm, big-type(14pt, fill: c, goals-label))
          for g in goals { block(above: 0mm, below: 2.7mm, grid(columns: (6.4mm, 1fr), icon("check-fat", c, size: 4.2mm), text(size: 10.8pt, weight: 600, g))) }
        },
        for (i, x) in steps.enumerate() {
          let k = skills.at(x.skill)
          link(x.at("to", default: label-of(unit, i + 1)), block(above: 0mm, below: 1.2mm, width: 100%, height: 10.4mm, fill: pale(k.at(0), 14%), {
            place(top + left, polygon(fill: k.at(0), (0mm, 0mm), (14mm, 0mm), (11.5mm, 10.4mm), (0mm, 10.4mm)))
            place(top + left, dx: 2.6mm, dy: 1.9mm, icon(k.at(3), k.at(2), size: 6.6mm))
            place(left + horizon, dx: 17mm, block(width: COL - 19mm, { set par(leading: 0.3em, spacing: 0pt); text(size: 7.8pt, weight: 700, fill: k.at(1), x.name); h(2mm); text(size: if measure(x.title).width > COL - 38mm { 9pt } else { 10.4pt }, weight: 700, x.title) }))
          }))
        })
      if first != none { v(5mm); first }
    }))
  })
}
#let first(head: [], body) = block(width: 100%, fill: cream, inset: (x: 5mm, y: 4mm), context grid(columns: (13mm, 1fr), icon("lightbulb-filament", orange, size: 9mm), { block(below: 2mm, big-type(12pt, fill: orange, head)); body }))
#let nextup(head: [], body) = context block(width: 100%, breakable: false, fill: accent.get(), inset: 5mm, { set text(fill: white, size: 10.5pt); show strong: it => it.body; block(below: 2.2mm, big-type(13pt, fill: sun, head)); body })

// ---- A dialogue. Each line is a part, so the talk can go on in the second column.

#let tint(i, c) = (soft, pale(c, 15%), rgb("#FFF0BF"), pale(c, 28%)).at(calc.rem(i, 4))
#let face(p, i, c, size: 13mm, flip: false) = box(width: size, height: size, radius: 50%, clip: true, fill: tint(i, c), if p.face != none { scale(x: if flip { -100% } else { 100% }, image(p.face, width: size, height: size, fit: "cover")) } else { align(center + horizon, big-type(size * 0.56, fill: if i == 0 { quiet } else { c }, p.initial)) })
#let glosses(xs) = { set text(size: 7.9pt); set par(leading: 0.45em); xs.map(x => box[#text(weight: 700, x.at(0)) #text(fill: quiet, x.at(1))]).join([#h(2.2mm) ]) }
#let bubble(l, people, first) = context {
  let p = people.at(l.person); let i = l.person; let c = accent.get(); let left-side = i == first; let fill = tint(i, c)
  let say(..x) = block(..x, fill: fill, radius: 1.6mm, inset: (x: 3.2mm, y: 2.5mm), {
    set par(leading: 0.42em, spacing: 0pt)
    text(size: 7.6pt, weight: 700, fill: if i == 0 { quiet } else { c }, p.name)
    v(1.7mm)
    text(size: 11.4pt, weight: 600, l.target)
    if l.notes.len() > 0 { v(2.1mm); glosses(l.notes) }
  })
  let width = calc.min(measure(say()).width, COL - 17mm)
  let tail = polygon(fill: fill, ..if left-side { ((2.6mm, 0mm), (2.6mm, 4.4mm), (0mm, 1mm)) } else { ((0mm, 0mm), (0mm, 4.4mm), (2.6mm, 1mm)) })
  if left-side { grid(columns: (13mm, 2.6mm, width), column-gutter: (0.9mm, -0.05mm), face(p, i, c), move(dy: 3mm, tail), say(width: 100%)) }
  else { align(right, grid(columns: (width, 2.6mm, 13mm), column-gutter: (-0.05mm, 0.9mm), align: left, say(width: 100%), move(dy: 3mm, tail), face(p, i, c, flip: true))) }
}
#let talk(title: [], qr: none, translation: [], lines: (), people: ()) = {
  let start = if lines.len() > 0 { lines.at(0).person } else { 0 }
  n(headline(qr, h3(title)), glue: true)
  for (i, l) in lines.enumerate() { n(bubble(l, people, start), gap: 2.4mm, glue: i == 0) }
  if translation != [] { n(block(width: 100%, stroke: (left: 2pt + sun), inset: (left: 3.4mm, y: 0.6mm), { set text(size: 8.3pt, fill: quiet); set par(leading: 0.5em); translation }), gap: 4mm) }
}

// ---- Words

#let wordhead(title, qr) = context block(width: 100%, spacing: 0pt, fill: pale(flat.get().at(0), 24%), inset: (x: 3mm, y: 2.4mm), headline(qr, big-type(12pt, fill: accent.get(), title)))
#let wordrow(x) = context block(width: 100%, spacing: 0pt, breakable: false, inset: (x: 3mm, y: 1.75mm), stroke: (bottom: 0.6pt + pale(flat.get().at(0), 46%)), grid(columns: (29%, 1fr), column-gutter: 3mm,
  { set par(leading: 0.35em); text(size: 11pt, weight: 700, x.word); if x.reading != [] { linebreak(); text(size: 8pt, fill: quiet, x.reading) } },
  { set par(leading: 0.42em, spacing: 0.5em); x.meaning; if x.example != [] { linebreak(); text(size: 8.8pt, fill: quiet, x.example) } }))
// A list over the full width has two columns.
#let words(title: [], qr: none, items: ()) = { wordhead(title, qr); let k = calc.ceil(items.len() / 2); grid(columns: (1fr, 1fr), column-gutter: GUT, items.slice(0, k).map(wordrow).join(), items.slice(k).map(wordrow).join()) }
// A list in a column has one part for each word, so it can go on in the next column.
#let wordrows(title: [], qr: none, items: ()) = (narrow(wordhead(title, qr), glue: true), ..items.map(x => narrow(wordrow(x), gap: 0mm))).flatten()
#let wordpics(items: ()) = layout(size => {
  let k = if size.width > 120mm { calc.min(6, items.len()) } else { calc.min(3, items.len()) }
  let h = if size.width > 120mm { 30mm } else { 24mm }
  grid(columns: (1fr,) * k, column-gutter: 2.4mm, row-gutter: 3.4mm, ..items.map(x => { box(width: 100%, height: h, clip: true, image(x.photo, width: 100%, height: h, fit: "cover")); v(-1.6mm); set par(leading: 0.35em); text(size: 11pt, weight: 700, x.word); linebreak(); text(size: 8.4pt, fill: quiet, x.meaning) }))
})

// ---- Boxes

#let panel(body, fill: cream) = block(width: 100%, breakable: false, spacing: 0pt, fill: fill, inset: (x: 4mm, y: 3.6mm), body)
// A note is orange, with the mark at the corner.
#let note(title: [], body) = block(width: 100%, inset: (top: 3mm), breakable: false, {
  block(width: 100%, stroke: 1pt + orange, inset: (x: 4mm, top: 4.8mm, bottom: 3.8mm), spacing: 0pt, { block(below: 2mm, big-type(11.5pt, fill: orange, title)); body })
  place(top + left, dx: 4mm, dy: -3mm, rotate(-5deg, block(width: 6.4mm, height: 6.4mm, fill: orange, align(center + horizon, big-type(13pt, fill: white, [!])))))
})
#let big(lines: ()) = {
  set par(leading: 0.55em, spacing: 0pt)
  for (i, l) in lines.enumerate() {
    if i + 1 < lines.len() or lines.len() == 1 { block(above: 0mm, below: 3mm, box(fill: sun, outset: (x: 1.6mm, y: 1.4mm), big-type(21pt, l))) }
    else { block(above: 4mm, text(size: 11pt, weight: 600, l)) }
  }
}

// The sentence as blocks. Under each part its meaning, and below it other parts that can stand there.
// The parts that change have the strong colour, and the parts that stay are quiet. So the eye sees what to exchange.
#let pattern(target: (), gloss: (), more: (), change: ()) = context {
  let c = accent.get(); let (f, on) = flat.get()
  grid(columns: target.map(x => auto), column-gutter: 1mm,
    ..target.enumerate().map(((i, x)) => grid.cell(fill: if change.at(i) { f } else { pale(f, 18%) }, inset: (x: 3mm, y: 2.6mm), text(size: 13pt, weight: 700, fill: if change.at(i) { on } else { ink }, x))),
    ..gloss.enumerate().map(((i, x)) => grid.cell(inset: (x: 3mm, top: 1.6mm, bottom: 1mm), text(size: 7.9pt, fill: quiet, x))),
    ..more.map(row => row.enumerate().map(((i, x)) => grid.cell(inset: (x: 3mm, top: 1.6mm, bottom: 0.3mm), text(size: 11pt, weight: if change.at(i) { 700 } else { 400 }, fill: if change.at(i) { c } else { ink }, x)))).flatten())
}
#let ladder(items: ()) = context {
  let c = accent.get()
  grid(columns: (auto, 1fr), row-gutter: 1mm, ..items.map(x => (
    grid.cell(fill: pale(c, 18%), inset: (x: 3mm, y: 2.2mm), align: horizon, text(size: 11.4pt, weight: 700, x.at(0))),
    grid.cell(fill: pale(c, 6%), inset: (x: 3mm, y: 2.2mm), align: horizon, { set par(leading: 0.42em); x.at(1); if x.at(2) != [] { linebreak(); text(size: 8.8pt, fill: quiet, x.at(2)) } }))).flatten())
}
#let mistake(no: [], why: [], yes: []) = {
  let red = rgb("#C62828"); let green = rgb("#0B7A41")
  panel(fill: rgb("#F6F6F4"), { set par(leading: 0.5em); grid(columns: (6mm, 1fr), row-gutter: 2.6mm,
    text(weight: 700, fill: red, size: 13pt, sym.times), text(font: hand, size: 10.6pt, fill: quiet, strike(stroke: 1pt + red, no)),
    text(weight: 700, fill: green, size: 11pt, sym.checkmark), text(font: hand, size: 10.6pt, fill: pen, yes), [], text(size: 8.9pt, why)) })
}
#let examples(qr: none, items: ()) = context {
  let c = accent.get()
  headline(qr, for x in items { block(breakable: false, above: 0mm, below: 2.2mm, grid(columns: (4.6mm, 1fr), move(dy: 0.7mm, polygon(fill: c, (0mm, 0mm), (2mm, 1.1mm), (0mm, 2.2mm))), { set par(leading: 0.42em); text(size: 11pt, weight: 600, x.at(0)); linebreak(); text(size: 8.8pt, fill: quiet, x.at(1)) })) })
}

// The tune of a syllable on five heights.
#let tones(qr: none, items: ()) = context {
  let c = accent.get(); let n = items.len(); let cols = if n > 4 or n == 3 { 3 } else { n }
  if qr != none { block(below: 2mm, align(right, qr)) }
  let tall = 21mm; let up = 16.4mm
  grid(columns: (1fr,) * cols, column-gutter: 2.4mm, row-gutter: 4mm, ..items.map(x => {
    box(width: 100%, height: tall, fill: pale(c, 9%), layout(size => {
      let pts = x.points; let m = pts.len()
      let place-of(i) = (4mm + (size.width - 8mm) * i / calc.max(1, m - 1), tall - 2.3mm - (pts.at(i) - 1) / 4 * up)
      for g in range(5) { place(top + left, dy: tall - 2.3mm - g / 4 * up, line(length: size.width, stroke: 0.4pt + pale(c, 26%))) }
      let steps = (curve.move(place-of(0)),)
      for i in range(1, m) {
        let (x0, y0) = place-of(i - 1); let (x1, y1) = place-of(i)
        let d = (x1 - x0) / 2.4
        let s0 = if i > 1 { (y1 - place-of(i - 2).at(1)) / 2.4 / 2 } else { (y1 - y0) / 2.4 }
        let s1 = if i + 1 < m { (place-of(i + 1).at(1) - y0) / 2.4 / 2 } else { (y1 - y0) / 2.4 }
        steps.push(curve.cubic((x0 + d, y0 + s0), (x1 - d, y1 - s1), (x1, y1)))
      }
      place(top + left, curve(stroke: (paint: c, thickness: 1.9mm, cap: "round"), ..steps))
    }))
    v(-1.8mm); set par(leading: 0.35em)
    text(size: 13pt, weight: 700, x.word); h(1.4mm); text(size: 8pt, fill: quiet, x.name); linebreak(); text(size: 8.8pt, x.meaning)
  }))
}
#let say(columns: 3, qr: none, intro: [], items: ()) = { if intro != [] { block(below: 3mm, intro) }; headline(qr, context grid(columns: (1fr,) * columns, column-gutter: 3mm, row-gutter: 3mm, ..items.map(p => text(size: 11.6pt, weight: 600, p.join(text(fill: accent.get(), weight: 400)[#h(1.2mm)/#h(1.2mm)]))))) }

// ---- Exercises

#let numbered(from, xs) = context { let c = accent.get(); for (i, x) in xs.enumerate() { block(above: 0mm, below: 2.3mm, breakable: false, width: 100%, grid(columns: (5.4mm, 1fr), text(weight: 700, fill: c, str(from + i)), x)) } }
#let items(..xs) = { let xs = xs.pos(); layout(size => if size.width > 120mm and xs.len() > 3 { let k = calc.ceil(xs.len() / 2); grid(columns: (1fr, 1fr), column-gutter: GUT, numbered(1, xs.slice(0, k)), numbered(k + 1, xs.slice(k))) } else { numbered(1, xs) }) }
#let bankrow(..xs) = block(above: 3mm, below: 3mm, context { set text(size: 10pt, weight: 600); set par(leading: 1.15em); for x in xs.pos() { box(fill: pale(accent.get(), 15%), outset: (y: 1.4mm), inset: (x: 2.4mm), x); h(1.4mm, weak: false); sym.zws } })
#let practice-head(n, heard, title, qr) = headline(qr, context { let c = accent.get(); grid(columns: (8.4mm, 1fr), align: horizon, block(width: 6.4mm, height: 6.4mm, fill: flat.get().at(0), align(center + horizon, big-type(12pt, fill: flat.get().at(1), str(n)))), { if heard { icon("speaker-high", c, size: 4.4mm); h(1.4mm) }; text(size: 11pt, weight: 700, title) }) })
#let indent(body) = pad(left: 8.4mm, body)
#let practice(n: 1, heard: false, title: [], qr: none, before: none, xs: (), bank: ()) = {
  let head = practice-head(n, heard, title, qr)
  let lead = { if before != none { block(above: 0mm, below: 2.8mm, before) } }
  let bankr = if bank.len() > 0 { bankrow(..bank) } else { none }
  let body = stack(spacing: 2.6mm, head, indent({ lead; bankr; if xs.len() > 0 { items(..xs) } }))
  let k = calc.max(2, calc.ceil(xs.len() / 2))
  let parts = if xs.len() < 4 { none } else {
    let one = stack(spacing: 2.6mm, head, indent({ lead; bankr; numbered(1, xs.slice(0, k)) }))
    (narrow(one, gap: 6.4mm) + narrow(indent(numbered(k + 1, xs.slice(k))), gap: 2.3mm))
  }
  ((kind: "n", body: body, glue: false, gap: 6.4mm, parts: parts, alone: true),)
}
#let ask(head: [], body) = panel(grid(columns: (8.4mm, 1fr), icon("hand-pointing", orange, size: 5.8mm), { block(below: 2mm, big-type(11.5pt, fill: orange, head)); body }))

// ---- Reading

#let story(title: [], translation: [], qr: none, photo: none, paras: ()) = {
  n(glue: true, { if photo != none { box(width: 100%, height: 54mm, clip: true, image(photo, width: 100%, height: 54mm, fit: "cover")); v(1mm) }; headline(qr, context { set par(leading: 0.3em); big-type(18pt, fill: accent.get(), title); linebreak(); v(0.6mm); text(size: 9pt, fill: quiet, translation) }) })
  for (i, p) in paras.enumerate() { n(gap: if i == 0 { 3.4mm } else { 3.2mm }, stack(spacing: 1.7mm, text(size: 11.3pt, { set par(leading: 0.56em); p.target }), ..if p.notes.len() > 0 { (glosses(p.notes),) })) }
}
#let can(head: [], items: ()) = context { let c = skills.task.at(0); block(width: 100%, stroke: 1pt + c, inset: 4mm, { block(below: 3mm, big-type(13pt, fill: c, head)); for x in items { block(above: 0mm, below: 2.6mm, grid(columns: (6.6mm, 1fr), box(width: 3.8mm, height: 3.8mm, stroke: 1pt + c), { set par(leading: 0.42em); x.at(0); if x.at(1) != [] { linebreak(); text(weight: 600, fill: c, x.at(1)) } })) } }) }
#let photo(path, height: 54mm, caption: []) = { box(width: 100%, height: height, clip: true, image(path, width: 100%, height: height, fit: "cover")); if caption != [] { v(-1.6mm); text(size: 8.2pt, fill: quiet, caption) } }
#let photos(items: (), height: 42mm) = grid(columns: (1fr,) * items.len(), column-gutter: 3mm, ..items.map(x => photo(x.photo, height: height, caption: x.caption)))
#let plaintable(rows: ()) = context { set text(size: 9.2pt); set par(leading: 0.42em); let c = accent.get(); table(columns: rows.at(0).len(), stroke: none, inset: (x: 2.6mm, y: 1.8mm), fill: (x, y) => if y == 0 { c } else if calc.even(y) { pale(c, 9%) } else { none }, ..rows.enumerate().map(((i, r)) => r.map(x => if i == 0 { text(weight: 700, fill: white, x) } else { x })).flatten()) }

// Japanese pitch: a line over the parts of the word that are high, and a step where the voice falls.
#let pitch(qr: none, items: ()) = context {
  if qr != none { block(below: 2mm, align(right, qr)) }
  let c = accent.get()
  layout(size => grid(columns: (1fr,) * (if size.width > 120mm { 5 } else { 3 }), column-gutter: 3mm, row-gutter: 4.4mm, ..items.map(x => {
    let n = x.morae.len()
    box(inset: (top: 1mm), grid(columns: n, ..range(n).map(i => {
      let high = x.high.at(i); let next = if i + 1 < x.high.len() { x.high.at(i + 1) } else { high }
      box(inset: (x: 0.4mm, top: 1.7mm, bottom: 0.8mm), stroke: (top: if high { 1.2pt + c } else { none }, bottom: if high { none } else { 1.2pt + c }, right: if next != high { 1.2pt + c } else { none }), text(size: 11.5pt, weight: 600, x.morae.at(i)))
    })))
    v(-1.8mm); set par(leading: 0.35em)
    text(size: 9.4pt, weight: 600, x.word); h(1.2mm); text(size: 8.4pt, fill: quiet, x.meaning)
  })))
}

// Characters. The sign is large, and beside it the sound, the meaning, a help for the memory and words with it.
#let signs(items) = items.map(x => n(gap: 3.4mm, context { let c = accent.get(); grid(columns: (19mm, 1fr), column-gutter: 3.4mm,
  box(width: 19mm, height: 19mm, fill: pale(c, 10%), align(center + horizon, text(size: 38pt, fill: c, top-edge: "bounds", bottom-edge: "bounds", x.sign))),
  { set par(leading: 0.42em, spacing: 0.55em); text(size: 11pt, weight: 700, x.reading); h(1.6mm); x.meaning; if x.about != [] { parbreak(); text(size: 8.8pt, fill: quiet, x.about) }; if x.more != [] { parbreak(); text(size: 9.6pt, weight: 600, x.more) } }) }))
#let sources(head: [], body) = { label(head); v(1.6mm, weak: false); set text(size: 7.9pt, fill: quiet); set par(leading: 0.45em, spacing: 0.6em); body }

// Two cards for two people. Each one sees only one side.
#let role(items: ()) = context grid(columns: (1fr,) * calc.min(2, items.len()), gutter: GUT, ..items.enumerate().map(((i, x)) => { let c = if calc.even(i) { accent.get() } else { orange }; block(width: 100%, fill: pale(c, 11%), { block(width: 100%, spacing: 0pt, fill: c, inset: (x: 4mm, y: 2.4mm), big-type(12pt, fill: white, x.at(0))); block(inset: 4mm, spacing: 0pt, x.at(1)) }) }))

// Things from life: a sign, a menu, a ticket, a message on a phone.
#let real(kind: "sign", title: [], rows: ()) = align(center, {
  set par(leading: 0.42em, spacing: 0.6em)
  let line-of(r, size, ..more) = grid(columns: (1fr, auto), column-gutter: 3mm, text(size: size, weight: 600, r.at(0)), text(size: size, weight: 600, ..more, r.at(1, default: [])))
  if kind == "sign" { for r in rows { block(above: 0mm, below: 2mm, fill: rgb("#0B5CAD"), inset: 1mm, block(stroke: 1pt + white, inset: (x: 7mm, y: 4mm), { set text(fill: white); text(size: 16pt, weight: 700, r.at(0)); if r.at(1, default: []) != [] { linebreak(); text(size: 10pt, r.at(1)) } })) } }
  else if kind == "menu" { block(width: 78mm, fill: rgb("#26352F"), inset: 1.6mm, block(width: 100%, stroke: 0.8pt + rgb("#C9B27A"), inset: 5mm, align(left, { set text(fill: rgb("#fff6e3")); block(below: 4mm, big-type(17pt, fill: sun, title)); for r in rows { block(above: 0mm, below: 2.6mm, line-of(r, 11.4pt, fill: sun)) } }))) }
  else if kind == "chat" { context block(width: 74mm, radius: 4mm, fill: rgb("#20242A"), inset: (x: 1.8mm, y: 4mm), block(width: 100%, fill: soft, align(left, { block(width: 100%, spacing: 0pt, fill: white, inset: (x: 3.4mm, y: 2.6mm), text(size: 9.6pt, weight: 700, title)); block(width: 100%, inset: 3.4mm, { for r in rows { let mine = r.at(1, default: []) != []; align(if mine { right } else { left }, block(above: 0mm, below: 1.8mm, radius: 1.6mm, fill: if mine { accent.get() } else { white }, inset: (x: 3mm, y: 2.1mm), text(size: 10.4pt, weight: 500, fill: if mine { white } else { ink }, align(left, r.at(0))))) } }) }))) }
  else if kind == "ticket" { block(width: 80mm, fill: soft, align(left, { block(width: 100%, spacing: 0pt, fill: ink, inset: (x: 5mm, y: 3mm), text(size: 11.4pt, weight: 700, fill: white, title)); block(width: 100%, inset: (x: 5mm, y: 4.4mm), { for r in rows { block(above: 0mm, below: 2.2mm, line-of(r, 11pt)) } }) })) }
  else { rotate(-1.2deg, block(width: 76mm, fill: rgb("#FFEE9E"), inset: 5.4mm, align(left, { set text(font: hand); if title != [] { block(below: 3.4mm, text(size: 11.4pt, weight: 700, title)) }; for r in rows { block(above: 0mm, below: 2.4mm, line-of(r, 10.4pt)) } }))) }
})

// Lines to write on. The start of the text helps.
#let writing(title: [], start: [], lines: 5, body) = {
  context grid(columns: (8.4mm, 1fr), align: horizon, icon("pencil-line", accent.get(), size: 6.4mm), text(size: 11pt, weight: 700, title)); v(-0.6mm); body
  context block(width: 100%, above: 3.6mm, below: 0mm, fill: pale(accent.get(), 7%), inset: (x: 4mm, top: 4mm, bottom: 5mm), { if start != [] { text(font: hand, size: 10.8pt, fill: pen, start) }; for i in range(lines) { block(above: 0mm, below: 0mm, width: 100%, height: 7.6mm, stroke: (bottom: 0.7pt + pale(accent.get(), 50%))) } })
}
#let puzzle(title: [], hint: [], grid-rows: (), words: ()) = context {
  let c = accent.get(); let n = grid-rows.at(0).len(); let cell = calc.min(6.2mm, 52mm / n)
  grid(columns: (8.4mm, 1fr), align: horizon, icon("magnifying-glass", c, size: 6.2mm), text(size: 11pt, weight: 700, title)); v(-0.6mm)
  if hint != [] { block(above: 0mm, below: 3mm, hint) }
  grid(columns: (auto, 1fr), column-gutter: 4mm,
    block(fill: flat.get().at(0), inset: 1mm, grid(columns: (cell,) * n, rows: cell, align: center + horizon, fill: white, gutter: 0.4mm, ..grid-rows.flatten().map(x => text(size: 10pt, weight: 600, x)))),
    { set par(leading: 0.4em); for w in words { block(above: 0mm, below: 2mm, grid(columns: (4.8mm, 1fr), box(width: 2.8mm, height: 2.8mm, stroke: 0.9pt + c), text(size: 9.4pt, w))) } })
}
#let smile(title: [], body) = panel(grid(columns: (11mm, 1fr), icon("smiley-wink", orange, size: 8mm), { if title != [] { block(below: 2mm, big-type(11.5pt, fill: orange, title)) }; body }))

// ---- The front and the end of the book

#let toc(units) = for x in units { link(label-of(x.unit, 1), context { let (c, on) = flat.get(); block(width: 100%, above: 0mm, below: 2.6mm, breakable: false, fill: pale(c, 10%), {
  let text-of = grid(columns: (1fr, 1.25fr), column-gutter: 6mm, align: horizon, { set par(leading: 0.35em); big-type(14.5pt, x.title); linebreak(); text(size: 9.4pt, fill: quiet, x.subtitle) }, { set par(leading: 0.4em); set text(size: 8.8pt); for g in x.goals { block(above: 0mm, below: 1.3mm, grid(columns: (4.4mm, 1fr), icon("check-fat", c, size: 2.8mm), g)) } })
  let high = calc.max(20mm, measure(block(width: FULL - 32mm, text-of)).height + 6mm)
  place(top + left, polygon(fill: c, (0mm, 0mm), (20mm, 0mm), (15mm, high), (0mm, high)))
  place(top + left, dx: 4.8mm, dy: high / 2 - 3.4mm, big-type(24pt, fill: on, str(x.unit)))
  block(width: 100%, height: high, inset: (left: 25mm, right: 5mm), align(horizon, text-of))
}) }) }
#let cast(items: ()) = grid(columns: (1fr,) * 2, column-gutter: GUT, row-gutter: 6mm, ..items.map(p => context { let c = accent.get(); block(breakable: false, width: 100%, grid(columns: (24mm, 1fr), column-gutter: 4mm, box(width: 24mm, height: 24mm, clip: true, fill: pale(c, 20%), radius: 50%, if p.face != none { image(p.face, width: 24mm, height: 24mm, fit: "cover") } else { align(center + horizon, big-type(30pt, fill: c, p.initial)) }), { set par(leading: 0.45em); big-type(15pt, fill: c, p.name); if p.age != "" { h(2mm); text(size: 9pt, fill: quiet, p.age) }; linebreak(); v(0.6mm); text(size: 9.4pt, p.about) })) }))
#let part(body) = { show heading: it => context big-type(26pt, fill: accent.get(), it.body); block(below: 6mm, heading(level: 1, body)) }
#let answers(title: [], items: ()) = block(breakable: false, above: 3.6mm, below: 0mm, { text(weight: 700, title); for (i, x) in items.enumerate() { block(above: 1.4mm, below: 0mm, grid(columns: (4.6mm, 1fr), context text(weight: 700, fill: accent.get(), str(i + 1)), { set par(leading: 0.45em); x })) } })
#let wordlist(items: ()) = {
  set text(size: 8.6pt); set par(leading: 0.42em)
  let k = calc.max(1, calc.ceil(items.len() / 4))
  let entry(x) = block(above: 0mm, below: 1.9mm, breakable: false, { text(weight: 700, size: 9.4pt, x.at(0)); if x.at(1) != [] { h(1mm); text(fill: quiet, x.at(1)) }; h(1.4mm); x.at(2); h(1.4mm); context text(size: 7.4pt, weight: 700, fill: accent.get(), x.at(3)) })
  if items.len() < 200 { grid(columns: (1fr,) * 4, column-gutter: 5mm, ..items.chunks(k).map(c => c.map(entry).join())) } else { columns(4, gutter: 5mm, items.map(entry).join()) }
}
