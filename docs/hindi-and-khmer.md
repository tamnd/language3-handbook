# Write a book for Hindi or Khmer

The form of a lesson is the same as for all books. It is in [lesson-format.md](lesson-format.md). This page has only what is different for the two scripts: how to type the words, how to write the readings, and where a line can end. Two small books in [tests/books/](../tests/books/) show each block one time.

## Both scripts

- **One written sign can be many letters.** `हिन्दी` has two written signs, `हि` and `न्दी`. `ខ្ញុំ` has one. The puzzle puts one whole written sign into each square, and the program never cuts a sign.
- **A word for a puzzle has two or more written signs.** `press.check` tells you if a word has only one, such as `ស្ត្រី`.
- **A sign that is only a part** gets a hyphen before it: `*-ा*`, `*-ំ*`. Without the hyphen the page shows an empty circle at a wrong place. In the block `signs` the first part of the line can be such a sign without a hyphen.
- **Give the reading for each word alone**, as `{मैं|maiṁ} {मीरा|mīrā}`. A line cannot end inside such a word, so do not put a full sentence into one.
- **The voice reads the script** and not the Latin letters.
- **The list of words** has the order of a dictionary of the language. You do not sort it.
- **Copy no words from a PDF.** The letters of a PDF come out in a wrong order. Type them.

`python -m press.check` finds the usual faults of typing: a vowel sign without a consonant, a vowel that has two signs and not one, signs in a wrong order, `|` in the place of `।`, and Khmer words without a break.

## Hindi

Type with a keyboard for Hindi, such as InScript. End a sentence with `।` and no space before it. Use `?` and `!` as in English. Write the numbers as 1, 2, 3, because signs, prices and phones in India have them.

Write the dot below: `ज़रूर`, `फ़ोन`, `लड़का`. An n or m before a consonant has two spellings, `हिन्दी` and `हिंदी`. Write the dot above, which is usual today: `हिंदी`, `अंडा`, `पंजाब`. For the search and the list they are two words, so keep one form in all books.

### The readings

We use the Hunterian system with the long marks and the dots. It is the national system of India, and the names on maps and stations come from it. We do not use IAST. It is made for Sanskrit: it writes `c` for `च` and `ś` for `श`, and a learner reads them as k and s. It also writes vowels that nobody says in Hindi.

| Signs | Reading |
| --- | --- |
| `अ आ इ ई उ ऊ ऋ` | a ā i ī u ū ri |
| `ए ऐ ओ औ ऑ` | e ai o au o |
| `क ख ग घ` | k kh g gh |
| `च छ ज झ` | ch chh j jh |
| `ट ठ ड ढ ण` | ṭ ṭh ḍ ḍh ṇ |
| `त थ द ध न` | t th d dh n |
| `प फ ब भ म` | p ph b bh m |
| `य र ल व` | y r l v |
| `श ष स ह` | sh sh s h |
| `ड़ ढ़` | ṛ ṛh |
| `क़ ख़ ग़ ज़ फ़` | q kh g z f |
| `क्ष ज्ञ` | ksh gy |

- Write only the vowels that people say: `कमल` is kamal, `लड़का` is laṛkā, `नमकीन` is namkīn.
- A vowel through the nose has `ṁ` after it: `मैं` is maiṁ, `हूँ` is hūṁ, `पाँच` is pāṁch. If the dot is a full n or m, write this letter: `हिंदी` is hindī, `लंबा` is lambā. Before k and g write `ṅ`: `रंग` is raṅg.
- A name on a map or in the text for the learner has its usual English form: Delhi, not dillī.

## Khmer

### The breaks

Khmer has no space between words. The program cannot find the words, so you mark them: put U+200B between two words. Nobody sees it, and a line can end there. On many Khmer keyboards the space bar types it, and shift with the space bar types a real space.

- Put one break between two words, also between two readings: `{ខ្ញុំ|khnhom}`, the break, `{ទៅ|tŏu}`.
- Put a real space where Khmer has one: between two parts of a sentence and around a number. Put no break beside a space.
- Put no break before `។ ៕ ៗ ? !` and no break at the end of a line.
- Put a break into a long word where it has two words, such as `ទូទឹកកក`. A word with more than nine written signs in a row without a break is a fault for `press.check`, but look at the shorter ones too.

To see the breaks, run `sed 's/\xe2\x80\x8b/·/g' books/km/en/a1/01.md` on Linux.

The breaks go into the PDF and the EPUB, and nowhere else. The puzzle, the list of words, the search for words in `press.method` and the text of the voice do not have them. So `ចង់​បាន` with a break and without one are the same word.

### Typing

Type the consonant, then the consonant below it, then `៉` or `៊`, then the vowel, then `ំ`, `ះ` or `់`. The vowels `ើ` and `ោ` are one sign each, and not `េ` with a second sign. End a sentence with `។` and no space before it. Prices and dates in a `real` can have the Khmer numbers `០១២៣៤៥៦៧៨៩`. In the text for the learner use 1, 2, 3.

### The readings

We use the system of the United Nations of 1972. It is also the system of BGN and PCGN, and many maps have it. It is one public table, so two writers write the same reading, and it shows which of the two rows of consonants a vowel belongs to. The table with all rules is on the page of the [UNGEGN group for romanization](https://www.eki.ee/wgrs/rom1_km.pdf). Do not use the newer system of Cambodia without marks: two different vowels look the same in it.

| Signs | Reading |
| --- | --- |
| `ក ខ គ ឃ ង` | kâ khâ kô khô ngô |
| `ច ឆ ជ ឈ ញ` | châ chhâ chô chhô nhô |
| `ដ ឋ ឌ ឍ ណ` | dâ thâ dô thô nâ |
| `ត ថ ទ ធ ន` | tâ thâ tô thô nô |
| `ប ផ ព ភ ម` | bâ phâ pô phô mô |
| `យ រ ល វ` | yô rô lô vô |
| `ស ហ ឡ អ` | sâ hâ lâ ’â |

A consonant with â is in the first row, and one with ô is in the second. The row changes how you read the vowel.

| Vowel | First row | Second row |
| --- | --- | --- |
| `-ា` | a | éa |
| `-ិ` | ĕ | ĭ |
| `-ី` | ei | i |
| `-ឹ` | œ̆ | œ̆ |
| `-ឺ` | œ | œ |
| `-ុ` | ŏ | ŭ |
| `-ូ` | o | u |
| `-ួ` | uŏ | uŏ |
| `-ើ` | aeu | eu |
| `-ឿ` | œă | œă |
| `-ៀ` | iĕ | iĕ |
| `-េ` | é | é |
| `-ែ` | ê | ê |
| `-ៃ` | ai | ey |
| `-ោ` | aô | oŭ |
| `-ៅ` | au | ŏu |
| `-ុំ` | om | ŭm |
| `-ំ` | âm | um |
| `-ាំ` | ăm | ŏâm |
| `-ះ` | ăh | eăh |
| `-ុះ` | ŏh | ŭh |
| `-េះ` | éh | éh |
| `-ោះ` | aôh | ŏăh |
| `់` on the last consonant | á | ó |
| `-ា` with `់`, or `័` | ă | eă before k, ng and h; oă before others |

- The consonant below decides the row, but not if it is `ង ញ ណ ន ម យ រ ល វ ស`. Then the first consonant decides: `ផ្ទះ` is phteăh, `ខ្ញុំ` is khnhom.
- `៉` puts a consonant into the first row, and `៊` puts it into the second: `ដារ៉ា` is dara. `ប` with `៉` or with a consonant below is p.
- Do not write `’` at the start of a word: `អរគុណ` is ârkŭn.
- The table has no f. We write f for `ហ្វ`: `កាហ្វេ` is kafé.
- The readings follow the writing. If people say a word in another way, say so in one line and let the learner listen.

## Before you ask for a review

Make the PDF and look at each page: the signs above and below a line do not touch the next line, no word breaks inside, and each square of a puzzle has one whole sign. Then open the EPUB in a reader.
