"""Read-only verification of our output against allowed manifests/records and
independently derived finite answers; executes no benchmark code."""
from pathlib import Path
import csv, json, collections, re, gzip
ROOT=Path('.')
rows=[l.rstrip('\n').split('\t') for l in Path('status.python.tsv').open()]
rs=json.loads(Path('records.slim.json').read_text())
out=json.loads(Path('python.json').read_text())['outcomes']
stages=json.loads((ROOT/'harnesses/stages.json').read_text())
counts={sp['id']:len(sp['stages']) for p in stages['problems'] for sp in p['subproblems']}
manifest={(r['variant'],r['configuration'],r['instance']):r for r in csv.DictReader((ROOT/'variants/wave-1b/substitutions/python/manifest.tsv').open(),delimiter='\t') if r['problem'] in {f'P{i:02}' for i in range(1,9)}}
expected=set()
for r in rows:
 assert r[0]=='python' and r[9] in ('valid','harness fault')
 readings=['finite','rational'] if r[3]=='P01c' else ['closed','open'] if r[3].startswith('P08') else [None]
 for k in range(1,counts[r[3]]+1):
  for reading in readings:expected.add((r[2],r[1],r[4],'results/'+r[10],k,reading))
actual=[(o['variant'],o['configuration'],o['instance'],o['record'],o['stage'],o['reading']) for o in out]
assert len(actual)==len(set(actual))==len(expected)==594
assert set(actual)==expected
assert len(set(o['record'] for o in out))==len(rows)==288
for o in out:
 assert o['program']==manifest[(o['variant'],o['configuration'],o['instance'])]['program']
 assert o['effects'] is None
 assert o['harness_fault']==('.INVALID.json' in o['record'])
 assert o['semantic'] in ('complete','partial','unsound','undetermined','none reported','not reached')
 assert o['representation'] in ('explicit','solved form','residual','cyclic',None)
 assert bool(o['reasoning'])
 assert o['reached']==(o['semantic']!='not reached')
 assert o['reached'] or (o['representation'] is None and o['execution_state']==[])
 assert o['representation'] is not None or o['semantic'] in ('none reported','not reached')

# Direct independent finite answers, transcribed/derived from set/p03.md.
def seq(xs):return '⟨'+','.join(str(x) for x in xs)+'⟩'
p3={
 'P03a-1':['c = '+seq([7,-2])], 'P03a-2':['c = '+seq([4,4,9])],
 'P03b-1':['a = '+seq([5,6,7][:i])+', b = '+seq([5,6,7][i:]) for i in range(4)],
 'P03b-2':['a = ⟨⟩, b = ⟨⟩'], 'P03c-1':[], 'P03c-2':['b = ⟨⟩'],
 'P03d-1':['a = ⟨1⟩'], 'P03d-2':[], 'P03e-1':['b = ⟨0,6,-1,6⟩'],
 'P03e-2':['b = ⟨⟩'], 'P03f-1':['a = ⟨9⟩'], 'P03f-2':['a = ⟨1,5,7,7,2⟩']}
checks=0
for d in rs:
 p,v=d['subproblem'],d['variant']
 assert len(d['stages'])==counts[p]
 for s in d['stages']:
  k=s['stage'];a=s['answers']
  if p.startswith('P03'):
   assert a==p3[v],(d,a,p3[v]);checks+=1
  if p.startswith('P05') and not (p=='P05b' and k==1):
   xs=[1,2,3]
   if p=='P05a':
    if k>=2:xs=[x for x in xs if x>(0 if v.endswith('-1') else 2)]
    if k>=3:xs=[x for x in xs if x!=(3 if v.endswith('-1') else 1)]
   if p=='P05b':xs=[x for x in xs if x>(2 if v.endswith('-1') else 3)]
   if p=='P05c':
    if k>=2:xs=[x for x in xs if x==(2 if v.endswith('-1') else 0)]
    if k>=3:xs=[x for x in xs if x==(3 if v.endswith('-1') else 1)]
   assert a==[f'x = {x}' for x in xs],(d,k,a,xs);checks+=1
  if p=='P06d':
   assert a==['d = '+('⟨3,8⟩' if v.endswith('-1') else '⟨⟩')];checks+=1
  if p.startswith('P06e'):
   assert a==(['true'] if v=='P06e2-1' else []);checks+=1
  if p=='P07a':
   x,y,z=(-10,-4,10) if v.endswith('-1') else (0,25,-5)
   assert a==[f'x = {x}, y = {y}, z = {z}'];checks+=1
  if p in ('P06a','P06b','P06c'):
   if k==1 and p!='P06b':assert not a
   elif v in ('P06a-1','P06b-1','P06c-2') and k==2:assert not a and 'no solution:' in s['stdout']
   else:
    value={'P06a-2':5,'P06b-1':4,'P06b-2':-1,'P06c-1':3}[v]
    assert a==[f'x = {value}']
   checks+=1
  if p.startswith('P02'):
   if len(d['stages'])==1 or k==3:
    if v=='P02-V1':assert a==['u = -3, v = 15, w = -5']
    elif v=='P02-V2':assert not a and 'no solution:' in s['stdout']
    else:assert a==['u = 0, v = 0']
    checks+=1
  if p.startswith('P08'):
   never=any('never posed' in n for n in s['notes'])
   selected=[o for o in out if o['record']==d['record'] and o['stage']==k]
   assert all(o['reached']!=never for o in selected)
print(f'Coverage, uniqueness, manifest paths, axes and reached flags: OK ({len(out)} entries / {len(rows)} records).')
print(f'Independent direct-answer checks: OK ({checks} stage comparisons).')
print('Eligible record statuses:',dict(collections.Counter(r[9] for r in rows)))
print('By problem:')
for p in [f'P{i:02}' for i in range(1,9)]:
 print(p,dict(collections.Counter(o['semantic'] for o in out if o['instance'].startswith(p))))
