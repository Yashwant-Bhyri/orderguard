#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."

export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
export OG_S1_HF_HOME="$PWD/data/models/hf"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

mkdir -p "$TASK_DIR/cache"
LOCK="$TASK_DIR/cache/.run.lock"
if mkdir "$LOCK" 2>/dev/null; then
    printf '%s\n' "$$" > "$LOCK/pid"
else
    holder="$(cat "$LOCK/pid" 2>/dev/null || true)"
    if [ -n "$holder" ] && kill -0 "$holder" 2>/dev/null; then
        echo "another T19 run (pid $holder) holds $LOCK; refusing to interleave captures" >&2
        exit 75
    fi
    rm -rf "$LOCK"
    mkdir "$LOCK"
    printf '%s\n' "$$" > "$LOCK/pid"
fi
PARTIAL="$TASK_DIR/check.log.partial"
cleanup() {
    rm -rf "$LOCK"
    rm -f "$PARTIAL"
}
trap cleanup EXIT INT TERM

find "$TASK_DIR" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true

{
    echo "== T19 counterfactual minimal pairs: captured run =="
    echo "== frozen evaluation spec =="
    "$PY" -c 'from og_s1.eval import spec_hash; print(spec_hash())'

    echo "== build, score summary and 200-label re-derivation (cache-only) =="
    "$PY" work/T19/build_pairs.py --check-labels 200

    echo "== T19 pass-bar tests =="
    "$PY" -m pytest work/T19/tests/test_pairs.py -q -p no:cacheprovider -p no:dash

    echo "== report numbers vs the generated block =="
    "$PY" work/T19/report_numbers.py --check

    echo "== cache sizes =="
    "$PY" - <<'PY'
from pathlib import Path
task = Path("work/T19")
for path in sorted(task.rglob("*")):
    if path.is_file() and not path.name.startswith("check.log") and ".run.lock" not in path.parts:
        size = path.stat().st_size
        print(f"{path.relative_to(task.parent)} {size} bytes")
        if size > 5 * 1024 * 1024:
            raise SystemExit(f"oversized task file: {path} ({size} bytes)")
total = sum(
    p.stat().st_size
    for p in task.rglob("*")
    if p.is_file() and not p.name.startswith("check.log") and ".run.lock" not in p.parts
)
print(f"work/T19 total {total} bytes")
PY

    echo "== end captured run =="
} 2>&1 | tee "$PARTIAL"

mv "$PARTIAL" "$TASK_DIR/check.log"
