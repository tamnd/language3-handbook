#!/usr/bin/env bash
# All checks of this repository. The workflow ci.yml runs this script. Run it before you open a pull request.
set -euo pipefail
cd "$(dirname "$0")/.."

# Run a check that also gives many hints. Show only its last line, or the faults.
few() {
  local out
  out=$("$@") || { grep -v ': look: ' <<<"$out"; exit 1; }
  tail -n 1 <<<"$out"
}

python3 scripts/changes.py check ${CHANGES_BASE:+--base "$CHANGES_BASE"}
python3 scripts/style.py
python3 scripts/books_table.py --check
uv run -q --locked python -m press.check
# The base of the pull request, and its own last commit: main can have a new core since then.
if [ -n "${CHANGES_BASE:-}" ]; then
  # shellcheck disable=SC2046
  uv run -q --locked python -m press.edition --changed "$CHANGES_BASE" $(git rev-parse -q --verify HEAD^2 || true)
fi
few uv run -q --locked python -m press.levels
few uv run -q --locked python -m press.method
uv run -q --locked python -m unittest discover -s tests
echo "ci: all checks passed"
