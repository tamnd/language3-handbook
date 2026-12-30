#!/usr/bin/env bash
# Put all books as EPUB and PDF into the folder dist/. Only the books that changed since the last release are made.
# usage: scripts/build.sh [EDITION]
set -euo pipefail
cd "$(dirname "$0")/.."

# The courses come from this commit of tamnd/language3-courses. Take a new commit to put new units into the books.
courses=dee8e021130184214d11dd5e224591ff6a04100c

edition=${1:-}
date=$(git log -1 --format=%cs)
data=build/courses-$courses

if [ ! -d "$data" ]; then
  rm -rf "$data.part"
  git init -q "$data.part"
  git -C "$data.part" fetch -q --depth 1 https://github.com/tamnd/language3-courses "$courses"
  git -C "$data.part" checkout -q FETCH_HEAD
  mv "$data.part" "$data"
fi
rm -rf dist build/pairs
mkdir -p dist

# ALL=1 makes each book. Without it, a book that did not change comes from the last release.
uv run -q --locked python scripts/books.py --data "$data" --courses "$courses" --edition "$edition" --date "$date" ${ALL:+--all}
# Each book that the README names must be here.
missing=$(grep -o 'latest/download/[a-z0-9.-]*' README.md | sort -u | while read -r link; do [ -f "dist/${link##*/}" ] || echo "${link##*/}"; done)
if [ -n "$missing" ]; then
  echo "build: README.md names books that do not exist:" $missing >&2
  exit 1
fi
ls -l dist
