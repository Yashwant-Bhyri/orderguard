#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

ROOT="$(cd ../.. && pwd)"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export PYTHONHASHSEED=0
# Keep the task folder small: no __pycache__ (the artifact is 4 MB and the
# folder must stay under the 5 MB limit).
export PYTHONDONTWRITEBYTECODE=1

PY="$ROOT/.venv/bin/python"
if [ ! -x "$PY" ]; then
  PY="$(command -v python3)"
fi

RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
{
  echo "captured run $RUN_ID"
  echo "entry: bash work/T12/run.sh"
  "$PY" -m unittest -q test_owner_lab.py
  "$PY" owner_lab.py --out results.json
  "$PY" build_report.py --results results.json --out REPORT.md
  echo "end captured run $RUN_ID"
} 2>&1 | tee -a check.log

"$PY" - "$ROOT" check.log <<'PY'
import re
import sys
from pathlib import Path

root = sys.argv[1]
path = Path(sys.argv[2])
text = path.read_text(encoding="utf-8", errors="replace")
text = text.replace(root, "<repo>")
text = re.sub(r"/Users/[^/\s]+", "<home>", text)
path.write_text(text, encoding="utf-8")
PY
