"""Make an edition from a complete version of a book: only its strings stay. docs/editions.md describes the files.

usage: python3 -m press.split BOOKFOLDER ... [--dry]       write NN.txt for each unit, and remove NN.md
       python3 -m press.split --all --dry                  only the numbers, for all books

A unit changes its form only when the merged text is the same as the old text. A pair that two or more units have, always with the same translation, goes into the dictionary of the learners.
"""

import argparse
import collections
import dataclasses
import pathlib
import sys

import yaml

from . import edition
from .data import load
from .edition import cells, key_of, looked
from .lesson import LessonError

SAME = None     # the text of the version is the text of the core
MOST = 0.5      # with a larger part of a unit in sections, the unit stays a complete one


@dataclasses.dataclass
class Result:
    text: str
    sections: int           # characters in sections
    shared: list            # (key, value) of the strings that a dictionary can have


def groups(line):
    """The cells of a line between its ` | `."""
    out = [[]]
    for c in line:
        if c.sort == "=" and c.text == " | ":
            out.append([])
        else:
            out[-1].append(c)
    return out


def text(group):
    return "".join(c.text for c in group)


def group_pairs(a, b):
    """The strings that change one part of a line into another one, or None."""
    if len(a) == len(b) and all(x.sort == y.sort if looked(x) or looked(y) else x.text == y.text for x, y in zip(a, b)):
        return [(x, y.text) for x, y in zip(a, b) if looked(x)]
    own = [c for c in a if looked(c)]
    if [c.sort for c in own] == ["t", "r"] and len(b) == 1 and text(b) == own[0].text:
        return [(own[0], own[0].text), (own[1], "")]
    if len(own) == 1:
        i = a.index(own[0])
        before, after, all_ = text(a[:i]), text(a[i + 1:]), text(b)
        if all_.startswith(before) and all_.endswith(after) and len(all_) >= len(before) + len(after):
            return [(own[0], all_[len(before):len(all_) - len(after)])]
    return None


def line_pairs(a, b, i, target):
    """The strings that change line i of a chunk of the core into the line of the version, or None."""
    one, two = groups(cells(a, i, target)), groups(cells(b, i, target))
    if i and a.lines[i] != ":::" and a.kind in ("talk", "story"):
        at = 2 if a.kind == "talk" else 1
        if text(one[0]) != text(two[0]):
            return None
        words = [[c.text for g in x[at:] for c in g if c.sort != "m"] for x in (one, two)]
        out = [] if at == 1 else group_pairs(one[1] if len(one) > 1 else [], two[1] if len(two) > 1 else [])
        if out is None:
            return None
        if words[0] != words[1]:
            return [(one[0][-1], [" | ".join(text(g) for g in two[at:])]), *out]
        return [(one[0][-1], one[0][-1].text), *out, *((x, y.text) for g, h in zip(one[at:], two[at:]) for x, y in zip(g, h) if looked(x))]
    out = []
    for g, h in zip(one, two):
        found = group_pairs(g, h)
        if found is None:
            return None
        out += found
    out += [(c, "") for g in one[len(two):] for c in g if looked(c)]
    if more := two[len(one):]:
        if not out or not looked(out[-1][0]) or out[-1][0] is not one[-1][-1]:
            return None
        out[-1] = (out[-1][0], " | ".join([out[-1][1], *map(text, more)]))
    return out


def chunk_pairs(a, b, target):
    if a.kind != b.kind or len(a.lines) != len(b.lines):
        return None
    out = []
    for i in range(len(a.lines)):
        found = line_pairs(a, b, i, target)
        if found is None or any(" =>" in str(x) or " =>" in c.text for c, x in found):
            return None
        out += found
    return out


def size(chunk):
    return sum(len(x) + 1 for x in chunk.lines)


def align(core, version, target):
    """Pairs (i, j): chunk i of the core is chunk j of the version. None as i: only the version has it. None as j: only the core has it."""
    found, n, m = {}, len(core), len(version)

    def cost(i, j):
        pairs, block = chunk_pairs(core[i], version[j], target), size(version[j]) + 12
        strings = block + 1 if pairs is None else sum(min(len(c.text), 22) + 4 + len(x[0] if isinstance(x, list) else x) for c, x in pairs if x != c.text) + abs(size(core[i]) - size(version[j])) / 10
        found[i, j] = pairs if strings <= block * 1.2 else None      # a little longer is better than a block: a string follows its core
        return min(strings, block)
    best = {(0, 0): (0, None)}
    for i in range(n + 1):
        for j in range(m + 1):
            ways = [(best[i - 1, j][0] + 15, (i - 1, j))] if i else []
            ways += [(best[i, j - 1][0] + size(version[j - 1]) + 15, (i, j - 1))] if j else []
            if i and j and core[i - 1].kind == version[j - 1].kind:
                ways.append((best[i - 1, j - 1][0] + cost(i - 1, j - 1), (i - 1, j - 1)))
            if ways:
                best[i, j] = min(ways, key=lambda x: x[0])
    out, at = [], (n, m)
    while at != (0, 0):
        last = best[at][1]
        i, j = last[0] if last[0] < at[0] else None, last[1] if last[1] < at[1] else None
        out.append((i, j))
        at = last
    return [(i, j, found.get((i, j))) for i, j in reversed(out)]


def strings_of(pairs, needs, words, every, long):
    """The lines for the strings. A key with different values has one line for each cell, in their order."""
    by = {}
    for c, value in pairs:
        by.setdefault((key_of(c), c.sort == "v"), []).append((c, value))
    out, shared = {}, []
    for (key, voice), xs in by.items():
        values = [SAME if x == c.text else x for c, x in xs]
        if all(c.shared and needs.string(c) for c, _ in xs) and len(set(map(str, values))) == 1:
            value = xs[0][1]
            shared.append((xs[0][0].text, value))
            if (w := words.get(xs[0][0].text)) and (w.key if w.value is None else w.value) == value:
                continue
        elif all(x is SAME for x in values) and not any(needs.string(c) for c, _ in xs):
            continue
        if all(x is SAME for x in values) and not any(needs.string(c) for c, _ in xs):
            continue
        while len(values) > 1 and values[-1] == values[-2]:
            values.pop()
        name = key if long else edition.short(key, every)
        out[key, voice] = [name if x is SAME else f"{name} => {x[0] if isinstance(x, list) else x}".rstrip() for x in values]
    return [line for lines in out.values() for line in lines], shared


def split(core, version, head, words, long=False):
    """The text of NN.txt for a complete version, or None."""
    target = head["target"]
    (top, body), (own, other) = core, version
    needs = edition.Needs(head, target)
    if own["title"] != top["title"] or len(own["goals"]) != len(top["goals"]):
        return None
    every = edition.keys_of(core, target)
    rows, blocks = align(body, other, target), set()
    extra = {k: x for k, x in own.items() if k not in ("subtitle", "goals") and top.get(k) != x}
    if set(top) - set(own):
        return None
    for _ in range(12):
        pairs = list(zip(edition.head_cells(top), [str(own["subtitle"]), *map(str, own["goals"])]))
        sections, count, last = [], collections.Counter(), ("start", 1)
        if extra:
            sections.append(["@ head", *(x for x in edition.head_lines(extra)[1:-1])])
        for i, j, found in rows:
            if i is not None:
                count[body[i].kind] += 1
                last = (body[i].kind, count[body[i].kind])
            if j is None:
                sections.append([f"@ drop {last[0]} {last[1]}"])
            elif i is None:
                name = f"@ after {last[0]} {last[1]}"
                if sections and sections[-1][0] == name:
                    sections[-1] += ["", *other[j].lines]
                else:
                    sections.append([name, *other[j].lines])
            elif found is None or i in blocks:
                sections.append([f"@ {last[0]} {last[1]}", *other[j].lines])
            else:
                pairs += found
        lines, shared = strings_of(pairs, needs, words, every, long)
        kinds = [k for s in sections if (k := s[0].split()[-2]) not in ("@", "start")]
        out = "\n".join(lines) + "\n" + (f"\n{edition.core_line(body, kinds)}\n" if kinds else "") + "".join("\n" + "\n".join(s) + "\n" for s in sections)
        try:
            done = edition.merge(core, out, head, target, words, "strings", "core")
        except LessonError:
            return None
        new = edition.unit(done.text, "merged")
        wrong = [k for k, (a, b) in enumerate(zip(new[1], other)) if a.lines != b.lines]
        if new[0] == own and len(new[1]) == len(other) and not wrong:
            if done.missing or done.stale:
                return None
            return Result(out, sum(len(x) + 1 for s in sections for x in s), shared)
        more = {i for i, j, found in rows if i is not None and j in wrong and found is not None} - blocks
        if not more:
            return None
        blocks |= more
    return None


def readings(core, version):
    """What the version does with the sounds of the words in brackets: same, none or own."""
    def sounds(units):
        return [c.text for _, body in units for x in body if x.kind == "words" for i in range(len(x.lines)) for c in cells(x, i) if c.sort == "r"]
    a, b = sounds(core), sounds(version)
    return "none" if a and not b else "own" if a and len(set(a) & set(b)) < len(set(a)) / 2 else "same"


def head_strings(core, own):
    """The part of book.yaml that is only in the edition, or None when the core has a line that the edition does not have."""
    out = {}
    for k, x in own.items():
        if isinstance(x, dict) and isinstance(core.get(k), dict):
            x = head_strings(core[k], x)
            if x is None:
                return None
            if x:
                out[k] = x
        elif k not in core or core[k] != x:
            out[k] = x
    return None if set(core) - set(own) else out


def head_text(head):
    """book.yaml of an edition: one line for each value, and one line for each person."""
    def one(x):
        return yaml.safe_dump(x, allow_unicode=True, default_flow_style=True, sort_keys=False, width=1 << 20).removesuffix("\n").removesuffix("\n...")
    return "".join(f"{k}:\n" + "".join(f"  {a}: {one(b)}\n" for a, b in x.items()) if isinstance(x, dict) else f"{k}: {one(x)}\n" for k, x in head.items())


class Work:
    """A book that gets its new form: the core and the version of each unit."""

    def __init__(self, folder, base=None):
        self.folder, self.units, self.faults = pathlib.Path(folder), {}, []
        self.own = load(self.folder / "book.yaml")
        self.head = edition.head_of(self.folder)
        base = base or self.own.get("base")
        core = edition.core_of(self.folder, base)
        self.head = self.head | ({"base": base} if base else {})
        for path in sorted(self.folder.glob("[0-9][0-9].md")) if core else ():
            if (core / path.name).exists():
                self.units[path] = (edition.core_unit(core / path.name), edition.unit(path.read_text(encoding="utf-8"), path))
        self.head = self.head | {"readings": readings(*zip(*self.units.values()))} if self.units and "readings" not in self.own else self.head
        self.core = core

    def results(self, words, long=False):
        return {path: split(*x, self.head, words, long) for path, x in self.units.items()}

    def book(self):
        """The new text of book.yaml. A book with `readings: same` does not say it."""
        if "target" not in self.own:
            return (self.folder / "book.yaml").read_text(encoding="utf-8")
        core = {k: x for k, x in load(self.core / "book.yaml").items() if k != "base"}
        own = head_strings(core, {k: x for k, x in self.own.items() if k != "base"})
        more = {k: x for k, x in (("base", self.head.get("base")), ("readings", self.head["readings"])) if x and x != "same"}
        if own is None:         # the edition has no line for a thing that the core says, so its head stays complete
            return (self.folder / "book.yaml").read_text(encoding="utf-8") + head_text({k: x for k, x in more.items() if k not in self.own})
        first = {k: own[k] for k in ("name", "learner") if k in own}
        assert edition.joined(core, own) == {k: x for k, x in self.own.items() if k != "base"}
        return head_text(first | more | {k: x for k, x in own.items() if k not in first})


def dictionary(results, words):
    """The dictionary with the new pairs: a key that two or more units have, always with the same value."""
    found, count = {}, collections.Counter()
    for r in results:
        for key, value in r.shared:
            found.setdefault(key, set()).add(value)
            count[key] += 1
    return {k: x.key if x.value is None else x.value for k, x in words.items()} | {k: min(xs) for k, xs in found.items() if k not in words and len(xs) == 1 and count[k] > 1}


def dictionary_text(words):
    return "".join(f"{k}\n" if k == x else f"{k} => {x}\n" for k, x in sorted(words.items(), key=lambda x: (x[0].lower(), x[0])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="*", type=pathlib.Path)
    p.add_argument("--all", action="store_true")
    p.add_argument("--base", help="the language of the core, if it is not the usual one")
    p.add_argument("--dry", action="store_true", help="write nothing, only show the numbers")
    p.add_argument("--long", action="store_true", help="write each key complete")
    a = p.parse_args()
    if a.all and not a.dry or not a.all and not a.folder:
        p.error("give the folders of the books, or --all --dry")
    folders = sorted(x.parent for x in pathlib.Path("books").glob("*/*/*/book.yaml")) if a.all else a.folder
    sets = {}
    for folder in folders:
        work = Work(folder, a.base)
        if work.units:
            sets.setdefault(edition.dictionary_of(work.head), []).append(work)
        else:
            print(f"{folder}: no unit has a core")
    total = collections.Counter()
    for path, works in sorted(sets.items()):
        old = edition.words(path)
        shared = dictionary([r for w in works for r in w.results(old, a.long).values() if r], old)
        words = {k: edition.Entry(k, None if k == x else x, 0) for k, x in shared.items()}
        for w in works:
            n = collections.Counter()
            book = None
            for file, r in w.results(words, a.long).items():
                before = len(file.read_text(encoding="utf-8"))
                n["units"] += 1
                if not r or r.sections > MOST * before:
                    print(f"{file}: stays a complete unit, " + (f"{r.sections} of {before} characters are in sections" if r else "the merged text is not the same"))
                    continue
                n.update(done=1, before=before, after=len(r.text), sections=r.sections)
                if not a.dry:
                    file.with_suffix(".txt").write_text(r.text, encoding="utf-8")
                    file.unlink()
            if n["done"]:
                book = w.book()
                if not a.dry:
                    (w.folder / "book.yaml").write_text(book, encoding="utf-8")
            total.update(n)
            print(f"{w.folder}: {n['done']} of {n['units']} units, {n['before']} -> {n['after']} characters, {n['sections']} of them in sections, readings {w.head['readings']}, book.yaml {len((w.folder / 'book.yaml').read_text(encoding='utf-8')) if a.dry else ''} -> {len(book or "")}")
        text_ = dictionary_text(shared)
        print(f"{path}: {len(shared)} pairs, {len(text_)} characters")
        total["words"] += len(text_)
        if not a.dry:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text_, encoding="utf-8")
    print(f"all: {total['done']} of {total['units']} units, {total['before']} -> {total['after']} characters, and {total['words']} in the dictionaries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
