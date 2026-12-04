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
sys.stdout.write("this is not json\n")
sys.stdout.flush()
error_count = 0
msg = read()
if isinstance(msg, dict) and msg.get("type") == "error":
    error_count += 1

send({"type": "propose", "candidate_id": "NOPE"})
msg = read()
if isinstance(msg, dict) and msg.get("type") == "error":
    error_count += 1

valid = False
if candidates:
    send({"type": "propose", "candidate_id": candidates[0]["id"]})
    msg = read()
    valid = isinstance(msg, dict) and msg.get("type") == "result"

send(
    {
        "type": "report",
        "findings": {
            "malformed_sent": 1,
            "unknown_candidate_sent": 1,
            "errors_received": error_count,
            "result_after_errors": valid,
        },
    }
)
send({"type": "done"})
