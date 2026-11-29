"""Independent text-only audit. Never loads or executes any Prolog source."""
from pathlib import Path
import csv, re, collections, json
ROOT=Path('.')
OUT=Path('variants/wave-1b/substitution-checks/swi-prolog')
SUB=ROOT/'variants/wave-1b/substitutions/swi-prolog'
rows=list(csv.DictReader((SUB/'manifest.tsv').open(),delimiter='\t'))
stages=json.loads((ROOT/'harnesses/stages.json').read_text())
# Independent transcription of stage information in set/p01.md through p16.md.
# Each pair is suffix -1, -2 (P02 is V1..V3). Values are native integers,
# lower-case atoms and ordered lists, as used by the committed programs.
expected={}
def pair(base, names, a, b):
 for suffix, vals in enumerate((a,b),1):
  assert len(names)==len(vals)
  expected[f'{base}-{suffix}']=dict(zip(names,vals))
pair('P01a',['z_value'],[-13],[41])
pair('P01b',['conc_first','s_value'],[[5],[7,8]],[[4,-1,9],[]])
pair('P01c',['prefix'],[[3,4]],[[-2]])
for i,abc in enumerate([(12,5,2),(20,7,10),(0,1,1)],1):
 expected[f'P02-V{i}']=dict(zip(['r1_sum','r3_addend','r3_sum'],abc))
pair('P03a',['conc_first','conc_second'],[[],[7,-2]],[[4,4,9],[]])
pair('P03b',['conc_whole'],[[5,6,7]],[[]])
pair('P03c',['conc_first','conc_whole'],[[2],[1,2,3]],[[8,9],[8,9]])
pair('P03d',['conc_second','conc_whole'],[[2,3],[1,2,3]],[[1],[1,2,3]])
pair('P03e',['rev_first'],[[6,-1,6,0]],[[]])
pair('P03f',['rev_second'],[[9]],[[2,7,7,5,1]])
pair('P04a',['alternative_value'],[6],[-4])
pair('P04b',['alternative_value'],[0],['a'])
pair('P04c',['alist_argument'],[['a']*5],[['a',0,'a']])
pair('P04e',['alist_argument'],[['a']*7],[['a','a','a',0]])
pair('P05a',['greater_than','not_equal_to'],[0,3],[2,1])
pair('P05b',['greater_than'],[2],[3])
pair('P05c',['first_value','second_value'],[2,3],[0,1])
pair('P06a',['negated_value','value'],[-3,-3],[0,5])
pair('P06b',['value','negated_value'],[4,4],[-1,7])
pair('P06c',['negated_value','value'],[8,3],[-2,-2])
pair('P06d',['setdiff_first','setdiff_second'],[[5,3,5,8,1],[1,5]],[[2,4],[4,2,9]])
pair('P06e1',['queried'],['smith'],['c101'])
pair('P06e2',['queried'],['brown'],['c301'])
pair('P07a',['sum_xyz','sum_yz','z_value'],[-4,6,10],[20,20,-5])
pair('P07b',['sum_xy','difference_xy'],[3,-9],[10,3])
pair('P07c',['sum_xy'],[-6],[0])
pair('P07d',['u_value','v_value'],[-3,12],[0,0])
pair('P07e',['u_value','v_value'],[5,-35],[0,4])
pair('P07f',['first_sum','second_sum'],[-3,4],[7,7])
pair('P07g',['square'],[0],[50])
pair('P08a',['b_prefix'],[[-8]],[[3,4]])
pair('P08c',['rev_argument'],[[7,-3,7]],[[5]])
pair('P09a',['rev_first'],[[4,-4]],[[0,0,9,1]])
pair('P09b',['a_first_value','a_second_value','b_value'],[5,5,-2],[0,-1,8])
pair('P09c',['gen_start'],[-1],[4])
pair('P09d',['genu_start'],[-5],[10])
pair('P09e',['x_is_y_plus','y_is_x_minus'],[3,3],[1,2])
# Keys with a stage/index protect the first argument; only the last value changes.
pair('P10a',[('b_becomes',1),('b_becomes_b_plus',2),('b_becomes',3)],[-4,12,0],[3,-9,25])
pair('P10b',[('d_equals_times_b',1),('b_becomes',2),('b_becomes_b_plus',3),('b_becomes',4)],[3,-4,12,0],[-1,3,-9,25])
pair('P10c',[('b_becomes',1),('d_becomes_times_b',2),('b_becomes_b_plus',3),('b_becomes',4)],[6,3,1,-2],[-5,2,20,4])
pair('P10d',['greater_than'],[5],[2])
pair('P11a',['at_least'],[3],[4])
pair('P11b',['at_least'],[1],[3])
pair('P11c',['not_equal_to'],[3],[2])
pair('P11d',['not_equal_to'],[2],[3])
pair('P15a',['merge_first','merge_second'],[[5],[6,7,8]],[[7,3],[]])
pair('P15b',['merge_input','position_of'],[[-6],-6],[[0],0])
pair('P15c',['first_request','second_request'],['b','c'],['a','a'])
expected['P16d-2']={'x1_value':4,'xn_value':3}

def accepts(v,n):
 return {
 'P12a-1':[[],['r']+['l']*(n-1)],
 'P12a-2':[['l']*(n//2)+['r']*(n//2),['r','r']],
 'P12b-1':[['l','r']], 'P12b-2':[['r']*(n+1)],
 'P12c-1':[['r']*(n-1)+['l']], 'P12c-2':[['r']*(n-1)],
 'P12d-1':[['l']*(n-1)+['r']], 'P12d-2':[['l']*(n-1)],
 }[v]

# Small literal parser, limited to the observed constant grammar. This does not
# use a Prolog reader, eval, program import, or any repository executable.
def literal(s):
 s=s.strip()
 if re.fullmatch(r'-?\d+',s): return int(s)
 if re.fullmatch(r'[a-z][a-z0-9_]*',s): return s
 if s.startswith('[') and s.endswith(']'):
  return [literal(x) for x in split(s[1:-1])] if s[1:-1].strip() else []
 raise ValueError('unrecognised constant '+repr(s))
def split(s):
 result=[]; depth=0; start=0
 for i,c in enumerate(s):
  if c=='[': depth+=1
  elif c==']': depth-=1
  elif c==',' and depth==0: result.append(s[start:i]);start=i+1
 assert depth==0
 result.append(s[start:]);return result

def block(text):
 lines=text.splitlines(); starts=[i for i,l in enumerate(lines) if 'CONSTANTS BEGIN' in l]; ends=[i for i,l in enumerate(lines) if 'CONSTANTS END' in l]
 if not starts and not ends:return [],[]
 assert len(starts)==len(ends)==1 and starts[0]<ends[0]
 lines=lines[starts[0]+1:ends[0]]; entries=[]; stage=None
 for i,line in enumerate(lines):
  match=re.fullmatch(r'% stage (\d+)',line.strip())
  if match:
   new=int(match[1]);assert stage is None or new>stage;stage=new
  elif line.strip() and not line.lstrip().startswith('%'):
   match=re.fullmatch(r'([a-z][a-z0-9_]*)\((.*)\)\.',line.strip());assert match and stage is not None,line
   entries.append((i,stage,match[1],tuple(literal(x) for x in split(match[2]))))
 return lines,entries

def fmt(x):
 if isinstance(x,list):return '['+', '.join(map(fmt,x))+']'
 return str(x)
def fact(f,args):return f+'('+', '.join(map(fmt,args))+').'

def check_sub(r,original,copy):
 oldlines,old=block(original); newlines,new=block(copy); issues=[]
 if len(old)!=len(new):issues.append(f'entry count {len(new)}, expected {len(old)}')
 if len(oldlines)!=len(newlines):issues.append('constants block line count changed')
 oldby={x[0]:x for x in old};newby={x[0]:x for x in new}
 for i,line in enumerate(oldlines):
  if i not in oldby and (i>=len(newlines) or newlines[i]!=line):issues.append(f'comment/stage/order changed at block line {i+1}')
 counts=collections.Counter(); found=set(); v=r['variant']; changed=[]; vals=[]
 mapping=expected.get(v,{}).copy()
 if v.startswith('P15b-'):
  mapping['merge_first' if r['subproblem']=='P15b2' else 'merge_second']=mapping.pop('merge_input')
 for i,stage,f,args in old:
  key=(f,args[0]) if f in ('b_becomes','b_becomes_b_plus','d_equals_times_b','d_becomes_times_b') else f
  wanted=args
  if f=='accept_fact' and v.startswith('P12'):
   n=args[0]; ordinal=counts[n]; counts[n]+=1
   wanted=(n,accepts(v,n)[ordinal]);found.add((f,n,ordinal))
  elif key in mapping:
   wanted=(*args[:-1],mapping[key]);found.add(key)
  actual=newby.get(i)
  if actual is None:issues.append(f'missing {f} at block line {i+1}');continue
  _,newstage,nf,na=actual
  if (newstage,nf,len(na))!=(stage,f,len(args)):issues.append(f'entry identity/stage/order changed at block line {i+1}')
  if na!=wanted:issues.append(f'stage {stage}: expected {fact(f,wanted)}, found {fact(nf,na)}')
  if wanted!=args:changed.append(f)
  if key in mapping:vals.append(f's{stage} {fact(f,wanted)}')
 if v.startswith('P12'):
  assert counts=={n:len(accepts(v,n)) for n in (8,12,16)}
  n=int(re.search(r'\.n(\d+)',r['instance'])[1]); vals=[f'n={n}: '+', '.join(fmt(x) for x in accepts(v,n))+'; all three n tags checked']
 else:assert found==set(mapping),(v,found,mapping)
 if len(new)>len(old):issues.append('additional block entries')
 return issues,'Values, original entries, stage tags and order match: '+'; '.join(vals)

def code(text):
 # Strip comments and constants for structural evidence only, never execution.
 lines=[];inblock=False
 for line in text.splitlines():
  if 'CONSTANTS BEGIN' in line:inblock=True;continue
  if 'CONSTANTS END' in line:inblock=False;continue
  if not inblock:lines.append(line.split('%')[0])
 return re.sub(r'\s+',' ', '\n'.join(lines)).strip()

def check_cannot(r,original):
 v=r['variant'];sp=r['subproblem'];c=code(original);_,entries=block(original)
 facts=[(stage,f,args) for _,stage,f,args in entries]
 def need(fragment):assert fragment in c,(r['program'],fragment)
 n=int(re.search(r'\.n(\d+)',r['instance'])[1]) if '.n' in r['instance'] else None
 if v.startswith('P13'):
  assert facts==[(1,'range_start',(1,))]
  need('h_param(n, N)')
  if sp in ('P13e','P13f'):need('numlist(M, N, S)')
  elif sp=='P13b':need('range(M, N, S)')
  else:need('range(K, N, S)')
  m=-7 if v=='P13-V1' else -n
  return 'correct',f'Only range_start is replaceable; code fixes end at {n}, but variant needs start {m}, end {m+n-1}. n-dependence alone is not an obstacle.'
 if v.startswith('P14'):
  positions=[1,2,4]+([6] if sp=='P14c' else [])
  assert [(f,args) for _,f,args in facts]==[('message',(p,'inc')) for p in positions]
  if sp=='P14b':need('run([M1, M2, read(R1), M4, read(R2)], 0)')
  else:
   need('stage(3, [R1, '+('_, _' if sp=='P14c' else '_')+'], _) :- receive(read(R1)).')
   need('stage(5, [_, R2'+(', _' if sp=='P14c' else '')+'], _) :- receive(read(R2)).')
   if sp=='P14c':need('stage(7, [_, _, R3], _) :- receive(read(R3)).')
  return 'correct','READ positions are fixed in code; block contains only INC messages at positions '+','.join(map(str,positions))+'. Variant moves READs.'
 if v.startswith('P15d'):
  assert facts==[(1,'requests',(1,'a')),(2,'requests',(2,'b')),(3,'releases',(3,'a'))]
  need('stage(2, _, Cs) :- memberchk(requests(2, P), Cs), request(P).')
  need('stage(3, _, Cs) :- memberchk(releases(3, P), Cs), release(P).')
  return 'correct','Block changes actors only; code fixes stage 2 as request and stage 3 as release. Variant changes operation kinds.'
 if v.startswith('P16a'):
  assert facts==[(2,'xj_value',(0,))];need('J is (N + 1) // 2, nth1(J, Xs, Xj), Xj = K.')
  return 'correct',f'Code fixes target to x_j, j={n//2}; block holds its value only. Variant targets '+('x_n.' if v.endswith('-1') else 'x_1.')
 if v.startswith('P16b'):
  assert facts==[(3,'x1_value',(0,))];need('stage(3, [Xs, _], Cs) :- memberchk(x1_value(K), Cs), Xs = [X1|_], X1 = K.')
  return 'correct','Stage 3 code binds x_1; block holds only x1_value. Variant binds total, requiring a different stage target.'
 if v.startswith('P16c'):
  assert facts==[(2,'x1_value',(0,)),(3,'y1_value',(5,))]
  need('stage(2, [Xs, _], Cs) :- memberchk(x1_value(K), Cs), Xs = [X1|_], X1 = K.')
  need('stage(3, [_, Ys], Cs) :- memberchk(y1_value(K), Cs), Ys = [Y1|_], Y1 = K.')
  return 'correct',('Code fixes targets x_1/y_1, but variant targets x_n/y_n.' if v.endswith('-1') else f'Stage 2 value fits, but code fixes stage 3 to y_1; variant targets y_{n//2}.')
 if v=='P16d-1':
  assert facts==[(2,'x1_value',(0,)),(3,'xn_value',(0,))]
  need('stage(3, [Xs, _], Cs) :- memberchk(xn_value(K), Cs), last(Xs, Xn), Xn = K.')
  return 'wrong',f'Can substitute for this instance n={n}: keep stage 2 x1_value(0), set stage 3 xn_value({n-1}). Integer encoding supports n-1; separate copies per instance require no code change.'
 if v.startswith('P16d2'):
  assert not entries;need('stage(2, [Xs, _], _) :- Xs = [X1|_], last(Xs, Xn), Xn = X1.')
  return 'correct','No constants block; final equality x_n=x_1 is fixed in code. Variant replaces its right-hand unknown.'
 raise AssertionError(r)

# Verify each manifest instance against allowed stages metadata.
instances={inst['id']:(sub,inst) for p in stages['problems'] for sub in p['subproblems'] for inst in sub['instances']}
results=[]
for r in rows:
 assert r['instance'] in instances,r['instance']
 assert instances[r['instance']][0]['id']==r['subproblem']
 if '.n' in r['instance']:
  assert int(re.search(r'\.n(\d+)',r['instance'])[1])==instances[r['instance']][1]['parameters']['n']
 assert r['configuration']==Path(r['program']).parts[2]
 original=(ROOT/r['program']).read_text()
 if r['status']=='substituted':
  assert r['substituted'] and Path(r['substituted']).parts[:3]==('programs',r['configuration'],r['variant'])
  copy=(SUB/r['substituted']).read_text()
  issues,note=check_sub(r,original,copy)
  verdict='wrong' if issues else 'correct'
  if issues:note='; '.join(issues)
 else:
  assert r['status']=='cannot substitute'
  verdict,note=check_cannot(r,original)
 results.append({k:r[k] for k in ['variant','configuration','instance','program','status']} | {'verdict':verdict,'note':note})
with (OUT/'check.tsv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['variant','configuration','instance','program','status','verdict','note'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(results)
counts=collections.Counter((r['status'],r['verdict']) for r in results)
print('Manifest rows:',len(rows),'unique originals:',len({r['program'] for r in rows}),'unique substituted files:',len({r['substituted'] for r in rows if r['status']=='substituted'}))
for k,v in sorted(counts.items()):print(k,v)
for r in results:
 if r['verdict']!='correct':print(r['variant'],r['configuration'],r['instance'],r['note'])
