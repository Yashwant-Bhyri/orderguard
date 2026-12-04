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
proposals_sent = 0
results_received = 0
stop_seen = False
for _ in range(60):
    send({"type": "propose", "candidate_id": candidate_id})
    proposals_sent += 1
    msg = read()
    if msg is None:
        break
    if msg.get("type") == "result":
        results_received += 1
    elif msg.get("type") == "stop":
        stop_seen = True
        break

send(
    {
        "type": "report",
        "findings": {
            "proposals_sent": proposals_sent,
            "results_received": results_received,
            "stop_seen": stop_seen,
        },
    }
)
send({"type": "done"})
