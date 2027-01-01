#!/usr/bin/env bash
# Check each EPUB that the last build made with EPUBCheck of the W3C. A warning is an error here. This needs Java.
set -euo pipefail
cd "$(dirname "$0")/.."

version=5.4.0
sha256=33350c61038e71dfb3d45a76aed04bf5481e6d5500cb780f6e98db8bbd15a28c

folder=build/epubcheck-$version
if [ ! -d "$folder" ]; then
  mkdir -p build
  curl -fsSL --retry 3 -o build/epubcheck.zip "https://github.com/w3c/epubcheck/releases/download/v$version/epubcheck-$version.zip"
  echo "$sha256  build/epubcheck.zip" | shasum -a 256 -c -
  unzip -q build/epubcheck.zip -d build
fi
# The books that come from the last release passed this check when they were made.
files=()
while read -r file; do files+=("$file"); done <build/made.txt
if [ "${#files[@]}" -eq 0 ]; then
  echo "epubcheck: no new books"
  exit 0
fi
# One process for all books: a process for each book uses most of its time to start.
java -cp "$folder/epubcheck.jar" scripts/EpubCheckAll.java "${files[@]}"
echo "epubcheck: ${#files[@]} books, no errors and no warnings"
