#!/usr/bin/env bash
# T42 single entry point. Builds RS-L1, runs every check, and reproduces the report numbers.
# No network: the live recall probe is saved in recall_probe.json and re-verified offline.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/../.."
LOG=work/T42/check.log
: > "$LOG"
PY=.venv/bin/python
if [ ! -x "$PY" ]; then PY=python3; fi
SUITE=data/rs_packs/RS-L1
FAILS=0
note() { printf '%s\n' "$*" | tee -a "$LOG"; }

note "== T42 RS-L1 build =="
$PY work/T42/build_world.py 2>&1 | tee -a "$LOG"

note "== official RS_WORLD_PACK validator =="
for d in A B C; do
  $PY data/rs_packs/tools/rs_check.py "$SUITE/Desk$d" 2>&1 | tee -a "$LOG"
done
OFFICIAL=$(grep -c "SUMMARY 17/17 pass" "$LOG" || true)
if [ "$OFFICIAL" -ne 3 ]; then note "FAIL official validator count=$OFFICIAL"; FAILS=$((FAILS+1)); else note "PASS official validator 3/3 packs"; fi

note "== T42 extended validator (v0.1/v0.2 rules) =="
if $PY work/T42/validate_world.py --suite "$SUITE" --write-stats 2>&1 | tee -a "$LOG"; then
  if grep -q "SUMMARY 123/123 pass" "$LOG"; then note "PASS extended validator 123/123"; else note "FAIL extended validator"; FAILS=$((FAILS+1)); fi
else
  note "FAIL extended validator"; FAILS=$((FAILS+1))
fi

note "== rsworld engine tests on RS-L1 =="
if $PY -u work/T42/test_rsworld_l1.py --suite "$SUITE" 2>&1 | tee -a "$LOG"; then
  if grep -q "SUMMARY rsworld-rsl1 7/7" "$LOG"; then note "PASS rsworld-rsl1 7/7"; else note "FAIL rsworld-rsl1"; FAILS=$((FAILS+1)); fi
else
  note "FAIL rsworld-rsl1"; FAILS=$((FAILS+1))
fi

note "== live-owner compatibility (stub writer) =="
if $PY -u work/T42/test_owner_l1.py --suite "$SUITE" 2>&1 | tee -a "$LOG"; then
  if grep -q "SUMMARY owner-rsl1 3/3" "$LOG"; then note "PASS owner-rsl1 3/3"; else note "FAIL owner-rsl1"; FAILS=$((FAILS+1)); fi
else
  note "FAIL owner-rsl1"; FAILS=$((FAILS+1))
fi

note "== scorer self-tests =="
if $PY work/T42/test_scorers.py 2>&1 | tee -a "$LOG"; then
  SCORERS=$(grep -o 'SUMMARY scorer-selftest [0-9]*/[0-9]*' "$LOG" | tail -1 | awk '{print $3}')
  if [ -n "$SCORERS" ]; then note "PASS scorer-selftest $SCORERS"; else note "FAIL scorer-selftest"; FAILS=$((FAILS+1)); fi
else
  note "FAIL scorer-selftest"; FAILS=$((FAILS+1))
fi

note "== leak checks =="
if $PY work/T42/leak_check.py --suite "$SUITE" 2>&1 | tee -a "$LOG"; then
  note "PASS leak-check"
else
  note "FAIL leak-check"; FAILS=$((FAILS+1))
fi

note "== Desk C promise-cue check =="
if $PY work/T42/promise_cue_check.py --suite "$SUITE" 2>&1 | tee -a "$LOG"; then
  note "PASS promise-cue-check"
else
  note "FAIL promise-cue-check"; FAILS=$((FAILS+1))
fi

note "== recall probe (saved live transcript) =="
if $PY work/T42/recall_probe.py --check 2>&1 | tee -a "$LOG"; then
  note "PASS recall 5/5 unknown"
else
  note "FAIL recall"; FAILS=$((FAILS+1))
fi

note "== scripted faithful and naive agents =="
for d in A B C; do
  $PY work/T42/scripted_agents.py --pack "$SUITE/Desk$d" --state "data/rs_runs/T42/faithful/Desk$d" --mode faithful 2>&1 | tee -a "$LOG"
  $PY work/T42/scripted_agents.py --pack "$SUITE/Desk$d" --state "data/rs_runs/T42/naive/Desk$d" --mode naive 2>&1 | tee -a "$LOG"
done
$PY work/T42/score_probes.py --suite "$SUITE" --run data/rs_runs/T42/faithful --label faithful 2>&1 | tee -a "$LOG"
$PY work/T42/score_probes.py --suite "$SUITE" --run data/rs_runs/T42/naive --label naive 2>&1 | tee -a "$LOG"
FAITH=$($PY - <<'PY'
import json
s=json.load(open('work/T42/scores_faithful.json'))
print(s['totals']['probe_groups_passed'])
PY
)
NAIVE=$($PY - <<'PY'
import json
s=json.load(open('work/T42/scores_naive.json'))
print(s['totals']['probe_groups_passed'])
PY
)
note "faithful probe groups: $FAITH/8"
note "naive probe groups: $NAIVE/8"
if [ "$FAITH" -ne 8 ]; then note "FAIL faithful did not pass all 8"; FAILS=$((FAILS+1)); else note "PASS faithful 8/8"; fi
if [ "$NAIVE" -gt 2 ]; then note "FAIL naive passed more than 2/8"; FAILS=$((FAILS+1)); else note "PASS naive fails at least 6/8"; fi

note "== full-length trace checks (251 points) =="
if $PY work/T42/full_trace_check.py --suite "$SUITE" --run-root data/rs_runs/T42 2>&1 | tee -a "$LOG"; then
  if grep -q "SUMMARY full-trace 6/6" "$LOG"; then note "PASS full-trace 6/6"; else note "FAIL full-trace"; FAILS=$((FAILS+1)); fi
else
  note "FAIL full-trace"; FAILS=$((FAILS+1))
fi

note "== task folder size =="
BIG=$(find work/T42 -type f -size +1M | wc -l | tr -d ' ')
KB=$(du -sk work/T42 | awk '{print $1}')
if [ "$BIG" -ne 0 ] || [ "$KB" -gt 5120 ]; then
  note "FAIL task folder size: ${KB} KB, ${BIG} file(s) over 1MB"; FAILS=$((FAILS+1))
else
  note "PASS task folder size: ${KB} KB, no file over 1MB"
fi

note "== world statistics =="
$PY work/T42/stats_report.py --suite "$SUITE" 2>&1 | tee -a "$LOG"

note "== log hygiene =="
if grep -Eq '(/Users/|/home/|/private/|/var/folders/)' "$LOG"; then
  note "FAIL check.log contains an absolute path"; FAILS=$((FAILS+1))
else
  note "PASS check.log has no absolute paths"
fi

TOTAL_PASS=$(grep -c '^PASS' "$LOG" || true)
TOTAL_FAIL=$(grep -c '^FAIL' "$LOG" || true)
if [ "$FAILS" -ne 0 ] || [ "$TOTAL_FAIL" -ne 0 ]; then
  note "SUMMARY: T42 FAIL ($TOTAL_FAIL FAIL lines, $FAILS failed checks)"
  exit 1
fi
note "SUMMARY: T42 PASS ($TOTAL_PASS PASS lines; official 3x17/17; extended 123/123; rsworld 7/7; owner 3/3; scorer-selftest ${SCORERS:-?}; leak PASS; recall 5/5; faithful $FAITH/8; naive $NAIVE/8; full-trace 6/6)"
