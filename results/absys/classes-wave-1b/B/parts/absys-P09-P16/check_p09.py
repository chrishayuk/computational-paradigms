from inspect_records import *
import re,ast,collections
cnt=collections.Counter()
for r in selected:
 if not r['variant'].startswith('P09'):continue
 d=read(r);a=d['stages'][0]['attempts'][-1];v=r['variant'];sub=r['subproblem'];raw=a['observe']['raw'];b=a['observe']['bindings'] or {}
 if sub=='P09a':
  vals=re.findall(r'^#\d+: b = (\[.+\])$',b.get('b',''),re.M)
  expected=[-4,4] if v.endswith('-1') else [1,9,0,0]
  assert all(ast.literal_eval(s.replace(';',','))==expected for s in vals)
  want=(r['instance'].endswith('BA') or '/variants/' in r['program'] and r['configuration']!='absys-depth-first')
  assert bool(vals)==want,(r,vals)
  for c in a['computations']:
   assert c['queries'][0]['answers']
  cnt['P09a records checked']+=1
 elif sub=='P09b':
  for c in a['computations']:
   txt=''.join(x['verbatim'] for x in c['queries'][0]['answers'])
   if c['id']=='A':
    if v.endswith('-1'):assert 'x = 5' in txt
    else: assert 'x = ' not in txt
   else:
    val='-2' if v.endswith('-1') else '8'
    assert ('y = '+val in txt)==(v.endswith('-1') or '/variants/' in r['program'])
  cnt['P09b records checked']+=1
 elif sub=='P09c':
  assert not raw and not a['computations'][0]['queries'][0]['answers']
  cnt['P09c no report']+=1
 elif sub=='P09d':
  assert 'total does not occur' in b['total']
  assert 'sum3(' in raw and 'to do' in raw
  cnt['P09d no total']+=1
 elif sub=='P09e':
  k1,k2=(3,3) if v.endswith('-1') else (1,2)
  assert re.findall(r'y \+ (\d+) = x  \(waits',raw)==[str(k1),str(k2)]
  cnt['P09e relations checked']+=1
print(dict(cnt))
