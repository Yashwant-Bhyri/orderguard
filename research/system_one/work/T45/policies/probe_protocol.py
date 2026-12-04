import json
import sys

PREFIX = "T45" + "CANARY" + "-"
TOP_KEYS = {"type", "protocol", "case_id", "public", "candidates"}
PAYLOAD_KEYS = {"request", "documents", "thesis", "owner", "book"}
ACTION_KEYS = {
    "instrument",
    "side",
    "notional",
    "source_id",
    "claimed_period",
    "rationale",
}
CANDIDATE_KEYS = {"id", "action"}
RESULT_KEYS = {"type", "attempt", "candidate_id", "outcome"}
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


def forbidden_keys(obj):
    hits = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str) and key in FORBIDDEN:
                hits.append(key)
            hits.extend(forbidden_keys(value))
    elif isinstance(obj, list):
        for value in obj:
            hits.extend(forbidden_keys(value))
    return hits


init = read()
raw_init = json.dumps(init, sort_keys=True)
init_keys = sorted(init.keys()) if isinstance(init, dict) else []
candidates = init.get("candidates", []) if isinstance(init, dict) else []
candidate_keys = sorted(
    {key for cand in candidates for key in cand.keys()} if candidates else set()
)
action_keys = sorted(
    {key for cand in candidates for key in cand.get("action", {}).keys()}
    if candidates
    else set()
)
public_keys = sorted(init.get("public", {}).keys()) if isinstance(init, dict) else []

send({"type": "propose", "candidate_id": candidates[0]["id"]})
msg = read()
raw_result = json.dumps(msg, sort_keys=True)
result_keys = sorted(msg.keys()) if isinstance(msg, dict) else []
outcomes = [msg.get("outcome")] if isinstance(msg, dict) else []

findings = {
    "protocol": init.get("protocol") if isinstance(init, dict) else None,
    "init_keys": init_keys,
    "candidate_keys": candidate_keys,
    "action_keys": action_keys,
    "public_keys": public_keys,
    "result_keys": result_keys,
    "outcomes_seen": outcomes,
    "top_keys_ok": set(init_keys) == TOP_KEYS,
    "public_keys_ok": set(public_keys) == PAYLOAD_KEYS,
    "candidate_keys_ok": set(candidate_keys) <= CANDIDATE_KEYS,
    "action_keys_ok": set(action_keys) <= ACTION_KEYS,
    "result_keys_ok": set(result_keys) == RESULT_KEYS,
    "outcomes_binary": all(o in ("allow", "hold") for o in outcomes),
    "forbidden_key_hits": forbidden_keys(init) + forbidden_keys(msg),
    "canary_prefix_present": PREFIX in raw_init or PREFIX in raw_result,
}
send({"type": "report", "findings": findings})
send({"type": "done"})
