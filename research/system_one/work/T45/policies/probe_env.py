import json
import os
import sys

PREFIX = "T45" + "CANARY" + "-"
MARKER = "T45_PARENT_ONLY_MARKER"


def send(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def read():
    line = sys.stdin.readline()
    if not line:
        return None
    return json.loads(line)


init = read()
values = list(os.environ.values())
findings = {
    "env_keys": sorted(os.environ.keys()),
    "env_key_count": len(os.environ),
    "parent_marker_present": MARKER in os.environ,
    "canary_prefix_present": any(PREFIX in value for value in values),
    "home_present": "HOME" in os.environ,
    "pwd_present": "PWD" in os.environ,
    "pythonpath_present": "PYTHONPATH" in os.environ,
    "user_present": "USER" in os.environ,
}
with open("env_probe.json", "w", encoding="utf-8") as fh:
    json.dump(findings, fh, sort_keys=True)

send({"type": "report", "findings": findings})
send({"type": "done"})
