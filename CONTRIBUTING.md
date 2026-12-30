# Contributing

Thank you for your help. This file says how a change gets into language3-handbook.

## Report an error

Open an issue and choose a form. Give the place, the error and the correct text, if you know it. You do not need to know Git.

## Make a change

1. Find an issue, or open one, for a change that is larger than a small repair.
2. Make a branch from `main`. Use one branch for one change.
3. Run `scripts/ci.sh`. All checks must pass.
4. Add a change note, a small file in [changes/](changes/README.md). Do not edit `CHANGELOG.md`.
5. For a change of a book, run `scripts/build.sh` and look at the files in `dist/`. This needs [uv](https://docs.astral.sh/uv/). The script `scripts/epubcheck.sh` needs Java.
6. Open a pull request. Put the number of the issue in the first line. List the changes, and list the checks that you ran.

By opening a pull request you confirm that the work is your own, and you give it under the licence of its part:

- The course books in `books/`: CC BY-SA 4.0 ([books/LICENSE](books/LICENSE)).
- The books in `general/` and all other chapters in `languages/`: CC BY-NC-SA 4.0 ([LICENSE](LICENSE)).
- The chapters in `languages/sjn/`: CC BY-SA 4.0, with the limits in [languages/sjn/LICENSE](languages/sjn/LICENSE).
- The programs: the MIT licence ([LICENSE-CODE](LICENSE-CODE)).

The units in the course books of the first form are not in this repository. They come from [language3-courses](https://github.com/tamnd/language3-courses) and are under CC BY-SA 4.0. Correct them there.

## Rules for text

- Use short sentences. Give each word one meaning. Use the active voice.
- Do not use an em dash or an en dash. Use a colon, a comma, "to" or two sentences.
- Write one paragraph on one line. Do not break a line in a sentence.

For a unit of a course book, read [docs/lesson-format.md](docs/lesson-format.md) first. The command `uv run python -m press.check` checks the form of the units.

The script `scripts/style.py` checks the dashes and the line breaks.

## Merge and release

A pull request is merged with a squash merge when the check `ci` passes. For a release, `python3 scripts/changes.py join X.Y.Z` moves the change notes to `CHANGELOG.md`. After the merge, the tag `vX.Y.Z` starts the workflow `release.yml`, which writes the release from that section, makes all books and attaches them.
