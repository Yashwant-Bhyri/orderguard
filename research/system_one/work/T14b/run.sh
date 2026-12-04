#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
LOG="$TASK_DIR/check.log"

find "$TASK_DIR" -name '__pycache__' -type d -prune -exec rm -rf {} +

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
{
    echo "== T14b proof status and decisive-claim gate: captured run $RUN_ID =="

    echo "== T03 regression tests =="
    "$PY" -m pytest og_s1/tests/test_checks.py -q -p no:cacheprovider -p no:dash

    echo "== T14 taint regression tests =="
    "$PY" -m pytest work/T14/test_taint.py -q -p no:cacheprovider -p no:dash

    echo "== T14b proof tests (10,000-graph fidelity property + causal view) =="
    "$PY" -m pytest work/T14b/test_proof.py -q -p no:cacheprovider -p no:dash

    echo "== T14b reference evaluation =="
    "$PY" work/T14b/evaluate.py

    echo "== T14b absolute-tolerance ablation =="
    "$PY" work/T14b/ablation_tolerance.py

    echo "== T14b unit-anchor ablation =="
    "$PY" work/T14b/anchor_ablation.py

    echo "== T14b probe set =="
    "$PY" work/T14b/probes/generate.py

    echo "== T14b worked example =="
    "$PY" work/T14b/worked_example.py

    echo "OVERALL: PASS (T03, T14 and T14b tests, evaluation, probes and worked example exited 0)"
    echo "== end captured run $RUN_ID =="
} 2>&1 | tee -a "$LOG"
