#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"

LOG="$TASK_DIR/check.log"
RUN_START="$(date +%s)"

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

sanitize_log() {
    "$PY" - "$LOG" <<'PYEOF'
import sys
from pathlib import Path

path = Path(sys.argv[1])
if not path.exists():
    raise SystemExit(0)
home = str(Path.home())
text = path.read_text(encoding="utf-8", errors="replace")
if home and home in text:
    path.write_text(text.replace(home, "<home>"), encoding="utf-8")
PYEOF
}

# One clean invocation at a time: two runs would race on the JSON and report.
LOCK_DIR="$TASK_DIR/.run_lock"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    if [ -f "$LOCK_DIR/pid" ] && kill -0 "$(cat "$LOCK_DIR/pid")" 2>/dev/null; then
        echo "run.sh is already running (pid $(cat "$LOCK_DIR/pid")); refusing to start" >&2
        exit 1
    fi
    rm -rf "$LOCK_DIR"
    mkdir "$LOCK_DIR"
fi
echo "$$" > "$LOCK_DIR/pid"

cleanup() {
    sanitize_log || true
    rm -rf "$LOCK_DIR"
}
trap cleanup EXIT

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export PYTHONHASHSEED=0

{
    echo "== T04 captured run $(date -u +%Y%m%dT%H%M%SZ) =="
    echo "== tests =="
    TESTS_START="$(date +%s)"
    "$PY" -m pytest og_s1/tests/test_models_eval.py -q -p no:cacheprovider -p no:dash
    TESTS_END="$(date +%s)"

    echo "== build tiny fake --test directory from reference-test episodes =="
    "$PY" "$TASK_DIR/make_fake_test.py"

    echo "== full reference evaluation (5 seeds, 1000 episode bootstraps) =="
    REF_START="$(date +%s)"
    "$PY" -m og_s1.evaluate \
        --train data/ref \
        --test data/ref \
        --out "$TASK_DIR/results_ref.json"
    REF_END="$(date +%s)"

    echo "== new --test directory needs no code change =="
    FAKE_START="$(date +%s)"
    "$PY" -m og_s1.evaluate \
        --train data/ref \
        --test "$TASK_DIR/fake_test" \
        --out "$TASK_DIR/fake_test_results.json" \
        --seeds 1 \
        --bootstrap 50 \
        --max-train-episodes 40 \
        --max-cal-episodes 40 \
        --max-test-episodes 5 \
        --quiet
    FAKE_END="$(date +%s)"

    echo "== reproduced results table =="
    cat "$TASK_DIR/results_ref.md"
    echo "== fake test table =="
    cat "$TASK_DIR/fake_test_results.md"

    sanitize_log

    RUN_END="$(date +%s)"
    "$PY" - "$RUN_START" "$RUN_END" "$TESTS_START" "$TESTS_END" "$REF_START" "$REF_END" "$FAKE_START" "$FAKE_END" "$TASK_DIR/run_meta.json" <<'PYEOF'
import json
import sys

start, end = int(sys.argv[1]), int(sys.argv[2])
tests_start, tests_end = int(sys.argv[3]), int(sys.argv[4])
ref_start, ref_end = int(sys.argv[5]), int(sys.argv[6])
fake_start, fake_end = int(sys.argv[7]), int(sys.argv[8])
path = sys.argv[9]
payload = {
    "run_start": start,
    "run_end": end,
    "elapsed_seconds": end - start,
    "tests_seconds": tests_end - tests_start,
    "reference_seconds": ref_end - ref_start,
    "fake_seconds": fake_end - fake_start,
}
with open(path, "w", encoding="utf-8") as handle:
    json.dump(payload, handle, indent=2)
    handle.write("\n")
print(f"entry point elapsed: {end - start} s")
PYEOF

    echo "== regenerate REPORT.md from the JSON =="
    "$PY" "$TASK_DIR/build_report.py"
} 2>&1 | tee -a "$LOG"
