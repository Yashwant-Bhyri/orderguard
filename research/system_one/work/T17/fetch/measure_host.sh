#!/usr/bin/env bash
# Measure the university host's raw public-data footprint and write provenance.
#
# The report never types the host byte count: it renders every occurrence from
# data/public/_index/host_raw.json, which this script writes with the command,
# UTC timestamp, workspace path, per-source sizes, and Snorkel's raw/cap
# metadata.  Re-run this after any host-tree change.
#
# Override the defaults with T17_HOST / T17_WORKSPACE if the host moves.
set -euo pipefail

TASK_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SYSTEM="$(cd "$TASK_DIR/../.." && pwd)"
HOST="${T17_HOST:-wilson-gpu}"
WORKSPACE="${T17_WORKSPACE:-/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1}"
REMOTE_PATH="$WORKSPACE/data/public"
OUT="$SYSTEM/data/public/_index/host_raw.json"

if [ -x "$SYSTEM/.venv/bin/python" ]; then
    PY="$SYSTEM/.venv/bin/python"
else
    PY=python3
fi

mkdir -p "$(dirname "$OUT")"

# One ssh round trip: run the host venv's Python, which measures with du -sb,
# counts the Snorkel parquet rows, and checks that the 200-row seed equals the
# first 200 parquet rows.  It prints one JSON object on stdout.
HOST_JSON="$(
    ssh -o BatchMode=yes -o ConnectTimeout=15 "$HOST" \
        "cd '$WORKSPACE' && '$WORKSPACE/venv/bin/python' - '$REMOTE_PATH'" <<'PY'
import hashlib
import json
import os
import subprocess
import sys

root = sys.argv[1]


def du(path):
    out = subprocess.run(["du", "-sb", path], capture_output=True, text=True, check=True)
    return int(out.stdout.split()[0])


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


data = {
    "bytes": du(root),
    "per_source_bytes": {},
}
for name in sorted(os.listdir(root)):
    path = os.path.join(root, name)
    if os.path.isdir(path):
        data["per_source_bytes"][name] = du(path)

sdir = os.path.join(root, "snorkel_agent_finance")
snorkel = {}
parquet = os.path.join(sdir, "train.parquet")
seed = os.path.join(sdir, "seed.jsonl")
if os.path.exists(parquet):
    snorkel["parquet_path"] = parquet
    snorkel["parquet_bytes"] = os.path.getsize(parquet)
    snorkel["parquet_sha256"] = sha(parquet)
    try:
        import pyarrow.parquet as pq

        rows = pq.read_table(parquet).to_pylist()
        snorkel["full_rows"] = len(rows)
        if os.path.exists(seed):
            seed_rows = [json.loads(line) for line in open(seed, encoding="utf-8") if line.strip()]
            first = rows[: len(seed_rows)]
            canon = lambda x: json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            snorkel["seed_rows"] = len(seed_rows)
            snorkel["seed_equals_first_n"] = canon(first) == canon(seed_rows)
    except Exception as exc:  # pragma: no cover - only if host venv changes
        snorkel["rows_error"] = type(exc).__name__
if os.path.exists(seed):
    snorkel["seed_path"] = seed
    snorkel["seed_bytes"] = os.path.getsize(seed)
    snorkel["seed_sha256"] = sha(seed)
    snorkel["seed_lines"] = sum(1 for line in open(seed, encoding="utf-8") if line.strip())
data["snorkel"] = snorkel

print(json.dumps(data, sort_keys=True))
PY
)"

TMP="$OUT.tmp"
T17_HOST_JSON="$HOST_JSON" "$PY" - "$TMP" "$HOST" "$WORKSPACE" "$REMOTE_PATH" <<'PY'
import json
import os
import sys
from datetime import datetime, timezone

tmp, host, workspace, remote_path = sys.argv[1:]
data = json.loads(os.environ["T17_HOST_JSON"])
data["host"] = host
data["workspace"] = workspace
data["remote_path"] = remote_path
data["command"] = f"du -sb {remote_path} (plus per-source du -sb on {host})"
data["measured_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
with open(tmp, "w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=1, sort_keys=True)
    fh.write("\n")
PY
mv "$TMP" "$OUT"
"$PY" - "$OUT" <<'PY'
import json
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
print(
    f"host raw: {data['bytes']:,} bytes; "
    "provenance data/public/_index/host_raw.json"
)
PY
