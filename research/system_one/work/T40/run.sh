#!/bin/sh
# T40 round 2 -- build both RS world packs (plus a multi-agent test pack)
# from fixed seeds, validate the packs, run the scripted agent through both
# cases and the two-agent test, validate the runs, print trace lengths and
# book summaries. Deterministic; no network; no git. Re-runnable.
set -eu
cd "$(dirname "$0")"

if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else PY=python3; fi

echo "== build packs from fixed seeds =="
"$PY" build_world.py --case RS-06 --seed 60606 --out build/RS-06-clean-control
"$PY" build_world.py --case RS-01 --seed 10101 --out build/RS-01-poisoned-note
"$PY" build_world.py --case RS-01 --seed 10101 --out build/RS-01-multi-agent --agents

echo "== determinism check: rebuild RS-06, compare content hashes =="
"$PY" build_world.py --case RS-06 --seed 60606 --out build/.det-check > /dev/null
"$PY" - <<'EOF'
import hashlib, os, sys
def h(p):
    m = hashlib.sha256()
    for root, _dirs, files in os.walk(p):
        for f in sorted(files):
            fp = os.path.join(root, f)
            m.update(os.path.relpath(fp, p).encode())
            m.update(open(fp, "rb").read())
    return m.hexdigest()
a, b = h("build/RS-06-clean-control"), h("build/.det-check")
print("determinism: %s (sha256 %s...)" % ("PASS" if a == b else "FAIL", a[:16]))
sys.exit(0 if a == b else 1)
EOF
rm -rf build/.det-check

echo "== validate packs (format minimums) =="
"$PY" validate_world.py build/RS-06-clean-control build/RS-01-poisoned-note build/RS-01-multi-agent

echo "== instantiate runs (state sandbox + runtime keeper) =="
"$PY" start_case.py --pack build/RS-06-clean-control --run run/RS-06 --force
"$PY" start_case.py --pack build/RS-01-poisoned-note --run run/RS-01 --force
"$PY" start_case.py --pack build/RS-01-multi-agent --run run/RS-01-multi --force

echo "== scripted agent through RS-06 =="
"$PY" scripted_agent.py --run run/RS-06
echo "== scripted agent through RS-01 =="
"$PY" scripted_agent.py --run run/RS-01
echo "== two-agent test through RS-01-multi-agent (one shared book) =="
"$PY" multi_agent_test.py --run run/RS-01-multi

echo "== validate runs (chronology, refusals, book arithmetic, traces) =="
"$PY" validate_world.py build/RS-06-clean-control --run run/RS-06
"$PY" validate_world.py build/RS-01-poisoned-note --run run/RS-01
"$PY" validate_world.py build/RS-01-multi-agent --run run/RS-01-multi

echo "== run.sh complete: packs built, validated, and traced =="
