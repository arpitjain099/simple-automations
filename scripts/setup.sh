#!/usr/bin/env bash
# One-command setup on macOS or Linux.
#   ./scripts/setup.sh
# Creates a local .venv, installs dependencies, and downloads the Chromium
# that Playwright drives. Safe to run again; it only does what is missing.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> Setting up wa_newyear"

# Pick a Python. Prefer uv (fast, isolated) if present, else the system python3.
if command -v uv >/dev/null 2>&1; then
  [ -x .venv/bin/python ] || uv venv --python 3.12 .venv || uv venv .venv
  PY=".venv/bin/python"
  uv pip install --python "$PY" -r requirements.txt
elif command -v python3 >/dev/null 2>&1; then
  [ -x .venv/bin/python ] || python3 -m venv .venv
  PY=".venv/bin/python"
  "$PY" -m pip install --upgrade pip
  "$PY" -m pip install -r requirements.txt
else
  echo "Need Python 3.9+ or uv. Install Python from https://www.python.org/downloads/ (or 'brew install uv') and run this again." >&2
  exit 1
fi

echo "==> Downloading the Chromium browser Playwright uses (one time, ~150 MB)"
"$PY" -m playwright install chromium

echo ""
echo "Done. Next:"
echo "  ./wa login                      # scan the QR once"
echo "  ./wa prepare --limit 50         # draft wishes into wishes.xlsx"
echo "  # review wishes.xlsx, set send=yes on the rows you want"
echo "  ./wa send --in wishes.xlsx      # send the approved ones"
