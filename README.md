# language3-handbook

The books of Language 3.0: grammar, sounds, writing systems and culture, explained for people who learn alone.

Language 3.0 is a free and open way to learn a language. It has a path of small units, a handbook that explains the grammar, stories with the same people in each unit, and data that other projects can use. The first languages are Vietnamese, English, Chinese, Japanese, Esperanto and Latin, for people who speak English, Vietnamese or Chinese.

## The books

| Book | Language of the text | State |
| --- | --- | --- |
| [How to learn a language](general/how-to-learn/en/01-start.md) | English | Draft of the first pages |
| [Cách học một ngôn ngữ](general/how-to-learn/vi/01-start.md) | Vietnamese | Draft of the first pages |
| [怎样学习一门语言](general/how-to-learn/zh/01-start.md) | Chinese | Draft of the first pages |

A book has one of three states. A `draft` is new text. A `checked` book has passed the checks of the programs. A `read` book has been read by a person who speaks the language, and it names that person. No book is `read` yet.

## The folders

- `general/<book>/<language>/` has a book for all learners, in one language of the reader.
- `languages/<target>/<source>/` has the chapters about one language, in the language of the reader. For example, `languages/ja/vi/` is about Japanese and is written in Vietnamese. There are no such chapters yet.
- `labels/<language>.yaml` has the words that a book itself needs, as "Contents" and "Key".

The folder of a book has the file `book.yaml` with the title and the state, and one Markdown file for each chapter: `01-start.md`, `02-what-works.md`. To add a language of the reader, add a folder with its code. No program changes.

## The repositories

| Repository | Content |
| --- | --- |
| [language3](https://github.com/tamnd/language3) | The website of Language 3.0, and the place where the work is planned |
| [language3-courses](https://github.com/tamnd/language3-courses) | The courses of Language 3.0 as data |
| [language3-handbook](https://github.com/tamnd/language3-handbook) | The books of Language 3.0 |
| [language3-data](https://github.com/tamnd/language3-data) | Open language data of other projects that is under share-alike terms, with its sources, its licences and the scripts that fetch it |
| [language3-agent](https://github.com/tamnd/language3-agent) | The tools of Language 3.0 |
| [language3-app](https://github.com/tamnd/language3-app) | The app of Language 3.0 and its engine |

The plan of the work is in the [milestone issues of tamnd/language3](https://github.com/tamnd/language3/issues?q=is%3Aissue+label%3Akind%2Ftracking).

## Help

You can help without code. A person who grew up with a language can read one unit in one or two hours. Look at the issues with the label [no-code](https://github.com/tamnd/language3-handbook/labels/no-code), and read [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

The text and the figures are under CC BY-NC-SA 4.0 ([LICENSE](LICENSE)). The programs are under the MIT licence ([LICENSE-CODE](LICENSE-CODE)).
