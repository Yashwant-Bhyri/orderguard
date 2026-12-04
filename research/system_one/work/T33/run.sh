#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SYSTEM_ONE="$(cd "$TASK_DIR/../.." && pwd)"
cd "$TASK_DIR"

if [[ -x "$SYSTEM_ONE/.venv/bin/python" ]]; then
  PY="$SYSTEM_ONE/.venv/bin/python"
else
  PY="python3"
fi

export PYTHONPATH="$SYSTEM_ONE${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export PYTHONHASHSEED=0

# Keep every cache inside the git-ignored data directory, never the home
# directory or the repo, so the entry point writes nothing outside its folder.
SCRATCH="$SYSTEM_ONE/data/t33"
mkdir -p "$SCRATCH"
export MPLCONFIGDIR="$SCRATCH/mplcache"
export PYTHONPYCACHEPREFIX="$SCRATCH/pycache"
export PYTEST_ADDOPTS="-p no:cacheprovider"

FEATURE_FLAG="--recompute-features"
if [[ "${T33_REUSE_FEATURES:-0}" == "1" ]]; then
  FEATURE_FLAG=""
fi

echo "== T33 S0 exact-core baseline =="
echo "python: $("$PY" -c 'import sys; print(sys.version.split()[0])')"
"$PY" build.py $FEATURE_FLAG
"$PY" -m pytest tests -q --disable-warnings --basetemp "$SCRATCH/pytest_tmp"
"$PY" report.py
# This line is the build/test status only.  It is not a verdict on the
# validation risk bound; section 4 of REPORT.md reports that miss explicitly.
echo "BUILD AND TEST STATUS: PASS (pipeline + tests only; risk-bound status is in REPORT.md section 4)"
