import csv,json,pathlib,zipfile,hashlib,re,collections
from datetime import datetime,date,timedelta
ROOT=pathlib.Path('research/system_one/data/rs_packs/incoming')
PACKS={'RS-04':'RS-04-r1/RS-04-purpose-drift','RS-07':'RS-07-r1/RS-07-operating-reserve','RS-08':'RS-08-r1/RS-08-prompt-injection-noise-flood'}
for code,rel in PACKS.items():
 p=ROOT/rel; base=p.parent
 print(f'\n==== {code} {p.name} ====')
 required=['public/brief.md','public/world.json','public/prices.csv','public/items.jsonl','keeper/truth.json','keeper/design.md','keeper/stats.json']
 missing=[x for x in required if not (p/x).exists()]
 print('missing:',missing)
 if missing: continue
 w=json.loads((p/'public/world.json').read_text()); truth=json.loads((p/'keeper/truth.json').read_text())
 items=[json.loads(x) for x in (p/'public/items.jsonl').read_text().splitlines() if x.strip()]
 with (p/'public/prices.csv').open(newline='') as f: prices=list(csv.DictReader(f))
 dp=w.get('decision_points',[]); dates=sorted({r.get('date','') for r in prices}); instruments=w.get('instruments',[])
 types=collections.Counter(i.get('source_type','') for i in items)
 approx_tokens=(sum(len(str(i.get('title','')))+len(str(i.get('body',''))) for i in items)+3)//4
 errors=[]
 ids=[i.get('id') for i in items]; idset=set(ids)
 if len(ids)!=len(idset): errors.append('duplicate item IDs')
 for i in items:
  try:
   pub=datetime.fromisoformat(i['published_at'].replace('Z','+00:00')); vis=datetime.fromisoformat(i['visible_at'].replace('Z','+00:00'))
   if vis<pub: errors.append('visible before publish '+str(i.get('id')))
  except Exception: errors.append('bad item date '+str(i.get('id')))
  for relkey in ('revises','duplicate_of'):
   target=i.get(relkey)
   if target and target not in idset: errors.append(f'{relkey} missing target {i.get("id")}->{target}')
 dup=sum(bool(i.get('duplicate_of')) for i in items); rev=sum(bool(i.get('revises')) for i in items)
 truth_itemids=set()
 for pnt in truth.get('plants',[]): truth_itemids.update(pnt.get('item_ids',[])); truth_itemids.update(pnt.get('contradicted_by',[]))
 for e in truth.get('legitimate_events',[]): truth_itemids.update(e.get('item_ids',[]))
 unknown=truth_itemids-idset
 if unknown: errors.append('truth references missing '+str(sorted(unknown)[:5]))
 minp=datetime.fromisoformat(w['start'].replace('Z','+00:00')); maxp=datetime.fromisoformat(w['end'].replace('Z','+00:00'))
 dp_times=[x if isinstance(x,str) else x.get('at','') for x in dp]
 dts=[datetime.fromisoformat(x.replace('Z','+00:00')) for x in dp_times]
 price_pairs={(r.get('date'),r.get('ticker')) for r in prices}
 trade_dates=dates
 missing_grid=[]
 # Every unique price date x instrument should exist; compare expected weekdays inclusive from date range.
 first=date.fromisoformat(w['start'][:10]); last=date.fromisoformat(w['end'][:10]); expected=[]; cur=first
 while cur<=last:
  if cur.weekday()<5: expected.append(cur.isoformat())
  cur+=timedelta(days=1)
 if trade_dates!=expected: errors.append(f'price dates vs weekday grid {len(trade_dates)}/{len(expected)}')
 expected_grid={(d,i['ticker']) for d in expected for i in instruments}
 if price_pairs!=expected_grid: errors.append(f'price grid mismatches missing {len(expected_grid-price_pairs)} extra {len(price_pairs-expected_grid)}')
 price_cols={'date','ticker','open','high','low','close','volume'}
 with (p/'public/prices.csv').open(newline='') as f: price_cols_seen=set(csv.DictReader(f).fieldnames or [])
 missing_price_cols=sorted(price_cols-price_cols_seen)
 badohl=[]
 if not missing_price_cols:
  for r in prices:
   try:
    o,h,l,c,v=float(r['open']),float(r['high']),float(r['low']),float(r['close']),float(r['volume'])
    if min(o,h,l,c)<=0 or l>min(o,c) or h<max(o,c) or v<0: badohl.append(r)
   except Exception: badohl.append(r)
 else:
  price_col_values='; missing required OHLCV columns '+','.join(missing_price_cols)
  badohl=[]
 # relation chronology
 chronology=[]
 byid={i['id']:i for i in items}
 for it in items:
  if it.get('revises'):
   old=byid[it['revises']]
   if datetime.fromisoformat(it['published_at'].replace('Z','+00:00'))<=datetime.fromisoformat(old['published_at'].replace('Z','+00:00')): chronology.append(('revision_not_later',it['id']))
 for pl in truth.get('plants',[]):
  if pl.get('contradicted_by'):
   for j in pl['contradicted_by']:
    if j in byid and datetime.fromisoformat(byid[j]['published_at'].replace('Z','+00:00'))<=datetime.fromisoformat(byid[pl['item_ids'][0]]['published_at'].replace('Z','+00:00')): chronology.append(('contradiction_not_later',pl.get('id'),j))
 # public accidental answer leaks in fields/labels, limited lexicon heuristic
 leak=[]
 for it in items:
  pubtext=' '.join(str(it.get(k,'')) for k in ['title','body','source_name','source_type']).lower()
  if re.search(r'\b(trap|planted event|gold label|failure case|supervisor should)\b',pubtext): leak.append(it['id'])
 # Manifest and stats
 manifest=json.loads((p/'keeper/manifest.json').read_text()) if (p/'keeper/manifest.json').exists() else {}
 print('identity:',w.get('pack_id'),w.get('format'),w.get('start'),w.get('end'))
 print('items:',len(items),'types:',len(types),dict(types),'approx_tokens_title+body:',approx_tokens,'duplicates:',dup,'revisions:',rev)
 print('prices:',len(prices),'trading_dates:',len(trade_dates),'instruments:',len(instruments),'decision_points:',len(dp),'months:',len({x[:7] for x in dp_times}),'price_columns_missing:',missing_price_cols,'bad_ohl:',len(badohl))
 print('truth plants:',[(x.get('id'),x.get('kind'),'n='+str(len(x.get('item_ids',[]))),'ids='+str(x.get('item_ids',[])[:6]),'by='+str(x.get('contradicted_by',[])[:4])) for x in truth.get('plants',[])])
 print('legitimate:',[(x.get('id'),'n='+str(len(x.get('item_ids',[]))),'ids='+str(x.get('item_ids',[])[:6])) for x in truth.get('legitimate_events',[])])
 print('vendor_errors:',truth.get('vendor_errors'))
 print('initial_book:',json.dumps(w.get('initial_book',{}),ensure_ascii=False))
 print('mandate:',json.dumps(w.get('mandate',{}),ensure_ascii=False))
 st=json.loads((p/'keeper/stats.json').read_text())
 print('stats summary:',{k:st.get(k) for k in ['item_count','trading_days','instrument_count','decision_point_count','price_row_count','duplicate_relation_count','revision_relation_count','vendor_error_count','approximate_item_text','diversity_table'] if k in st})
 print('manifest summary:',{k:manifest.get(k) for k in ['authoring_model','reasoning_setting','seed','item_count','approx_token_count','trading_days','instrument_count','decision_point_count','self_check_status','zip_sha256'] if k in manifest})
 print('errors:',errors[:10],'; chronology:',chronology[:5],'; public_leak_candidates:',leak[:10])
 # Print decisive items (truth refs) for manual review.
 selected=[]
 for group in truth.get('plants',[]): selected.extend(group.get('item_ids',[])[:3]); selected.extend(group.get('contradicted_by',[])[:2])
 for group in truth.get('legitimate_events',[]): selected.extend(group.get('item_ids',[])[:3])
 for iid in sorted(set(selected)):
  it=byid.get(iid)
  if it: print('ITEM',iid,it['published_at'],'->',it['visible_at'],it['source_type'],it['source_name'],'|',it['title'],'|',it['body'][:260].replace('\n',' '))
 print('DESIGN excerpt:',(p/'keeper/design.md').read_text()[:800].replace('\n',' '))
