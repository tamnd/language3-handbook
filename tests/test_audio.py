"""Tests of audio.toml and of the script that gets the sound."""

import hashlib
import importlib.util
import io
import pathlib
import tarfile
import tempfile
import unittest

ROOT = pathlib.Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("audio_script", ROOT / "scripts/audio.py")
audio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audio)

NAME = "vi-from-en-a1"


def pack(folder, files):
    """Make an archive with these files, and its entry in audio.toml."""
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as tar:
        for path, text in files.items():
            info = tarfile.TarInfo(path)
            info.size = len(text)
            tar.addfile(info, io.BytesIO(text))
    sha = hashlib.sha256(data.getvalue()).hexdigest()
    entry = {"file": f"{NAME}-{sha[:12]}.tar.gz", "sha256": sha}
    (folder / entry["file"]).write_bytes(data.getvalue())
    return entry


class Audio(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = pathlib.Path(temp.name)
        self.out = self.source / "audio"

    def test_the_file_of_this_repository(self):
        names = {x.parent.relative_to(ROOT / "books").parts for x in (ROOT / "books").rglob("book.yaml")}
        for name in audio.read(ROOT / "audio.toml"):
            target, _, learner, level = name.split("-", 3)
            self.assertIn((target, learner, level), names)

    def test_faults(self):
        good = {"file": f"{NAME}-{'a' * 12}.tar.gz", "sha256": "a" * 64}
        self.assertEqual(audio.faults({NAME: good}), [])
        part = "la-from-en-b1-1"        # a level can have more than one book
        self.assertEqual(audio.faults({part: {**good, "file": f"{part}-{'a' * 12}.tar.gz"}}), [])
        for name, book in [
            ("..", good),
            (NAME, {"file": good["file"]}),
            (NAME, {**good, "sha256": "a" * 12}),
            (NAME, {**good, "file": "../x.tar.gz"}),
        ]:
            self.assertTrue(audio.faults({name: book}), book)

    def test_get(self):
        entry = pack(self.source, {f"{NAME}/01-01.m4a": b"sound", f"{NAME}/01-01.slow.json": b"{}"})
        self.assertTrue(audio.get(NAME, entry, self.out, self.source))
        self.assertEqual((self.out / NAME / "01-01.m4a").read_bytes(), b"sound")
        self.assertFalse(audio.get(NAME, entry, self.out, self.source))
        # New sound takes the place of the old one.
        entry = pack(self.source, {f"{NAME}/01-02.m4a": b"new"})
        self.assertTrue(audio.get(NAME, entry, self.out, self.source))
        self.assertEqual([x.name for x in (self.out / NAME).iterdir()], ["01-02.m4a"])

    def test_a_wrong_hash_stops(self):
        entry = pack(self.source, {f"{NAME}/01-01.m4a": b"sound"})
        (self.source / entry["file"]).write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "the sha256 is"):
            audio.get(NAME, entry, self.out, self.source)
        self.assertFalse((self.out / NAME).exists())

    def test_a_file_outside_the_folder_stops(self):
        for path in ["../01-01.m4a", "01-01.m4a", f"{NAME}/x/01-01.m4a", f"{NAME}/run.sh", "/tmp/01-01.m4a"]:
            entry = pack(self.source, {path: b"x"})
            with self.assertRaisesRegex(ValueError, "is not the sound of a track"):
                audio.get(NAME, entry, self.out, self.source)


if __name__ == "__main__":
    unittest.main()
