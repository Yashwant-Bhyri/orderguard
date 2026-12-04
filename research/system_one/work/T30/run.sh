#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

export PYTHONHASHSEED=0
export PYTHONDONTWRITEBYTECODE=1

$PY work/T30/audit.py
$PY work/T30/report.py

$PY - <<'PY'
from pathlib import Path

root = Path("work/T30")
files = [p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
over = [p for p in files if p.stat().st_size > 5 * 1024 * 1024]
largest = max(files, key=lambda p: p.stat().st_size)
print(f"task files={len(files)} largest={largest.name} bytes={largest.stat().st_size} over_5mb={len(over)}")
raise SystemExit(1 if over else 0)
PY

echo "T30 STATUS: PASS (oracle agreement, calibration/test separation, source checks, file-size check)"
