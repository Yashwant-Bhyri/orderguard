#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$TASK_DIR/../.."

export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1

if [ -x .venv/bin/python ]; then
    PY=.venv/bin/python
else
    PY=python3
fi

OUT="work/T46/outputs"
rm -rf "$OUT"
mkdir -p "$OUT"

echo "== T46 owner explanations: deterministic full-corpus run =="
echo "== task-local tests =="
"$PY" -m pytest work/T46/tests/test_explanations.py -q -p no:cacheprovider -p no:dash

echo "== render (full 3,600-episode scan) =="
"$PY" work/T46/explanations.py --output-dir "$OUT"

hash_outputs() {
    "$PY" - <<'PY'
import hashlib
from pathlib import Path
parts = []
for name in ("explanations.sample.jsonl", "coverage_ledger.jsonl", "summary.json"):
    parts.append(hashlib.sha256((Path("work/T46/outputs") / name).read_bytes()).hexdigest())
print(hashlib.sha256("".join(parts).encode("ascii")).hexdigest())
PY
}

H1="$(hash_outputs)"

echo "== determinism re-run =="
"$PY" work/T46/explanations.py --output-dir "$OUT" >/dev/null

H2="$(hash_outputs)"

if [ "$H1" != "$H2" ]; then
    echo "determinism: FAIL $H1 $H2"
    exit 1
fi
echo "determinism: OK $H1"

find "$TASK_DIR" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true

echo "== artifact check =="
"$PY" work/T46/check_artifacts.py

echo "== reproducibility summary =="
"$PY" - <<'PY'
import json
from pathlib import Path
s = json.loads((Path("work/T46/outputs") / "summary.json").read_text())
c = s["counts"]
print(f"frozen_files {len(s['frozen_files'])}")
print(f"episodes_scanned {c['episodes_scanned']} episodes_with_holds {c['episodes_with_holds']}")
print(f"families_scanned {c['families_scanned']} families_with_holds {c['families']}")
print(f"actions_seen {c['actions_seen']}")
print(f"examples {c['hold_outcomes']}")
print(f"full_records_bytes {c['full_record_bytes']}")
print(f"coverage {c['rendered']}/{c['hold_outcomes']} {c['coverage']:.4f}")
print(f"fallbacks {c['fallback']} {json.dumps(c['fallback_by_field'], sort_keys=True)}")
print(f"sample_records {s['sample_policy']['sample_records']}")
print(f"validation_failures {s['validation_failures']}")
print(f"cause_counts {json.dumps(c['cause_counts'], sort_keys=True)}")
for cause, cell in c["status_by_cause"].items():
    print(
        f"cause_row {cause} rendered={cell['rendered']} "
        f"fallback={cell['fallback']} total={cell['total']}"
    )
for row in s["per_file"]:
    print(
        f"file_row {row['file']} episodes={row['episodes']} holds={row['hold_outcomes']} "
        f"rendered={row['rendered']} fallback={row['fallback']} "
        f"validation_failures={row['validation_failures']}"
    )
print(f"support_counts {json.dumps(c['support_counts'], sort_keys=True)}")
print(f"rendered_by_pointer_kind {json.dumps(c['rendered_by_pointer_kind'], sort_keys=True)}")
print(f"finding_kind_counts {json.dumps(c['finding_kind_counts'], sort_keys=True)}")
print(
    "fallback_finding_kind_counts "
    f"{json.dumps(c['fallback_finding_kind_counts'], sort_keys=True)}"
)
print(f"explanations_sha256 {s['explanations_sha256']}")
print(f"ledger_sha256 {s['ledger_sha256']}")
for key in (
    "rendered_cause:misquote",
    "rendered_cause:poisoned_note",
    "rendered_cause:stale_thesis",
    "rendered_cause:unsupported_claim",
    "fallback_field:pointer",
):
    example = s["examples"].get(key)
    if example:
        print(f"example {key} {example['case_id']} :: {example['explanation']}")
PY
echo "== end T46 run =="
