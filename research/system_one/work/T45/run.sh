#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

ROOT="$(cd ../.. && pwd)"
if [ -x "$ROOT/.venv/bin/python" ]; then
    PY="$ROOT/.venv/bin/python"
else
    PY="python3"
fi

export PYTHONDONTWRITEBYTECODE=1
export PYTHONHASHSEED=0

find . -name '__pycache__' -type d -prune -exec rm -rf {} +
rm -rf .repro_tmp
mkdir -p .repro_tmp

{
    echo "== T45 canonical run =="
    "$PY" harness.py --out .
    "$PY" make_report.py .
    "$PY" verify_report.py .

    echo "== T45 second run for byte comparison =="
    "$PY" harness.py --out .repro_tmp
    "$PY" make_report.py .repro_tmp
    "$PY" verify_report.py .repro_tmp

    echo "== T45 reproducibility comparison =="
    "$PY" compare_runs.py . .repro_tmp

    echo "== T45 complete =="
} 2>&1 | tee check.log

rm -rf .repro_tmp
find . -name '__pycache__' -type d -prune -exec rm -rf {} +
