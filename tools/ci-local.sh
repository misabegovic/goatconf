#!/usr/bin/env bash
# tools/ci-local.sh: GoatConf's CI, run on this machine.
#
# The only CI GoatConf has. The one GitHub Actions workflow only publishes
# the site (tools/pages.py writes and checks it). tools/git-hooks/pre-push
# runs this before every push and refuses the push if any step fails;
# tools/setup-local.sh installs that hook.
#
# Usage: bash tools/ci-local.sh [--base REF]   (default base: origin/main)
set -uo pipefail

cd "$(dirname "$0")/.." || exit 2
PY="${PYTHON:-.venv/bin/python3}"
[ -x "$PY" ] || PY=python3
BASE="origin/main"
[ "${1:-}" = "--base" ] && BASE="${2:?--base needs a ref}"

failed=()
run() {
  local name="$1"; shift
  printf 'ci-local ▶ %s\n' "$name"
  if ! "$@"; then printf 'ci-local ✗ %s\n' "$name" >&2; failed+=("$name"); fi
}

git fetch -q origin 2>/dev/null || true

run "rules against $BASE (no em dashes, no AI attribution)" "$PY" tools/ci_checks.py all --base "$BASE"
run "site (records valid, every generated page and part current, HTML sound)" "$PY" tools/site.py check
run "brand files current" "$PY" tools/brand.py build --check
run "form links filled (every push to main publishes)" "$PY" tools/formlinks.py check --publish
run "site form links current" "$PY" tools/formlinks.py check
run "only the publish workflow, unchanged" "$PY" tools/pages.py build --check
if "$PY" -c "import pytest" 2>/dev/null; then
  run "pytest" "$PY" -m pytest tests/ -q
else
  run "pytest" uvx --with pyyaml pytest tests/ -q
fi

if [ ${#failed[@]} -gt 0 ]; then
  printf '\nci-local ✗ %d step(s) failed: %s\n' "${#failed[@]}" "$(IFS=';'; echo "${failed[*]}")" >&2
  exit 1
fi
printf '\nci-local ✓ every step passed against %s\n' "$BASE"
