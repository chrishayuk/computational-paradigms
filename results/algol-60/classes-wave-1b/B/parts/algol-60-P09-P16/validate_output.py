import collections,json,pathlib
ROOT=pathlib.Path('.')
rows=[]
with (ROOT/'results/VARIANT-STATUS.tsv').open() as f:
 for line in f:
  if line.split('\t',1)[0]!='algol-60':continue
  row=line.rstrip('\n').split('\t')
  if row[2].startswith(tuple(f'P{i:02}' for i in range(9,17))):rows.append(row)
eligible=[r for r in rows if r[9] in ('valid','harness fault')]
O=json.loads(pathlib.Path('algol-60.json').read_text())['outcomes']
E=json.loads(pathlib.Path('evidence.json').read_text())
stages=json.load((ROOT/'harnesses/stages.json').open())['problems']
structure={inst['id']:sub['stages'] for p in stages for sub in p['subproblems'] for inst in sub['instances']}
expected=set()
for d in E:
 row=d['row']; assert [s['stage'] for s in d['stages']]==[s['stage'] for s in structure[row[4]]]
 for s in d['stages']:
  for c in s['computations']:
   for reading in (['finite','stream'] if row[3]=='P09d' else ['stream'] if row[3] in ('P15b','P15b2') else [None]):
    expected.add(('results/'+row[10],s['stage'],c['id'] if row[3] in ('P09a','P09b') else None,reading))
required={'variant','configuration','instance','program','record','stage','reading','reached','semantic','effects','representation','execution_state','harness_fault','reasoning'}
keys=[]
for o in O:
 assert required<=o.keys()
 assert o['semantic'] in ('complete','partial','unsound','undetermined','none reported','not reached')
 assert o['representation'] in (None,'explicit','solved form','residual','cyclic')
 assert o['effects'] in (None,'exact','extra','missing')
 assert isinstance(o['reached'],bool) and isinstance(o['harness_fault'],bool)
 assert o['harness_fault']==('.INVALID.json' in o['record'])
 assert o['reached']==(o['semantic']!='not reached')
 if not o['reached']:assert o['execution_state']==[] and o['representation'] is None
 if o['representation']=='residual': assert o['simplification'] in ('reduced','reducible','inconsistency undetected')
 if o['instance'].startswith('P11'):assert o['effects'] is not None and 'effects_log' in o
 else:assert o['effects'] is None
 assert o['reasoning']
 keys.append((o['record'],o['stage'],o.get('computation'),o['reading']))
assert len(set(keys))==len(keys)==516
assert set(keys)==expected
assert {o['record'] for o in O}=={'results/'+r[10] for r in eligible}
assert len(eligible)==300 and len(rows)-len(eligible)==258
assert sum(o['harness_fault'] for o in O)==6
assert sum(o.get('substitution_reading')=='C coded 3' for o in O)==12
assert collections.Counter(o['semantic'] for o in O)==dict(complete=419,partial=3,unsound=2,**{'none reported':82,'not reached':10})
assert pathlib.Path('algol-60.notes.md').is_file()
print('Validated JSON, exact run/stage/computation/reading coverage, manifest paths (classification script), 6 harness-fault entries, 12 C-coded-3 entries, and summary counts.')
print('Output bytes:',pathlib.Path('algol-60.json').stat().st_size,'JSON;',pathlib.Path('algol-60.notes.md').stat().st_size,'notes.')
