from inspect_records import *
import re,ast,hashlib
manifest=list(csv.DictReader((ROOT/'variants/wave-1b/substitutions/absys/manifest.tsv').open(),delimiter='\t'))
lookup={(m['variant'],m['configuration'],m['instance'],m['program']):m for m in manifest}
def values(text,name):
 return [v for v in re.findall(r'^#\d+: '+name+r' = (.+)$',text,re.M)]
def seq(s):return tuple(ast.literal_eval(s.replace(';',',')))
counts=collections.Counter()
for r in selected:
 d=read(r); sub=r['subproblem']; v=r['variant']; conf=r['configuration']
 m=lookup[v,conf,r['instance'],r['program']]
 src=ROOT/'variants/wave-1b/substitutions/absys'/m['substituted']
 assert hashlib.sha256(src.read_bytes()).hexdigest()==d['run']['program']['sha256'],src
 if sub.startswith('P12'):
  a=d['stages'][0]['attempts'][-1]; raw=a['observe']['raw']; n=d['run']['parameters']['n']
  variant=v[3:]; expected={'a-1':{(),tuple('r'+'l'*(n-1))},'a-2':{tuple('l'*(n//2)+'r'*(n//2)),('r','r')},'b-1':{('l','r')},'b-2':set(),'c-1':{tuple('r'*(n-1)+'l')},'c-2':{tuple('r'*(n-1))},'d-1':{tuple('l'*(n-1)+'r')},'d-2':{tuple('l'*(n-1))}}[variant]
  c=a['computations'][0]
  if 'timeout' in c['execution_state']['states']:
   assert not raw and not c['queries'][0]['answers']; counts['P12 no report at timeout']+=1
  else:
   assert {seq(s) for s in values((a['observe']['bindings'] or {}).get('s',''),'s')}==expected,(v,conf,n)
   if not expected: assert 'No derivation survives' in raw
   else: assert 'suspended' not in raw and 'to do' not in raw
   counts['P12 exact values or explicit empty']+=1
 elif sub=='P16d':
  n=int(re.search(r'n(\d+)',r['instance'])[1]); start=0 if v.endswith('-1') else 4
  for s in d['stages']:
   a=s['attempts'][-1]; raw=a['observe']['raw']; k=s['stage']
   if k==3 and v.endswith('-2'):
    assert 'No derivation survives' in raw;counts['P16 explicit empty']+=1;continue
   bindings={name:int(val) for name,val in re.findall(r'^    ([xy]\d+) = (-?\d+)$',raw,re.M)}
   assert bindings==({} if k==1 else {'x'+str(i):start+i-1 for i in range(1,n+1)}),(v,conf,n,k)
   relations=re.findall(r'([xy]\d+) \+ 1 = ([xy]\d+)  \(waits',raw)
   expected=[(chain+str(i),chain+str(i+1)) for chain in (['x','y'] if k==1 else ['y']) for i in range(1,n)]
   assert relations==expected,(v,conf,n,k,len(relations))
   assert 'to do' not in raw
   counts['P16 full residual and bindings checked']+=1
 elif sub=='P10a' or sub=='P10c':
  bv=([-4,8,0] if v=='P10a-1' else [3,-6,25]) if sub=='P10a' else ([6,6,7,-2] if v=='P10c-1' else [-5,-5,15,4])
  dv=None if sub=='P10a' else ([None,18,18,18] if v=='P10c-1' else [None,-10,-10,-10])
  for i,s in enumerate(d['stages']):
   raw=s['attempts'][-1]['observe']['raw']; name='bv'+str(i+1 if sub=='P10a' else max(1,i))
   assert re.search(r'^    '+name+' = '+str(bv[i])+r'$',raw,re.M),(v,conf,i)
   if dv and dv[i] is not None:assert re.search(r'^    dv1 = '+str(dv[i])+r'$',raw,re.M)
   counts['P10 indexed current values checked']+=1
 elif sub=='P10b':
  expected=([-4,8,0],[-12,24,0]) if v.endswith('-1') else ([3,-6,25],[-3,6,-25])
  for i,s in enumerate(d['stages'][1:]):
   a=s['attempts'][-1]
   for name,vals in zip(['b','d'],expected):
    b=(a['observe']['bindings'] or {})[name];text=re.search(r'= \[(.+)&',b)[1]; got=[int(x) for x in text.split(';')]
    assert got==vals[:i+1],(v,conf,i,got)
   counts['P10 standing current values checked']+=1
 elif sub in ['P15a1','P15a2']:
  a=d['stages'][0]['attempts'][-1]; observed={seq(s) for s in values(a['observe']['bindings']['m'],'m')}
  expected={(5,6,7,8),(6,5,7,8),(6,7,5,8),(6,7,8,5)} if v.endswith('-1') else {(7,3)}
  assert observed==expected;counts['P15 all merge values checked']+=1
 elif sub=='P15c':
  a=d['stages'][0]['attempts'][-1]; observed=set(values(a['observe']['bindings']['g'],'g'))
  assert observed==({'\'b\'','\'c\''} if v.endswith('-1') else {'\'a\''})
  counts['P15 grants checked']+=1
 elif sub in ['P15b','P15b2']:
  for s in d['stages']:
   for a in s['attempts']:
    b=a['observe']['bindings'] or {};assert not re.search(r'^#\d+: i =',b.get('i',''),re.M)
    assert not re.search(r'^    i =',a['observe']['raw'],re.M)
  counts['P15 no i in either attempt']+=1
 elif sub.startswith('P11'):
  for s in d['stages']:
   b=s['attempts'][-1]['observe']['bindings']['x']; obs={int(x) for x in values(b,'x')}
   excluded=int(re.search(r'nek\s*=\s*(\d+)',src.read_text())[1]);expected={1,2,3} if s['stage']==1 or sub=='P11d' and s['stage']==2 else {1,2,3}-{excluded}
   assert obs==expected
   counts['P11 full provisional sets checked']+=1
  log=d['effects']['log_after_run'];assert [e['entry'] for e in log]==['1','2','3'];assert all(e['stage']==1 and e['during_replay_of'] is None for e in log)
print(dict(counts))
print('282 substituted source hashes match every selected record.')
