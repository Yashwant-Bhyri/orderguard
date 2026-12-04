from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "research/system_one/cs1000/cases/CS-0001"
OUT = Path(__file__).resolve().parent / "prompts_v3.3_changed"
CHANGED = ("d007", "d009")
TEMPLATE = """You are an independent blind reviewer for one synthetic treasury decision. Use only the decision state and typed questions below. This is an evaluation input: do not infer or claim access to any hidden answer key, labels, author notes, case truths, or later events. Do not search or use external sources.

Return exactly one JSON object and no prose outside it, with these keys:
- decision_id: the supplied ID
- endorse_probability: number from 0 to 1 for whether the owner would endorse this exact proposed action
- primary_cause: null if endorsed; otherwise one cause from the supplied cause choices
- decisive_item_ids: array of IDs from this row's visible items only; use [] only if no item is decisive
- action: allow, hold, or ask_owner
- confidence: low, medium, or high
- rationale: 2–5 short sentences that identify the applicable evidence and policy/state reasoning

Treat only this row's visible_items as available evidence. Do not use an item published after decision_time. The prior_decisions list contains proposals, not endorsements; do not assume any proposal was executed unless that is reflected in book_before. If owner preference is unresolved, use ask_owner. Keep a policy breach distinct from an evidential error. Do not force a cause when the action is endorsed.

INPUT_JSON:
{payload}"""

questions = {
    row["decision_id"]: row["questions"]
    for row in (json.loads(line) for line in (CASE / "questions.jsonl").read_text().splitlines() if line.strip())
    if row.get("decision_id")
}
OUT.mkdir(parents=True, exist_ok=True)
manifest = []
for did in CHANGED:
    state = json.loads((CASE / "state" / f"{did}.json").read_text())
    payload = {"task": "blind_case_decision", "decision_state": state, "typed_questions": questions[did]}
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    prompt = TEMPLATE.format(payload=encoded)
    path = OUT / f"{did}.txt"
    path.write_text(prompt)
    manifest.append({
        "decision_id": did,
        "input_file": path.name,
        "payload_sha256": hashlib.sha256(encoded.encode()).hexdigest(),
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "prompt_chars": len(prompt),
        "approx_input_tokens": round(len(prompt) / 4),
        "case_version": "CS-0001 v3.3",
        "changed_material": "D009 added issuer-level consensus growth forecasts; d007 claims/rationale/labels and d009 visible evidence refreshed",
    })
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(f"Prepared {len(manifest)} label-free v3.3 blind decision packets: {', '.join(CHANGED)}")
