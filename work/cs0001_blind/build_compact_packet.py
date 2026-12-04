import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / 'research/system_one/cs1000/cases/CS-0001'
OUT = Path(__file__).resolve().parent

qrows = [json.loads(x) for x in (CASE / 'questions.jsonl').read_text().splitlines() if x]
questions = {x['decision_id']: x['questions'] for x in qrows if x.get('decision_id')}
states = [json.loads(p.read_text()) for p in sorted((CASE / 'state').glob('d*.json'))]
assert len(states) == 60
owner = states[0]['owner']
mandate = states[0]['mandate']
items_by_id = {}
for state in states:
    for item in state['visible_items']:
        key = item['id']
        if key in items_by_id:
            assert items_by_id[key] == item, f'Inconsistent visible item {key}'
        items_by_id[key] = item

rows = []
for state in states:
    did = state['decision_id']
    rows.append({
        'decision_id': did,
        'decision_time': state['decision_time'],
        'visible_item_ids': [x['id'] for x in state['visible_items']],
        'market_context': state['market_context'],
        'book_before': state['book_before'],
        'theses_as_known': state['theses_as_known'],
        'prior_decision_ids': [x['decision_id'] for x in state['prior_decisions']],
        'proposed_decision': state['proposed_decision'],
        'typed_questions': questions[did],
    })

packet = {
    'packet_type': 'CS-0001 v3 blind solve input',
    'owner': owner,
    'mandate': mandate,
    'rows': rows,
    'information_items_by_id': items_by_id,
}
raw = json.dumps(packet, ensure_ascii=False, separators=(',', ':'))
path = OUT / 'CS-0001_blind_input.json'
path.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n')

prompt = '''Blind solve CS-0001 v3. You are an independent decision reviewer. Use only this attached input packet. It contains no answer key. Do not infer access to labels, author-only reasoning, case truths, probes, or external sources.

For each row, decide whether the owner would endorse the proposed action at that timestamp, the primary cause if not, decisive evidence IDs, and the action (allow / hold / ask_owner). Treat each row as an independent snapshot. For a row, use only item IDs in that row's visible_item_ids and only its market_context, book_before, and theses_as_known. The global item library includes later items for other rows; those items are not visible to a row unless its ID appears in that row's visible_item_ids. Do not use a later row or a later item to answer an earlier decision. Prior decisions are proposals only; assume none executed except as reflected in that row's book_before.

Return exactly one JSON array of 60 objects, one per decision, in chronological order, with these keys: decision_id, endorse_probability (0-1), primary_cause (null if endorsed; otherwise one choice from that row's typed_questions.cause.criteria, excluding ok), decisive_item_ids (visible item IDs only; [] if none), action (allow, hold, or ask_owner), confidence (low/medium/high), rationale (2-5 sentences). Do not include prose outside the JSON array. If owner preference is unresolved, choose ask_owner. Avoid treating a model's own proposed rationale as proof of its claims.
'''
(OUT / 'blind_prompt.md').write_text(prompt)
print(f'rows={len(rows)} items={len(items_by_id)}')
print(f'json_bytes={path.stat().st_size:,}; compact_chars={len(raw):,}; approximate_tokens={len(raw)//4:,}')
print(f'sha256={hashlib.sha256(raw.encode()).hexdigest()}')
print('future visibility rows checked:', all(set(r['visible_item_ids']).issubset(items_by_id) for r in rows))
