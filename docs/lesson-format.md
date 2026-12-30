# How to write a lesson

A lesson is one Markdown file. The program in `press/` makes the PDF, the EPUB and the list of the sound tracks from it. The model for all lessons is [books/vi/en/01.md](../books/vi/en/01.md). Read it before you write.

## The files

- `books/<target>/<learner>/book.yaml`: the title, the people and the voices of the book.
- `books/<target>/<learner>/NN.md`: unit NN.
- `pictures/<target>/<name>.yaml` or `pictures/all/<name>.yaml`: the record of a picture, with the person who made it, the licence and the source.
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

One paragraph is one line. `## Title` starts a part and `### Title` starts a small part.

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
| `task Title` | normal text | a thing to do with real people |
| `can` | `I can ... \| example` | the check at the end |
| `next` | normal text | one or two sentences about the next unit |
| `picture name \| caption`, `pictures` | `name \| caption` in each line | pictures in the text |
| `sources` | normal text | the sources of facts and forms |

An exercise has an instruction, items `1. ...`, and answers `= 1. ...`. The program puts the answers in the key at the end of the book. `bank: a / b / c` gives words to choose from. `listen: a / b / c` gives the text that the voice says, one for each item. Each item has one answer that is right, or the key says that others are right too. Say why, if the reason is not clear.

## The shape of a unit

1. The opener: a photo, the title and the goals.
2. `first`: a look at the photo and one small thing to do.
3. The first scene: two sentences of story, a `talk`, and what happened in it.
4. The words, in small groups with a meaning for each group.
5. How it works: two or three rules. Each one has a `pattern`, a few lines of explanation, and a `try`.
6. `mistake`: the mistakes that this learner makes, and why.
7. The second scene: the same people, and something new that goes a little further than the first scene.
8. Listen and say it: one or two sounds, with pairs.
9. Practise: five to eight exercises, from easy to free. Two of them use the sound, and one uses words of units before.
10. The story: 60 to 150 words. At least 95 of 100 words are known or have a gloss. It has a small surprise at the end. A `try` follows.
11. The page about life, with facts that are true.
12. `task`, `can` and `next`.

One unit is 10 to 16 pages. A person can finish it in three or four evenings.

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
