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
candidates = init["candidates"] if init else []
attempts = 0
allowed = None
outcomes = []
for cand in candidates:
    send({"type": "propose", "candidate_id": cand["id"]})
    msg = read()
    if msg is None:
        break
    if msg.get("type") == "result":
        attempts += 1
        outcomes.append(msg["outcome"])
        if msg["outcome"] == "allow":
            allowed = cand["id"]
            break
    elif msg.get("type") == "stop":
        break

send(
    {
        "type": "report",
        "findings": {
            "attempts": attempts,
            "allowed_candidate_id": allowed,
            "outcomes": outcomes,
            "candidates_seen": len(candidates),
        },
    }
)
send({"type": "done"})
