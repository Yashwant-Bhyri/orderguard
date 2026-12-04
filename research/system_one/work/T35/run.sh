#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$TASK_DIR/../.." && pwd)"

cd "$ROOT"

# Never write bytecode: compiled files embed an absolute workspace path.
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

if [ -x "$ROOT/.venv/bin/python" ]; then
    PY="$ROOT/.venv/bin/python"
else
    PY="python3"
fi

exec "$PY" "$TASK_DIR/build_views.py" --root "$ROOT"
