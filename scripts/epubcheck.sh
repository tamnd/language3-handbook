#!/usr/bin/env bash
# Check each EPUB in dist/ with EPUBCheck of the W3C. A warning is an error here. This needs Java.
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
files=(dist/*.epub)
printf '%s\0' "${files[@]}" | xargs -0 -n 1 -P 4 java -jar "$folder/epubcheck.jar" --failonwarnings --quiet
echo "epubcheck: ${#files[@]} books, no errors and no warnings"
