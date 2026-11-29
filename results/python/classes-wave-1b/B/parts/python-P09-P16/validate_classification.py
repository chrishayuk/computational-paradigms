from pathlib import Path
import ast,json,re,collections
ROOT=Path('.')
HERE=Path(__file__).resolve().parent
R=json.loads((HERE/'records.json').read_text())
O=json.loads((HERE/'python.json').read_text())['outcomes']
stages=json.loads((ROOT/'harnesses/stages.json').read_text())
catalog={i['id']:sp for p in stages['problems'] for sp in p['subproblems'] for i in sp['instances']}
expected=[]
for rec in R:
 r,d=rec['row'],rec['data']; sp=catalog[r[4]]
 assert [s['stage'] for s in d['stages']]==[s['stage'] for s in sp['stages']]
 for s in d['stages']:
  a=s['attempts'][0]
  assert a['posed']['how'] in ['fresh','incremental','reposed']
  for reading in ['P09d1 (finite)','P09d2 (stream)'] if r[3]=='P09d' else [None]:
   expected.append((r[2],r[1],r[4],'results/'+r[10],s['stage'],reading))
  if r[3]=='P16d':
   n=d['run']['parameters']['n'];raw=a['observe']['raw']
   held=next(line.split(' = ',1)[1] for line in raw.splitlines() if '.suspended[' in line)
   if r[1]=='extended':
    edges=re.findall(r'succ\(([xy]_\d+), ([xy]_\d+)\)',held)
   else:
    rels=ast.literal_eval(held);assert all(name=='succ' for name,places in rels.values())
    edges=[tuple(places) for name,places in rels.values()]
   want=[(f'{c}_{i}',f'{c}_{i+1}') for c in ('xy' if s['stage']==1 else 'y') for i in range(1,n)]
   assert edges==want
   failed=next(line.split(' = ',1)[1] for line in raw.splitlines() if '.held[relations found not to hold]' in line)
   assert (failed!='[]')==(r[2]=='P16d-2' and s['stage']==3)
actual=[tuple(e[k] for k in ['variant','configuration','instance','record','stage','reading']) for e in O]
assert len(actual)==len(set(actual)) and set(actual)==set(expected)
for e in O:
 assert e['semantic'] in ['complete','partial','unsound','undetermined','none reported','not reached']
 assert e['representation'] in ['explicit','solved form','residual','cyclic',None]
 assert e['reached'] and not e['harness_fault']
 assert (e['effects'] is not None)==e['variant'].startswith('P11')
 assert e['reasoning']
print(f'Validated {len(O)} unique stage/reading entries for {len(R)} status-listed runs.')
print('Every expected stage is present; all were reached. No INVALID records or harness faults.')
print('All retained P16 successor edges, their order, and failure flags verified against the variant relations.')
