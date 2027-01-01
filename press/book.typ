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
// Hangul has its own fonts: Noto Sans KR for the text, Poor Story for the hand. They draw Hangul only, so all other signs stay as they are.
#let hangul(font) = (name: font, covers: regex("[\u{1100}-\u{11ff}\u{3130}-\u{318f}\u{ac00}-\u{d7a3}]"))
// Devanagari and Khmer: Noto Sans for the text, Baloo 2 and Noto Sans Khmer for titles, Playpen Sans Deva and Fasthand for the hand.
#let deva(font) = (name: font, covers: regex("[\u{0900}-\u{097f}]"))
#let khmer(font) = (name: font, covers: regex("[\u{1780}-\u{17ff}]"))
// A font for Latin letters must not touch a sign of these scripts, or a vowel sign before its letter (U+17C1, U+17C2, U+093F) is an empty circle. Baloo 2 has Devanagari of its own.
#let latin(font) = (name: font, covers: regex("[^\u{0900}-\u{097f}\u{1780}-\u{17ff}]"))
#let not-khmer(font) = (name: font, covers: regex("[^\u{1780}-\u{17ff}]"))
#let sans = (latin("Source Sans 3"), hangul("Noto Sans KR"), deva("Noto Sans Devanagari"), khmer("Noto Sans Khmer"), cjk, "Klee One", "LXGW WenKai GB")
#let display = (not-khmer("Baloo 2"), hangul("Noto Sans KR"), khmer("Noto Sans Khmer"), cjk, "Klee One", "LXGW WenKai GB")
#let hand = (latin("Playpen Sans"), hangul("Poor Story"), deva("Playpen Sans Deva"), khmer("Fasthand"), cjk, "Klee One", "LXGW WenKai GB")
#let kana(body) = text(font: ("Klee One", "LXGW WenKai GB"), body)   // Japanese in a book for people who read Chinese

// ！ and ？ before a closing bracket: Typst cuts the right half of the mark. Klee One has the mark in the middle, so it keeps its room as in Japanese, and LXGW WenKai GB gets a little room back.
#let before-bracket(x) = context if "klee one" in lower(repr(text.font)).split("lxgw").first() { text(lang: "ja", x) } else { text(tracking: 0.12em, x) }

#let line-grey = rgb("#d5dade")
#let pale(c, p) = color.mix((c, p), (white, 100% - p), space: rgb)
// The lines of a title stand close together. A letter with a mark above or below it (Ý, Ổ, ế, ệ) takes its real height, so the mark does not touch the line or the label next to it.
#let with-marks(body) = {
  show regex("[\\p{Lu}&&\\p{Latin}&&[^A-Z]]|[ấầẩẫắằẳẵếềểễốồổỗ]"): set text(top-edge: "bounds")
  show regex("[ạặậẹệịọộợụựỵẠẶẬẸỆỊỌỘỢỤỰỴ]"): set text(bottom-edge: "bounds")
  body
}
#let tight-type(size, fill: ink, body) = text(font: display, size: size, weight: 800, fill: fill, hyphenate: false, body)      // for the guide, where each page has its own room for the marks
#let big-type(size, fill: ink, body) = tight-type(size, fill: fill, with-marks(body))
#let small(body) = text(size: 7.9pt, body)

// These two scripts have signs above and below the line, so a line needs more room below it: `deep` for each script. A text with exact edges keeps them.
#let tall-script = regex("[\u{0900}-\u{097f}\u{1780}-\u{17ff}]")
#let deep(room, body) = context if text.bottom-edge == "baseline" { text(bottom-edge: -room, body) } else { body }

#let tall-book = state("tall", false)

// `target` is the language that the book teaches, if its script needs rules of its own.
#let book(lang: "en", target: none, title: "", author: "", color: rgb("#0A6C63"), tfont: (), body) = {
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
  show regex("[！？]+[」』）》〉】]"): before-bracket
  show regex("[\u{AC00}-\u{D7A3}]+[.,?!]*"): box       // a line does not end inside a Korean word
  show: it => if target == none { it } else {
    tall-book.update(true)
    show regex("[\u{0900}-\u{097f}\u{200c}\u{200d}]+"): x => deep(0.33em, x)
    show regex("[\u{1780}-\u{17ff}\u{200c}\u{200d}]+[.,?!]*"): x => box(deep(0.46em, x))       // the writer puts U+200B between the words, and a line ends only there
    it
  }
  paint(color)
  body
}

// The language of the book inside other text. In a title it keeps the weight of the title.
#let t(body) = context text(weight: if text.weight in ("bold", "extrabold", "black") { text.weight } else { 600 }, body)
#let key(body) = box(fill: soft, inset: (x: 2.5pt), outset: (y: 2.5pt), text(size: 0.94em, body))
#let blank(n) = box(width: n * 1.6mm + 8mm, height: 0.8em, stroke: (bottom: 0.7pt + quiet))
#let writeline = block(width: 100%, height: 4.6mm, stroke: (bottom: 0.7pt + quiet))
#let rb(base, reading, after: none) = context {
  let r = text(font: sans, size: 0.58em, weight: 500, reading)
  let own = measure(base).width
  let w = calc.max(measure(r).width + 0.28em.to-absolute(), own)     // two readings do not touch
  let up = if base.contains(tall-script) { 0.34em } else { 0em }       // signs above the headline or above a Khmer consonant
  if after == none { return box(width: w, inset: (top: 0.62em + up), { place(top + center, dy: -0.7em - up, r); align(center, base) }) }
  let end = (w - own) / 2 + measure({ base; after }).width + 0.1pt      // the marks after the word stay at the word, also under a wide reading
  box(width: calc.max(w, end), inset: (top: 0.62em + up), { place(top + left, dy: -0.7em - up, box(width: w, align(center, r))); h((w - own) / 2); base; after })
}
#let label(body, fill: none) = context text(size: 8.2pt, weight: 700, fill: if fill == none { accent.get() } else { fill }, body)
#let qrcode(svg, url, body) = link(url, box(width: 11mm, image(bytes(svg), format: "svg", width: 11mm)))
// A title with the code for the sound at its right side.
#let headline(qr, body) = if qr == none { body } else { grid(columns: (1fr, 11mm), column-gutter: 3mm, align: horizon, body, qr) }

#let h2(body, qr: none) = block(sticky: true, above: 8mm, below: 4mm, { set par(leading: 0.36em); context big-type(20pt, fill: accent.get(), body) })
#let h3(body) = block(sticky: true, above: 5mm, below: 3.4mm, { set par(leading: 0.3em); context big-type(13.5pt, fill: accent.get(), body) })

// ---- The parts of a page

// `chain` is the kind of a block that has many items, so `flow` knows where a cut is bad. `tail` is a last item that can stand alone. `large` is the same item for a page with much room.
#let n(body, glue: false, gap: 5.6mm, parts: none, alone: false, chain: none, tail: false, large: none) = ((kind: "n", body: body, glue: glue, gap: gap, parts: parts, alone: alone, chain: chain, tail: tail, large: large),)
// `hold` keeps a wide part on the page of the columns after it.
#let w(body, glue: false, gap: 5.6mm, hold: false) = ((kind: "w", body: body, glue: glue, gap: gap, parts: none, alone: false, hold: hold),)
#let a(body, glue: false, gap: 5.6mm) = ((kind: "a", body: body, glue: glue, gap: gap, parts: none, alone: false),)
#let narrow = n   // for functions that have their own n
#let label-of(unit, n) = std.label("u" + str(unit) + "-" + str(n))
#let step(unit: 1, n: 0, skill: "listen", name: [], title: []) = ((kind: "step", unit: unit, n: n, skill: skill, name: name, title: title),)

// The head of a step: one tile of colour with the icon, and the title on white paper.
#let band-high(s, top) = if top { 31mm } else { 15mm }
#let band(s, high, top: false) = {
  let k = skills.at(s.skill)
  conf.update(c => c + (step: s.n)); accent.update(k.at(1)); flat.update((k.at(0), k.at(2)))
  [#metadata(none) #label-of(s.unit, if s.n > 0 { str(s.n) } else { s.skill })]
  block(width: FULL, height: high, {
    set par(leading: 0.3em, spacing: 0pt)
    place(bottom + left, dy: -2mm, block(width: 12.6mm, height: 12.6mm, fill: k.at(0), align(center + horizon, icon(k.at(3), k.at(2), size: 9mm))))
    place(bottom + left, dx: 17mm, dy: -2mm, block(width: FULL - 17mm, height: 12.6mm, align(horizon, context {
      text(size: 8.6pt, weight: 700, fill: quiet, if s.n > 0 [#s.n #h(0.6mm) #s.name] else { s.name })
      v(2.6mm)
      big-type(19pt, fill: k.at(1), s.title)
    })))
  })
}

// Lined space for the words of the learner, at the end of a unit that leaves much of its last page free.
#let own-lines(title, high) = {
  block(width: 100%, spacing: 0pt, stroke: (top: 1.6pt + line-grey), inset: (top: 3.4mm), big-type(13pt, fill: quiet, title))
  grid(columns: (1fr, 1fr), column-gutter: GUT, ..range(2).map(_ => for i in range(calc.floor((high - 9mm) / 9mm)) { block(spacing: 0pt, width: 100%, height: 9mm, stroke: (bottom: 0.6pt + rgb("#c6ccd1"))) }))
}

// What it costs to cut a block: between the two columns of a page, between two pages, and more if fewer than two items stand alone.
#let cuts = (talk: (3, 30, 12), words: (6, 160, 12), story: (1, 12, 6), signs: (1, 4, 14), strokes: (1, 8, 20), parts: (0, 16, 0))

// Sets the parts of a unit on pages. It tries all good places for the end of a page and takes the way with few pages, equal pages, and few cuts in a block. The numbers in it are in mm.
#let flow(unit: "", running: [], own: none, extra: none, items) = context {
  let high(body, width) = measure(block(width: width, body)).height / 1mm
  let area = AREA / 1mm
  // 1. A very long exercise becomes parts. Things that must stay together become one group.
  let list = ()
  for x in items {
    if x.kind == "n" and x.parts != none and high(x.body, COL) > 105 { list += x.parts } else { list.push(x) }
  }
  let atoms = ()       // a step, a wide part, or a group for a column
  let pending = ()
  for (i, x) in list.enumerate() {
    if x.kind == "step" { atoms.push((kind: "step", step: x, h: 0, gap: 0, chain: none, hold: false)); continue }
    if x.kind == "a" { x.kind = if measure(x.body).width > COL { "w" } else { "n" } }
    pending.push(x)
    if x.glue and i + 1 < list.len() and list.at(i + 1).kind != "step" { continue }
    let wide = pending.any(p => p.kind == "w")
    let set-all(of) = for (j, p) in pending.enumerate() { if j > 0 { v(p.gap, weak: false) }; block(spacing: 0pt, width: 100%, of(p)) }
    let body = set-all(p => p.body)
    let (first, last) = (pending.first(), pending.last())
    let g = (kind: if wide { "w" } else { "n" }, body: body, gap: first.gap / 1mm, alone: last.alone, hold: last.at("hold", default: false), chain: last.at("chain", default: none), tail: last.at("tail", default: false), at: 0, of: 1, h: high(body, if wide { FULL } else { COL }))
    if g.alone { g.insert("wide", high(body, FULL)) }
    if pending.any(p => p.at("large", default: none) != none) { let more = set-all(p => if p.at("large", default: none) != none { p.large } else { p.body }); g.insert("large", (body: more, h: high(more, COL))) }
    // The place of the group in its block.
    if g.chain != none and pending.len() == 1 and atoms.len() > 0 and atoms.last().chain == g.chain { g.at = atoms.last().at + 1 }
    pending = ()
    atoms.push(g)
  }
  let many = atoms.len()
  for i in range(many).rev() { let g = atoms.at(i); if g.chain != none { atoms.at(i).of = if i + 1 < many and atoms.at(i + 1).chain == g.chain and atoms.at(i + 1).at > 0 { atoms.at(i + 1).of } else { g.at + if g.tail { 0 } else { 1 } } } }
  // The cost of a cut before a group. `way` is 0 for a column and 1 for a page.
  let cut(i, way) = {
    let g = atoms.at(i)
    if g.kind == "step" { return 0 }
    if i > 0 and (atoms.at(i - 1).kind == "step" or atoms.at(i - 1).hold) { return 200 }
    if g.chain == none or g.at == 0 { return if way == 0 { 0 } else if g.h < 18 { 30 } else { 6 } }      // a short remark stays on the page of the thing that it is about
    let c = cuts.at(g.chain)
    if g.tail { return if way == 0 { 0 } else { 25 } }
    c.at(way) + if calc.min(g.at, g.of - g.at) < 2 { c.at(2) * (1 + 2 * way) } else { 0 }
  }
  let column-cut = range(many).map(i => cut(i, 0))
  let page-cut = range(many).map(i => cut(i, 1))
  // 2. The pages. `s` makes the gaps smaller for a unit that runs a little over.
  let plan(s) = {
    let gaps = atoms.map(g => g.gap * s)
    let sum = (0,); for (i, g) in atoms.enumerate() { sum.push(sum.last() + g.h + gaps.at(i)) }
    let total(a, b) = if b <= a { 0 } else { sum.at(b) - sum.at(a) - gaps.at(a) }
    // The groups a to b in two columns: where the second column starts, and the height. The best cut is near the middle.
    let columns-of(a, b, room) = {
      if b == a + 1 { let g = atoms.at(a); let h = if g.alone { g.wide } else { g.h }; return if h <= room { (b, h) } }
      let best = none
      for k in range(a + 1, b + 1) {
        let (left, right) = (total(a, k), total(k, b)); let m = calc.max(left, right)
        if m <= room {
          let score = m + (if k < b { column-cut.at(k) } else { 0 }) + calc.max(0, right - left) * 0.2
          if best == none or score < best.at(2) { best = (k, m, score) }
        }
        if left > room { break }
      }
      best
    }
    // All pages that start at i, as (end, height, segments).
    let from(i) = {
      let out = (); let y = 0; let run = none; let base = 0; let segs = (); let top-of-step = none
      for j in range(i, many) {
        let x = atoms.at(j); let here = segs; let end = y
        if x.kind == "n" {
          if run == none { run = j; base = y }
          let gap = if base == 0 { 0 } else { calc.max(5.6 * s, gaps.at(run)) }
          let found = columns-of(run, j + 1, if j == i { 10000 } else { area - base - gap })
          if found == none { break }
          end = base + gap + found.at(1)
          here.push((kind: "run", y: base + gap, a: run, k: found.at(0), b: j + 1))
        } else {
          if run != none { segs = out.last().at(2); run = none; here = segs }
          if x.kind == "step" { let gap = if y == 0 { -TOP / 1mm } else { 9 * s }; top-of-step = y; end = y + gap + band-high(x.step, y == 0mm or y == 0) / 1mm; here.push((kind: "step", y: y + gap, a: j)) }
          else { let gap = if y == 0 { 0 } else { gaps.at(j) }; end = y + gap + x.h; here.push((kind: "w", y: y + gap, a: j)) }
          if end > area and j > i { break }
          segs = here
        }
        y = end
        out.push((j + 1, end, here, top-of-step))
      }
      out
    }
    let best = (none,) * (many + 1); best.at(0) = (0, none, none)
    for i in range(many) {
      if best.at(i) == none { continue }
      let pages = from(i)
      for (n, p) in pages.enumerate() {
        let (j, y, segs, step) = p
        if y < area * 0.4 and j < many and n + 1 < pages.len() { continue }
        let free = calc.max(0, 1 - y / area)
        let cost = best.at(i).at(0) + 25 + 100 * free * free
        if j < many { cost += page-cut.at(j); if step != none and step > 0 and y - step < 70 { cost += 25 } }
        if best.at(j) == none or cost < best.at(j).at(0) { best.at(j) = (cost, i, (y, segs)) }
      }
    }
    let path = (); let j = many
    while j > 0 { let (_, i, page) = best.at(j); path.push(page); j = i }
    (best.last().at(0), path.rev())
  }
  if many == 0 { return }
  let (cost, path) = plan(1)
  let (tight-cost, tight) = plan(0.8)
  let s = 1
  if tight-cost + 12 < cost { path = tight; s = 0.8 }
  // 3. Put the parts on each page. A page with free space gets larger gaps, up to a limit.
  let last = path.len() - 1
  let running-head = context place(top + left, dy: -TOP + 7mm, { big-type(10pt, fill: accent.get(), unit); h(2.4mm); text(size: 8.4pt, fill: quiet, running) })
  let own-at(y, least: 52) = if own != none and area - y > least { place(top + left, dy: (y + 12) * 1mm, block(width: FULL, own-lines(own, (area - y - 12) * 1mm))) }
  for (i, (y, segs)) in path.enumerate() {
    // Signs are larger if all signs of the list are on this page and the page has room for them. The signs to write come before the signs to read.
    let runs = segs.filter(g => g.kind == "run")
    let signs = runs.map(g => range(g.a, g.b)).flatten().filter(k => "large" in atoms.at(k))
    let write = signs.filter(k => atoms.at(k).chain == "strokes")
    if write.len() > 0 { signs = write }
    let growth-of(a, b) = signs.filter(k => a <= k and k < b).map(k => atoms.at(k).large.h - atoms.at(k).h).sum(default: 0)
    let long(a, b) = range(a, b).map(k => atoms.at(k).h + if k > a { atoms.at(k).gap * s } else { 0 }).sum(default: 0)
    // A sign grows and a word does not, so the second column of a run with large signs can start at another place. `was` is the height of the run before.
    let after(g, k) = calc.max(long(g.a, k) + growth-of(g.a, k), long(k, g.b) + growth-of(k, g.b))
    let grow(g) = {
      if g.kind != "run" or growth-of(g.a, g.b) == 0 { return g }
      let score(k) = after(g, k) + if k < g.b { column-cut.at(k) } else { 0 }
      (..g, was: calc.max(long(g.a, g.k), long(g.k, g.b)), k: range(g.a + 1, g.b + 1).fold(g.k, (best, k) => if score(k) < score(best) { k } else { best }))
    }
    let larger = segs.map(grow)
    let growth = larger.filter(g => "was" in g).map(g => after(g, g.k) - g.was).sum(default: 0)
    let large = signs.len() > 0 and signs.len() == atoms.at(signs.first()).of and y + growth < area - 10
    if large { segs = larger }
    if large { y += growth }
    let gaps(a, b) = range(a + 1, b).filter(k => atoms.at(k).gap > 0).len()
    let units = segs.map(g => if g.kind == "run" { calc.max(gaps(g.a, g.k), gaps(g.k, g.b)) } else { 0 }).sum(default: 0) + 2.5 * (segs.len() - 1)
    let more = if units == 0 { 0 } else { calc.min(if i == last and own != none { 1.6 } else if y < area * 0.75 { 4.6 } else { 3 }, 0.8 * calc.max(0, area - y) / units) }
    let out = (); let down = 0
    for (n, g) in segs.enumerate() {
      if n > 0 { down += 2.5 * more }
      let top = g.y + down
      if g.kind == "step" { out.push((x: 0mm, y: top * 1mm, w: FULL, body: band(atoms.at(g.a).step, band-high(atoms.at(g.a).step, n == 0), top: n == 0))) }
      else if g.kind == "w" { out.push((x: 0mm, y: top * 1mm, w: FULL, body: atoms.at(g.a).body)) }
      else {
        let grown = 0
        for (x, a, b) in ((0mm, g.a, g.k), (COL + GUT, g.k, g.b)) {
          let at = top
          for k in range(a, b) {
            let one = atoms.at(k); if large and k in signs { one += one.large }
            if k > a { at += one.gap * s + if one.gap > 0 { more } else { 0 } }
            out.push((x: x, y: at * 1mm, w: if g.b == g.a + 1 and one.alone { FULL } else { COL }, body: one.body))
            at += one.h
          }
          grown = calc.max(grown, gaps(a, b) * more + if "was" in g { long(a, b) + growth-of(a, b) - g.was } else { 0 })
        }
        down += grown
      }
    }
    if i > 0 { pagebreak() }
    block(width: FULL, height: AREA - 0.2mm, spacing: 0pt, {
      if segs.first().kind != "step" {
        // The head of a page that continues a step.
        running-head
      }
      for x in out { place(top + left, dx: x.x, dy: x.y, block(width: x.w, x.body)) }
      if i == last {
        // The word page stands below the end of the unit when the page has the room. Else it has a page of its own.
        let used = y + down
        let room = if extra == none { 52 } else { 75 }      // mm for the lines for own words: under a word page, 6 lines or none
        if extra != none and used + 14 + high(extra(false), FULL) <= area { place(top + left, dy: (used + 14) * 1mm, block(width: FULL, extra(false))); used += 14 + high(extra(false), FULL); extra = none }
        if extra == none { own-at(used, least: room) }
      }
    })
  }
  if extra != none {
    let body = if high(extra(false), FULL) <= area { extra(false) } else { extra(true) }
    let used = high(body, FULL)
    assert(used <= area, message: "the word page of unit " + unit + " is longer than one page by " + str(calc.round(used - area)) + " mm")
    pagebreak()
    block(width: FULL, height: AREA - 0.2mm, spacing: 0pt, { place(top + left, block(width: FULL, body)); running-head; own-at(used, least: 75) })
  }
}

// ---- Cover and opener

// People who stand on a line.
// All drawings of people have the same scale, so a bird or a child stays small.
#let tall(p) = float(read(p).match(regex("viewBox=\"\S+ \S+ \S+ ([\d.]+)\"")).captures.at(0))
#let crowd(people, high) = { let most = calc.max(..people.map(tall)); box(height: high, stack(dir: ltr, spacing: 3mm, ..people.map(p => box(height: high, align(bottom, image(p, height: high * (tall(p) / most))))))) }

// The same row, but never wider than the room.
#let crowd-in(people, high, room) = context { let wide = measure(crowd(people, high)).width; crowd(people, if wide > room { high * (room / wide) } else { high }) }

// The cover is the one page with a full colour. The name of the language is as wide as the page allows. The people stand in front of a disc: one at the first level, two at the second, then three.
// A book whose people have no drawings yet shows its level on the disc.
#let fit(most, room, high, make) = context {
  let size = most
  while size > 40pt and (measure(make(size)).width > room or measure(make(size)).height > high) { size -= 2pt }
  make(size)
}
// Two or three people stand close together, so that they are large.
#let close-crowd(people, high, gap: -0.1) = { let most = calc.max(..people.map(tall)); box(height: high, stack(dir: ltr, spacing: high * gap, ..people.map(p => box(height: high, align(bottom, image(p, height: high * (tall(p) / most))))))) }
#let cover(people: (), name: "", title: "", subtitle: "", level: "", volume: "", author: "", color: black, gap: -0.1) = page(margin: 0pt, footer: none, {
  let stands = people != ()
  place(top + left, rect(width: W, height: H, fill: color))
  place(bottom + center, dy: 40mm, circle(radius: 96mm, fill: pale(color, 78%)))
  if stands { place(bottom + center, context { let wide = measure(close-crowd(people, 142mm, gap: gap)).width; close-crowd(people, 142mm * calc.min(1, (W - 8mm) / wide), gap: gap) }) }
  else if level != "" { place(bottom + center, dy: -34mm, text(font: display, size: 230pt, weight: 800, fill: white, level)) }
  place(top + left, dx: L, dy: 16mm, block(width: FULL, {
    set par(leading: 0.24em, spacing: 0pt); set text(fill: white)
    block(width: 100%, height: if stands { 50mm } else { 19mm }, {
      place(top + left, { text(size: 16pt, weight: 700, author); v(2.8mm); text(size: 12pt)[Language 3.0]; if volume != "" { v(5mm); text(size: 20pt, weight: 700, fill: if stands { sun } else { white }, volume) } })
      if stands { place(top + right, dx: 2mm, text(font: display, size: 200pt, weight: 800, fill: sun, top-edge: "cap-height", bottom-edge: "baseline", level)) }
    })
    v(if stands { 9mm } else if volume != "" { 15mm } else { 11mm })
    fit(136pt, FULL, 80mm, x => big-type(x, fill: white, text(top-edge: "bounds", bottom-edge: "bounds", name)))
    v(9mm)
    text(size: 23pt, weight: 700, with-marks(title))
    v(4mm)
    text(size: 16pt, with-marks(subtitle))
  }))
})

#let opener(steps: (), unit: 1, name: [], title: [], subtitle: [], goals: (), goals-label: "", first: none, people: (), running: "") = {
  conf.update(c => c + (running: running, steps: steps.map(x => x.skill), step: 0))
  page(margin: 0pt, footer: none, context {
    let c = accent.get()
    let below = {
      grid(columns: (COL, COL), column-gutter: GUT,
        {
          block(below: 3.4mm, big-type(14pt, fill: c, goals-label))
          for g in goals { block(above: 0mm, below: 2.7mm, grid(columns: (6.4mm, 1fr), icon("check-fat", c, size: 4.2mm), text(size: 10.8pt, weight: 600, g))) }
        },
        for (i, x) in steps.enumerate() {
          let k = skills.at(x.skill)
          link(x.at("to", default: label-of(unit, i + 1)), block(above: 0mm, below: 2mm, width: 100%, height: 8.4mm, {
            place(top + left, block(width: 8.4mm, height: 8.4mm, fill: k.at(0), align(center + horizon, icon(k.at(3), k.at(2), size: 6mm))))
            place(left + horizon, dx: 11.6mm, block(width: COL - 12mm, { set par(leading: 0.3em, spacing: 0pt); text(size: 7.8pt, weight: 700, fill: k.at(1), x.name); h(2mm); text(size: if measure(x.title).width > COL - 32mm { 9pt } else { 10.4pt }, weight: 600, x.title) }))
          }))
        })
      if first != none { v(5mm); first }
    }
    let above = block(width: FULL, {
      set par(leading: 0.28em, spacing: 0pt)
      text(size: 11pt, weight: 700, fill: c, name)
      v(if tall-book.get() { 9mm } else { 5mm })
      show heading: it => big-type(44pt, fill: c, it.body)
      heading(level: 1, title)
      v(5mm)
      text(size: 14pt, weight: 600, with-marks(subtitle))
    })
    // The people stand on a line over the full page. The line goes up if the part below it needs more room.
    let high = calc.min(158mm, H - 12mm - 12mm - measure(block(width: FULL, below)).height)
    place(top + left, dx: L, dy: 22mm, above)
    if people != () { place(top + left, dx: L, block(width: FULL, height: high, align(bottom + right, crowd-in(people, calc.min(78mm, high - 28mm - measure(above).height), FULL)))) }
    place(top + left, dy: high, line(length: W, stroke: 1.2pt + ink))
    place(top + left, dx: L, dy: high + 12mm, block(width: FULL, below))
  })
}
#let first(head: [], body) = block(width: 100%, stroke: (top: 0.8pt + line-grey), inset: (top: 5mm), context grid(columns: (13mm, 1fr), icon("lightbulb-filament", orange, size: 9mm), { block(below: 2mm, big-type(12pt, fill: orange, head)); body }))
#let recall(head: [], about: [], items: ()) = context block(width: 100%, stroke: (top: 0.8pt + line-grey), inset: (top: 5mm), {
  let c = accent.get()
  block(below: 3mm, { big-type(12pt, fill: c, head); h(3mm); text(size: 9pt, fill: quiet, about) })
  grid(columns: (1fr, 1fr), column-gutter: GUT, row-gutter: 3mm, ..items.enumerate().map(((i, x)) => grid(columns: (5.4mm, 1fr), text(weight: 700, fill: c, str(i + 1)), x)))
})
#let nextup(head: [], body) = context block(width: 100%, breakable: false, stroke: (top: 1.6pt + accent.get()), inset: (top: 3.4mm), { set text(size: 10.5pt); show strong: it => it.body; block(below: 3mm, big-type(13pt, fill: accent.get(), head)); body })

// ---- A dialogue. Each line is a part, so the talk can go on in the second column.

#let tint(i, c) = (soft, pale(c, 9%), rgb("#F8F6F1"), pale(c, 16%)).at(calc.rem(i, 4))
// A person without a drawing gets a quiet outline.
#let face(p, i, c, size: 13mm, flip: false) = box(width: size, height: size, radius: 50%, clip: true, fill: if p.face != none { white } else { tint(i, c) }, stroke: 0.8pt + ink, scale(x: if flip { -100% } else { 100% }, image(if p.face != none { p.face } else { "icons/person.svg" }, width: size, height: size, fit: "cover")))
#let glosses(xs, fill: quiet) = { set text(size: 7.9pt); set par(leading: 0.45em); xs.map(x => box[#text(weight: 700, x.at(0)) #text(fill: fill, x.at(1))]).join([#h(2.2mm) ]) }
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
  for (i, l) in lines.enumerate() { n(bubble(l, people, start), gap: 2.4mm, chain: "talk") }
  if translation != [] { n(block(width: 100%, stroke: (left: 2pt + sun), inset: (left: 3.4mm, y: 0.6mm), { set text(size: 8.3pt, fill: quiet); set par(leading: 0.5em); translation }), gap: 4mm, chain: "talk", tail: true) }
}

// ---- Words

#let wordhead(title, qr) = context block(width: 100%, spacing: 0pt, stroke: (bottom: 1.4pt + flat.get().at(0)), inset: (bottom: 2mm), headline(qr, big-type(13pt, fill: accent.get(), title)))
// A word that is too long for its column is smaller, so that it does not touch its meaning.
#let headword(x) = {
  let sized(size) = { text(size: size, weight: 700, x.word); if x.reading != [] { linebreak(); text(size: 8pt, fill: quiet, x.reading) } }
  if x.long == "" { sized(11pt) } else { layout(room => sized(11pt * calc.min(1, room.width / measure(text(size: 11pt, weight: 700, x.long)).width))) }
}
#let wordrow(x, pad: 1.75mm) = context block(width: 100%, spacing: 0pt, breakable: false, inset: (y: pad), stroke: (bottom: 0.5pt + line-grey), grid(columns: (29%, 1fr) + if x.icon != none and not x.wide { (8mm,) }, column-gutter: 3mm, row-gutter: 2.4mm,
  { set par(leading: 0.35em); headword(x) },
  { set par(leading: 0.42em, spacing: 0.5em); x.meaning; if x.example != [] { linebreak(); text(size: 8.8pt, fill: quiet, x.example) } }, ..if x.wide { (grid.cell(colspan: 2, align(center, image(x.icon, width: 100%, height: 15mm, fit: "contain"))),) } else if x.icon != none { (align(horizon, image(x.icon, width: 8mm)),) }))
// A list in a column has one part for each word, so it can go on in the next column.
#let wordrows(title: [], qr: none, items: ()) = (narrow(wordhead(title, qr), glue: true), ..items.map(x => narrow(wordrow(x), gap: 0mm, chain: "words"))).flatten()
// ---- Boxes

#let panel(body) = block(width: 100%, breakable: false, spacing: 0pt, body)
// A note is orange, with the mark at the corner.
#let note(title: [], body) = block(width: 100%, breakable: false, stroke: (left: 2pt + orange), inset: (left: 3.6mm, y: 0.6mm), { block(below: 1.8mm, big-type(11.5pt, fill: orange, title)); body })
#let big(lines: ()) = {
  set par(leading: 0.55em, spacing: 0pt)
  for (i, l) in lines.enumerate() {
    if i + 1 < lines.len() or lines.len() == 1 { block(above: 0mm, below: 3mm, context big-type(21pt, fill: accent.get(), l)) }
    else { block(above: 4mm, text(size: 11pt, weight: 600, l)) }
  }
}

// The sentence as blocks. Under each part its meaning, and below it other parts that can stand there.
// The parts that change have the strong colour, and the parts that stay are quiet. So the eye sees what to exchange.
#let pattern(target: (), gloss: (), more: (), change: ()) = context {
  let c = accent.get(); let (f, on) = flat.get()
  grid(columns: target.map(x => auto), column-gutter: 1.6mm,
    ..target.enumerate().map(((i, x)) => grid.cell(stroke: (bottom: if change.at(i) { 2.4pt + f } else { 0.8pt + line-grey }), inset: (x: 1.6mm, top: 1mm, bottom: 2mm), text(size: 14pt, weight: 700, fill: if change.at(i) { c } else { ink }, x))),
    ..gloss.enumerate().map(((i, x)) => grid.cell(inset: (x: 1.6mm, top: 1.6mm, bottom: 1mm), text(size: 7.9pt, fill: quiet, x))),
    ..more.map(row => row.enumerate().map(((i, x)) => grid.cell(inset: (x: 1.6mm, top: 1.6mm, bottom: 0.3mm), text(size: 11pt, weight: if change.at(i) { 700 } else { 400 }, fill: if change.at(i) { c } else { ink }, x)))).flatten())
}
#let ladder(items: ()) = context {
  let c = accent.get()
  grid(columns: (auto, 1fr), ..items.map(x => (
    grid.cell(stroke: (bottom: 0.5pt + line-grey), inset: (right: 4mm, y: 2mm), align: horizon, text(size: 11.4pt, weight: 700, fill: c, x.at(0))),
    grid.cell(stroke: (bottom: 0.5pt + line-grey), inset: (y: 2mm), align: horizon, { set par(leading: 0.42em); x.at(1); if x.at(2) != [] { linebreak(); text(size: 8.8pt, fill: quiet, x.at(2)) } }))).flatten())
}
#let mistake(no: [], why: [], yes: []) = {
  let red = rgb("#C62828"); let green = rgb("#0B7A41")
  panel({ set par(leading: 0.5em); grid(columns: (6mm, 1fr), row-gutter: 2.6mm,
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
    box(width: 100%, height: tall, layout(size => {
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
// Words to say side by side. A word never breaks, and as many pairs stand in a row as have room.
#let say(qr: none, intro: [], items: ()) = { if intro != [] { block(below: 3mm, intro) }; headline(qr, context layout(size => {
  let whole(x) = if measure(text(size: 11.6pt, weight: 600, x)).width < size.width { box(x) } else { x }
  let pairs = items.map(p => text(size: 11.6pt, weight: 600, p.map(whole).join(text(fill: accent.get(), weight: 400)[#h(1.2mm)/#h(1.2mm)])))
  let widest = calc.max(0mm, ..pairs.map(p => measure(p).width))
  let k = if widest * 3 + 8mm <= size.width { 3 } else if widest * 2 + 4mm <= size.width { 2 } else { 1 }
  grid(columns: (1fr,) * k, column-gutter: 3mm, row-gutter: 3mm, ..pairs)
})) }

// ---- Exercises

#let numbered(from, xs) = context { let c = accent.get(); for (i, x) in xs.enumerate() { block(above: 0mm, below: 2.3mm, breakable: false, width: 100%, grid(columns: (5.4mm, 1fr), text(weight: 700, fill: c, str(from + i)), x)) } }
#let items(..xs) = { let xs = xs.pos(); layout(size => if size.width > 120mm and xs.len() > 3 { let k = calc.ceil(xs.len() / 2); grid(columns: (1fr, 1fr), column-gutter: GUT, numbered(1, xs.slice(0, k)), numbered(k + 1, xs.slice(k))) } else { numbered(1, xs) }) }
#let bankrow(..xs) = block(above: 3mm, below: 3mm, context { set text(size: 10pt, weight: 600); set par(leading: 1.15em); for x in xs.pos() { box(stroke: 0.7pt + pale(accent.get(), 55%), outset: if tall-book.get() { (top: 2.2mm, bottom: 0.6mm) } else { (y: 1.4mm) }, inset: (x: 2.4mm), x); h(1.4mm, weak: false); sym.zws } })
#let practice-head(n, heard, title, qr) = headline(qr, context { let c = accent.get(); grid(columns: (8.4mm, 1fr), align: horizon, block(width: 6.4mm, height: 6.4mm, fill: flat.get().at(0), align(center + horizon, big-type(12pt, fill: flat.get().at(1), str(n)))), { if heard { icon("speaker-high", c, size: 4.4mm); h(1.4mm) }; text(size: 11pt, weight: 700, title) }) })
#let indent(body) = pad(left: 8.4mm, body)
#let practice(n: 1, heard: false, short: false, title: [], qr: none, before: none, xs: (), bank: ()) = {
  let head = practice-head(n, heard, title, qr)
  let lead = { if before != none { block(above: 0mm, below: 2.8mm, before) } }
  let bankr = if bank.len() > 0 { bankrow(..bank) } else { none }
  if short { xs = (context { let c = accent.get(); grid(columns: (5.4mm, 1fr) * 2, column-gutter: (0mm, 6mm, 0mm), row-gutter: 2.9mm, ..range(xs.len()).map(i => (text(weight: 700, fill: c, str(i + 1)), writeline)).flatten()) },) }
  let body = stack(spacing: 2.6mm, head, indent({ lead; bankr; if short { xs.at(0) } else if xs.len() > 0 { items(..xs) } }))
  let k = calc.max(2, calc.ceil(xs.len() / 2))
  let parts = if xs.len() < 4 { none } else {
    let one = stack(spacing: 2.6mm, head, indent({ lead; bankr; numbered(1, xs.slice(0, k)) }))
    (narrow(one, gap: 6.4mm, chain: "parts") + narrow(indent(numbered(k + 1, xs.slice(k))), gap: 2.3mm, chain: "parts"))
  }
  ((kind: "n", body: body, glue: false, gap: 6.4mm, parts: parts, alone: true),)
}
#let ask(head: [], body) = panel(grid(columns: (8.4mm, 1fr), icon("hand-pointing", orange, size: 5.8mm), { block(below: 2mm, big-type(11.5pt, fill: orange, head)); body }))

// ---- The word page

// The word page of a unit: one icon, thin lines and no field of colour. The groups fill two columns. `tight` is for a page with many words. Use it in a context.
#let more-page(unit: 1, color: black, name: [], title: [], gloss: [], groups: (), ask: [], xs: ()) = tight => {
  // The rows of each group, as (gap above, body, height). The first row has the title of its group.
  let rows = groups.map(g => {
    let head = { wordhead({ g.title; if g.gloss != [] { h(2mm); text(font: sans, size: 9pt, weight: 400, fill: quiet, g.gloss) } }, none); for p in g.phrases { block(above: 2mm, below: 1mm, text(size: 9.4pt, p)) }; if g.phrases.len() > 0 { v(1.2mm) } }
    for (i, x) in g.items.enumerate() {
      let row = wordrow(x, pad: if tight { 1mm } else { 1.75mm })
      if i == 0 { row = block(spacing: 0pt, { block(spacing: 0pt, width: 100%, head); row }) }
      ((if i == 0 { 6.4mm } else { 0mm }, row, measure(block(width: COL, row)).height),)
    }
  })
  let long(xs) = xs.enumerate().map(((i, x)) => x.at(2) + if i > 0 { x.at(0) } else { 0mm }).sum(default: 0mm)
  // A group goes to the left or to the right, and the way with the shortest page wins. A group is cut only when that makes the page much shorter.
  let ways = ()
  for code in range(calc.pow(2, calc.min(groups.len(), 8) - 1)) {
    let right = range(groups.len()).map(i => calc.rem(calc.quo(code * 2, calc.pow(2, calc.min(i, 7))), 2) == 1)
    let side(want) = rows.enumerate().filter(((i, r)) => right.at(i) == want).map(((i, r)) => r).sum(default: ())
    // The groups keep their order, down the left and then down the right, when that costs less than 6 mm.
    ways.push((side(false), side(true), if right == right.sorted() { 0mm } else { 6mm }))
  }
  let all = rows.sum()
  for k in range(2, all.len() - 1) { if all.slice(k - 1, k + 2).all(x => x.at(0) == 0mm) { ways.push((all.slice(0, k), all.slice(k), 20mm)) } }
  let cost(way) = calc.max(long(way.at(0)), long(way.at(1))) + way.at(2)
  let best = ways.fold(none, (best, way) => { let c = cost(way); if best == none or c < best.at(0) - 1mm { (c, way) } else { best } }).at(1)
  let column(xs) = stack(..xs.enumerate().map(((i, x)) => { if i > 0 { v(x.at(0)) }; block(width: 100%, x.at(1)) }))
  paint(color)
  block(width: FULL, spacing: 0pt, {
    set par(leading: 0.3em, spacing: 0pt)
    grid(columns: (12mm, 1fr), align: horizon, icon("cards-three", color, size: 9mm), context {
      text(size: 8.6pt, weight: 700, fill: quiet, name)
      v(2.6mm)
      big-type(19pt, fill: color, title)
      if gloss != [] { h(3mm); text(size: 10.5pt, fill: quiet, gloss) }
    })
  })
  v(if tight { 5mm } else { 7mm }, weak: false)
  grid(columns: (COL, COL), column-gutter: GUT, column(best.at(0)), column(best.at(1)))
  v(if tight { 6mm } else { 9mm }, weak: false)
  block(spacing: 0pt, width: 100%, { block(above: 0mm, below: 3mm, text(size: 11pt, weight: 700, ask)); items(..xs) })
}

// ---- Reading

#let story(title: [], translation: [], qr: none, paras: ()) = {
  n(glue: true, headline(qr, context { set par(leading: 0.3em); big-type(18pt, fill: accent.get(), title); if translation != [] { linebreak(); v(0.6mm); text(size: 9pt, fill: quiet, translation) } }))
  for (i, p) in paras.enumerate() { n(gap: if i == 0 { 3.4mm } else { 3.2mm }, chain: "story", stack(spacing: 1.7mm, text(size: 11.3pt, { set par(leading: 0.56em); p.target }), ..if p.notes.len() > 0 { (glosses(p.notes),) })) }
}
// A song or a poem. Each line has its translation beside it, and there is air between the lines and between the verses.
#let song(title: [], translation: [], qr: none, by: [], verses: ()) = {
  block(spacing: 0pt, headline(qr, context { set par(leading: 0.3em); big-type(18pt, fill: accent.get(), title); linebreak(); v(0.6mm); text(size: 9pt, fill: quiet, translation) }))
  set par(leading: 0.42em)
  grid(columns: 2, column-gutter: 7mm, inset: (x, y) => (top: if y == 0 { 4.6mm } else { 3mm }), align: bottom,
    ..verses.enumerate().map(((i, v)) => (if i > 0 { (grid.cell(colspan: 2, inset: 0mm, box(height: 2.4mm)),) } else { () }) + v.map(l => (text(size: 11.3pt, weight: 600, l.at(0)), text(size: 9pt, fill: quiet, l.at(1))))).flatten())
  if by != [] { block(above: 4.6mm, below: 0mm, text(size: 7.9pt, fill: quiet, by)) }
}
#let can(head: [], about: [], times: (), items: ()) = context {
  let c = skills.task.at(0); let k = times.len()
  block(spacing: 0pt, big-type(13pt, fill: c, head)); block(above: 2.4mm, below: 1mm, text(size: 8.8pt, fill: quiet, about))
  grid(columns: (1fr,) + (13mm,) * k, align: (x, y) => if x == 0 { left + horizon } else { center + horizon }, inset: (y: 1.5mm), stroke: (x, y) => (bottom: 0.5pt + line-grey),
    [], ..times.map(x => text(size: 7.6pt, fill: quiet, x)),
    ..items.map(x => (x, ..range(k).map(i => box(width: 3.8mm, height: 3.8mm, stroke: 1pt + c)))).flatten())
}
// The end of a unit in one band: the task and the next unit at the left, and the check at the right.
#let ending(task: [], can: [], next: []) = grid(columns: (1fr, 1fr), column-gutter: GUT, { task; v(5.6mm, weak: false); next }, can)
#let plaintable(head: true, rows: ()) = context { set text(size: 9.2pt); set par(leading: 0.42em); let c = accent.get(); table(columns: rows.at(0).len(), stroke: (x, y) => (bottom: if head and y == 0 { 1.4pt + c } else { 0.5pt + line-grey }), inset: (left: 0mm, right: 4mm, y: 1.8mm), ..rows.enumerate().map(((i, r)) => r.map(x => if head and i == 0 { text(weight: 700, fill: c, x) } else { x })).flatten()) }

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

// A small kana stands low and on the left in its square. The two broken lines show the middle, so the eye sees that it is small.
#let small-sign(x) = box(width: 19mm, height: 19mm, stroke: 0.6pt + line-grey, {
  let thin = (paint: line-grey, thickness: 0.5pt, dash: "dashed")
  place(top + left, dx: 9.5mm, line(length: 19mm, angle: 90deg, stroke: thin)); place(top + left, dy: 9.5mm, line(length: 19mm, stroke: thin))
  place(bottom + left, dx: 3mm, dy: -3mm, text(size: 32pt, top-edge: "bounds", bottom-edge: "bounds", x))
})

// Characters. The sign is large, and beside it the sound, the meaning, a help for the memory and words with it.
#let signs(items) = {
  let one(x, size) = context grid(columns: (size, 1fr), column-gutter: 3.4mm,
    if x.small { small-sign(x.sign) } else { box(width: size, height: size, stroke: 0.6pt + line-grey, align(center + horizon, {
      // A sign of Devanagari or Khmer can be wide or high. The bounds of a Khmer sign do not have the marks that hang under it, so it gets fixed edges.
      let (most, edges) = if x.at("khmer", default: false) { (0.54, (top-edge: 1em, bottom-edge: -0.56em)) } else { (0.7, (top-edge: "bounds", bottom-edge: "bounds")) }
      let sign(k) = text(size: size * k, ..edges, x.sign)
      let of = measure(sign(most))
      sign(most * calc.min(1, size * 0.86 / calc.max(of.width, of.height, 1pt)))
    })) },
    { set par(leading: 0.42em, spacing: 0.55em); text(size: 11pt, weight: 700, x.reading); h(1.6mm); x.meaning; if x.about != [] { parbreak(); text(size: 8.8pt, fill: quiet, x.about) }; if x.more != [] { parbreak(); text(size: 9.6pt, weight: 600, x.more) } })
  items.map(x => n(gap: 3.4mm, chain: "signs", large: if not items.any(x => x.small) { one(x, 27mm) }, one(x, 19mm)))
}
#let sources(head: [], body) = { label(head); v(1.6mm, weak: false); set text(size: 7.9pt, fill: quiet); set par(leading: 0.45em, spacing: 0.6em); body }

// Two cards for two people. Each one sees only one side.
#let role(items: ()) = context grid(columns: (1fr,) * calc.min(2, items.len()), gutter: GUT, ..items.enumerate().map(((i, x)) => { let c = if calc.even(i) { accent.get() } else { orange }; block(width: 100%, stroke: (top: 1.6pt + c), inset: (top: 2.8mm), { block(below: 2.4mm, big-type(12pt, fill: c, x.at(0))); x.at(1) }) }))

// The rows of a menu, a ticket or a note: a text and its second part, and below them the meaning of a word. A price stands at the right. If a second part is too long for that, the first part is a label and the second part is text beside it.
#let pairs(rows, size, gap, each: false, quiet: quiet, ..more) = layout(room => {
  let wide(x) = measure(text(size: size, weight: 600, x)).width
  let two = rows.filter(r => r.at(1) != []).map(r => (wide(r.at(0)), wide(r.at(1))))
  let long((a, b)) = a + b + 3mm > room.width and b > 0.4 * room.width
  let some = two.filter(x => not each or long(x))
  let label = if two.any(long) { let most = calc.max(..some.map(x => x.at(0))); calc.min(most, calc.max(0.38 * room.width, room.width - 3mm - calc.max(..some.map(x => x.at(1))))) }
  for r in rows {
    let beside = label != none and (not each or long((wide(r.at(0)), wide(r.at(1)))))
    block(above: 0mm, below: gap, {
      if r.at(1) == [] { text(size: size, weight: 600, r.at(0)) }
      else { grid(columns: if beside { (label, 1fr) } else { (1fr, auto) }, column-gutter: 3mm, text(size: size, weight: 600, r.at(0)), text(size: size, weight: 600, ..more, r.at(1))) }
      if r.at(2) != () { block(above: 1.6mm, below: 0mm, text(font: sans, glosses(r.at(2), fill: quiet))) }
    })
  }
})

// Things from life: a sign, a menu, a ticket, a message on a phone.
#let real(kind: "sign", title: [], rows: ()) = align(center, {
  set par(leading: 0.42em, spacing: 0.6em)
  let on-dark = rgb("#DCE6EE")
  let with-words(body, r) = if r.at(2) == () { body } else { body; block(above: 1.8mm, below: 0mm, glosses(r.at(2), fill: on-dark)) }
  if kind == "sign" { block(fill: rgb("#0B5CAD"), inset: 1.2mm, block(stroke: 1pt + white, inset: (x: 7mm, top: 4.6mm, bottom: 5mm), {
    set text(fill: white)
    if title != [] { block(above: 0mm, below: 4mm, text(size: 8.8pt, title)) }
    if rows.any(r => r.at(1) != []) { grid(columns: 2, column-gutter: 8mm, row-gutter: 3mm, align: (left + bottom, right + bottom), ..rows.map(r => if r.at(1) != [] { (with-words(text(size: 13pt, weight: 700, r.at(0)), r), text(size: 11pt, r.at(1))) } else { (grid.cell(colspan: 2, with-words(text(size: 13pt, weight: 700, r.at(0)), r)),) }).flatten()) }
    else { for (i, r) in rows.enumerate() { block(above: 0mm, below: if i + 1 < rows.len() { 3mm } else { 0mm }, with-words(text(size: if i == 0 { 16pt } else { 13pt }, weight: 700, r.at(0)), r)) } }
  })) }
  else if kind == "menu" { block(width: 78mm, fill: rgb("#26352F"), inset: 1.6mm, block(width: 100%, stroke: 0.8pt + rgb("#C9B27A"), inset: 5mm, align(left, { set text(fill: rgb("#fff6e3")); block(below: 4mm, big-type(17pt, fill: sun, title)); pairs(rows, 11.4pt, 2.6mm, each: true, quiet: on-dark, fill: sun) }))) }
  else if kind == "chat" { context block(width: 74mm, radius: 4mm, fill: rgb("#20242A"), inset: (x: 1.8mm, y: 4mm), block(width: 100%, fill: soft, align(left, { block(width: 100%, spacing: 0pt, fill: white, inset: (x: 3.4mm, y: 2.6mm), text(size: 9.6pt, weight: 700, title)); block(width: 100%, inset: 3.4mm, { for r in rows { let mine = r.at(1) != []; align(if mine { right } else { left }, block(above: 0mm, below: 1.8mm, radius: 1.6mm, fill: if mine { accent.get() } else { white }, inset: (x: 3mm, y: 2.1mm), text(size: 10.4pt, weight: 500, fill: if mine { white } else { ink }, align(left, { r.at(0); if r.at(2) != () { block(above: 1.8mm, below: 0mm, glosses(r.at(2), fill: if mine { on-dark } else { quiet })) } })))) } }) }))) }
  else if kind == "ticket" { block(width: 80mm, fill: soft, align(left, { block(width: 100%, spacing: 0pt, fill: ink, inset: (x: 5mm, y: 3mm), text(size: 11.4pt, weight: 700, fill: white, title)); block(width: 100%, inset: (x: 5mm, y: 4.4mm), pairs(rows, 11pt, 2.2mm)) })) }
  else { rotate(-1.2deg, block(width: 76mm, fill: rgb("#FFEE9E"), inset: 5.4mm, align(left, { set text(font: hand); if title != [] { block(below: 3.4mm, text(size: 11.4pt, weight: 700, title)) }; pairs(rows, 10.4pt, 2.4mm) }))) }
})

// Lines to write on. The start of the text helps.
#let writing(title: [], start: [], lines: 5, body) = {
  context grid(columns: (8.4mm, 1fr), align: horizon, icon("pencil-line", accent.get(), size: 6.4mm), text(size: 11pt, weight: 700, title)); v(1mm); body
  context block(width: 100%, above: 3.6mm, below: 0mm, { if start != [] { text(font: hand, size: 10.8pt, fill: pen, start) }; for i in range(lines) { block(above: 0mm, below: 0mm, width: 100%, height: 7.6mm, stroke: (bottom: 0.6pt + rgb("#b9c0c6"))) } })
}
#let puzzle(title: [], hint: [], grid-rows: (), words: (), tall: false) = context {
  let c = accent.get(); let n = grid-rows.at(0).len(); let cell = if tall { calc.min(7.4mm, 58mm / n) } else { calc.min(6.2mm, 52mm / n) }
  grid(columns: (8.4mm, 1fr), align: horizon, icon("magnifying-glass", c, size: 6.2mm), text(size: 11pt, weight: 700, title)); v(1mm)
  if hint != [] { block(above: 0mm, below: 3mm, hint) }
  let letter(x, k: 1) = text(size: 10pt * k, weight: 600, ..if tall { (top-edge: 0.95em, bottom-edge: -0.4em) }, x)
  let k = if tall { calc.min(1.2, ..grid-rows.flatten().map(x => cell * 0.8 / measure(letter(x)).width), cell * 0.96 / measure(letter[x]).height) } else { 1 }       // one size for all signs, and the widest has room
  grid(columns: (auto, 1fr), column-gutter: 4mm,
    block(grid(columns: (cell,) * n, rows: cell, align: center + horizon, stroke: 0.5pt + line-grey, ..grid-rows.flatten().map(letter.with(k: k)))),
    { set par(leading: 0.4em); for w in words { block(above: 0mm, below: 2mm, grid(columns: (4.8mm, 1fr), box(width: 2.8mm, height: 2.8mm, stroke: 0.9pt + c), text(size: 9.4pt, w))) } })
}
#let smile(title: [], body) = panel(grid(columns: (11mm, 1fr), icon("smiley-wink", orange, size: 8mm), { if title != [] { block(below: 2mm, big-type(11.5pt, fill: orange, title)) }; body }))

// ---- The front and the end of the book

// A unit in the contents. `wide` is a line over the full page with the goals. The shorter forms stand in two columns, because the goals are also at the start of the unit.
#let entry(x, form) = link(label-of(x.unit, 1), context {
  let (c, on) = flat.get()
  let f = (wide: (20mm, 12mm, 14.5pt, 9.4pt, 17pt), high: (22mm, 12mm, 14pt, 9.8pt, 16pt), pair: (18mm, 11mm, 13pt, 9.4pt, 15pt), tight: (12.8mm, 8.4mm, 12pt, 8.8pt, 12pt)).at(form)
  let name = { set par(leading: 0.35em); big-type(f.at(2), x.title); linebreak(); text(size: f.at(3), fill: quiet, x.subtitle) }
  let goals = { set par(leading: 0.4em); set text(size: 8.8pt); for g in x.goals { block(above: 0mm, below: 1.3mm, grid(columns: (4.4mm, 1fr), icon("check-fat", c, size: 2.8mm), g)) } }
  let all = if form == "wide" { grid(columns: (1fr, 1.25fr), column-gutter: 6mm, align: horizon, name, goals) } else { name }
  let (from, width) = (f.at(1) + if form == "tight" { 3.6mm } else { 5mm }, if form == "wide" { FULL } else { COL })
  let high = calc.max(f.at(0), measure(block(width: width - from - 2mm, all)).height + f.at(0) * 0.25)
  block(width: 100%, height: high, spacing: 0pt, stroke: (bottom: 0.5pt + line-grey), {
    place(left + horizon, box(width: f.at(1), height: f.at(1), fill: c, align(center + horizon, big-type(f.at(4), fill: on, str(x.unit)))))
    place(left + horizon, dx: from, block(width: width - from - 2mm, all))
  })
})
#let toc(units, form) = if form == "wide" { for x in units { entry(x, form) } } else {
  let k = calc.ceil(units.len() / 2)
  grid(columns: (1fr, 1fr), column-gutter: GUT, ..range(units.len()).map(i => entry(units.at(if calc.even(i) { calc.quo(i, 2) } else { k + calc.quo(i, 2) }), form)))
}
// The people of the book. They are larger if they have a page of their own.
#let cast(items, form: "small") = {
  let (across, face, name, about, gap) = (one: (1, 48mm, 20pt, 12pt, 12mm), large: (2, 40mm, 16pt, 10.8pt, 20mm), middle: (2, 32mm, 16pt, 10.4pt, 10mm), small: (2, 24mm, 15pt, 9.4pt, 6mm)).at(form)
  grid(columns: (1fr,) * across, column-gutter: GUT, row-gutter: gap, ..items.map(p => context { let c = accent.get(); block(breakable: false, width: 100%, grid(columns: (face, 1fr), column-gutter: 4mm, box(width: face, height: face, clip: true, fill: if p.face != none { white } else { pale(c, 20%) }, stroke: 1pt + ink, radius: 50%, image(if p.face != none { p.face } else { "icons/person.svg" }, width: face, height: face, fit: "cover")), { set par(leading: 0.45em); big-type(name, fill: c, p.name); if p.age != "" { h(2mm); text(size: 9pt, fill: quiet, p.age) }; linebreak(); v(0.6mm); text(size: about, p.about) })) }))
}
// The contents and the people. They share one page if they have room there, and if not, the people have a page of their own. No list leaves a small rest for the next page.
#let front(contents: [], people: [], units: (), items: (), small: ()) = context {
  // The small print at the foot of the last front page. The other front pages keep the same room free, so it always fits.
  let foot = if small == () { [] } else { set text(size: 7pt, fill: quiet); set par(leading: 0.42em, spacing: 0.6em); block(width: FULL, stroke: (top: 0.4pt + line-grey), inset: (top: 2.4mm), small.join(parbreak())) }
  let low = if small == () { 0mm } else { measure(block(width: FULL, foot)).height + 5mm }
  let part(title, body) = { block(spacing: 0pt, big-type(20pt, fill: accent.get(), title)); v(5mm, weak: false); block(spacing: 0pt, width: 100%, body) }
  let fits(body) = measure(block(width: FULL, body)).height <= AREA - 1mm - low
  let split(xs, k) = xs.chunks(calc.max(1, calc.ceil(xs.len() / k)))
  // The first form that has room, on as few pages as possible.
  let set-on-pages(title, xs, forms) = {
    for k in range(1, xs.len() + 1) {
      for form in forms {
        let pages = split(xs, k).enumerate().map(((i, some)) => if i == 0 { part(title, form(some)) } else { form(some) })
        if pages.all(fits) { return pages }
      }
    }
    ()
  }
  for form in ("wide", "pair") {
    let all = { part(contents, toc(units, form)); if items != () { v(10mm, weak: false); part(people, cast(items)) } }
    if fits(all) { return all + place(bottom + left, foot) }
  }
  (set-on-pages(contents, units, ("wide", "high", "pair", "tight").map(form => some => toc(some, form))) + set-on-pages(people, items, (if items.len() < 5 { ("one",) } + ("large", "middle", "small")).map(form => some => cast(some, form: form)))).join(pagebreak())
  place(bottom + left, foot)
}
#let part(body) = { show heading: it => context big-type(26pt, fill: accent.get(), it.body); block(below: 6mm, heading(level: 1, body)) }
#let answers(title: [], items: ()) = block(breakable: false, spacing: 0mm, { text(weight: 700, title); for (i, x) in items.enumerate() { block(above: 1.4mm, below: 0mm, grid(columns: (4.6mm, 1fr), context text(weight: 700, fill: accent.get(), str(i + 1)), { set par(leading: 0.45em); x })) } })
// Short texts in columns of equal width, each text as (gap above it, body). They fill the columns of a page before they go on to the next page, and on the last page the columns are equal. `from` is the height that the first page has used already. It gives the pages, and the height that the last one has used. Use it in a context.
#let in-columns(k, gutter, from, xs) = {
  let wide = (FULL - gutter * (k - 1)) / k; let many = xs.len()
  let high = xs.map(x => measure(block(width: wide, x.at(1))).height)
  // The ends of the columns that start at text i, and the height of the highest one, if each column has this room.
  let fill(i, room) = {
    let (ends, most) = ((), 0mm)
    while ends.len() < k {
      let start = i; let used = 0mm
      while i < many and (i == start or used + xs.at(i).at(0) + high.at(i) <= room) { used += high.at(i) + if i == start { 0mm } else { xs.at(i).at(0) }; i += 1 }
      ends.push(i); most = calc.max(most, used)
    }
    (ends, most)
  }
  let (pages, i, room, used) = ((), 0, AREA - from, from)
  while i < many {
    let (ends, most) = fill(i, room)
    if ends.last() == many {
      let (low, top) = (0mm, room)
      for _ in range(14) { let half = (low + top) / 2; if fill(i, half).at(0).last() == many { top = half } else { low = half } }
      (ends, most) = fill(i, top)
    }
    pages.push(grid(columns: (wide,) * k, column-gutter: gutter, ..(i, ..ends.slice(0, k - 1)).zip(ends).map(((a, b)) => stack(..range(a, b).map(n => { if n > a { v(xs.at(n).at(0)) }; block(width: 100%, xs.at(n).at(1)) })))))
    i = ends.last(); used = most + if pages.len() == 1 { from } else { 0mm }; room = AREA
  }
  (pages.join(pagebreak()), used)
}

// The end of the book: the key in three columns, the list of all words in four, and a last part. A part starts on the page of the part before it if that page is nearly empty, or if the whole part has room there. It measures all parts, and does not ask for a place, because the numbers of the pages need the rounds of Typst.
#let back-pages(key: [], answers: (), words: [], items: ()) = context {
  let low(body) = block(width: FULL, spacing: 0mm, { body; v(6mm) })
  let high(body) = measure(block(width: FULL, body)).height
  let small(body) = { set text(size: 8.6pt); body }
  let word(x) = { set par(leading: 0.42em); text(weight: 700, size: 9.4pt, x.at(0)); if x.at(1) != [] { h(1mm); text(fill: quiet, x.at(1)) }; for (i, (m, u)) in x.at(2).enumerate() { if i > 0 [;]; h(1.4mm); m; h(1.4mm); context text(size: 7.4pt, weight: 700, fill: accent.get(), u) } }
  let y = 0mm
  for (k, gutter, head, xs) in ((3, 6mm, key, answers), (4, 5mm, words, items.map(x => (1.9mm, word(x))))) {
    if y > 0mm { if y < AREA * 0.4 { y += 12mm; v(12mm) } else { y = 0mm; pagebreak() } }
    let (pages, used) = in-columns(k, gutter, y + high(low(head)), xs.map(x => (x.at(0), small(x.at(1)))))
    low(head); pages; y = used
  }
}
