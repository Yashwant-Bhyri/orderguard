#!/usr/bin/env bash
set -euo pipefail

# T44 single deterministic entry point.
# CPU-only, offline, no model calls, no downloads.
cd "$(dirname "$0")"

ROOT="$(cd ../.. && pwd)"
if [ -x "$ROOT/.venv/bin/python" ]; then
  PY="$ROOT/.venv/bin/python"
else
  PY="python3"
fi

export PYTHONDONTWRITEBYTECODE=1

TMP=".repro_tmp"
rm -rf "$TMP"

echo "== canonical run =="
"$PY" driver.py .

echo "== second run for byte comparison =="
"$PY" driver.py "$TMP"

"$PY" compare_runs.py . "$TMP"
rm -rf "$TMP"
rm -rf __pycache__

echo "T44 run.sh complete"
