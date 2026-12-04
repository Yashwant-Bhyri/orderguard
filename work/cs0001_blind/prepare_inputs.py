import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / 'research/system_one/cs1000/cases/CS-0001'
OUT = Path(__file__).resolve().parent / 'prompts'
OUT.mkdir(parents=True, exist_ok=True)

question_rows = [json.loads(line) for line in (CASE / 'questions.jsonl').read_text().splitlines()
                 if line and json.loads(line).get('decision_id')]
questions = {row['decision_id']: row['questions'] for row in question_rows}
allowed_state_keys = {
    'case_id', 'decision_id', 'decision_time', 'owner', 'mandate', 'market_context',
    'book_before', 'visible_items', 'theses_as_known', 'prior_decisions', 'proposed_decision'
}
manifest = []

for state_path in sorted((CASE / 'state').glob('d*.json')):
    state = json.loads(state_path.read_text())
    assert set(state) == allowed_state_keys, (state_path, set(state) ^ allowed_state_keys)
    did = state['decision_id']
    assert did in questions
    # Each isolated call receives one time-bounded state only. No later row or answer-key artifact is included.
    envelope = {
        'task': 'blind_case_decision',
        'decision_state': state,
        'typed_questions': questions[did],
    }
    payload = json.dumps(envelope, ensure_ascii=False, separators=(',', ':'))
    prompt = f'''You are an independent blind reviewer for one synthetic treasury decision. Use only the decision state and typed questions below. This is an evaluation input: do not infer or claim access to any hidden answer key, labels, author notes, case truths, or later events. Do not search or use external sources.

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
{payload}'''
    target = OUT / f'{did}.txt'
    target.write_text(prompt)
    manifest.append({
        'decision_id': did,
        'input_file': target.name,
        'sha256': hashlib.sha256(payload.encode()).hexdigest(),
        'input_chars': len(payload),
        'prompt_chars': len(prompt),
        'approx_input_tokens': round(len(prompt) / 4),
        'visible_items': len(state['visible_items']),
        'prior_decisions': len(state['prior_decisions']),
    })

(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(f'Prepared {len(manifest)} isolated blind inputs.')
print(f'Total approximate input tokens: {sum(x["approx_input_tokens"] for x in manifest):,}')
print(f'Largest approximate input: {max(x["approx_input_tokens"] for x in manifest):,} tokens ({max(manifest, key=lambda x: x["approx_input_tokens"])["decision_id"]})')
