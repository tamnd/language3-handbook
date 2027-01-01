# Word pages: more words, written once

A unit teaches a few words in its story and its dialogues. A level needs more words than that: clothes, rooms, animals, hobbies. A word page gives these words at the end of the unit, on one page at most. The page is written one time for each language, and all learners get it. For a new learner only the meanings are written.

## The files

- `books/<target>/more/<level>/NN.txt`: the page of unit NN, for all learners. Everything in it is in the language that the book teaches.
- `learners/<learner>/more/<target>/<level>/NN.txt`: the meanings for one learner.

The level is the folder of the book, as `a2` or `b1-1`. The core and all editions use the same page. A unit without a page prints as before. A page without meanings for a learner does not print in the book of this learner, and `press.check` shows its number.

### The page

```text
# At the counter

## Something sweet
ice cream (/ˈaɪs ˌkriːm/) | two ice creams, please
cookie (/ˈkʊki/) | a cookie to go

## Money
cash (/kæʃ/) | Cash is OK.
pay (/peɪ/, *paid*) | I *paid* in cash.

? fill
1. Two hot ___ with my milk, please. = cookies
2. Cash or ___? = credit card
```

| Line | Effect |
| --- | --- |
| `# title` | the topic of the page, one time |
| `## group` | a group of words, 2 to 4 groups on a page |
| `word (reading) \| phrase` | a word, its sound or reading as in the word lists of this book, and a short phrase. Stars stand around a form that is very different from the word, as `I *paid* in cash`. They do not print |
| `> phrase` | one phrase for more than one word of the group. Then these words need no phrase of their own. This is for B1 and B2 |
| `? fill`, `? odd` or `? guess` | the exercise. All lines below it are items |
| `text = answer` | an item, 5 to 8 on a page |
| `// text` | a note for the writers. It does not print |

The book has the instruction of each exercise in the language of the learner (`press/labels.yaml`), so the page has none:

- `fill`: which word is missing?
- `odd`: which word does not belong with the others? The words of an item stand between ` / `.
- `guess`: what is it? The item tells about the word with easy words.

### The meanings

```text
At the counter = Ở quầy
Something sweet = món ngọt
ice cream = kem
cookie = bánh quy
```

One line for the title, for each group and for each word. Write the meaning that the word has in the phrase. Two meanings with a comma are enough.

## How many words

| Book for | A1 | A2 | B1 | B2 |
| --- | --- | --- | --- | --- |
| English | 10 | 15 | 28 | 50 |
| German | 14 | 14 | 25 | not measured |
| Chinese | 8 | 8 | 10 | 20 |
| another language | 12 | 15 | 30 | 50 |

These are the words for each unit, when all units of the level have a page. They come from the measured gap: the words that the level needs, without the words that the books teach, divided by the units. The last row is the start for a language that nobody measured yet. `python -m press.levels BOOK` prints the words that the book has.

At A1 the page must stay very light: two groups of five words are best, because the two columns are then equally long. At B1 and B2 the phrases are short, or the words of a group share one phrase.

## Write a page

1. Read the unit, and the topic that it has. Take words of this topic that no unit teaches, the most frequent first. Do not copy the word list of a school or an exam into this repository.
2. Bring back two or three words that an earlier unit taught and that never came again, in a phrase or in the exercise. `python -m press.method BOOK` has lines `not again` for such words.
3. Write the phrases only with words that the reader knows at this unit. Short is good: `two cookies to go`.
4. Write 5 to 8 items. Each item has exactly one answer on the page. Try each other word of the page in the gap: if it fits, change the item.
5. Write the meanings for each learner.
6. Run the checks, and look at the page beside the last page of the unit.

`python -m press.check BOOK` finds these faults:

- a word, a group or a title without a meaning, and a meaning that is not on the page
- a word that an earlier book for this learner teaches, or any unit of this book, or an earlier word page
- a word that has no form in its phrase
- a page with more words than fit on one A4 page

`python -m press.method BOOK` shows lines to look at: a word in a phrase or an item that no unit has before this page, and a word that a later book teaches. For Chinese and Japanese, which have no spaces, it does not look at the phrases.

`python -m press.levels BOOK` counts the words of the pages as words to know, not as words to use.

## How it looks

The page stands after the last step of the unit. If the last page of the unit has room, the words stand there, and the book gets no new page. If not, they have a page of their own. The groups go to the left or to the right column so that the two columns are about equally long. They keep their order when that costs almost no room. Free lines for own words stand below only when 6 lines fit. The answers are in the key, and the words are in the list of all words at the end. The EPUB has the same parts in one column.

There are no cards for these words in the online lessons yet, and the page has no sound.
