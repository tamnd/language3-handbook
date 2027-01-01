"""Check the units against the method: recall first, meaning before form, few new things, and each word many times.

usage: python3 -m press.method [FOLDER ...]

A fault is a thing that a program can decide. A line with `look:` is a count or a guess, and a person decides. Without a folder, the check shows only the number of these lines; name a book to read them.
"""

import collections
import pathlib
import re
import sys
import unicodedata

from . import lesson, script
from .book import Book
from .lesson import FIRST_LEVELS, LATER_LEVELS, LessonError, fields, song_parts, task_parts, write_parts
from .levels import earlier
from .levels import later as next_books

lesson.BLOCKS.add("recall")      # the block that opens a unit from unit 2

SIGNS = {"zh", "ja"}             # no spaces between the words
ENDS = {"en", "es", "fr", "pt", "it", "de", "eo", "la", "sjn"}      # the end of a word changes, so we look for its start
ARTICLES = {"en": {"a", "an", "the"}, "es": {"el", "la", "los", "las", "un", "una", "unos", "unas"}, "fr": {"le", "la", "les", "un", "une", "des", "du"}, "pt": {"o", "a", "os", "as", "um", "uma", "uns", "umas"}, "it": {"il", "lo", "la", "i", "gli", "le", "un", "uno", "una"}, "de": {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer", "eines"}, "eo": {"la"}}     # `el limón` in a word list is also `un limón` in a text
GLUED = {"ko"}                   # small words and endings stand at the end of a word without a space
HI_VERB = "(?:न(?:[ाीे]|ों)|त[ाीे]ं?|य[ाीे]ं?|[ाीआई]ं?|[ूऊ][ँं](?:ग[ाी])?|[ोओेए][ँं]?(?:ग[ाीे])?|[िइ][एय]े?(?:गा)?|कर|के|ंगे|ंगी|ग[ाीे])?"      # करना: कर, करता, करूँगा, करें
HI_ODD = {"करना": "कि(?:या|ए|ये)|कीजि(?:ए|ये)(?:गा)?", "जाना": "ग(?:या|यी|ये|[ईए])ं?", "देना": "दि(?:या|ए|ये)|दीं?|दीजि(?:ए|ये)(?:गा)?|दू[ँं](?:ग[ाी])?", "लेना": "लि(?:या|ए|ये)|लीं?|लीजि(?:ए|ये)(?:गा)?|लू[ँं](?:ग[ाी])?", "होना": "हू[ँं]|हैं?|था|थे|थीं?|हु(?:आ|ए|ई)ं?", "पीना": "पि(?:या|ए|ये)"}
TARGET = re.compile(r"(?<!\*)\*(?!\*)(.+?)\*")
FORM = {"pattern", "examples", "ladder", "mistake"}
FASTER = {"en": r"fast|quick|minute|seconds|without (the|a) (page|book|text)|without looking|by heart|close the book", "vi": r"nhanh|một phút|không nhìn|không xem|gấp sách|giây|thuộc lòng",
          "zh": r"快|分钟|秒|不看|合上书|背出来",
          "es": r"rápido|deprisa|\ben [\w ]{2,20}(minuto|segundo)s?\b|sin (mirar|parar)|de memoria|cierra el libro",
          "ko": r"빨리|빠르게|\b(\d+|[일이삼사오십]+)분 (안|만)에|\d+초|(책|글)을? (보지 않고|안 보고|덮고)"}
PHOTO = {"en": r"look at the (photo|picture)|(in|on|from) the (photo|picture)|the (photo|picture) (shows|above|below)", "vi": r"(nhìn|xem|trong) (vào )?(bức |tấm )?(ảnh|tranh|hình)\b", "zh": r"照片|看图|图片"}
NEVER = {"en": r"learning styles?|like a child learns|the way (a child|children) learns?|\b([abc][12]|fluent)\b[^.]*\bin \w+ weeks", "vi": r"phong cách học|như trẻ (em|con) học|\b[abc][12]\b[^.]*trong \w+ tuần",
         "zh": r"学习风格|像(孩子|小孩|儿童)(一样|那样)学|[a-c][12][^。]*[\d一二三四五六七八九十]+(个星期|周)"}
CHOOSE = {"en": r"\b(true|false|yes or no|choose|match|which one|tick|circle|put a cross)\b", "vi": r"đúng hay sai|\b(chọn|nối|khoanh|đánh dấu)\b", "zh": r"对还是错|对不对|选|连线|连起来|打勾|画圈"}
SETS = {"numbers": "one two three four five six seven eight nine ten / một hai ba bốn năm sáu bảy tám chín mười / 一 二 三 四 五 六 七 八 九 十",
        "colours": "red blue green yellow black white brown grey orange pink / đỏ xanh vàng đen trắng nâu xám cam hồng / 红色 蓝色 绿色 黄色 黑色 白色 棕色 灰色",
        "days": "monday tuesday wednesday thursday friday saturday sunday / 星期一 星期二 星期三 星期四 星期五 星期六 星期日"}

MOST_NEW = {"A1": 14, "A2": 16, "B1": 18, "B2": 20, "C1": 25}      # new words in a unit, see levels/README.md


def plain(text):
    """The text with the breaks between Khmer words, because they show where a word ends."""
    return unicodedata.normalize("NFC", lesson.plain(text, breaks=True))


def bare(text):
    """Small letters without accents: two words that look alike become equal."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if not unicodedata.combining(c))


def near(a, b):
    """If two words are equal without accents, or if one letter is different in two words of four letters or more."""
    a, b = bare(a), bare(b)
    if a == b:
        return True
    if min(len(a), len(b)) < 4 or abs(len(a) - len(b)) > 1:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return a[i + 1:] == b[i + 1:] or a[i:] == b[i + 1:] or a[i + 1:] == b[i:]


def length(text, learner):
    """Words. In Chinese, two signs count as one word."""
    text = plain(text)
    return len(re.findall(r"[㐀-鿿]", text)) / 2 if learner == "zh" else len(re.findall(r"\w+(?:['’-]\w+)*", text))


def stars(text):
    return [plain(x) for x in TARGET.findall(text)]


def has_target(text, learner, target):
    return bool(stars(text)) or (target in SIGNS and learner != "zh" and bool(re.search(r"[㐀-鿿぀-ヿ]", text)))


def clean(word):
    """The word of a word list without the marks around it: `to be (is)`, `-kan`, `der ...`."""
    return " ".join(re.sub(r"\(.*?\)|[.…!?¿¡,;。！？、～~।॥។៕]", " ", lesson.plain(word)).split()).strip(" -").lower()


def hindi(word):
    """The forms of a Hindi word: लड़का is also लड़के and लड़कों, अच्छा is अच्छी, and करना is करता and किया."""
    if len(script.clusters(word)) < 2:
        return re.escape(word)
    stem = re.escape(word[:-1])
    if word.endswith("ना"):
        return f"{re.escape(word[:-2])}{HI_VERB}" + (f"|{HI_ODD[word]}" if word in HI_ODD else "")
    if word.endswith("ा"):
        return f"{stem}(?:[ाीे]ं?|ों|ाए[ँं]|ाओं)" + (f"|{re.escape(word[:-2])}[एई]" if word.endswith("या") else "")
    if word.endswith("ी"):
        return f"{stem}(?:ी|ि(?:या|यो)[ँं])"
    return f"{stem}(?:ू|ु(?:ओं|ए[ँं]))" if word.endswith("ू") else f"{re.escape(word)}(?:ें|ों|ए[ँं]|ओं)?"


def finder(word, target):
    """A pattern that finds the word in a text. A word list can give two forms: `a / an`."""
    out = []
    for raw in re.split(r"[/／,、]", re.sub(r"\(.*?\)", " ", plain(word))):
        form = clean(raw)
        if not form:
            continue
        if target == "pt":      # "a rede" is also in "na rede", and "o pão" in "quero pão"
            form = re.sub(r"^[oa]s? (?=\w)", "", form)
        if target == "fr":      # "l'eau" is also in "un verre d'eau"
            form = re.sub(r"^l['’](?=\w)", "", form)
        if target == "it":      # "l'amico" is also in "un amico" and "gli amici"
            form = re.sub(r"^(?:l|un)['’](?=\w)", "", form)
        parts = re.split(r"[ -]", form) if target not in SIGNS else [re.sub(r"\s", "", form)]
        if target in SIGNS:
            stem = parts[0][:-1] if target == "ja" and len(parts[0]) > 1 and re.search(r"[うくぐすつぬぶむるい]$", parts[0]) else parts[0]
            out.append(re.escape(stem))
        elif target == "hi":      # \b and \w do not know the vowel signs
            out.append("(?<![ऀ-ॣ])" + "[ -]+".join(f"(?:{hindi(x)})" for x in parts) + "(?![ऀ-ॣ])")
        elif target == "km":      # a word stands between breaks or spaces, and it can have a break inside
            out.append("(?<![ក-៓])" + f"[ {script.BREAK}]*".join(re.escape(x) for x in "".join(parts)) + "(?![ក-៓])")
        elif target in GLUED:
            tail = raw.strip().startswith("-")      # `-은` is found only at the end of a word
            out.append((r"\B" if tail else r"\b") + r"\W*".join(map(re.escape, parts)) + (r"\b" if tail else ""))
        elif target in ENDS:
            if len(parts) > 1 and parts[0] in ARTICLES.get(target, ()):
                parts = parts[1:]
            cut = [x if len(x) < 4 else x[:-1] if len(x) < 6 else x[:-2] for x in parts]
            out.append(r"\b" + r"\w*(?:['’]\w+)?\W+".join(re.sub("['’]", "['’]", re.escape(x)) + ("" if x != y else r"\b") for x, y in zip(cut, parts)) + (r"\w*" if len(parts[-1]) > 3 else ""))      # an apostrophe is straight or curly, and the end of a word can have one: devil's advocate
        else:
            out.append(r"\b" + r"\W+".join(map(re.escape, parts)) + r"\b")
    return re.compile("|".join(out) or r"(?!)", re.I)


def spoken(b):
    """The text of a block in the language that the book teaches, as (kind of use, text). The use is `see` or `make`."""
    rows = [x for x in b.lines if isinstance(x, str) and x.strip()]
    if b.kind == "talk":
        return [("see", plain(fields(x.partition(": ")[2], 1)[0])) for x in rows]
    if b.kind in ("story", "examples", "ladder", "tones", "pitch", "signs"):
        return [("see", plain(fields(x, 1)[0])) for x in rows]
    if b.kind == "strokes":  # a longer first field without a `word:` or `hand:` is the name of a letter
        firsts = [fields(x, 1)[0] for x in rows]
        return [("see", plain(x[6:] if x.startswith(("word: ", "hand: ")) else x)) for x in firsts if len(x) == 1 or x.startswith(("word: ", "hand: "))]
    if b.kind == "song":
        return [("see", plain(a)) for v in song_parts(b.lines)[0] for a, _ in v]
    if b.kind == "pattern":
        return [("see", plain(x.removeprefix("+ ").replace(" | ", " "))) for i, x in enumerate(rows) if i != 1]
    if b.kind == "real":
        return [("see", plain(x)) for x in rows]
    if b.kind == "words":
        return [("see", x) for r in rows for x in stars(fields(r, 3)[2])]
    if b.kind == "say":
        return [("make", plain(x)) for x in rows]
    if b.kind in ("recall", "can"):
        return [("make", plain(fields(x, 2)[1])) for x in rows]
    if b.kind == "write":
        return [("make", x) for r in write_parts(b.lines)[2] for x in stars(r) or [plain(r)]]
    if b.kind in ("exercise", "try"):
        intro, items, answers, bank, heard = task_parts(b.lines)
        use = "see" if bank else "make"
        return [("see", x) for r in intro + items for x in stars(r)] + [("see", plain(x)) for x in bank + heard] + [(use, x) for r in answers for x in stars(r)]
    if b.kind == "role":
        return [("make", x) for r in rows for x in stars(r)]
    if b.kind == "puzzle":
        return [("make", plain(fields(x, 1)[0])) for x in rows if " | " in x]
    return [("see", x) for r in [b.title, *rows] for x in stars(r)]


def words(book, unit):
    """The new words of a unit as (word, reading, meaning, line of the block)."""
    return [(*book.word(x)[:3], b.line) for b in unit.blocks if b.kind == "words" for x in b.lines if x.strip()]


def makes(b, book):
    """If the learner says or writes the answers from the head: they are in the language of the book, and nothing offers them."""
    if b.kind in ("write", "role"):
        return True
    intro, items, answers, bank, _ = task_parts(b.lines)
    text = " ".join([b.title, *intro]).lower()
    offers = bank or any(re.search(r"\S / \S", x) for x in items) or re.search(says(CHOOSE, book), text)
    return not offers and sum(has_target(x, book.learner, book.target) for x in answers) * 2 >= max(1, len(answers))


def says(rule, book):
    """The words of a rule in the language of the learner, and from B2 also in the language of the book, because the instructions can be in it."""
    return "|".join(rule[x] for x in dict.fromkeys([book.learner] + [book.target] * (book.level in LATER_LEVELS)) if x in rule)


def step(unit, name):
    """The blocks of one step."""
    out, on = [], False
    for b in unit.blocks:
        if b.kind == "step":
            on = b.args[0] == name
        elif on:
            out.append(b)
    return out


def check(book, unit, before):
    """The faults and the lines to look at in one unit, as (line, message). `before` has the new words of the units before it: [(unit, word, finder)]. Words of the books before have unit 0."""
    faults, look = [], []
    say, learner, n = lambda out, line, text: out.append((line, text)), book.learner, unit.head["unit"]
    blocks = unit.blocks
    new = words(book, unit)
    find = [(w, finder(w[0], book.target)) for w in new]

    old = {clean(x) for _, x, _ in before}

    # 1. recall
    start = "first" if n == 1 else "recall"
    if not blocks or blocks[0].kind != start:
        say(faults, 1, f"the unit opens with {start}")
    for i, b in enumerate(blocks):
        if b.kind != "recall":
            continue
        if n == 1 and (i != 1 or book.level in FIRST_LEVELS):
            say(faults, b.line, "unit 1 has a recall only from level A2, directly after first")
        rows = [(b.line + i, *fields(x, 2)[:2]) for i, x in enumerate(b.lines, 1) if x.strip()]
        if len(rows) != 4 or not all(x[1] and x[2] for x in rows):
            say(faults, b.line, "recall has four lines, each with a situation and its answer")
        ages = []
        for line, left, right in rows:
            if length(left, learner) > 10:
                say(faults, line, "the situation has more than 10 words")
            if any(f.search(plain(right)) for w, f in find if clean(w[0]) not in old):
                say(look, line, "the answer has a new word of this unit")
            ages.append(max((u for u, _, f in before if f.search(plain(right))), default=-1))
        if n > 2 and before and sum(x == n - 1 for x in ages) != 2:
            say(look, b.line, f"the newest words of the answers are from the units {', '.join({-1: '?', 0: 'of the book before'}.get(x, str(x)) for x in ages)}; two questions are from unit {n - 1} and two from older units")

    # 2. meaning first
    tasks = [b for b in blocks if b.kind in ("exercise", "try")]
    form = next((b.line for b in blocks if b.kind in FORM or b.kind == "step" and b.args[0] == "build"), None)
    if tasks and form and tasks[0].line > form:
        say(faults, form, "a form comes before the first question about the meaning")
    elif tasks and any(re.search(r"\w.*___|___.*\w", x) for x in task_parts(tasks[0].lines)[1]):
        say(look, tasks[0].line, "the first exercise has gaps; it asks what happens, not for a form")

    # 3. see, find, then the rule
    seen, run = False, 0
    for b in step(unit, "build"):
        if b.kind == "h3":
            seen, run = False, 0
        elif b.kind in FORM - {"mistake"}:
            seen, run = True, 0
        elif b.kind in ("p", "big", "note", "ul", "ol"):
            if not seen:
                say(faults, b.line, "text comes before the examples; in build the examples are first")
                seen = True
            run += b.kind == "p"
            if b.kind == "p" and (run == 2 or length(b.lines[0], learner) > 30):
                say(look, b.line, "a rule is one short line")
        else:
            run = 0

    # 4. little at a time
    most = 14 if book.level.startswith("F") else MOST_NEW.get(book.level.split("-")[0].upper(), 16)
    if not 10 <= len(new) <= most:
        say(faults, 1, f"{len(new)} new words; a unit has 10 to {most}")
    for b in blocks:
        if b.kind == "words" and sum(1 for x in b.lines if x.strip()) > 7:
            say(faults, b.line, f"{sum(1 for x in b.lines if x.strip())} words in one group; at most 7")
    for w in new:
        if clean(w[0]) in old:
            say(look, w[3], f"{plain(w[0])} is not new; {next(f'unit {u}' if u else 'the book before' for u, x, _ in before if clean(x) == clean(w[0]))} has it")
    patterns = [b for b in blocks if b.kind == "pattern"]
    if len(patterns) > 2:
        say(look, patterns[2].line, f"{len(patterns)} patterns; a unit has one main pattern and at most one small one")
    for i, a in enumerate(new):
        for b in new[i + 1:]:
            if near(clean(a[0]), clean(b[0])) or (a[1] and b[1] and bare(a[1]) == bare(b[1])):
                say(look, b[3], f"{plain(a[0])} and {plain(b[0])} look or sound alike")
    for name, text in SETS.items():
        part = [plain(w[0]) for w in new if re.sub(r"\(.*?\)", "", plain(w[2])).strip().lower() in text.split()]
        if len(part) > 4:
            say(look, 1, f"{len(part)} {name} are new at one time: {', '.join(part)}")

    # 5. meet it again
    texts = [(b.kind, use, t) for b in blocks for use, t in spoken(b)]
    for w, f in find:
        hits = [(kind, use) for kind, use, t in texts for _ in f.findall(t)]
        kinds = {k for k, _ in hits}
        if not hits:
            say(faults, w[3], f"{plain(w[0])} does not come again in the unit")
            continue
        few = [f"{len(hits)} times"] * (len(hits) < 3) + [f"only in {', '.join(kinds)}"] * (len(kinds) < 2) + ["never as an answer"] * all(use == "see" for _, use in hits)
        if few:
            say(look, w[3], f"{plain(w[0])}: {', '.join(few)}")

    # 6. produce
    work = [b for b in blocks if b.kind in ("exercise", "write")]
    made = [makes(b, book) for b in work]
    if sum(made) * 2 < len(made):
        say(look, 1, f"{sum(made)} of {len(made)} exercises ask the learner to say or write; at least half")

    # 7. mix
    last = next((b for b in reversed(blocks) if b.kind == "exercise"), None)
    if last and n > 1:
        _, items, answers, _, heard = task_parts(last.lines)
        items = items or [""] * len(heard)
        rows = [" ".join(x) for x in zip(items, answers if len(answers) == len(items) else [""] * len(items), heard or [""] * len(items))]
        kept = sum(not any(f.search(" ".join(stars(x))) for _, f in find) for x in rows)
        if not kept or kept == len(rows):
            say(look, last.line, f"the last exercise has {kept} old items of {len(rows)}; it mixes, and about 4 of 10 are old")

    # 8. each item has its answer
    for b in tasks:
        _, items, answers, _, heard = task_parts(b.lines)
        if (b.kind == "exercise" or answers) and len(answers) != max(1, len(items or heard)):
            say(faults, b.line, f"{len(items or heard)} items and {len(answers)} answers")
        elif not answers:
            say(look, b.line, "these questions have no answer in the key")

    # 9. get faster
    pages = [x for name in ("speak", "read") for b in step(unit, name) for x in [b.title, *b.lines] if isinstance(x, str) and b.kind not in ("talk", "story", "real")]
    if not any(re.search(says(FASTER, book), TARGET.sub("", x), re.I) for x in pages):
        say(look, 1, "I find no line in speak or read for getting faster, such as: Read the story again in one minute")

    # 10 and 11. the task and the checks
    for kind in ("task", "can"):
        if not any(b.kind == kind for b in blocks):
            say(faults, 1, f"the unit has no block {kind}")

    # 12. no photos
    if unit.head.get("picture"):
        say(faults, 1, "the head has a picture")
    for b in blocks:
        if b.kind in ("picture", "pictures") or b.kind == "step" and len(b.args) > 1 or b.kind == "story" and len(b.args) > 1 or b.kind == "culture" and b.args:
            say(faults, b.line, "the units have no photos; take the picture away")
        if b.kind in ("talk", "story", "song", "words", "examples", "real", "table"):
            continue
        for i, x in enumerate([b.title, *b.lines]):
            text = TARGET.sub("", x) if isinstance(x, str) else ""
            at = b.line + (i if b.kind != "p" else 0)
            if m := re.search(says(PHOTO, book), text, re.I):
                say(look, at, f"a text speaks of a picture: {m[0]}")
            if m := re.search(says(NEVER, book), text, re.I):
                say(faults, at, f"we never write this: {m[0]}")
    return faults, look


def later(book, finders):
    """The words that do not come again in the next unit, and those that do not come again in the three units after that one."""
    text = {u.head["unit"]: " \n ".join(t for b in u.blocks for _, t in spoken(b)) for u in book.lessons}
    for u in book.lessons:
        n = u.head["unit"]
        for units, name in (([n + 1], f"in unit {n + 1}"), ([n + 2, n + 3, n + 4], f"in the units {n + 2} to {n + 4}")):
            if all(x in text for x in units):
                lost = [w for w, f in finders[n] if not any(f.search(text[x]) for x in units)]
                if lost:
                    yield u.path, f"not again {name}: {', '.join(lost)}"


def pages(book):
    """What to look at on the word pages: a word in a phrase or in the exercise that the reader did not see before, and a word that a later book teaches, as (place, message)."""
    if not any(u.more for u in book.lessons):
        return
    signs, texts = book.target in SIGNS, lambda u: [x for b in u.blocks for x in [b.title, *b.lines]] + [str(u.head["title"])]
    split = lambda text: {x.strip("'’") for x in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", plain(str(text)).lower())}
    known = {w for b in map(Book, earlier(book.folder)) for u in b.lessons for x in texts(u) + ([y for w in u.more.words for y in (w.word, w.phrase)] if u.more else []) for w in split(x)} if not signs else set()
    after = {clean(w[0]): f"unit {u.head['unit']} of {b.folder.name}" for b in reversed([*map(Book, next_books(book.folder))]) for u in reversed(b.lessons) for w in words(b, u)}
    for u in book.lessons:
        known |= {w for x in texts(u) for w in split(x)} if not signs else set()
        if not u.more:
            continue
        known |= {x for w in u.more.words for y in (w.word, w.reading, *TARGET.findall(w.phrase)) for x in split(y)}
        for w in u.more.words:
            if clean(w.word) in after:
                yield f"{u.more.path}:{w.line}", f"{after[clean(w.word)]} teaches {w.word}"
        for line, text in [*((w.line, w.phrase) for w in u.more.words), *(x for g in u.more.groups for x in g.phrases), *((n, f"{x} {a}") for n, x, a in u.more.items)] if not signs else ():
            new = sorted(x for x in split(text) if x not in known and not any(x.startswith(k) and len(x) - len(k) < 4 for k in known if len(k) > 2))
            if new:
                yield f"{u.more.path}:{line}", f"no unit has {', '.join(new)} before this page"


def report(book):
    """All faults and all lines to look at, as text."""
    faults, look, finders = [], [], {}
    before = [(0, plain(w[0]), finder(w[0], book.target)) for b in map(Book, earlier(book.folder)) for u in b.lessons for w in words(b, u)]
    for unit in book.lessons:
        bad, see = check(book, unit, before)
        faults += [f"{unit.at(line)}: {text}" for line, text in sorted(bad)]
        look += [f"{unit.at(line)}: look: {text}" for line, text in sorted(see)]
        n = unit.head["unit"]
        finders[n] = [(plain(w[0]), finder(w[0], book.target)) for w in words(book, unit)]
        before += [(n, w, f) for w, f in finders[n]]
    look += [f"{path}: look: {text}" for path, text in [*later(book, finders), *pages(book)]]
    if m := re.search(NEVER[book.learner], str(book.head.get("about", "")), re.I):
        faults.append(f"{book.folder}/book.yaml: we never write this: {m[0]}")
    return faults, look


def main(folders):
    books = pathlib.Path("books")
    count = collections.Counter()
    for folder in folders or sorted(x.parent for x in books.glob("*/*/*/book.yaml")):
        try:
            faults, look = report(Book(folder))
        except (LessonError, OSError, KeyError, ValueError) as e:
            faults, look = [str(e) if isinstance(e, LessonError) else f"{folder}: {type(e).__name__} {e}"], []
        print(*faults, *(look if folders else [f"{folder}: {len(faults)} faults, {len(look)} lines to look at"]), sep="\n")
        count.update(faults=len(faults), look=len(look))
    print(f"method: {count['faults']} faults, {count['look']} lines to look at")
    return 1 if count["faults"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
