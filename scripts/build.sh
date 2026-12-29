#!/usr/bin/env bash
# Make all books as EPUB and PDF in the folder dist/. The same commit and the same edition give the same files.
# usage: scripts/build.sh [EDITION]
set -euo pipefail
cd "$(dirname "$0")/.."

# The courses come from this commit of tamnd/language3-courses. Take a new commit to put new units into the books.
courses=e6d734f073663b2bebc11fd03d3fc9b9c54dfeb4

edition=${1:-}
date=$(git log -1 --format=%cs)
data=build/courses-$courses
# LHB can name another lhb, to try a version that has no release yet.
read -ra lhb <<<"${LHB:-uv run -q --locked lhb}"

if [ ! -d "$data" ]; then
  rm -rf "$data.part"
  git init -q "$data.part"
  git -C "$data.part" fetch -q --depth 1 https://github.com/tamnd/language3-courses "$courses"
  git -C "$data.part" checkout -q FETCH_HEAD
  mv "$data.part" "$data"
fi
rm -rf dist build/pairs
mkdir -p dist

# book LEARNER ARGUMENT...: one book. The words of the book itself are in the language of the learner.
jobs=()
book() {
  local learner=$1
  shift
  "${lhb[@]}" --root "$data" book "$@" --labels "labels/$learner.yaml" --edition "$edition" --date "$date" --out dist &
  jobs+=($!)
  if [ "${#jobs[@]}" -ge 4 ]; then finish; fi
}
finish() {
  local job
  for job in ${jobs[@]+"${jobs[@]}"}; do wait "$job"; done
  jobs=()
}

for folder in general/*/*/; do
  book "$(basename "$folder")" --text "$folder"
done
# One book for each pair that has a unit. The chapters of languages/<target>/<learner>/ come before the units.
"${lhb[@]}" --root "$data" join --out build/pairs >/dev/null
for file in build/pairs/*.json; do
  pair=$(basename "$file" .json)
  text=languages/${pair%-from-*}/${pair#*-from-}
  if [ -d "$text" ]; then book "${pair#*-from-}" "$pair" --text "$text"; else book "${pair#*-from-}" "$pair"; fi
done
finish
# Each book that the README names must be here.
missing=$(grep -o 'latest/download/[a-z0-9.-]*' README.md | sort -u | while read -r link; do [ -f "dist/${link##*/}" ] || echo "${link##*/}"; done)
if [ -n "$missing" ]; then
  echo "build: README.md names books that do not exist:" $missing >&2
  exit 1
fi
ls -l dist
