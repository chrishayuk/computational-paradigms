import ast
import collections
import json
import pathlib
import re

HERE=pathlib.Path(__file__).resolve().parent
es=json.loads((HERE/'evidence.json').read_text())
os=json.loads((HERE/'swi-prolog.json').read_text())['outcomes']
expected={
 'P03a-1':[{'C':[7,-2]}], 'P03a-2':[{'C':[4,4,9]}],
 'P03b-1':[{'A':[],'B':[5,6,7]},{'A':[5],'B':[6,7]},{'A':[5,6],'B':[7]},{'A':[5,6,7],'B':[]}],
 'P03b-2':[{'A':[],'B':[]}], 'P03c-1':[], 'P03c-2':[{'B':[]}],
 'P03d-1':[{'A':[1]}], 'P03d-2':[], 'P03e-1':[{'B':[0,6,-1,6]}],
 'P03e-2':[{'B':[]}], 'P03f-1':[{'A':[9]}], 'P03f-2':[{'A':[1,5,7,7,2]}],
 'P06d-1':[{'D':[3,8]}], 'P06d-2':[{'D':[]}]
}
def parse(a):
 result={}
 for line in re.split(r',\s*(?=[A-Z]\s*=)',a.strip().rstrip('.')):
  parts=[x.strip() for x in line.strip().rstrip('.').split(' = ')]
  try:val=ast.literal_eval(parts[-1])
  except (ValueError,SyntaxError):val=parts[-1]
  for name in parts[:-1]:result[name]=val
 for _ in range(len(result)):
  for key,val in result.items():
   if isinstance(val,str) and val in result:result[key]=result[val]
 return result
checks=0
for e in es:
 if e['row'][2] in expected and e['end']!='error':
  vals=[parse(a) for a in e['answers']]
  assert vals==expected[e['row'][2]],(e['row'],vals);checks+=1
for e in es:
 if e['row'][3] in ['P05a','P05c'] and not ('before stage' in (e['steps']['restart_cost_source'] or '')) and not (e['row'][3]=='P05c' and e['row'][2]=='P05c-2' and e['stage']==3):
  v=e['row'][2];k=e['stage'];want={
   'P05a-1':[[1,2,3],[1,2,3],[1,2]],'P05a-2':[[1,2,3],[3],[3]],
   'P05c-1':[[1,2,3],[2],[]],'P05c-2':[[1,2,3],[],[]]}[v][k-1]
  assert [parse(a)['X'] for a in e['answers']]==want;checks+=1
assert len(os)==1210
assert sum(o['harness_fault'] for o in os)==43
assert all(o['representation'] is None and o['execution_state']==[] for o in os if not o['reached'])
print('Independent finite-answer checks:',checks)
print('Cross tables:')
for config in ['plain','tabling','coroutines','constraints','session']:
 print(config,dict(collections.Counter(o['semantic'] for o in os if o['configuration']==config)))
print('Readings:')
for rd in [None,'finite','rational','closed','open']:
 print(rd,dict(collections.Counter(o['semantic'] for o in os if o['reading']==rd)))
print('Representations:',dict(collections.Counter(o['representation'] for o in os)))
print('Residual simplification:',dict(collections.Counter(o.get('simplification') for o in os if o['representation']=='residual')))
