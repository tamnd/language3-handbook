# Add a language

The programs find most of a new language by themselves: the tests and `press.levels` read `levels/*.yaml`, and a book without its own colour becomes grey blue. This page lists what a person must still do.

## For each new target language

1. `levels/<target>.yaml`: the sizes, the can-do lines and the points of each level. The form is in [levels/README.md](../levels/README.md). Add there the row of the examination, the column in the table of levels and the sources.
2. `books/<target>/story.md`: the people, the words and the surprises of the first book, the same for all learners.
3. `books/<target>/<learner>/a1/`: `book.yaml` and the units. The form is in [lesson-format.md](lesson-format.md).
4. `pictures/<target>/`: the icons, with a record for each, and the list `wanted.yaml` of the pictures that the book still needs.
5. `README.md`: a row in the table of books, and a line about the state of the language if the reader must know more.
6. `changes/<name>.md`: one line that starts with `- Added:`.

## Only if the language needs it

- **How words change.** `press.method` counts how often a unit uses a word. Put the language into one of the three sets in `press/method.py`: `SIGNS` (no spaces between words), `ENDS` (the end of a word changes) or `GLUED` (small words stand at the end of a word). A language in no set is searched by whole words. Hindi and Khmer have their own lines in the finder. Add two or three words of it to the test of the finder in `tests/test_method.py`.
- **Another script.** Add a free font to `scripts/fonts.py`, with its checksum and licence, and to the three lists `sans`, `display` and `hand` in `press/book.typ`. Give it only its own signs, as `hangul` does there, so that the other books do not change. The EPUB uses the fonts of the reader. If many readers have no good font for the script, put one into the book with `OWN` in `press/epub.py`. If one written sign has many letters in the file, or if its signs are higher than a line, add the language to `press/script.py`: then the puzzles cut whole signs and the lines get more room. [hindi-and-khmer.md](hindi-and-khmer.md) shows the result.
- **A reading above the signs.** The voice speaks the reading if a text has one, as in Japanese. If the reading is only a help for the eye, as the Latin letters above Hangul, add the language to `OWN_SOUND` in `press/tracks.py`. Say in the docs which system the readings follow.
- **The order of the word list.** It sorts by the reading, or by the word if it has no reading. If a dictionary of the language has another order, add it to `key` in `press/order.py`, with a test.
- **A colour.** Add it to `COLOURS` in `press/book.py`. White text on it must be easy to read.

## For a new language of the reader

`press/labels.yaml` and `labels/<learner>.yaml` hold the fixed words of the books. `press.method` also knows a few words of each reader language, for example "fast" and "without looking". Add yours to `FASTER`, `PHOTO`, `NEVER` and `CHOOSE`, or the check does not see them.

## Before you ask for a review

Run `python -m press.check`, `python -m press.levels` and `python -m press.method` with the folder of the book, then the tests, then make the PDF and look at each page. A new script shows its faults only on paper: a missing sign, a line that is too low, a word that breaks in the middle.
