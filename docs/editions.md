# Editions: one core for many learners

A unit is written one time. This complete unit is the core. A book for other learners is an edition: it has only the translations of the texts of the core, and its own tips. Thus a correction of a dialogue, a story or an exercise is made in one file, and all editions get it.

## The core

The core is the version in the base language. The base language is English, and for the books that teach English it is Vietnamese. Some books were first written for other learners. Then the edition says it with the line `base: vi` in its `book.yaml`. The function `base_of` in `press/edition.py` has this rule, and no other file has it.

## The files

- `books/<target>/<learner>/<level>/book.yaml`: only the lines that are different from the core.
- `books/<target>/<learner>/<level>/NN.txt`: the strings of unit NN.
- `learners/<learner>/words.txt`: the dictionary, with the strings that all books for these learners share. For cores in Vietnamese, the file is `words-vi.txt`.

A unit of a book can still be a complete file `NN.md`. One book can have units in both forms, but one unit has only one form.

### book.yaml

```yaml
name: es-from-vi-a1
learner: vi
readings: own
title: Tiếng Tây Ban Nha cho người Việt
subtitle: Chiếc hộp trong tiệm sửa đồ
people:
  ha: {about: Chị là kỹ thuật viên âm thanh.}
```

An edition has no line `target`. The other lines, for example the voices of the people, come from the core. These lines are only for editions:

| Line | Effect |
| --- | --- |
| `base: vi` | the core is the version for Vietnamese speakers |
| `readings: own` | each sound in brackets after a word, as `(KAH-sah)`, needs a string. With `readings: none` the edition shows no sounds. Without this line the sounds are the same as in the core |
| `lines: target` | the lines of dialogues have no translation. This is for books from B1 and F3 |

## The strings

One line is one string: the text of the core, an arrow, and the text for the learner.

```text
Where is the key? => Chìa khóa ở đâu?
house, home => ngôi nhà
(KAH-sah) => (KA-xa)
Monday morning. Where… => Sáng thứ Hai. Trên kệ chỉ còn một vòng bụi.
Ramón
```

- The key is one cell of the core: a title, a goal, the meaning of a word, one meaning of a gloss, the translation of a line, an item or an answer of an exercise, or a line of text.
- A long key can stop after some words with the sign `…`. No other cell of the unit can start with the same words.
- A line without an arrow says that the text stays the same, for example a name. Do not write the same text on the two sides of an arrow.
- A meaning in brackets, `*text* (word = _meaning_)`, is for the learner too. Write the meaning in the language of the learner.
- If a text is in the core more than one time and needs different translations, write one line for each, in the order of the unit. The last line counts for all that follow.
- A line that starts with `# ` is a comment.

Text in the language that the book teaches needs no string. If such a text must be different, its key has stars. For a line of a dialogue or a story, this key gives the glosses of the line, because the learner can need other ones. The line itself never changes: all editions have the same sound. Glosses, `word = meaning`, go only to such a line. If an exercise has the same text, it does not change, and a string without glosses goes only to the exercise.

```text
*la mesa* => la mesa (MÊ-xa)
*¿Un paraguas?* => un paraguas = một cái ô
```

Write a translation for the learner, not for the dictionary. A Vietnamese line needs the pronouns of the two people, and a joke needs its own words. The string must be a good sentence when nobody sees the core.

## The blocks of the learner

Some blocks are not a translation, because the learner has other problems. They stand below the strings. Each one starts with a line `@`, and the number counts the blocks of this kind in the core.

```text
@ core mistake 2, note 3, say 1

@ mistake 1
::: mistake
no: Ramón es en la mesa.
yes: Ramón está en la mesa.
why: Nói chỗ ở thì dùng *está*.
:::

@ drop note 2

@ after say 1
::: note Ở Tây Ban Nha
Nghe máy, người ta nói *¿Diga?*
:::
```

| Section | Effect |
| --- | --- |
| `@ mistake 1` | the text below it replaces the first block `mistake` |
| `@ drop note 2` | the edition does not have the second note |
| `@ after say 1` | the text below it comes after the first block `say` |
| `@ after start 1` | the text below it comes before the first block |
| `@ head` | the lines below it replace lines of the head, for example `covers` |

A file with sections also has one line `@ core`, for example `@ core mistake 2, note 3, say 1`: it says how many blocks of these kinds the core had when the sections were written. When the core has another number, `press.check` gives a fault, because the sections can then be at the wrong blocks.

The kinds are the names of the blocks, and `step`, `h2`, `h3`, `p` (a line of text), `ul`, `ol` and `table`. Use a section for a tip, a mistake, a pair of sounds or a note about culture. Do not use it to write another exercise: then each correction needs two files again.

## The dictionary

When a unit has no string for a key, the dictionary can give it. This is only for meanings of words, glosses, titles and instructions. A translation of a sentence is always a string of the unit. When you write an edition, do not change the dictionary: put your string in the unit. `press.split` moves a pair to the dictionary when two or more units have it, always with the same translation.

## Write an edition

1. Make the folder and its `book.yaml`.
2. Write the list of the strings of a unit: `python -m press.edition books/es/vi/a2 --missing 09 > books/es/vi/a2/09.txt`. The strings that the dictionary has are not in the list. The last line is `@ core`, with the blocks of the core.
3. Fill in the translations. Read the core next to it.
4. Replace the blocks that are wrong for your learners.
5. Run `python -m press.check books/es/vi/a2`. It finds missing strings, strings that no cell of the core uses, and strings that still have a text in the language of the core. It cannot find each short title that stays in the language of the core, so read the titles of the complete unit. Read the complete unit with `python -m press.edition books/es/vi/a2 --out build/units`.

From B1 and F3, a text of the core in the target language needs no string. When you change a core, run `python -m press.check` for all books: it shows each edition that needs a new string. A key with `…` still fits when only the text behind the sign changes. `python -m press.edition --changed origin/main` finds these strings and shows the text before and after, and the CI of a pull request does the same. Read the two texts: correct the string, or, if it is still right, write more words of the core in the key. When you move a block in a core, or replace it with another one, look at the numbers after `@` in the editions of that unit too.

## The tools

- `python -m press.edition BOOK --out DIR` writes the complete units as `NN.md`, and a complete `book.yaml`. With `--all` it does this for all books. Programs outside this repository can read these files as before.
- `python -m press.edition BOOK --missing [NN ...]` prints the strings that are not there. It knows the language of a short cell, as `One word`, from the other words of the core. It also shows the cells that are nearly always in the language that the book teaches, when they have words of the base language: the second part of a line in `say`, the meaning in an example of `signs` (`洗います = wash`), the caption in `real`, a word bank. Such a key has stars: `*洗います = wash* => 洗います = giặt`. If a text that it shows is right for your learners too, write the line without an arrow, or `text => text`. `python -m press.check` uses the same rules, so the CI fails on a cell that stays in the base language.
- `python -m press.edition [BOOK ...] --changed COMMIT` lists the strings with a short key whose text in the core is not the same as in this commit, while the line of the edition did not change.
- `python -m press.split BOOK` changes a complete version into an edition. It compares the merged text with the old text, and it changes a unit only when they are the same. A unit with more than half of its text in sections stays as it is. `--dry` only shows the numbers, and `--base vi` gives the language of the core.
- `python -m press BOOK --units 7-12 --no-epub` makes a PDF of only these units, so you can look at their pages sooner.

In the code, `press.edition.units` is the only function that reads the units of a book.
