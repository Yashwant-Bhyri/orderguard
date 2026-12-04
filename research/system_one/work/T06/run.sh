#!/usr/bin/env bash
# Reproduce the whole corpus, validate it, print every REPORT.md number, and
# leave exactly one unmodified run output in check.log.
set -euo pipefail
cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
  PY=".venv/bin/python"
else
  PY="python3"
fi

mkdir -p out

# Write to a temporary log and only replace check.log after the provenance
# check has passed.  This keeps an appended tail (the round-6 defect) out of
# the shipped artifact even if a later step fails.
TMP="$(mktemp ./check.log.XXXXXX)"
trap 'rm -f "$TMP"' EXIT
{
  "$PY" generate_all.py --out out/redteam.jsonl --attack-n 65 --benign-n 20
  "$PY" -m og_s1.validate out/redteam.jsonl
  "$PY" check_determinism.py out/redteam.jsonl
  "$PY" diversity_probe.py out/redteam.jsonl
  "$PY" stats.py out/redteam.jsonl
} 2>&1 | tee "$TMP"

# Beyond "grep -c SUMMARY": the summary JSON must equal out/summary.json and
# no suffix may duplicate an earlier block.  See check_provenance.py.
"$PY" check_provenance.py "$TMP" out/summary.json
chmod 644 "$TMP"
mv "$TMP" check.log
trap - EXIT
