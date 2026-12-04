from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "research/system_one/cs1000/cases/CS-0001"
RUN = Path(__file__).resolve().parent / "run"
rows = [json.loads(line) for line in (RUN / "v3.3_changed_responses_high.jsonl").read_text().splitlines() if line.strip()]
labels = {x["decision_id"]: x for x in (json.loads(line) for line in (CASE / "labels.jsonl").read_text().splitlines() if line.strip())}
assert rows and len({r["decision_id"] for r in rows}) == len(rows)
results = []
for row in rows:
    did = row["decision_id"]
    label = labels[did]
    response = row["response"]
    result = {
        "decision_id": did,
        "expected_action": label["action"],
        "predicted_action": response["action"],
        "endorse_probability": response["endorse_probability"],
        "exact_action_match": response["action"] == label["action"],
    }
    results.append(result)
metrics = {
    "case_version": "CS-0001 v3.3 final",
    "destination": "ChatGPT project TEST",
    "reasoning_effort": "High",
    "n_changed_decisions": len(results),
    "exact_action_matches": sum(r["exact_action_match"] for r in results),
    "exact_action_accuracy": sum(r["exact_action_match"] for r in results) / len(results),
    "rows": results,
    "scope_note": "Targeted changed-row reruns only. Do not combine this result with the 60-row v3 Light baseline or the v3.1 High delta.",
}
(RUN / "v3.3_changed_metrics_high.json").write_text(json.dumps(metrics, indent=2) + "\n")
print(json.dumps(metrics, indent=2))
