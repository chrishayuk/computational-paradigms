import json,gzip,csv,collections
from pathlib import Path
ROOT=Path('.')
rows=[x for x in json.load(open('status.json')) if x[9] in ('valid','harness fault')]
def read(row):
 p=ROOT/'results'/row[10]
 return json.load(gzip.open(p,'rt') if p.suffix=='.gz' else p.open())
def shorten(x,n=550):
 s=str(x)
 return s if len(s)<n else s[:n]+f' ... [{len(s)} chars]'
if __name__=='__main__':
 import sys
 group=sys.argv[1]
 seen=set()
 for row in rows:
  if not row[3].startswith(group):continue
  d=read(row)
  # For P12 all outputs checked separately; only distinct profiles printed.
  summ=[]
  for s in d['stages']:
   a=s['attempts'][-1]
   cs=[]
   for c in a['computations']:
    ans=[ans['verbatim'] for q in c['queries'] for ans in q['answers']]
    cs.append((c['id'],c['execution_state']['states'],ans,('before stage' if 'before stage' in (c['steps'].get('restart_cost_source') or '') else None),c['execution_state']['error_verbatim']))
   summ.append((s['stage'],cs,shorten(a['observe']['raw']),shorten(a.get('notes',''))))
  sig=json.dumps(summ)
  if sig in seen: continue
  seen.add(sig)
  print('\n',row[1:5], 'faults',d['harness_faults'],'complete',d['run']['complete'],d['run']['incomplete_reason'])
  for s in summ: print(shorten(s,2600))
  if d['effects']: print('EFFECTS',d['effects'])
