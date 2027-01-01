# The units as data for the online lessons

The online lessons and the books have one source: the Markdown files in `books/`. This command writes one JSON file for each unit:

```
uv run python -m press.web books/vi/en --out build/web
uv run python -m press.web books --out build/web
```

The second command does it for all books. The file of unit 1 of the first Vietnamese book for speakers of English is `build/web/vi-from-en-a1/01.json`. The name of the folder is the `name` in `book.yaml`. For a book whose name has no level, it comes from `target`, `learner` and `level`. `--pictures` and `--audio` give the folders with the pictures and the sound.

An [edition](editions.md) gives complete units too. Its JSON is the same as that of a unit in one file. The command stops when a string is missing, because the page would show the text of the core. It finds the dictionary in `learners/` of the folder where you start it.

The files have no HTML, and they say nothing about the look. The app language3-app makes the exercises and the pages from them.

## Text

A text is a list. A string in it is normal text. An object in it has one key:

| Key | Value |
| --- | --- |
| `target` | a text in the language that the book teaches |
| `strong`, `em` | a text |
| `ruby` | the signs and their reading, as `["日本", "にほん"]` |
| `blank` | a gap to fill, with the number of the lines `_` |
| `key` | a string in the form of code |
| `link` | the words and the address |

Lines of a talk or a story, new words and parts of a pattern are always in the target language, so they have no `target` around them.

## One unit

| Key | Value |
| --- | --- |
| `form` | the number of this form, 1 now. It changes when an old reader cannot read a new file |
| `book` | `name`, `target`, `learner`, `level` as in the address (`a1`, or `b1-1` when a level has more than one book), `tag` for the attribute `lang`, `own_name`, `title`, `subtitle`, `state` |
| `unit`, `title`, `subtitle`, `goals`, `picture` | the head of the unit |
| `people` | for each person of the book the `name`, and `about` and `age` when the book has them |
| `blocks` | the blocks of the unit in their order |
| `tracks` | for each track the lines with `speaker`, `text` and `reading`, and `sound` |
| `pictures` | for each name in the unit the file and the record, or `null` when nobody has made the picture yet. `face-minh` and `body-minh` are the drawings of a person who speaks. `face-minh-happy` and `face-minh-surprised` are there only when the drawings exist |

`sound` is `null` when there is no sound, or when the sound is of an older text. Else it has the `file`, the `times` of each line in seconds, and the `credit` of the voices. `slow` and `slow_times` are the same for the slow version.

## The blocks

Each block has a `kind`. It can have a `title` and a `track`. The kinds are the kinds of the [lesson format](lesson-format.md), and `step`, `h2`, `h3`, `p`, `ul`, `ol` and `table`.

| Kind | Keys |
| --- | --- |
| `step` | `skill`, `picture` |
| `p`, `ul`, `ol`, `big` | `rows`: a list of texts |
| `table` | `rows`: lists of texts |
| `talk` | `rows` with `who`, `text`, `meaning` and `glosses`. A gloss has `text` and `meaning`. From B2 the `meaning` of each row can be empty, and then there is no translation to show |
| `song` | `meaning` of the title, `verses`, each with its lines (`text`, `meaning`), and `by` |
| `story` | `meaning` of the title (from B2 it can be empty), `picture`, `rows` with `text` and `glosses` |
| `words` | `rows` with `text`, `reading`, `meaning`, `example` and `picture` |
| `pattern` | `parts`, `meanings`, `more` with one list for each line below, and `change`: for each part, if another word can stand there |
| `mistake` | `no`, `yes`, `why` |
| `ladder` | `rows` with `text`, `meaning`, `note` |
| `examples` | `rows` with `text`, `meaning` |
| `signs` | `rows` with `text`, `reading`, `meaning`, `about`, `words` |
| `strokes` | `rows` with `text`, `reading`, `meaning`, `about`, and `words` with `form` (`word` or `hand`), `text`, `reading`, `meaning`, `letters`. The strokes are in a [file of their own](#the-strokes-of-the-signs) |
| `recall` | `rows` with `text`, the situation, and `answer`. It stands before the first `step`, and the online lesson starts with it |
| `can` | `rows` with `goal`, `text` |
| `tones` | `rows` with `text`, `meaning`, `name` and `heights`, numbers from 1 to 5 |
| `pitch` | `rows` with `text`, `meaning`, `beats` and `heights`, 5 for high and 2 for low |
| `say` | `text`: the instructions, and `rows`: lists of words |
| `role` | `cards` with `name` and `items` |
| `real` | `form` is `sign`, `menu`, `chat`, `ticket` or `note`. `title`, and `rows` with `text`, and `second` or `me`. A row with `text \| word = meaning` has `glosses`, as in `talk` |
| `write` | `text`: blocks, `start`, `example` |
| `puzzle` | `text`, `rows` with `text` and `meaning` |
| `picture`, `pictures` | `rows` with `picture` and `caption` |
| `exercise`, `try` | `text`: blocks before the items, `bank`, and `items` |
| all others | `blocks`: the text as blocks, and `picture` |

An item of an exercise has its `text`. It has `heard` when a voice says something, and `answer` when the key has one. An answer has the whole `text` of the key, and `right`.

`right` is what a program can check: one list for each way to answer, with one text for each gap. The program takes the text between stars at the start of the answer, and each text between stars after "Also right:", "or", "Cũng đúng:", "hoặc", "也对" or "或". When the answer starts with other words, `right` is empty, and only a person can compare. Put an answer that is also right after one of these words. If the key speaks about another word in another way, as in "many women choose *cô*", the app does not use that word as a wrong answer.

## The strokes of the signs

A unit of a Chinese, Japanese, Korean or Sindarin book with signs to write has a second file with their strokes, as `build/web/ja-from-en-a1/strokes/01.json`. Its keys are the texts of the rows in the blocks `signs` and `strokes`:

```json
{"一": {"strokes": [{"shape": "M506 506Q559 503 608 499...Z", "line": [[118, 495], [168, 512], [898, 487]], "number": [47, 476]}]}}
```

[strokes.md](strokes.md) describes the three fields of a stroke, the way to move them on a page, and the licence of each language. `under` is there for a mark of Tengwar that stands alone. It has the strokes of the pale letter below the mark. A sign in a `signs` block that has no data is not in the file.
