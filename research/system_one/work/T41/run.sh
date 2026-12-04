#!/usr/bin/env bash
# T41 check: stub-model owner tests, the existing rsworld suite, and the saved smoke log.
# The live smoke run is separate: .venv/bin/python work/T41/smoke_live.py
#
# Isolation is reported, never faked. If no OS backend can be applied (for
# example a runner that forbids nested Seatbelt profiles), the traversing
# launch test prints SKIP rather than PASS and the summary says isolation is
# unavailable; the permission fence is only an INFO diagnostic.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
if [ -x "$ROOT/.venv/bin/python" ]; then
  PY="$ROOT/.venv/bin/python"
else
  PY=python3
fi
LOG="$ROOT/work/T41/check.log"
rc=0
if ! isolation="$("$PY" -c "from rsworld.sandbox import backend; print(backend() or 'unavailable')" 2>&1)"; then
  isolation="unavailable"
  rc=1
fi
{
  echo "== isolation backend =="
  "$PY" -c "from rsworld.sandbox import isolation_status; print(isolation_status())" || rc=1
  echo "ISOLATION: $isolation"
  echo "== owner tests (stub model; the existing rsworld suite runs inside) =="
  "$PY" rsworld/tests/test_owner.py || rc=1
  echo "== saved live smoke log =="
  "$PY" work/T41/summarize_smoke.py || rc=1
  echo "== human-likeness observations from the saved smoke log =="
  "$PY" work/T41/human_likeness.py || rc=1
} >"$LOG" 2>&1
cat "$LOG"
passes=$(grep -c '^PASS ' "$LOG" 2>/dev/null || true)
fails=$(grep -c '^FAIL ' "$LOG" 2>/dev/null || true)
skips=$(grep -c '^SKIP ' "$LOG" 2>/dev/null || true)
if [ "$isolation" = "unavailable" ]; then
  summary="SUMMARY: exit $rc, ${passes:-0} PASS lines, ${fails:-0} FAIL lines, ${skips:-0} SKIP lines (ISOLATION UNAVAILABLE: launch path failed closed; not a fully passing isolation check)"
else
  summary="SUMMARY: exit $rc, ${passes:-0} PASS lines, ${fails:-0} FAIL lines, ${skips:-0} SKIP lines (isolation enforced: $isolation)"
fi
echo "$summary" | tee -a "$LOG"
exit "$rc"
