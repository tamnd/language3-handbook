"""Make the course books: one PDF and one EPUB for each folder.

usage: python3 -m press [FOLDER ...] [--out dist]
"""

import argparse
import concurrent.futures
import io
import pathlib
import shutil

from .book import Book
from .epub import Epub
from .typ import Writer

HERE = pathlib.Path(__file__).parent
# The file of the EPUB, the signs of the text, and the fonts of the PDF that it comes from. The second one is for the signs that the first one does not have.
FACES = {"sans-400.ttf": "Commissioner-Regular.ttf", "sans-700.ttf": "Commissioner-Bold.ttf", "title.ttf": "CommissionerDisplay-Bold.ttf"}


def small_fonts(folder):
    """A function that gives the fonts with only the signs of a text."""
    def make(text):
        from fontTools import subset
        out = {}
        for name, source in FACES.items():
            options = subset.Options(layout_features=["*"], notdef_outline=True, recalc_timestamp=False)
            font = subset.load_font(folder / source, options)
            s = subset.Subsetter(options)
            s.populate(text=text)
            s.subset(font)
            buf = io.BytesIO()
            font.save(buf)
            out[name] = buf.getvalue()
        return out
    return make


def make(folder, a):
    import typst

    book = Book(folder, a.pictures, a.audio, edition=a.edition, date=a.date)
    root = pathlib.Path("build/press") / book.name
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    (root / "book.typ").write_text((HERE / "book.typ").read_text(encoding="utf-8").replace('"CJK"', '"Klee One"' if book.target == "ja" and book.learner != "zh" else '"LXGW WenKai GB"'), encoding="utf-8")
    shutil.copytree(HERE / "icons", root / "icons")
    if a.pictures.exists():
        shutil.copytree(a.pictures, root / "pictures", copy_function=lambda x, y: pathlib.Path(y).symlink_to(pathlib.Path(x).resolve()))
    (root / "main.typ").write_text(Writer(book).write(), encoding="utf-8")
    given = {"root": "/", "font_paths": [a.fonts], "ignore_system_fonts": True}
    typst.compile(root / "main.typ", output=a.out / f"{book.name}.pdf", timestamp=0, **given)

    if a.epub:
        from PIL import Image
        (root / "cover.typ").write_text(Writer(book).cover(), encoding="utf-8")
        png = typst.compile(root / "cover.typ", format="png", ppi=150, **given)
        buf = io.BytesIO()
        Image.open(io.BytesIO(png[0] if isinstance(png, list) else png)).convert("RGB").save(buf, "JPEG", quality=85)
        Epub(book).write(a.out / f"{book.name}.epub", buf.getvalue(), small_fonts(a.fonts))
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
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    folders = a.folder or sorted(x.parent for x in pathlib.Path("books").glob("*/*/book.yaml"))
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        for name in pool.map(make, folders, [a] * len(folders)):
            print(name)


if __name__ == "__main__":
    main()
