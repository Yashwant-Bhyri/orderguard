#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1

find "$TASK_DIR" -name '__pycache__' -type d -prune -exec rm -rf {} +

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

TMP="$(mktemp "$TASK_DIR/.t36.XXXXXX")"
trap 'rm -f "$TMP"' EXIT

{
    echo "== T36 root-source-cap audit =="

    echo "== T36 metamorphic tests =="
    "$PY" -m pytest work/T36/test_oracle.py -q -p no:cacheprovider -p no:dash

    echo "== T36 corpus audit =="
    "$PY" work/T36/audit.py

    echo "== T36 report =="
    test -s "$TASK_DIR/REPORT.md"
    echo "REPORT.md written"

    echo "== T36 file-size check =="
    "$PY" - "$TASK_DIR" <<'PY'
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
limit = 5 * 1024 * 1024
files = [
    path
    for path in root.rglob("*")
    if path.is_file() and "__pycache__" not in path.parts
]
oversized = [path for path in files if path.stat().st_size > limit]
largest = max(files, key=lambda path: path.stat().st_size)
print(f"LARGEST_TASK_FILE_FINAL: {largest.relative_to(root)} {largest.stat().st_size} bytes")
if oversized:
    print("OVERSIZED_FILES: " + ", ".join(str(path.relative_to(root)) for path in oversized))
    raise SystemExit(1)
print("FILE_SIZE_CHECK: PASS")
PY

    echo "== end T36 audit =="
} 2>&1 | tee "$TMP"

mv "$TMP" "$TASK_DIR/check.log"
trap - EXIT
