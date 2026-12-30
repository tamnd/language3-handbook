# How to write a lesson

A lesson is one Markdown file. The program in `press/` makes the PDF, the EPUB and the list of the sound tracks from it. The model for all lessons is [books/vi/en/01.md](../books/vi/en/01.md). Read it before you write.

## The files

- `books/<target>/<learner>/book.yaml`: the title, the people and the voices of the book.
- `books/<target>/<learner>/NN.md`: unit NN.
- `pictures/<target>/<name>.yaml` or `pictures/all/<name>.yaml`: the record of a picture, with the person who made it, the licence and the source.
- `pictures/<target>/wanted.yaml`: the pictures that the lessons ask for. For each name one line about what the picture shows, and words to search with. The picture must be of the right country.
- `audio/<target>/NN-NN.m4a`: the sound of a track. A program makes it. It is not in git.

The versions of a unit for different learners have the same lines in the target language, the same blocks and the same order. Then they share one sound. Only the explanation, the notes and the translation change, and the explanation is for the learner of that version: a speaker of Vietnamese has other problems with English than a speaker of Chinese.

## The head

```yaml
---
unit: 1
title: Chào em!
subtitle: Say hello and say your name
picture: opener-1
goals:
  - greet a person who is older or younger than you
---
```

`title` is in the target language. `subtitle` and `goals` are in the language of the learner. A goal is a thing that the learner can do.

## The text

One paragraph is one line. `## skill: Title` starts a step of the unit, for example `## listen: Anna finds the coffee cart`. The skills are `listen`, `words`, `build`, `speak`, `read` and `write`. A step can have a photo in its head: `## listen: Title | name-of-picture`. `### Title` starts a small part.

| You write | You get |
| --- | --- |
| `*chào*` | text in the target language. Use it for each word of the target language in the explanation |
| `**word**` | strong text |
| `_word_` | italic text |
| `{日本\|にほん}` | the reading above the signs |
| `___` | a gap to fill |
| `[text](https://...)` | a link |

Lists start with `- ` or `1. `. A table is a normal Markdown table.

## The blocks

A block starts with `::: name title` and ends with `:::`. The parts of a line stand between ` | `. An empty part at the end can go away.

| Block | One line in it | Use |
| --- | --- | --- |
| `first` | normal text | the look at the picture before the lesson |
| `talk Title` | `person: line \| meaning \| word = gloss; word = gloss` | a dialogue. The person is a key of `people` in `book.yaml`. Gloss each word that is new |
| `words Title` | `word (reading) \| meaning \| example \| picture` | new words. The example has the target language between stars. The picture is the name of a record |
| `big` | normal text | one idea in very large letters. The last line is small |
| `note Title` | normal text | a warning or a piece of advice |
| `pattern` | `part \| part \| part`, then the meanings of the parts, then lines `+ part \| part \| part` | the plan of a sentence with parts that you can change |
| `ladder` | `word \| meaning \| note` | words in an order, for example from polite to close |
| `examples` | `sentence \| meaning` | sentences for a rule |
| `mistake` | `no: ...`, `yes: ...`, `why: ...` | a mistake that this learner makes |
| `tones` | `word \| meaning \| name \| heights` | tones. The heights are 1 to 5 in time, such as `3 1 4` |
| `pitch` | `word \| meaning \| parts with spaces \| H and L` | the pitch of a Japanese word, such as `はし \| bridge \| は し が \| LHL` |
| `signs Title` | `sign \| reading \| meaning \| help for the memory \| words with it` | Chinese characters and kanji |
| `say` | `word \| word` | pairs to say. A line without ` \| ` is the instruction |
| `try` | an exercise | one to four questions at once after new things |
| `exercise Title` | an exercise | the practice part |
| `story Title \| meaning \| picture` | `sentence \| word = gloss; word = gloss` | the story of the unit |
| `culture Title \| picture` | normal text | the page about life |
| `role` | the name of a card, then lines `- ` | two cards for two people who play the scene |
| `real kind \| title` | `text \| second part` | a thing from life. The kind is `sign`, `menu`, `chat`, `ticket` or `note`. In a menu the second part is the price. In a chat a line with ` \| me` is from the reader |
| `write Title` | normal text, `start: ...`, `lines: 4`, `= an example` | a text to write by hand. The example goes into the key |
| `puzzle Title` | `word \| meaning` | a square of letters with 5 to 8 hidden words. The program makes the square. For Chinese and Japanese the words have two or more signs, or use kana |
| `smile Title` | normal text | one funny true thing. At most one in a unit |
| `task Title` | normal text | a thing to do with real people |
| `can` | `I can ... \| example` | the check at the end |
| `next` | normal text | one or two sentences about the next unit |
| `picture name \| caption`, `pictures` | `name \| caption` in each line | pictures in the text |
| `sources` | normal text | the sources of facts and forms |

An exercise has an instruction, items `1. ...`, and answers `= 1. ...`. The program puts the answers in the key at the end of the book. `bank: a / b / c` gives words to choose from. `listen: a / b / c` gives the text that the voice says, one for each item. Each item has one answer that is right, or the key says that others are right too. Say why, if the reason is not clear.

## The shape of a unit

A unit has six steps, always in this order. Each step trains one skill, takes 10 to 20 minutes and is one or two pages. The learner can stop after each step. The map at the start of the unit shows the six titles, so a title says what happens and not what the grammar is.

1. The head and `first`: what you learn to do, and one small thing to do with the photo.
2. `## listen`: two sentences of story, the first `talk` with 5 to 8 lines, one `big` idea, and one exercise for the ear.
3. `## words`: 12 to 16 new words in two or three groups, one `note` with a help that nobody tells you, one exercise, and a `puzzle` in each second unit.
4. `## build`: at most two rules. Each one has a `pattern` (or `ladder`, `examples`, a table) and a few lines of explanation. One `mistake` that this learner makes. One exercise.
5. `## speak`: the second scene, with something new that goes a little further. Then one or two sounds with `tones`, `pitch` or `say`, and `role` cards to play.
6. `## read`: one `real` thing from life with two or three questions, and the `story` of 50 to 120 words with a small surprise at the end, and a `try`.
7. `## write`: write what you hear, a `real chat` or note as a model, and `write` for a short own text. In Chinese and Japanese also the `signs` of the unit.
8. `culture`: one page about life, with facts that are true, and `sources` after it if the facts need them.
9. `task`, `can` and `next`. The last line of `next` makes the reader want to know what happens.

Not each unit has to look the same. Change the kind of exercise, the kind of `real` thing and the place of `smile`. One time in three units, one step has a surprise: a letter, a map, a recipe, a song that is free, a riddle.

## Not too much

- 12 to 16 new words, at most two rules, one or two exercises in a step, five to seven exercises in a unit.
- No paragraph has more than 60 words. No step has more than four paragraphs of explanation.
- At least 95 of 100 words in a `talk` or a `story` are known or have a gloss.
- An exercise has 3 to 6 items. The first one is so easy that nobody fails.
- A unit is 14 to 18 pages with much white space.

## The quality

- The learner has no teacher. If a person can ask "why?", the page answers it.
- Give the scene first and the rule after it.
- The people are the same in all units, and their story goes on. Something happens in each scene. No line is there only to show grammar.
- A person who grew up with the language could say each line in this place, at this age and to this person.
- Use a new word again in the unit, in the next unit and three units later.
- Explain with the words of daily life. Name a grammar term once, and only if it helps to look something up.
- Do not write that something is easy, simple or fun.
- Do not promise a level of an examination.
- Do not copy a sentence, an exercise or a picture from another book.
- If you are not sure of a form or a fact, look it up in a source. If you do not find it, do not write it.
