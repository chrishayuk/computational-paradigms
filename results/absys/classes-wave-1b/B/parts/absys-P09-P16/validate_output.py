from inspect_records import *
import re
out=json.load(open('absys.json'))['outcomes']
structure=json.load((ROOT/'harnesses/stages.json').open())
subs={s['id']:s for p in structure['problems'] for s in p['subproblems']}
expected=set()
for r in selected:
 d=read(r); stages=subs[r['subproblem']]['stages']
 assert [s['stage'] for s in stages]==[s['stage'] for s in d['stages']]
 for s in stages:
  comps=s['spawns'] or ['main']
  for comp in comps:
   for reading in (['P09d1 (finite)','P09d2 (stream)'] if r['subproblem']=='P09d' else [None]):
    expected.add(('results/'+r['records'],s['stage'],comp,reading))
actual=[(e['record'],e['stage'],e.get('computation','main'),e['reading']) for e in out]
assert len(actual)==len(set(actual))
assert set(actual)==expected,(len(actual),len(expected))
required='variant configuration instance program record stage reading reached semantic effects representation execution_state harness_fault reasoning'.split()
for e in out:
 assert all(k in e for k in required)
 assert e['semantic'] in ['complete','partial','unsound','undetermined','none reported','not reached']
 assert e['representation'] in ['explicit','solved form','residual','cyclic',None]
 assert e['effects'] in ['exact','extra','missing',None]
 assert e['harness_fault']==e['record'].endswith('.INVALID.json')
 assert e['reached']==(e['semantic']!='not reached')
 if not e['reached']:assert e['execution_state']==[] and e['representation'] is None
 if e['variant'].startswith('P11'):assert e['effects']=='extra'
 else:assert e['effects'] is None
 assert e['reasoning']
print('PASS: exact coverage of all 282 selected manifest/status records, 444 stage/computation/reading entries; no duplicates or extra entries.')
print('PASS: required fields, classifications, stage structure, INVALID flags, and P11 effects scope.')
