# How to write a lesson

A lesson is one Markdown file. The program in `press/` makes the PDF, the EPUB and the list of the sound tracks from it. The model for all lessons is [books/vi/en/a1/01.md](../books/vi/en/a1/01.md). Read it before you write. For Hindi and Khmer, read [hindi-and-khmer.md](hindi-and-khmer.md) too.

## The files

- `books/<target>/<learner>/<level>/book.yaml`: the title, the level, the people and the voices of the book.
- `books/<target>/<learner>/<level>/NN.md`: unit NN, complete.
- `books/<target>/<learner>/<level>/NN.txt`: unit NN of an edition for other learners. It has only the translations of the texts of the core. Read [editions.md](editions.md) before you write one.
- `learners/<learner>/words.txt`: the translations that all books for these learners share.
- `pictures/<target>/<name>.yaml` or `pictures/all/<name>.yaml`: the record of a drawing, with the person who made it, the licence and the source.
- `pictures/<target>/wanted.yaml`: the people of the book, and the icons for things that one can see. The books have no photos. A person without a drawing has a quiet outline of a head.
- `audio/<name of the book>/NN-NN.m4a`: the sound of a track. A program makes it. It is not in git.

The versions of a unit for different learners have the same dialogues and the same story, and a check compares them. The new words are the same too. The first version is the core, and the other versions follow its exercises and its explanation. A tip, a pair of sounds or a mistake can be for the learner of one version only: a speaker of Vietnamese has other problems with English than a speaker of Chinese. An edition replaces these blocks.

## The head

```yaml
---
unit: 1
title: Chào em!
subtitle: Say hello and say your name
goals:
  - greet a person who is older or younger than you
covers: [a1-greet, a1-name]
---
```

`covers` names what the unit teaches, with the short names from [levels/](../levels/README.md). `python -m press.levels` looks at it.

`title` is in the target language. `subtitle` and `goals` are in the language of the learner. A goal is a thing that the learner can do. Put a title or a goal with a colon between two `"`, or it is not text in YAML.

From B2 a book can have one text for all learners. Then the subtitle, the goals, the instructions, the items, the notes and the culture are in simple sentences of the target language, and a talk and the title of a story have no translation. Only the meanings of words, the glosses, the block `mistake` and at most one line for a hard rule are in the language of the learner.

## The text

One paragraph is one line. `## skill: Title` starts a step of the unit, for example `## listen: Anna finds the coffee cart`. The skills are `listen`, `words`, `build`, `speak`, `read` and `write`. `### Title` starts a small part.

| You write | You get |
| --- | --- |
| `*chào*` | text in the target language. Use it for each word of the target language in the explanation |
| `**word**` | strong text |
| `_word_` | italic text |
| `{日本\|にほん}` | the reading above the signs |
| `___` | a gap to fill |
| `[text](https://...)` | a link; its address can have a pair of brackets |

Lists start with `- ` or `1. `. A table is a normal Markdown table.

## The blocks

A block starts with `::: name title` and ends with `:::`. The parts of a line stand between ` | `. An empty part at the end can go away.

A gloss, `| word = gloss`, stands only in a `talk`, a `story` and a `real`. Each other text, for example in a `culture`, an item or a model answer, has no parts: the page would print the bar. There the sentence itself says what the word means, or the word goes into a block `words`. The check reports such a line.

| Block | One line in it | Use |
| --- | --- | --- |
| `first` | normal text | one guess before unit 1 starts |
| `recall` | `situation \| answer` | the start of each unit from unit 2: four questions about older units. From level A2 it can also stand in unit 1, after `first`, with questions about the book before. The answers go into the key |
| `talk Title` | `person: line \| meaning \| word = gloss; word = gloss` | a dialogue. The person is a key of `people` in `book.yaml`. Gloss each word that is new. In books of the levels B2, C1, C2, F3 and F4, and in a book with `lines: target` in `book.yaml`, a line has no meaning: `person: line` or `person: line \| \| word = gloss` |
| `words Title` | `word (reading) \| meaning \| example \| picture` | new words. The example has the target language between stars. The picture is the name of a record |
| `big` | normal text | one idea in very large letters. The last line is small |
| `note Title` | normal text | a warning or a piece of advice |
| `pattern` | `part \| part \| part`, then the meanings of the parts, then lines `+ part \| part \| part` | the plan of a sentence with parts that you can change. A part can be empty, for example `+ \| part \| part` or `+ part \| \| part` |
| `ladder` | `word \| meaning \| note` | words in an order, for example from polite to close. A line has at most three parts |
| `examples` | `sentence \| meaning` | sentences for a rule |
| `mistake` | `no: ...`, `yes: ...`, `why: ...` | a mistake that this learner makes |
| `tones` | `word \| meaning \| name \| heights` | tones. The heights are 1 to 5 in time, such as `3 1 4` |
| `pitch` | `word \| meaning \| parts with spaces \| H and L` | the pitch of a Japanese word, such as `はし \| bridge \| は し が \| LHL` |
| `signs Title` | `sign \| reading \| meaning \| help for the memory \| words with it` | Chinese characters and kanji |
| `strokes Title` | `sign \| sound \| meaning \| help \| word with it`, then `word: word \| reading \| meaning` or `hand: sentence \| reading \| meaning` | how to write 2 to 6 signs, stroke by stroke. Only for Chinese, Japanese, Korean and Sindarin |
| `say` | `word \| word` | pairs to say. Only the first line can have no ` \| `: it is the instruction |
| `try` | an exercise | one to four questions at once after new things |
| `exercise Title` | an exercise | the practice part |
| `story Title \| meaning` | `sentence \| word = gloss; word = gloss` | the story of the unit |
| `song Title \| meaning of the title` | `line \| translation`, with an empty line between two verses, then `by: maker, licence` | a short song or poem that is free, with 2 to 16 lines. The translation stands beside each line, and the sound has a pause for breath after each line |
| `culture Title` | normal text | the page about life |
| `role` | the name of a card, then lines `- ` | two cards for two people who play the scene |
| `real kind \| title` | `text \| second part` | a thing from life. The kind is `sign`, `menu`, `chat`, `ticket` or `note`. In a menu the second part is the price. In a chat a line with ` \| me` is from the reader. A sign is one panel: the title stands small above the lines, and it goes away if the first line says the same. The meanings of words stand after the text or after the second part, for example `text \| word = meaning`, and the press puts them in small letters below the text |
| `write Title` | normal text, `start: ...`, `lines: 4`, `= an example` | a text to write by hand. The example goes into the key |
| `puzzle Title` | `word \| meaning` | a square of letters with 5 to 8 hidden words. The program makes the square. For Chinese and Japanese the words have two or more signs, or use kana. In Hindi and Khmer a square has one whole written sign |
| `smile Title` | normal text | one funny true thing. At most one in a unit |
| `task Title` | normal text | a thing to do with real people |
| `can` | `I can ... \| example` | the check at the end. The learner tries each line today, in 2 days and in 4 weeks. The examples go into the key |
| `next` | normal text | one or two sentences about the next unit |
| `sources` | normal text | the sources of facts and forms. The PDF and the EPUB do not print them: the small print below the contents names the folder of the book, where the reader finds them |

An exercise has an instruction, items `1. ...`, and answers `= 1. ...`. The program puts the answers in the key at the end of the book. `bank: a / b / c` gives words to choose from. `listen: a / b / c` gives the text that the voice says, one for each item. If the learner answers aloud, or draws or does something, leave the items out: then the page has no lines to write on, and the key has one answer for each text. If all answers are short, the lines are short too. Each item has one answer that is right, or the key says that others are right too. Say why, if the reason is not clear.

### How to write signs

```markdown
::: strokes Write the first signs
口 | kǒu | mouth | Three strokes, not four.
好 | hǎo | good | A woman 女 and a child 子.
word: 你好 | nǐ hǎo | hello
hand: 我叫小兰。 | Wǒ jiào Xiǎolán. | I am Xiaolan.
:::
```

The program draws each sign with a number at the start of each stroke, one small picture for each stroke, and practice squares. A sign is low, and it grows if the page has room. The sound is necessary. The help has at most eight words, and it does not say what the pictures show. The last field is an example, as `はは = mother`, and you can leave it out. A `word` line gives a word to trace, so each sign in it needs data. A `hand` line shows a word or a short sentence as a person writes it, and a line to copy it.

In Sindarin the first field is the name of the letter or of the vowel mark, and the last field of a `word` or a `hand` line gives the letters in their order. ` / ` stands between two words.

```markdown
::: strokes Write mellon
malta | m | gold | A short stem, two bows, and a floor.
the mark for e | e | | One short stroke. Pull it up.
word: mellon | a friend | malta, lambe with e and the line inside, númen with o
hand: mellon nín | my friend | malta, lambe with e and the line inside, númen with o / númen, ára with i, númen
:::
```

A script can also have a table at the end of the book, after the word list. Write it in `book.yaml`. The kinds are `hiragana` and `katakana`:

```yaml
charts:
  - {kind: hiragana, title: Hiragana, about: "The small numbers show where each stroke starts, in order."}
```

[strokes.md](strokes.md) has the names of the letters, the form of the data, and the way to add a sign.

## The shape of a unit

A unit has six steps, always in this order. Each step trains one skill, takes 10 to 20 minutes and is one or two pages. The learner can stop after each step. The map at the start of the unit shows the six titles, so a title says what happens and not what the grammar is.

1. The head, and `first` in unit 1 or `recall` from unit 2. From level A2, unit 1 can have `first` and then `recall`.
2. `## listen`: one or two sentences of story, the first `talk` with 5 to 8 lines, and one exercise for the ear that asks what happens.
3. `## words`: 10 to 14 new words (up to 16 from level A2) in two or three groups, one exercise that asks for the words from the head, and a `puzzle` in each second unit.
4. `## build`: one rule, and at most one small second rule. The examples come first (`pattern`, `ladder`, `examples`), then the rule in one line. One `mistake` that this learner makes. One exercise.
5. `## speak`: the second scene, with something new that goes a little further. Then one or two sounds with `tones`, `pitch` or `say`, and `role` cards to play.
6. `## read`: one `real` thing from life with two or three questions, and the `story` of 50 to 120 words with a small surprise at the end, and a `try`. One line asks the learner to read or say a known text again, faster.
7. `## write`: write what you hear, a `real chat` or note as a model, and `write` for a short own text. In Chinese, Japanese, Korean and Sindarin also `strokes`, with 2 to 6 signs of the unit in each block. Use `signs` only for a sign that the learner reads and does not write yet: a sign stands in one of the two, not in both.
8. `culture`: one page about life, with facts that are true, and `sources` after it if the facts need them.
9. `task`, `can` and `next`. The last line of `next` makes the reader want to know what happens.

The program chooses where each page ends. It keeps a short `talk`, a group of words and the lines of a story together, and it puts `task`, `can` and `next` in one band at the end, so write these three in this order and after everything else. If the last page still has much free space, it gets lines for the learner's own words. You do not need to write a unit for the page.

Not each unit has to look the same. Change the kind of exercise, the kind of `real` thing and the place of `smile`. One time in three units, one step has a surprise: a letter, a map, a recipe, a song that is free, a riddle.

## How people learn

The shape above follows what research says about learning. The numbers are our choice, and we test them with learners.

- **Recall first.** The learner answers from memory before the page shows something. A unit starts with four questions about older units.
- **Meaning before form.** The learner understands the scene first. Then come two or three examples, and after them the rule in one line.
- **Little at a time.** One main pattern in a unit. A group of new words has at most seven words. Two new words that look or sound alike do not come in one unit, and a full set such as all colours does not come at one time.
- **Meet it again.** Each new word comes at least three more times in its unit, in two or more kinds of block, and one time the learner must produce it. It comes again in the next unit and near the third unit after.
- **Produce.** At least half of the exercises ask the learner to say or write something. Exercises with a choice come before them.
- **Mix.** The first exercise after a new thing has only this thing. The last exercise of the unit mixes it with words and patterns of older units.
- **Answer at once.** Each item has its answer in the key, with a short reason where a person asks why.
- **Four parts.** A unit has understanding, producing, study of the language, and getting faster with known things, in about equal parts.
- **Only pictures with a meaning.** A face shows who speaks. An icon shows a thing. Nothing is there only to decorate.

## The budget of words

The learner meets the language, does something with it, and gets one short tip. The numbers are words in the language of the learner. For Vietnamese they are 1.3 times larger. For Chinese a word counts as 1.5 signs.

| Part | Most words |
| --- | --- |
| the unit without `sources` | 1,100 |
| all text outside blocks | 150 |
| one paragraph | 25 |
| `first`, text before a `talk` | 25 and 20 |
| `culture` | 60 |
| `task` | 35 |
| `next` | 15 |
| `why` of a mistake, instruction of an exercise | 10 |

- At least 95 of 100 words in a `talk` or a `story` are known or have a gloss.
- An exercise has 3 to 6 items, and a unit has five to seven exercises. The first item is so easy that nobody fails.

## The quality

- The learner has no teacher. If many people ask "why?", the page answers it in one line.
- Give the scene first and the rule after it.
- The people are the same in all units, and their story goes on. Something happens in each scene. No line is there only to show grammar.
- A person who grew up with the language could say each line in this place, at this age and to this person.
- Explain with the words of daily life. Name a grammar term once, and only if it helps to look something up.
- Do not write that something is easy, simple or fun.
- Do not promise a level of an examination.
- Do not copy a sentence, an exercise or a picture from another book.
- If you are not sure of a form or a fact, look it up in a source. If you do not find it, do not write it.
