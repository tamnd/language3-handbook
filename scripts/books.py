#!/usr/bin/env python3
"""Make the books in dist/. A book that did not change since the last release comes from that release, and only the other books are made.

Each release has the file books.json. For each book it has the hash of all files that the book comes from, the edition that made the book, and the sha256 of its files.

usage: python scripts/books.py --data COURSES_FOLDER --courses COMMIT [--edition X.Y.Z] [--date YYYY-MM-DD] [--all]
"""

import argparse
import concurrent.futures
import hashlib
import json
import os
import pathlib
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request

LAST = "https://github.com/tamnd/language3-handbook/releases/latest/download/"
DIST = pathlib.Path("dist")
LHB = shlex.split(os.environ.get("LHB", "lhb"))


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def key(paths, *words):
    """One hash for all files below these paths. A path that does not exist counts too, so that a new file changes the hash."""
    h = hashlib.sha256("\0".join(words).encode())
    for path in map(pathlib.Path, paths):
        files = sorted(p for p in path.rglob("*") if p.is_file() and "__pycache__" not in p.parts) if path.is_dir() else [path]
        for p in files:
            h.update(f"\0{p}\0{sha256(p) if p.exists() else 'none'}".encode())
    return h.hexdigest()


def books(data, courses):
    """All books as name: (hash, command)."""
    out = {}
    tool = LHB + ["--root", str(data), "book"]
    for folder in sorted(pathlib.Path("general").glob("*/*/")):
        labels = f"labels/{folder.name}.yaml"
        out[f"{folder.parent.name}-{folder.name}"] = (key([labels, folder, "uv.lock"], courses), [*tool, "--text", str(folder), "--labels", labels])
    for folder in sorted(p.parent for p in pathlib.Path("books").glob("*/*/*/book.yaml")):
        name = next(x[6:].strip() for x in (folder / "book.yaml").read_text(encoding="utf-8").splitlines() if x.startswith("name: "))
        target = folder.parts[1]
        shared = ["press", "scripts/fonts.py", "uv.lock", "pictures/all", f"pictures/{target}", f"audio/{name}"]
        out[name] = (key([folder, *shared]), [sys.executable, "-m", "press", str(folder)])
    # A pair with no written lessons gets a book that the program makes from the course data.
    written = {name.rpartition("-")[0] for name in out}
    subprocess.run([*LHB, "--root", str(data), "join", "--out", "build/pairs"], check=True, stdout=subprocess.DEVNULL)
    for file in sorted(pathlib.Path("build/pairs").glob("*.json")):
        pair = file.stem
        target, learner = pair.split("-from-")
        if pair not in written:
            text, labels = pathlib.Path("languages") / target / learner, f"labels/{learner}.yaml"
            out[pair] = (key([labels, text, "uv.lock"], courses), [*tool, pair, "--labels", labels, *(["--text", str(text)] if text.is_dir() else [])])
    return out


def fetch(name):
    for wait in (1, 4, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(LAST + name, headers={"User-Agent": "curl/8"}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or not wait:
                return None
        except OSError:
            if not wait:
                return None
        time.sleep(wait)


def take(record):
    """Copy a book from the last release. False if a file is not there or is not the same."""
    for name, digest in record["files"].items():
        data = fetch(name)
        if data is None or hashlib.sha256(data).hexdigest() != digest:
            return False
        (DIST / name).write_bytes(data)
    return True


def make(name, command, edition, date):
    start = time.time()
    r = subprocess.run([*command, "--edition", edition, "--date", date, "--out", str(DIST)], capture_output=True, text=True)
    files = sorted(p for p in DIST.glob(f"{name}.*") if p.suffix in (".pdf", ".epub"))
    if r.returncode or len(files) != 2:
        raise RuntimeError(f"{name}: {len(files)} files\n{r.stdout[-2000:]}{r.stderr[-4000:]}")
    return {"edition": edition, "date": date, "files": {p.name: sha256(p) for p in files}}, time.time() - start


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=pathlib.Path, required=True)
    p.add_argument("--courses", required=True)
    p.add_argument("--edition", default="")
    p.add_argument("--date", default="")
    p.add_argument("--all", action="store_true", help="make each book, also a book that did not change")
    a = p.parse_args()

    want = books(a.data, a.courses)
    last = {} if a.all else json.loads(fetch("books.json") or b"{}")
    same = [n for n, (h, _) in want.items() if last.get(n, {}).get("hash") == h]
    out = {}
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for name, ok in zip(same, pool.map(take, [last[n] for n in same])):
            if ok:
                out[name] = last[name]
    new = [n for n in want if n not in out]
    if any("press" in want[n][1] for n in new):
        subprocess.run([sys.executable, "scripts/fonts.py"], check=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for name, (record, seconds) in zip(new, pool.map(lambda n: make(n, want[n][1], a.edition, a.date), new)):
            out[name] = {"hash": want[name][0], **record}
            print(f"made {name} in {seconds:.1f} s", flush=True)
    (DIST / "books.json").write_text(json.dumps(dict(sorted(out.items())), indent=1) + "\n", encoding="utf-8")
    pathlib.Path("build/made.txt").write_text("".join(f"dist/{n}.epub\n" for n in new), encoding="utf-8")
    print(f"books: {len(new)} made, {len(out) - len(new)} the same as in the last release")


if __name__ == "__main__":
    main()
