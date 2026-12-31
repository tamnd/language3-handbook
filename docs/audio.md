# The sound of the books

The sound is not in git, because it is large and a program can make it again. It is in one release of this repository with the tag `audio`. This release is a prerelease, so it is never the latest one, and no workflow starts for its tag.

The release has one archive for each book: `<name of the book>-<first 12 signs of its sha256>.tar.gz`. An archive never changes. New sound gets a new file with a new name.

The file [audio.toml](../audio.toml) says which archive belongs to the books of this commit:

```toml
[vi-from-en-a1]
file = "vi-from-en-a1-0123456789ab.tar.gz"
sha256 = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
```

A book that is not in `audio.toml` has no sound. Then the online lessons of this book show the text, and they have no buttons to hear it.

## The archive

An archive has one folder with the name of the book, and no other folder. The folder has these files for each track:

| File | Content |
| --- | --- |
| `NN-NN.m4a` | the sound of a track: the number of the unit and the number of the track |
| `NN-NN.json` | the text, the voice and the time of each line, as the program for the sound writes it |
| `NN-NN.slow.m4a`, `NN-NN.slow.json` | the slow version, if there is one |
| `NN-NN.repeat.m4a`, `NN-NN.repeat.json` | the version with time to repeat, if there is one |
| `index.json` | a list of the tracks. It can be missing |

These commands make an archive from the folder `audio/vi-from-en-a1` and show its sha256:

```sh
tar -C audio -czf vi-from-en-a1.tar.gz vi-from-en-a1
sha256sum vi-from-en-a1.tar.gz
```

Then give the file its full name, attach it to the release `audio`, and change `audio.toml` in a pull request.

## Get the sound

```sh
python3 scripts/audio.py
```

This command loads the archive of each book in `audio.toml`, checks its sha256, and writes the files to `audio/`. It stops when a hash is wrong or when an archive has another file. `python3 scripts/audio.py vi-from-en-a1` does it for one book, and `--from FOLDER` takes the archives from a folder, so that you can test them before the release.
