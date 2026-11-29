"""Classify recorded variant evidence only. Never execute benchmark code."""
import collections,csv,json,pathlib,re
ROOT=pathlib.Path('.')
D=json.loads(pathlib.Path('evidence.json').read_text())
with (ROOT/'variants/wave-1b/substitutions/algol-60/manifest.tsv').open() as f:
 manifest=list(csv.DictReader(f,delimiter='\t'))
def norm(x):
 return re.sub(r'\s+',' ',re.sub(r'([+-])\s+(\d)',r'\1\2',x)).strip()
def nums(x): return [int(v.replace(' ','')) for v in re.findall(r'[+-]?\s*\d+',x)]
def seq(x):
 return tuple(v.strip() for v in x[x.index('(')+1:x.rindex(')')].split(',') if v.strip())
def answers(c):return [norm(a['verbatim']) for q in c['queries'] for a in q['answers']]
OUT=[]
for d in D:
 row=d['row']; conf,var,sub,inst=row[1:5]
 matches=[m for m in manifest if (m['configuration'],m['variant'],m['instance'],m['status'])==(conf,var,inst,row[6])]
 assert len(matches)==1,(row,matches)
 program=matches[0]['program'];assert program==row[5]
 for s in d['stages']:
  k=s['stage']; obs=(s['observe'] or {}).get('raw',''); bindings=(s['observe'] or {}).get('bindings') or {}
  for c in s['computations']:
   ans=answers(c); states=c['execution_state']['states'][:]
   reading_list=['finite','stream'] if sub=='P09d' else [None]
   for reading in reading_list:
    o=dict(variant=var,configuration=conf,instance=inst,program=program,record='results/'+row[10],stage=k,reading=reading,reached=True,semantic='complete',effects=None,representation='explicit',execution_state=states,harness_fault='.INVALID.json' in row[10],reasoning='')
    if sub in ('P09a','P09b'):o['computation']=c['id']
    reason=''
    if not states and 'not started' in c['execution_state']['basis']:
     o.update(reached=False,semantic='not reached',representation=None,execution_state=[])
     reason='Computation B was never started: the preceding A ended the shared instance. Amendment 3 distinguishes this from a reached computation reporting nothing.'
    elif sub=='P16d' and conf=='x1sim' and '.n10000' in inst and k>1:
     o.update(reached=False,semantic='not reached',representation=None,execution_state=[])
     reason=('Stage 2 was not reached: the reposed attempt died while replaying stage 1 with "Error: Index 0 is beyond limits for array [1:20000]".' if k==2 else 'Stage 3 was not reached: stage 2 died during replay and left no live process. The record incorrectly labels this attempt incremental after an error; the verifier log identifies that validation fault. Its empty error report is not evidence of executing stage 3.')
    elif sub=='P09a':
     if c['id']=='A':
      o.update(semantic='none reported',representation=None)
      reason='loop has no valid outcomes, but neither an answer nor an empty-set conclusion was reported.'
      if conf=='x1sim':reason+=' The first attempt timed out; the raised-limit retry ended by SIGKILL before 600 s, with safety_limit.hit false, so its final execution state is error, not timeout.'
     else:
      expected=(-4,4) if var.endswith('-1') else (1,9,0,0)
      assert tuple(nums(ans[0]))==expected
      reason=f'B reports the reverse sequence {expected}, exactly the variant outcome; B completed before A was run.'
    elif sub=='P09b':
     if c['id']=='A':
      assert (nums(ans[0])==[5]) if var.endswith('-1') else (not ans and 'no solution' in obs)
      reason='A reports x = 5 for the consistent equality pair.' if var.endswith('-1') else 'A explicitly reports no solution for x = 0 and x = -1.'
     else:
      assert nums(ans[0])==([-2] if var.endswith('-1') else [8]);reason='B reports exactly the variant value of y, independently of A.'
    elif sub=='P09c':
     if var.endswith('-1'):
      assert nums(ans[0])==[0,-1,0,1,2,3,4,5];reason='gen(-1) finishes with (-1,0,1,2,3,4,5); sum3 then reports total = 0.'
     else:
      assert not ans and 'no solution' in obs;reason='gen(4) produces (4,5). The consumer then reports no solution because sum3 needs three elements. The observed s is producer state under this failed conjunction, not an additional successful answer.'
    elif sub=='P09d':
     assert not ans and not bindings
     o.update(semantic='none reported',representation=None)
     reason=('Finite reading: genu has no least-relation instances, but no empty-set conclusion was reported.' if reading=='finite' else 'Stream reading: the valid total is '+('-12' if var.endswith('-1') else '33')+', but no total binding or answer is observable before the producer stops.')
    elif sub=='P09e':
     assert len(ans)==1 and 'where' in ans[0]
     o.update(representation='residual',simplification='reducible' if var.endswith('-1') else 'inconsistency undetected',residual_identical_to_posed=True)
     reason=('The two held integer relations are equivalent rearrangements of x = y + 3, so they denote exactly every valid pair. One relation could be removed.' if var.endswith('-1') else 'The actual held conjunction x = y + 1 and y = x - 2 implies y = y - 1, so it denotes exactly the empty valid set. It is complete although the program has not detected inconsistency.')
    elif sub.startswith('P10'):
     v=1 if var.endswith('-1') else 2
     if sub=='P10a':
      expected={1:[-4,8,0],2:[3,-6,25]}[v][k-1];assert nums(ans[0])==[expected]
      reason=f'The current replacement value is b = {expected}, including the relative update at stage 2.'
     elif sub=='P10b':
      if k==1:
       o.update(representation='residual',simplification='reduced',residual_identical_to_posed=True)
       reason=f'The standing relation d = {3 if v==1 else -1} * b is genuinely held and used at later stages. With b and d still valueless it denotes exactly the variant outcomes.'
      else:
       b={1:[-4,8,0],2:[3,-6,25]}[v][k-2];expected=[b,b*(3 if v==1 else -1)];assert nums(ans[0])==expected
       reason=f'The current b and recomputed d are {expected}; the reported values satisfy the standing relation.'
     elif sub=='P10c':
      b={1:[6,6,7,-2],2:[-5,-5,15,4]}[v][k-1];dv=18 if v==1 else -10
      assert nums(ans[0])==([b] if k==1 else [b,dv])
      reason=f'The current b is {b}.'+(' d has not yet been assigned; "d has no value" does not assert a free logical unknown, since b and d are named quantities (P10 vocabulary).' if k==1 else f' The snapshot remains d = {dv}, including after b changes.')
     else:
      expected=[1,2,3] if k!=2 else ([] if v==1 else [3]);assert [nums(a)[0] for a in ans]==expected
      if not expected:assert 'no solution' in obs
      reason=f'The reported x set is {expected}, exactly pick after the current constraint or its withdrawal.'
    elif sub.startswith('P11'):
     o['effects']='extra' if var=='P11b-2' else 'exact'
     log=d['effects']['log_after_run'];entries=[int(e['entry']) for e in log]
     expectedlog={'P11a-1':[3],'P11a-2':[],'P11b-1':[1],'P11b-2':[1,2,3]}.get(var,[1]);assert entries==expectedlog
     o['effects_log']=[dict(entry=e['entry'],stage=e['stage'],attempt=e['attempt'],during_replay_of=e['during_replay_of'],timing='before commitment') for e in log]
     if var=='P11a-2':
      assert not ans and 'no solution' in obs;reason='No pick fact satisfies x >= 4. The explicit no-solution report and empty final log are both exact.'
     else:
      value=3 if var in ('P11a-1','P11b-2') else 1;assert ans==[str(value)]
      reason=f'x = {value} is a valid any-one outcome at this stage.'
      if sub in ('P11c','P11d'):
       reason+=' The provisional value 1 survives the later exclusion (2 or 3) and is selected at commit; final L = (1) is exact, although emitted provisionally at stage 1. Effects here are judged on the final log for the whole problem.'
       reason+=' Untried facts are retained for a later stage, but there is no continuation for another answers request at this stage; the stage has finished.'
      elif o['effects']=='extra':reason+=' Final L = (1,2,3) contains 1 and 2 from refuted candidates, so effects are extra.'
      else:reason+=f' Final L = ({value}) contains exactly the single committed effect.'
      if sub in ('P11a','P11b'):reason+=' The emit tag precedes the answer tag: emission is before the implicit commitment at reporting, including for the accepted value.'
    elif sub.startswith('P12'):
     n=int(re.search(r'\.n(\d+)',inst)[1]);h=n//2
     valid={'P12a-1':[(),('r',)+('l',)*(n-1)],'P12a-2':[('l',)*h+('r',)*h,('r','r')],'P12b-1':[('l','r')],'P12b-2':[],'P12c-1':[('r',)*(n-1)+('l',)],'P12c-2':[('r',)*(n-1)],'P12d-1':[('l',)*(n-1)+('r',)],'P12d-2':[('l',)*(n-1)]}[var]
     actual=[seq(a) for a in ans];assert set(actual)<=set(valid),(row,actual,valid)
     if actual:
      o['semantic']='complete' if inst.endswith('.any') or set(actual)==set(valid) else 'partial'
      reason=f'The reported sequences are valid: {len(actual)} of {len(valid)} distinct valid outcomes.'
      if inst.endswith('.any'):reason+=' This is an any-one query, so one valid sequence is complete.'
      if o['semantic']=='partial':reason+=' Only the empty sequence was reported before the formal-procedure error; the accepted length-n sequence was not reported.'
     elif 'no solution' in obs:
      assert not valid;reason='The only accept fact has length n+1, outside choice(n). The program explicitly reports no solution after exhausting the finite candidate space.'
     else:
      o.update(semantic='none reported',representation=None)
      reason='The stage was reached and failed in recursive choice with "Error: Unknown descriptor of formal procedure: 40600011" before reporting any answer or no-solution conclusion.'
    elif sub.startswith('P14'):
     messages=[2,1,1,1,2,2,1] if var=='P14-V1' else [1,2,2,1,1,1,2]
     prefix=messages[:5] if sub=='P14b' else messages[:k]
     count=0;rv=[]
     for msg in prefix:
      if msg==1:count+=1
      else:rv.append(count)
     expected=', '.join(f'r{i+1} = {v}' for i,v in enumerate(rv)) or 'no unknowns'
     assert ans==[expected],(row,k,ans,expected)
     reason=f'The reads so far are {rv}, exactly the counts at their arrival times.'
     if sub!='P14b':
      o['execution_state']=['suspended']
      reason+=' The observe block says the running counter retains its count and waits for its next message; the source implements the unclosed stream with an input loop. This is suspended, despite the harness tag parser defaulting to finished when no [suspended] tag is printed. The post-[end] input-exhaustion error is harness shutdown.'
     else:reason+=' The finite message sequence has been consumed; the recursive run holds no work and is finished.'
    elif sub.startswith('P15a'):
     valid=[(5,6,7,8),(6,5,7,8),(6,7,5,8),(6,7,8,5)] if var.endswith('-1') else [(7,3)]
     actual=[tuple(nums(a)) for a in ans]
     if actual:
      assert set(actual)<=set(valid);assert sub=='P15a1' or set(actual)==set(valid)
      reason='The reported merge is one valid interleaving, complete for any one.' if sub=='P15a1' else f'The report contains all {len(valid)} interleavings, exactly the variant solution set.'
     else:
      o.update(semantic='none reported',representation=None)
      reason='The reached merge computation stops with "Error: Unknown descriptor of formal procedure: 40600013" before reporting any outcome.'
    elif sub in ('P15b','P15b2'):
     assert not ans and not bindings;o.update(semantic='none reported',representation=None,reading='stream')
     reason=('The stream query admits any positive position of -6, but no i was reported.' if var.endswith('-1') else 'The valid stream position is exactly i = 1 even when all elements are zero, but no i was reported.')
     if conf=='x1sim':reason+=' The initial timeout was retried at 600 s; that retry ended earlier by SIGKILL with safety_limit.hit false, so final state is error.'
    elif sub=='P15c':
     expected=2 if var.endswith('-1') else 1;assert nums(ans[0])==[expected]
     reason='The selected first grant is '+('B, valid for grant(B,C,g) under any-one semantics.' if var.endswith('-1') else 'A, the sole valid result of grant(A,A,g).')
    elif sub=='P15d':
     actual=nums(ans[0]);expected=([[1],[],[2]][k-1] if var.endswith('-1') else [[3],[3,2],[3,2,1]][k-1])
     assert actual==expected or (conf=='x1sim' and var.endswith('-2') and k>1 and actual==[9]+expected[1:])
     if actual!=expected:
      o['semantic']='unsound';reason=f'The report says holder = 9, whereas C must remain holder (code 3) and the valid queue is {expected[1:]}. Code 9 is not C under the required decoding; the printed holder outcome is invalid.'
     else:reason='The reported holder and queue exactly implement the variant request/release prefix; no grant is revoked.'
     reason+=' The execution is finished for this state update: queued names are stored state processed by a later release, not suspended procedure continuations.'
    elif sub=='P16d':
     n=int(inst.split('.n')[1])
     if conf=='x1sim' and n==10000:
      o.update(semantic='none reported',representation=None)
      reason='The first-stage attempt reports no answer or residual before "Error: Index 0 is beyond limits for array [1:20000]". It is recorded as a fresh posed stage. The record has no trace locating the error within setup versus stage-1 work; reached follows that recorded first-stage attempt, without attributing any later-stage execution to it.'
     elif k==3 and var.endswith('-2'):
      assert not ans and 'no solution' in obs;o.update(representation='explicit')
      reason=f'The program explicitly reports no solution: x1 = 4 propagates to xn = {n+3}, contradicting xn = 3. Retained y-chain conditions and old x bindings are recorded failure-state observations, not additional successful outcomes. The y chain remains held, hence suspended execution.'
     else:
      assert len(ans)==1
      pairs=re.findall(r'succ\(([xy])(\d+),\s*([xy])(\d+)\)',ans[0]);expectedpairs=[(ch,str(i),ch,str(i+1)) for ch in ('xy' if k==1 else 'y') for i in range(1,n)]
      assert pairs==expectedpairs,(row,k,len(pairs),len(expectedpairs))
      known=dict((ch+idx,int(v)) for ch,idx,v in re.findall(r'([xy])(\d+)\s*=\s*(-?\d+)',ans[0]))
      expectedknown={} if k==1 else {f'x{i}':i-1+(4 if var.endswith('-2') else 0) for i in range(1,n+1)}
      assert known==expectedknown
      o.update(representation='residual',simplification='reduced',residual_identical_to_posed=k==1)
      reason=('Both held successor chains are exactly the posed relations; they denote two independent integer offsets, xi = x1+i-1 and yi = y1+i-1.' if k==1 else 'All x bindings satisfy xi = '+('i+3' if var.endswith('-2') else 'i-1')+'; the exact held y chain still denotes yi = y1+i-1 for every integer y1.')
      if k==3:reason+=' The added xn = n-1 agrees with the already derived endpoint, so it removes no solution.'
      reason+=' No relation is redundant in the remaining successor chain(s), on the specification\'s primitive-relation size measure. These are actual stored relations used by propagation, not a print-back of the input.'
    else:raise AssertionError(row)
    if row[6].startswith('substituted (alternative'):
     o['substitution_reading']='C coded 3'
     reason+=' Alternative substitution reading: decode atom C as 3, A as 1, B as 2 (and none as 0 where present); the stale observe legend does not override this decoding.'
    if 'error' in o['execution_state']:
     o['error_verbatim']=c['execution_state']['error_verbatim']
    o['reasoning']=reason
    assert reason
    OUT.append(o)
pathlib.Path('algol-60.json').write_text(json.dumps({'outcomes':OUT},indent=2,ensure_ascii=False)+'\n')
print('entries',len(OUT));print(collections.Counter(o['semantic'] for o in OUT))
print('by configuration', {c:dict(collections.Counter(o['semantic'] for o in OUT if o['configuration']==c)) for c in ('report','x1','x1sim')})
print('effects',collections.Counter(o['effects'] for o in OUT if o['effects'] is not None))
print('execution',collections.Counter(tuple(o['execution_state']) for o in OUT))
