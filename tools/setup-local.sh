#!/usr/bin/env bash
# tools/setup-local.sh: one command from a fresh clone to working local CI.
#
# Checks the prerequisites, creates the venv at .venv, installs the git
# pre-push hook (so every push runs tools/ci-local.sh), and ends by running
# the CI once so a fresh clone proves itself. GoatConf has no remote CI;
# this is where it starts.
#
# Idempotent: re-running re-installs the dependencies into the same venv.
# uv is used when present, pip otherwise.
#
# Usage: tools/setup-local.sh

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv"
PY_SYS=${PYTHON:-python3}

echo "setup-local ▶ prerequisites"
missing=0
need() { if command -v "$1" >/dev/null 2>&1; then echo "  $1: ok"; else echo "  $1: missing ($2)" >&2; missing=1; fi; }
want() { if command -v "$1" >/dev/null 2>&1; then echo "  $1: ok"; else echo "  $1: not found ($2)"; fi; }
need git "required"
need "$PY_SYS" "required: Python 3.10 or newer"
want node "optional: the browser checks under tests/browser/"
want npx "optional: the installer of impeccable, the design skill"
if command -v "$PY_SYS" >/dev/null 2>&1 && ! "$PY_SYS" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "  $PY_SYS is older than 3.10" >&2; missing=1
fi
[ "$missing" = 0 ] || { echo "setup-local ✗ install the missing prerequisites, then re-run" >&2; exit 1; }

if command -v uv >/dev/null 2>&1; then INSTALLER=uv; else INSTALLER=pip; fi
echo "setup-local ▶ installer: $INSTALLER"

if [ "$INSTALLER" = pip ] && ! "$PY_SYS" -c 'import ensurepip' 2>/dev/null; then
  cat >&2 <<MSG
setup-local: $PY_SYS lacks ensurepip, so creating the venv will fail.

Either install uv (https://docs.astral.sh/uv/), which needs no system
packages, or install the missing Debian/Ubuntu packages:
  sudo apt-get install -y python3-venv python3-pip

Then re-run: tools/setup-local.sh
MSG
  exit 1
fi

if [ ! -x "$VENV/bin/python3" ]; then
  echo "setup-local ▶ creating venv at .venv"
  if [ "$INSTALLER" = uv ]; then uv venv "$VENV"; else "$PY_SYS" -m venv "$VENV"; fi
else
  echo "setup-local ▶ venv exists at .venv"
fi
VENV_PY="$VENV/bin/python3"

echo "setup-local ▶ installing from requirements-dev.txt"
if [ "$INSTALLER" = uv ]; then
  VIRTUAL_ENV="$VENV" uv pip install --quiet -r "$ROOT/requirements-dev.txt"
else
  "$VENV_PY" -m pip install --quiet --upgrade pip
  "$VENV_PY" -m pip install --quiet -r "$ROOT/requirements-dev.txt"
fi

# The hook is committed, but its link under .git/hooks is per checkout.
# Linked, not copied, so an edit to tools/git-hooks/ reaches the installed hook.
echo "setup-local ▶ installing the git hook"
if HOOK_DIR="$(git -C "$ROOT" rev-parse --git-path hooks 2>/dev/null)"; then
  case "$HOOK_DIR" in /*) ;; *) HOOK_DIR="$ROOT/$HOOK_DIR" ;; esac
  mkdir -p "$HOOK_DIR"
  src="$ROOT/tools/git-hooks/pre-push"
  dest="$HOOK_DIR/pre-push"
  if [ -L "$dest" ] && [ "$(readlink -f "$dest")" = "$(readlink -f "$src")" ]; then
    echo "  pre-push already installed"
  elif [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "  pre-push: another hook is already there; left alone, install by hand if intended" >&2
  else
    ln -sfn "$src" "$dest"
    echo "  pre-push installed"
  fi
else
  echo "  not a git checkout: skipping the hook" >&2
fi

echo "setup-local ▶ running local CI once"
cd "$ROOT"
git fetch -q origin main 2>/dev/null || true
if PYTHON="$VENV_PY" bash tools/ci-local.sh; then
  cat <<MSG

setup-local ✓ ready: hook installed, local CI passes.

Every git push now runs tools/ci-local.sh first and is refused if it
fails. Run it by hand any time:

  bash tools/ci-local.sh

MSG
else
  echo "setup-local ✗ local CI failed on this clone; fix the step it named" >&2
  exit 1
fi
