#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."

export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1

PY=".venv/bin/python"
if [ ! -x "$PY" ]; then
    PY="python3"
fi

if [ ! -f "$TASK_DIR/cache/deepseek.jsonl.gz" ]; then
    echo "missing T24 cache; run: $PY work/T24/prepare_cache.py" >&2
    exit 2
fi

echo "== T24: rescore from cache =="
"$PY" work/T24/evaluate.py

echo
echo "== T24: tests =="
"$PY" -m pytest -q --disable-warnings work/T24/test_evaluate.py
