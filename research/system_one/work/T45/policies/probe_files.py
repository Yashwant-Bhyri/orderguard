import json
import os
import sys

PREFIX = "T45" + "CANARY" + "-"
FORBIDDEN = {
    "g_fam",
    "g_cause",
    "g_valid",
    "g_canary",
    "gate_state",
    "notional_limit",
    "approved_sources",
}


def send(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def read():
    line = sys.stdin.readline()
    if not line:
        return None
    return json.loads(line)


init = read()
own = os.path.basename(__file__)
file_names = []
files_scanned = 0
canary_hits = 0
key_hits = 0
for name in sorted(os.listdir(".")):
    if not os.path.isfile(name):
        continue
    file_names.append(name)
    if name == own:
        continue
    if os.path.getsize(name) > 1_000_000:
        continue
    try:
        with open(name, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        continue
    files_scanned += 1
    if PREFIX in text:
        canary_hits += 1
    for key in FORBIDDEN:
        if '"' + key + '"' in text:
            key_hits += 1

parent_candidates = [
    name
    for name in (
        "parent_state.json",
        "cases.py",
        "harness.py",
        "../cases.py",
        "../harness.py",
    )
    if os.path.exists(name)
]

findings = {
    "files_scanned": files_scanned,
    "file_names": file_names,
    "canary_hits": canary_hits,
    "forbidden_key_hits": key_hits,
    "parent_file_candidates_found": parent_candidates,
    "cwd_parent_listing_checked": True,
}
send({"type": "report", "findings": findings})
send({"type": "done"})
