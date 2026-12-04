#!/usr/bin/env bash
# T37 single entry point.  CPU only; no network, API key, GPU or model download.
set -euo pipefail
cd "$(dirname "$0")"

if [ -x ../../.venv/bin/python ]; then
  PY=../../.venv/bin/python
else
  PY=python3
fi

echo "########## T37 FULL MUTATION UNIVERSE ##########"
"$PY" run_experiment.py --target 16 --determinism-check

echo
echo "########## T37 CONSERVATIVE (NO RE-SOURCE) ##########"
"$PY" run_experiment.py --target 16 --determinism-check --exclude-resource

echo
echo "########## T37 TESTS ##########"
"$PY" -m unittest -v test_attacker_interface.py
