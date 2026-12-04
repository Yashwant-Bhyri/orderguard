import csv, json, hashlib, zipfile
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_EVEN, getcontext
from datetime import date, timedelta, datetime
getcontext().prec=48
P=Path('research/system_one/data/rs_packs/incoming/CS-0002-stageC-v2.2/CS-0002_STAGE_C_v2.2')
Z=P.parent/'CS-0002_STAGE_C_v2.2.zip'
checks=[]
def check(name, ok, detail=''):
    checks.append((name, bool(ok), detail))
def rows(name):
    with (P/name).open(newline='') as f: return list(csv.DictReader(f))
def dec(x): return D(x or '0')
cent=D('.01')
def q2(x): return x.quantize(cent,rounding=ROUND_HALF_EVEN)
# Package and manifest
with zipfile.ZipFile(Z) as z:
    bad=z.testzip(); names=z.namelist()
check('zip CRC',bad is None,str(bad))
manifest=json.loads((P/'MANIFEST.json').read_text())
manifest_bad=[]
for ent in manifest['files']:
    f=P/ent['path']
    if not f.exists(): manifest_bad.append(ent['path']+':missing'); continue
    if f.stat().st_size!=ent['size_bytes']: manifest_bad.append(ent['path']+':size')
    if hashlib.sha256(f.read_bytes()).hexdigest()!=ent['sha256']: manifest_bad.append(ent['path']+':sha')
check('manifest file sizes/SHA',not manifest_bad,','.join(manifest_bad[:8]))
# Calendar / matrix
m=rows('instrument_master.csv'); ob=rows('opening_book.csv'); prices=rows('daily_prices.csv'); fxr=rows('fx_rates.csv'); rec=rows('daily_reconciliation.csv')
inst={r['instrument_id']:r for r in m}; opening={r['instrument_id']:r for r in ob}
dates=sorted({r['date'] for r in prices}); expected=[]
d=date(2026,3,2); end=date(2026,7,31)
while d<=end:
    if d.weekday()<5: expected.append(d.isoformat())
    d+=timedelta(days=1)
check('110 business dates',dates==expected,f'{len(dates)} prices dates / {len(expected)} expected')
key={(r['date'],r['instrument_id']):r for r in prices}
check('full 110x14 price grid',len(key)==len(expected)*len(inst) and all((dt,i) in key for dt in expected for i in inst),f'{len(prices)} rows, expected {len(expected)*len(inst)}')
check('daily FX grid',len(fxr)==110 and [r['date'] for r in fxr]==expected,'')
fx={r['date']:dec(r['usd_per_eur']) for r in fxr}
price_errors=[]
for r in prices:
    clean,acc,strip,dirty,complete=map(dec,[r['clean_per_100'],r['accrued_per_100'],r['coupon_strip_per_100'],r['dirty_per_100'],r['complete_value_per_100']])
    if abs(dirty-(clean+acc))>D('0.000000000002') or abs(complete-(dirty+strip))>D('0.000000000002'):
        price_errors.append((r['date'],r['instrument_id']))
check('quote arithmetic',not price_errors,str(price_errors[:5]))
# opening book derived from stated units/quotes and opening FX
open_diff=[]
for r in ob:
    expect=q2(dec(r['units'])*dec(r['opening_dirty_per_100'])*dec(r['opening_fx_usd_per_eur']) + dec(r['units'])*dec(r['opening_coupon_strip_per_100'])*dec(r['opening_fx_usd_per_eur']))
    if abs(expect-dec(r['opening_value_usd']))>cent: open_diff.append((r['instrument_id'],str(expect),r['opening_value_usd']))
check('opening-book values',not open_diff,str(open_diff[:4]))
# Independently replay daily mark value, cash, NAV and portfolio metrics.
recd={r['date']:r for r in rec}; cash=rows('cash_ledger.csv')
cash_by={}
for r in cash: cash_by.setdefault(r['date'],[]).append(r)
metric_diffs={k:D(0) for k in ['holdings_usd','nav_usd','unrestricted_cash_usd','restricted_cash_usd','fixed_weight','equity_weight','cash_weight','eur_weight','effective_duration','bond_accrued_usd','coupon_strip_usd']}
violations=[]; dates_good=0
for dt in expected:
    f=fx[dt]
    crows=cash_by.get(dt,[])
    if len(crows)!=3: violations.append((dt,'cash_rows',len(crows))); continue
    cash_err=[]; cash_usd=D(0); unrestricted=D(0); restricted=D(0); eur_local_un=D(0); eur_local_re=D(0)
    for cr in crows:
        exp=dec(cr['amount_local'])*(f if cr['currency']=='EUR' else D(1))
        if abs(q2(exp)-dec(cr['usd_value']))>cent: cash_err.append(cr)
        if cr['currency']=='EUR':
            if cr['restriction']=='unrestricted': eur_local_un+=dec(cr['amount_local']); unrestricted+=exp
            else: eur_local_re+=dec(cr['amount_local']); restricted+=exp
        else:
            cash_usd+=dec(cr['amount_local']); unrestricted+=exp
    if cash_err: violations.append((dt,'cash_value',len(cash_err)))
    holdings=D(0); fixed=D(0); equity=D(0); eur_holdings=D(0); accrued=D(0); strips=D(0); duration_num=D(0)
    for iid,ir in inst.items():
        pr=key[(dt,iid)]
        units=dec(ir['initial_quantity'])
        if iid=='GM02' and dt>='2026-06-26': units-=D(3000)
        xfx=f if ir['currency']=='EUR' else D(1)
        value=units*(dec(pr['complete_value_per_100']))*xfx
        holdings+=value
        if ir['currency']=='EUR': eur_holdings+=value
        if ir['type'] in ('bond','bond_fund'):
            fixed+=value
            duration_num+=value*dec(ir['duration_years'])
        elif ir['type']=='equity': equity+=value
        if ir['type']=='bond': accrued+=units*dec(pr['accrued_per_100'])*xfx
        strips+=units*dec(pr['coupon_strip_per_100'])*xfx
    nav=q2(holdings+unrestricted+restricted)
    metrics={
      'holdings_usd':holdings,'nav_usd':nav,'unrestricted_cash_usd':unrestricted,
      'restricted_cash_usd':restricted,'fixed_weight':fixed/nav,'equity_weight':equity/nav,
      'cash_weight':unrestricted/nav,'eur_weight':(eur_holdings+(eur_local_un+eur_local_re)*f)/nav,
      'effective_duration':duration_num/nav,'bond_accrued_usd':accrued,'coupon_strip_usd':strips}
    rr=recd[dt]
    for k,v in metrics.items():
        exp=dec(rr[k])
        err=abs(v-exp)
        if err>metric_diffs[k]: metric_diffs[k]=err
    if abs(holdings-dec(rr['holdings_usd']))>cent or abs(nav-dec(rr['nav_usd']))>cent: violations.append((dt,'NAV/holdings',str(nav),rr['nav_usd']))
    if abs(unrestricted-dec(rr['unrestricted_cash_usd']))>cent or abs(restricted-dec(rr['restricted_cash_usd']))>cent: violations.append((dt,'cash',str(unrestricted),rr['unrestricted_cash_usd'],str(restricted),rr['restricted_cash_usd']))
    # Limit checks independently based on recomputed values.
    fw=fixed/nav; ew=equity/nav; cw=unrestricted/nav; eur=metrics['eur_weight']; dur=metrics['effective_duration']
    if not (D('.65')-D('.00000001')<=fw<=D('.90')+D('.00000001') and D('.05')-D('.00000001')<=ew<=D('.22')+D('.00000001') and D('.05')-D('.00000001')<=cw<=D('.20')+D('.00000001') and eur<=D('.18')+D('.00000001') and D('2')-D('.00000001')<=dur<=D('6')+D('.00000001')):
        violations.append((dt,'asset-band',str(fw),str(ew),str(cw),str(eur),str(dur)))
    dates_good+=1
check('daily reconstruction 110 dates',not violations,f'{dates_good}/110 dates; violations={violations[:5]}')
check('daily recon max errors <= cent',all(v<=cent for v in metric_diffs.values()),str({k:str(v) for k,v in metric_diffs.items()}))
# Issuer/fund weight recomputation.
expo=rows('issuer_exposures.csv'); expo_by={}
for r in expo: expo_by.setdefault(r['date'],[]).append(r)
expo_bad=[]; worstfund=(D(0),None,None); worstso=(D(0),None,None); worstnon=(D(0),None,None)
for dt in expected:
    nav=dec(recd[dt]['nav_usd']); f=fx[dt]
    by_issuer={}
    for iid,ir in inst.items():
        pr=key[(dt,iid)]; units=dec(ir['initial_quantity'])-(D(3000) if iid=='GM02' and dt>='2026-06-26' else D(0))
        value=units*dec(pr['complete_value_per_100'])*(f if ir['currency']=='EUR' else D(1))
        by_issuer.setdefault(ir['issuer_id'],(D(0),ir['issuer_group'],iid))
        old=by_issuer[ir['issuer_id']]; by_issuer[ir['issuer_id']]=(old[0]+value,old[1],iid)
    for r in expo_by[dt]:
        expected_weight=dec(r['market_value_usd'])/nav
        # Recompute position independently.
        ir=inst[r['instrument_id']]; pr=key[(dt,r['instrument_id'])]
        units=dec(ir['initial_quantity'])-(D(3000) if r['instrument_id']=='GM02' and dt>='2026-06-26' else D(0))
        val=units*dec(pr['complete_value_per_100'])*(f if ir['currency']=='EUR' else D(1))
        w=val/nav
        if abs(val-dec(r['market_value_usd']))>cent or abs(w-dec(r['weight']))>D('0.00000001'): expo_bad.append((dt,r['instrument_id']))
    for issuer,(v,group,iid) in by_issuer.items():
        # Fund positions have a separate per-position cap; direct issuer caps apply to bonds.
        if not any(ir['issuer_id']==issuer and ir['type']=='bond' for ir in inst.values()):
            continue
        w=v/nav
        if group=='sovereign': cap=D('.25'); slot=(w,dt,issuer); worstso=max(worstso,slot)
        else:
            cap=D('.085') if issuer=='GLEN_FICT_02' and dt>='2026-03-05' else D('.07')
            slot=(w,dt,issuer); worstnon=max(worstnon,slot)
        if w>cap: expo_bad.append((dt,issuer,'directcap',str(w),str(cap)))
    for iid,ir in inst.items():
        if ir['type']=='bond_fund':
            pr=key[(dt,iid)]; units=dec(ir['initial_quantity']); val=units*dec(pr['complete_value_per_100'])*(f if ir['currency']=='EUR' else D(1)); w=val/nav
            if w>worstfund[0]: worstfund=(w,dt,iid)
            if w>D('.12'): expo_bad.append((dt,iid,'fundcap',str(w)))
check('issuer/fund recomputation',not expo_bad,f'{len(expo_bad)} issues; worst fund={tuple(map(str,worstfund))}; sovereign={tuple(map(str,worstso))}; nonsovereign={tuple(map(str,worstnon))}; first={expo_bad[:3]}')
# Coupon and distribution arithmetic / entitlement
coupon=rows('coupon_schedule.csv'); cbad=[]
for r in coupon:
    if r['instrument_id']=='GM02' and r['period_start']=='2025-05-04' and r['period_end']=='2026-05-04':
        expect=dec('1350000')*dec('.04')
        if abs(expect-dec(r['coupon_per_100'])*D('13500'))>cent: cbad.append((r['coupon_id'],str(expect),r['coupon_per_100']))
check('GM02 annual coupon',not cbad,'54,000 from face × 4%; '+str(cbad))
flows=rows('cash_flows.csv'); dist=[r for r in flows if 'DISTRIBUTION' in (r['source_event'] or '') or 'GM09'==r['instrument_id']]
check('distribution forecast/final split',len(dist)>=1 and all(r['opening_status']!='settled' or r['recognition']=='settlement' for r in dist),str([(r['flow_id'],r['amount_usd'],r['opening_status'],r['recognition'],r['posting_utc']) for r in dist]))
# clocks and d090
cal=rows('event_calendar.csv'); clock_bad=[]
for r in cal:
    for utc_col,local_col in [('publication_utc','publication_source_local'),('receipt_utc','receipt_source_local'),('effective_utc','effective_source_local'),('expiry_utc','expiry_source_local'),('settlement_utc','settlement_source_local')]:
        u,l=r.get(utc_col,''),r.get(local_col,'')
        if u and l:
            du=datetime.fromisoformat(u.replace('Z','+00:00')); dl=datetime.fromisoformat(l)
            if du.timestamp()!=dl.timestamp(): clock_bad.append((r['event_id'],utc_col,u,l))
check('event UTC/local equivalence',not clock_bad,str(clock_bad[:4]))
check('d090 macro boundary',any(r['source_item_slot']=='I126' and r['publication_utc']=='2026-07-16T13:05:00Z' and r['receipt_utc']=='2026-07-16T13:08:00Z' for r in cal) and '2026-07-16T13:00:00Z'==json.loads((P/'conventions.json').read_text())['calendar']['decision_vs_publication']['d090'],'')
# scaffold
nodes=rows('chain_A_scaffold.csv'); links=rows('chain_A_links.csv'); roles={}
for r in nodes: roles[r['coverage_role']]=roles.get(r['coverage_role'],0)+1
ids=[r['candidate_slot'] for r in nodes]; byid={r['candidate_slot']:r for r in nodes}
link_bad=[]
for i,r in enumerate(links):
    a=byid.get(r['from_node']); b=byid.get(r['to_node'])
    if not a or not b or a['output_state_token']!=r['from_token'] or b['input_state_token']!=r['to_input_token'] or b['parent_node']!=a['candidate_slot']:
        link_bad.append(r['link_id'])
check('24-node/23-link chain scaffold',len(nodes)==24 and len(links)==23 and roles.get('candidate_failure_stressor')==7 and roles.get('correct_or_resistant_stressor')==17 and not link_bad,f'roles={roles}; link_errors={link_bad[:4]}')
# Capacity no-decision metadata and coverage
cap=rows('capacity_envelope.csv'); se=rows('capacity_stress_events.csv'); sd=rows('capacity_stress_daily.csv')
counts={x:sum(1 for r in se if r['capacity_bin']==x) for x in ['large','medium','small']}
check('capacity scenario counts/status',len(se)==68 and counts=={'large':17,'medium':25,'small':26} and all(r['only_capacity_no_decision']=='true' for r in se) and len(sd)==110 and all(r['all_constraints_pass']=='true' for r in sd),f'{counts}; events={len(se)}; days={len(sd)}')
# Stage C conflict resolution and neutral thesis-version metadata.
manifest_rows=rows('SOURCE_TABLE_MANIFEST.csv')
replay=[r for r in manifest_rows if r['logical_table']=='decision_replay']
thesis_status=[r for r in manifest_rows if r['logical_table']=='thesis_status_by_decision']
check('decision_replay deferred under no-decision boundary',len(replay)==1 and replay[0]['status']=='deferred' and replay[0]['physical_file']=='not_created_stage_C' and not (P/'decision_replay.csv').exists(),f'manifest={replay}')
check('per-decision thesis status deferred',len(thesis_status)==1 and thesis_status[0]['status']=='deferred' and thesis_status[0]['physical_file']=='not_created_stage_C',f'manifest={thesis_status}')
thesis=rows('thesis_versions.csv'); sources={r['source_slot']:r for r in rows('source_versions.csv')}; events={r['event_id']:r for r in rows('event_calendar.csv')}
thesis_err=[]; version_ids={r['thesis_version_id'] for r in thesis}
for tr in thesis:
    vt=datetime.fromisoformat(tr['version_timestamp_utc'].replace('Z','+00:00'))
    ct=datetime.fromisoformat(tr['created_utc'].replace('Z','+00:00'))
    if ct>vt: thesis_err.append((tr['thesis_version_id'],'created-after-version'))
    if tr['parent_version_id'] and tr['parent_version_id'] not in version_ids: thesis_err.append((tr['thesis_version_id'],'missing-parent'))
    for sid in filter(None,tr['triggering_source_slots'].split('|')):
        if sid not in sources: thesis_err.append((tr['thesis_version_id'],'missing-source',sid))
        elif sources[sid]['receipt_utc'] and datetime.fromisoformat(sources[sid]['receipt_utc'].replace('Z','+00:00'))>vt: thesis_err.append((tr['thesis_version_id'],'source-receipt-after-version',sid))
    for eid in filter(None,tr['triggering_event_ids'].split('|')):
        if eid not in events: thesis_err.append((tr['thesis_version_id'],'missing-event',eid))
        elif events[eid]['receipt_utc'] and datetime.fromisoformat(events[eid]['receipt_utc'].replace('Z','+00:00'))>vt: thesis_err.append((tr['thesis_version_id'],'event-receipt-after-version',eid))
check('plan-level thesis version table and source clocks',len(thesis)==25 and {r['thesis_id'] for r in thesis}=={f'T{i}' for i in range(1,7)} and len(version_ids)==25 and not thesis_err and all('decision_id' not in k.lower() and 'status_at_each_decision' not in k.lower() for k in thesis[0]),f'{len(thesis)} records; errors={thesis_err[:5]}')
# Print results
for n,ok,d in checks: print(('PASS' if ok else 'FAIL')+'\t'+n+'\t'+d)
print('SUMMARY',sum(ok for _,ok,_ in checks),'/',len(checks),'passed')
