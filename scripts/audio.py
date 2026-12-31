"""Get the sound of the books that audio.toml names, and check it. docs/audio.md describes the files.

usage: python3 scripts/audio.py [--out FOLDER] [--from FOLDER] [BOOK...]

--out is the folder for the sound, audio/ when it is not there. --from takes the archives from a folder and not from the release. BOOK is the name of a book, such as vi-from-en-a1.
"""

import argparse
import hashlib
import pathlib
import re
import shutil
import sys
import tarfile
import tomllib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASE = "https://github.com/tamnd/language3-handbook/releases/download/audio/"
FILE = re.compile(r"\d\d-\d\d(\.slow|\.repeat)?\.(m4a|json)|index\.json")


def faults(books):
    """What is wrong in audio.toml."""
    out = []
    for name, book in books.items():
        if not re.fullmatch(r"[a-z]+-from-[a-z]+-[a-z]\d(-\d+)?", name):
            out.append(f"{name} is not the name of a book")
        if not isinstance(book, dict) or set(book) != {"file", "sha256"}:
            out.append(f"{name} needs file and sha256, and nothing else")
        elif not re.fullmatch(r"[0-9a-f]{64}", book["sha256"]):
            out.append(f"{name}: sha256 needs 64 signs from 0 to 9 and a to f")
        elif book["file"] != f"{name}-{book['sha256'][:12]}.tar.gz":
            out.append(f"{name}: the name of the file must be {name}-{book['sha256'][:12]}.tar.gz")
    return out


def read(path):
    books = tomllib.loads(path.read_text("utf-8"))
    if bad := faults(books):
        raise ValueError(f"{path.name}: " + "; ".join(bad))
    return books


def unpack(archive, name, out):
    """Put the sound of one book into its folder. The archive can have only the files of tracks, below the name of the book."""
    folder = out / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            path = pathlib.PurePosixPath(member.name)
            if member.isdir() and str(path) == name:
                continue
            if not member.isfile() or str(path.parent) != name or not FILE.fullmatch(path.name):
                raise ValueError(f"{archive.name}: {member.name} is not the sound of a track")
            with tar.extractfile(member) as data, (folder / path.name).open("wb") as file:
                shutil.copyfileobj(data, file)


def get(name, book, out, source=None):
    out.mkdir(parents=True, exist_ok=True)
    mark = out / f"{name}.sha256"
    if mark.exists() and mark.read_text() == book["sha256"] and (out / name).is_dir():
        return False
    archive = out / book["file"]
    if source:
        shutil.copyfile(source / book["file"], archive)
    else:
        request = urllib.request.Request(RELEASE + book["file"], headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(request, timeout=60) as answer, archive.open("wb") as file:
            shutil.copyfileobj(answer, file)
    try:
        with archive.open("rb") as file:
            found = hashlib.file_digest(file, "sha256").hexdigest()
        if found != book["sha256"]:
            raise ValueError(f"{book['file']}: the sha256 is {found}, but audio.toml says {book['sha256']}")
        mark.unlink(missing_ok=True)
        unpack(archive, name, out)
    finally:
        archive.unlink()
    mark.write_text(book["sha256"])
    return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument("books", nargs="*")
    p.add_argument("--out", type=pathlib.Path, default=ROOT / "audio")
    p.add_argument("--from", dest="source", type=pathlib.Path)
    a = p.parse_args()
    try:
        books = read(ROOT / "audio.toml")
        for name in a.books or books:
            if name not in books:
                print(f"audio: {name} has no sound")
            else:
                print(f"audio: {name}", "is new" if get(name, books[name], a.out, a.source) else "is there already")
    except (ValueError, OSError, tarfile.TarError) as e:
        sys.exit(f"audio: {e}")


if __name__ == "__main__":
    main()
