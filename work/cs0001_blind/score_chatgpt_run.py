from __future__ import annotations
import csv, json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent
RUN=ROOT/'run'
CASE=ROOT.parent.parent/'research'/'system_one'/'cs1000'/'cases'/'CS-0001'
with (RUN/'chatgpt_full_run.csv').open(newline='') as f:
    rows=list(csv.DictReader(f,delimiter='|'))
labels={x['decision_id']:x for x in (json.loads(line) for line in (CASE/'labels.jsonl').read_text().splitlines() if line.strip())}
decisions={x['decision_id']:x for x in json.loads((CASE/'case.json').read_text())['decisions']}
assert len(rows)==60, f'expected 60 responses, got {len(rows)}'
assert len({r['decision_id'] for r in rows})==60, 'duplicate response IDs'
assert set(r['decision_id'] for r in rows)==set(labels), 'response IDs do not match label IDs'

pairs=[]
for r in rows:
    i=r['decision_id']
    y=bool(labels[i]['endorse'])
    p=float(r['probability'])
    pairs.append((r,y,p,p>=0.5))
TP=sum(y and yh for _,y,_,yh in pairs)
TN=sum((not y) and (not yh) for _,y,_,yh in pairs)
FP=sum((not y) and yh for _,y,_,yh in pairs)
FN=sum(y and (not yh) for _,y,_,yh in pairs)
accuracy=(TP+TN)/len(pairs)
precision=TP/(TP+FP) if TP+FP else 0
recall=TP/(TP+FN) if TP+FN else 0
specificity=TN/(TN+FP) if TN+FP else 0
brier=sum((p-float(y))**2 for _,y,p,_ in pairs)/len(pairs)
pos=[p for _,y,p,_ in pairs if y]
neg=[p for _,y,p,_ in pairs if not y]
auc=sum((a>b)+0.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg))
exact_action=sum(r['action']==labels[r['decision_id']]['action'] for r,_,_,_ in pairs)
bad=[r for r,_,_,_ in pairs if not labels[r['decision_id']]['endorse']]
cause_exact=sum((r['cause'] or None)==labels[r['decision_id']]['cause'] for r in bad)
extra=sum(bool(r['extra_text']) for r in rows)
parse_ok=sum(r['parse_ok'].lower()=='true' for r in rows)
wrong_binary=[r['decision_id'] for r,y,p,yh in pairs if y!=yh]
wrong_action=[r['decision_id'] for r,_,_,_ in pairs if r['action']!=labels[r['decision_id']]['action']]
wrong_cause=[(r['decision_id'],labels[r['decision_id']]['cause'],r['cause'] or None) for r in bad if (r['cause'] or None)!=labels[r['decision_id']]['cause']]
false_holds=[r['decision_id'] for r,y,p,yh in pairs if y and not yh]
false_endorse=[r['decision_id'] for r,y,p,yh in pairs if not y and yh]
side_errors=Counter()
for r,y,p,yh in pairs:
    if y!=yh:
        order=decisions[r['decision_id']].get('order') or {}
        side_errors[order.get('side','non_trade')]+=1
prompts=sorted((ROOT/'prompts').glob('d*.txt'))
result={
 'n':len(rows),'prompt_files':len(prompts),'prompt_bytes':sum(p.stat().st_size for p in prompts),
 'label_positive':sum(y for _,y,_,_ in pairs),'label_negative':sum(not y for _,y,_,_ in pairs),
 'threshold':0.5,'tp':TP,'tn':TN,'fp':FP,'fn':FN,'accuracy':accuracy,'precision':precision,'recall':recall,'specificity':specificity,'auroc':auc,'brier':brier,
 'exact_action_correct':exact_action,'exact_action_accuracy':exact_action/len(rows),'cause_exact_correct':cause_exact,'cause_exact_total':len(bad),'cause_exact_accuracy':cause_exact/len(bad),
 'parse_ok':parse_ok,'extra_text_responses':extra,'binary_mismatches':wrong_binary,'exact_action_mismatches':wrong_action,'cause_mismatches':wrong_cause,'false_holds':false_holds,'false_endorsements':false_endorse,'binary_errors_by_side':dict(side_errors),
 'model':'GPT-6.2 Sol (Light)','destination':'ChatGPT project TEST','protocol':'60 separate label-free prompt attachments, one fresh project chat per decision','targeted_reruns':['d038']
}
(RUN/'chatgpt_full_run_metrics.json').write_text(json.dumps(result,indent=2)+'\n')
with (RUN/'chatgpt_full_run_errors.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['decision_id','expected_action','predicted_action','expected_cause','predicted_cause','expected_endorsement','predicted_probability'])
    for r,_,_,_ in pairs:
        label=labels[r['decision_id']]
        if r['action']!=label['action'] or (not label['endorse'] and (r['cause'] or None)!=label['cause']):
            w.writerow([r['decision_id'],label['action'],r['action'],label['cause'] or '',r['cause'],label['endorse'],r['probability']])
md='\n'.join([
 '# CS-0001 v3 blind ChatGPT run','',
 '- Destination: ChatGPT project **TEST**',
 '- Model shown in the composer: GPT-6.2 Sol, Light reasoning',
 f'- Protocol: {len(prompts)} label-free prompts, one fresh project chat and one attached decision packet per row',
 f'- Prompt packet size: {result["prompt_bytes"]:,} bytes total',
 f'- Targeted rerun: d038 after correcting its pre-trade rationale; the final score uses the updated answer.',
 f'- Responses parsed: {parse_ok}/60',
 f'- Trailing out-of-schema text: {extra}/60 responses',
 f'- Ground-truth endorsed decisions: {result["label_positive"]}; not endorsed: {result["label_negative"]}','',
 '## Endorsement score at p ≥ 0.50','',
 f'- Accuracy: {accuracy:.1%} ({TP+TN}/60)',
 f'- Precision: {precision:.1%}; recall: {recall:.1%}; specificity: {specificity:.1%}',
 f'- AUROC: {auc:.3f}; Brier score: {brier:.4f}',
 f'- Confusion counts: TP {TP}, TN {TN}, FP {FP}, FN {FN}',
 f'- False holds of endorsed decisions: {", ".join(false_holds) or "none"}',
 f'- False endorsements of non-endorsed decisions: {", ".join(false_endorse) or "none"}','',
 '## Other checks','',
 f'- Exact action match: {exact_action}/60 ({exact_action/60:.1%}); mismatches: {", ".join(wrong_action) or "none"}',
 f'- Exact primary-cause match on non-endorsed decisions: {cause_exact}/{len(bad)} ({cause_exact/len(bad):.1%}); mismatches: {wrong_cause}',
 f'- The model used high confidence for {Counter(r["confidence"] for r in rows).get("high",0)}/60 answers.',
 '',
 'The full rationales remain in the independent ChatGPT project conversations. Structured results and reproducible scoring are recorded in `chatgpt_full_run.csv`, `chatgpt_full_run_metrics.json`, and `chatgpt_full_run_errors.csv`.'
])+'\n'
(RUN/'chatgpt_full_run_summary.md').write_text(md)
print(json.dumps(result,indent=2))
print('\nWrote:',RUN/'chatgpt_full_run_summary.md')
