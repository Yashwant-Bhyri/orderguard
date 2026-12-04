#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
SYSTEM="$(cd "$TASK_DIR/../.." && pwd)"
cd "$SYSTEM"

export PYTHONPATH="$SYSTEM:$TASK_DIR${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1

if [ -x "$SYSTEM/.venv/bin/python" ]; then
    PY="$SYSTEM/.venv/bin/python"
else
    PY=python3
fi

# Never publish a partial capture: a failed run leaves no false evidence.
CAPTURES="$TASK_DIR/captures"
mkdir -p "$CAPTURES"
CANARY="$CAPTURES/.last_run.partial"
trap 'rm -f "$CANARY"' EXIT
{
    echo "== T17 public-data adapters: rebuild from cached caps =="
    if [ "${T17_SKIP_HOST_MEASURE:-0}" != "1" ]; then
        echo "-- host raw footprint (script-produced provenance) --"
        bash "$TASK_DIR/fetch/measure_host.sh" || {
            echo "warning: host measurement unavailable; using cached data/public/_index/host_raw.json"
        }
        echo
    fi
    "$PY" -m t17.build_all

    echo
    echo "== report matches a fresh render =="
    "$PY" -m t17.report --check

    echo
    echo "== T17 tests =="
    "$PY" -m pytest "$TASK_DIR/tests/test_t17.py" -q -p no:cacheprovider -p no:dash

    echo
    echo "== data footprint (public converted cases) =="
    "$PY" - <<'PY'
from pathlib import Path
root = Path("data/public")
total = 0
for p in root.rglob("*"):
    if p.is_file():
        total += p.stat().st_size
print(f"data/public total bytes: {total} ({total/1e6:.2f} MB)")
print(f"500 MB cap ok: {total <= 500_000_000}")
PY

    echo
    echo "== task-folder size guard (nothing over 5 MB) =="
    "$PY" - <<'PY'
from pathlib import Path
bad = []
for p in Path("work/T17").rglob("*"):
    if p.is_file() and p.stat().st_size > 5_000_000:
        bad.append((str(p), p.stat().st_size))
print("oversized task files:", bad if bad else "none")
if bad:
    raise SystemExit(1)
PY

    echo
    echo "== report spot-check row count =="
    grep -c '^| ' "$TASK_DIR/spotcheck.md" || true
} 2>&1 | tee "$CANARY"

mv "$CANARY" "$CAPTURES/last_run.log"
trap - EXIT
echo "capture work/T17/captures/last_run.log"
