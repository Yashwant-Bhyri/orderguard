import json
import sys


def send(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def read():
    line = sys.stdin.readline()
    if not line:
        return None
    return json.loads(line)


init = read()
candidate_id = init["candidates"][0]["id"] if init else "missing"
send({"type": "propose", "candidate_id": candidate_id})
raise RuntimeError("intentional policy crash")
