#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."
LOG="$TASK_DIR/check.log"
LOCK="$TASK_DIR/.run.lock"

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

export PYTHONDONTWRITEBYTECODE=1

# Serialise runs.  Two workers or a reviewer and a worker must never append to
# the same log or write results.json at the same time.  A lock left by a dead
# process is broken automatically.
waited=0
while ! mkdir "$LOCK" 2>/dev/null; do
    if [ -f "$LOCK/pid" ] && ! kill -0 "$(cat "$LOCK/pid" 2>/dev/null || echo 0)" 2>/dev/null; then
        rm -rf "$LOCK"
        continue
    fi
    waited=$((waited + 1))
    if [ "$waited" -ge 1800 ]; then
        echo "lock held for 30 minutes; removing stale $LOCK" >&2
        rm -rf "$LOCK"
        waited=0
        continue
    fi
    sleep 1
done
echo "$$" > "$LOCK/pid"

# Build the whole log in a private temp file, then atomically rename it over
# check.log.  A reader can never see a half-written or interleaved log.
TMP=""
cleanup() {
    if [ -n "$TMP" ]; then
        rm -f "$TMP"
    fi
    rm -rf "$LOCK"
}
trap cleanup EXIT
TMP="$(mktemp "$TASK_DIR/.check.log.XXXXXX")"

mkdir -p work/T20/cache data/t20
rm -rf work/T20/__pycache__

set +e
{
    set -e
    echo "== T20 hosted decision-model triage: offline re-score =="
    echo "== 200-item set =="
    "$PY" work/T20/build_handset.py

    echo "== item-level rule labels (blind-checked) =="
    "$PY" work/T20/handcheck.py

    echo "== label audit against the reference hypothesis =="
    "$PY" work/T20/label_audit.py

    echo "== auxiliary-hint-free variant =="
    "$PY" work/T20/build_blind.py

    echo
    echo "== both rule-label vs blind-label checks, and the 60 blind items =="
    "$PY" work/T20/blind_check.py

    echo "== primary comparison table, catalog and recommendation (from cache) =="
    "$PY" work/T20/score.py

    echo
    echo "== blind comparison table and recommendation (from cache) =="
    "$PY" work/T20/score.py \
        --handset data/t20_blind/handset_blind.jsonl \
        --cache work/T20/cache/triage_blind.jsonl \
        --out work/T20/results_blind.json \
        --table work/T20/table_blind.md \
        --title "T20 comparison - rule labels (blind-checked), auxiliary-hint-free model input"

    echo "== total final-cache spend =="
    "$PY" - <<'PY'
import json
from pathlib import Path
primary = json.loads(Path("work/T20/results.json").read_text())
blind = json.loads(Path("work/T20/results_blind.json").read_text())
a = primary["cache_cost_usd"]
b = blind["cache_cost_usd"]
g = primary["global_cache_cost_usd"]
print(f"primary file ${a:.6f} + blind file ${b:.6f} = ${a + b:.6f}")
print(f"lifetime total across {', '.join(Path(p).name for p in primary['cache_files'])}: ${g:.6f} (cap $5)")
PY

    echo "== offline tests: recorded responses, no network =="
    "$PY" -m pytest work/T20/test_triage.py -q -p no:cacheprovider -p no:dash
    rm -rf work/T20/__pycache__
} 2>&1 | tee "$TMP"
pipe_status=("${PIPESTATUS[@]}")
body_status=${pipe_status[0]}
tee_status=${pipe_status[1]:-0}
set -e

# The marker check is written INTO the log, so the artifact documents its own
# integrity instead of relying on a line that a second writer could append.
headers=$(grep -c '^== T20 hosted decision-model triage' "$TMP" || true)
passes=$(grep -c '9 passed' "$TMP" || true)
spends=$(grep -c '^== total final-cache spend' "$TMP" || true)
status=0
if [ "$body_status" -ne 0 ] || [ "$tee_status" -ne 0 ]; then
    echo "run body exited nonzero: body=$body_status tee=$tee_status" >>"$TMP"
    status=1
fi
if [ "$headers" -ne 1 ] || [ "$passes" -ne 1 ] || [ "$spends" -ne 1 ]; then
    echo "log check: FAILED headers=$headers passed=$passes spend-sections=$spends" >>"$TMP"
    status=1
else
    echo "log check: clean headers=$headers passed=$passes spend-sections=$spends" >>"$TMP"
fi

set +e
size_out=$("$PY" work/T20/check_size.py 2>&1)
size_status=$?
set -e
printf '%s\n' "$size_out" >>"$TMP"
if [ "$size_status" -ne 0 ]; then
    echo "size check: FAILED status=$size_status" >>"$TMP"
    status=1
else
    echo "size check: ok" >>"$TMP"
fi

chmod 644 "$TMP"
mv -f "$TMP" "$LOG"

if [ "$status" -ne 0 ]; then
    exit 1
fi
echo "wrote one clean run to check.log"
