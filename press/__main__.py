"""Make the course books: one PDF and one EPUB for each folder.

usage: python3 -m press [FOLDER ...] [--out dist]
       python3 -m press FOLDER --units 7-12 --no-epub      only these units, to look at their pages
"""

import argparse
import io
import pathlib
import re
import shutil

from .book import Book
from .epub import OWN, Epub
from .typ import Writer

HERE = pathlib.Path(__file__).parent
# The file of the EPUB, the signs of the text, and the fonts of the PDF that it comes from.
FACES = {"sans-400.ttf": "SourceSans3-Regular.ttf", "sans-700.ttf": "SourceSans3-Bold.ttf", "title.ttf": "Baloo2-ExtraBold.ttf"}


def small_fonts(folder, *targets):
    """A function that gives the fonts with only the signs of a text. Hindi and Khmer have fonts of their own, because many readers draw these signs badly or not at all."""
    def make(text):
        from fontTools import subset
        out = {}
        for name, source in (FACES | {n: x for t in targets for n, x in OWN.get(t, {}).items()}).items():
            options = subset.Options(layout_features=["*"], notdef_outline=True, recalc_timestamp=False)
            font = subset.load_font(folder / source, options)
            s = subset.Subsetter(options)
            s.populate(text=text if name in FACES else text + "\u25cc")      # the circle below a vowel sign that stands alone
            s.subset(font)
            buf = io.BytesIO()
            font.save(buf)
            out[name] = buf.getvalue()
        return out
    return make


def cause_first(diagnostic):
    """All faults that Typst found. A unit that stops with a fault has no labels, so the faults about labels come last."""
    faults = re.split(r"(?m)^(?=error: )", diagnostic)
    return "".join(sorted(faults, key=lambda x: x.startswith("error: label ")))


def some(text):
    """The first and the last number of `7-12`, or of `7`."""
    first, _, last = text.partition("-")
    return int(first), int(last or first)


def make(folder, a):
    import typst

    book = Book(folder, a.pictures, a.audio, edition=a.edition, date=a.date)
    if a.units:
        first, last = a.units
        book.lessons = [x for x in book.lessons if first <= x.head["unit"] <= last]
    root = pathlib.Path("build/press") / book.name
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    (root / "book.typ").write_text((HERE / "book.typ").read_text(encoding="utf-8").replace('"CJK"', '"Klee One"' if book.target == "ja" and book.learner != "zh" else '"LXGW WenKai GB"'), encoding="utf-8")
    shutil.copy(HERE / "strokes.typ", root)
    shutil.copytree(HERE / "icons", root / "icons")
    if a.pictures.exists():
        shutil.copytree(a.pictures, root / "pictures", copy_function=lambda x, y: pathlib.Path(y).symlink_to(pathlib.Path(x).resolve()))
    (root / "main.typ").write_text(Writer(book).write(), encoding="utf-8")
    given = {"root": "/", "font_paths": [a.fonts], "ignore_system_fonts": True}
    try:
        typst.compile(root / "main.typ", output=a.out / f"{book.name}.pdf", timestamp=0, **given)
    except typst.TypstError as error:      # the text of the error is only the first fault, and that is often not the cause
        raise SystemExit(f"{book.name}: {cause_first(error.diagnostic)}")

    if a.epub:
        from PIL import Image
        (root / "cover.typ").write_text(Writer(book).cover(), encoding="utf-8")
        png = typst.compile(root / "cover.typ", format="png", ppi=150, **given)
        buf = io.BytesIO()
        Image.open(io.BytesIO(png[0] if isinstance(png, list) else png)).convert("RGB").save(buf, "JPEG", quality=85)
        Epub(book).write(a.out / f"{book.name}.epub", buf.getvalue(), small_fonts(a.fonts, book.target))
    return book.name


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", nargs="*", type=pathlib.Path)
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path("dist"))
    p.add_argument("--pictures", type=pathlib.Path, default=pathlib.Path("pictures"))
    p.add_argument("--audio", type=pathlib.Path, default=pathlib.Path("audio"))
    p.add_argument("--fonts", type=pathlib.Path, default=pathlib.Path("build/fonts"))
    p.add_argument("--edition", default="")
    p.add_argument("--date", default="")
    p.add_argument("--no-epub", dest="epub", action="store_false")
    p.add_argument("--units", type=some, metavar="7-12", help="only these units, to look at a part of a book")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    folders = a.folder or sorted(x.parent for x in pathlib.Path("books").glob("*/*/*/book.yaml"))
    for folder in folders:
        print(make(folder, a), flush=True)


if __name__ == "__main__":
    main()
