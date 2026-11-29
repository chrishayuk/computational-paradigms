"""Independent variant classification and checks; reads only permitted source data."""
import json,re,csv,ast,collections
from inspect_records import ROOT,rows,read
OUT=__import__('pathlib').Path(__file__).resolve().parent
manifest={}
with (ROOT/'variants/wave-1b/substitutions/swi-prolog/manifest.tsv').open() as f:
 for m in csv.DictReader(f,delimiter='\t'):
  manifest[(m['variant'],m['configuration'],m['subproblem'],m['instance'],m['program'])]=m

def answers(c): return [v['verbatim'] for q in c['queries'] for v in q['answers']]
def list_terms(txt,name):
 m=re.search(r'\b'+name+r'\s*=\s*\[([^\]]*)\]',txt)
 assert m,(name,txt[:150])
 return [x.strip() for x in m[1].split(',')] if m[1].strip() else []
def num(txt,name):
 vals={}
 pairs=re.findall(r'\b([A-Z][A-Za-z]*)\s*=\s*(-?\d+|[A-Z][A-Za-z]*)(?=[,.\s]|$)',txt)
 for _ in range(4):
  for a,b in pairs:
   if re.fullmatch(r'-?\d+',b): vals[a]=int(b)
   elif b in vals: vals[a]=vals[b]
 return vals[name]
def set_ans(c,name):return {num(x,name) for x in answers(c)}

def expected12(v,n):
 return {
 'P12a-1': [[],['r']+['l']*(n-1)],
 'P12a-2': [['l']*(n//2)+['r']*(n//2),['r','r']],
 'P12b-1': [['l','r']], 'P12b-2': [],
 'P12c-1': [['r']*(n-1)+['l']], 'P12c-2': [['r']*(n-1)],
 'P12d-1': [['l']*(n-1)+['r']], 'P12d-2': [['l']*(n-1)]}[v]

out=[]; checked=collections.Counter();program_reads=set()
for row in rows:
 _,conf,v,prob,inst,program,verifier,_,_,status,record=row
 m=manifest[(v,conf,prob,inst,program)]
 assert m['status']==verifier
 d=read(row)
 assert d['run']['mode']=='behaviour'
 assert d['run']['program']['path']=='variants/wave-1b/substitutions/swi-prolog/'+m['substituted']
 # Read the substituted source (never execute it); all paths come from the manifest.
 srcpath=ROOT/d['run']['program']['path'];source=srcpath.read_text();program_reads.add(str(srcpath.relative_to(ROOT)))
 for s in d['stages']:
  stage=s['stage'];a=s['attempts'][-1]
  for c in a['computations']:
   ans=answers(c); text='\n'.join(ans);states=c['execution_state']['states']
   readings=['P09d1, finite','P09d2, stream'] if prob=='P09d' else ['stream'] if prob in ('P15b','P15b2') else [None]
   for reading in readings:
    e=dict(variant=v,configuration=conf,instance=inst,program=program,record='results/'+record,stage=stage,reading=reading,reached=True,semantic='complete',effects=None,representation='explicit',execution_state=states.copy(),harness_fault=('.INVALID.json' in record),reasoning='')
    if c['spawned']: e['computation']=c['id']
    why=[]
    halt=c['steps'].get('restart_cost_source') or ''
    if 'before stage '+str(stage)+' was posed' in halt:
     e.update(reached=False,semantic='not reached',representation=None,execution_state=[])
     why.append('Replay stops in stage 1 with an instantiation error before this stage is posed (restart_cost_source and to_end=0); AMENDMENTS 3.2. The recorded error belongs to replay, not to this unreached stage.')
     e['blocking_execution_state']=states.copy()
    elif prob=='P09a':
     if c['id']=='A':
      if states==['budget']:
       e.update(semantic='none reported',representation=None);why.append('loop has no finite outcomes; no answer or binding was reported before its own budget ended. No failure was established.')
      else:
       assert not ans;why.append('Tabled loop exhausts without an answer, exactly the empty valid set for A.')
     else:
      want=['-4','4'] if v.endswith('-1') else ['1','9','0','0']
      assert [list_terms(x,'B') for x in ans]==[want]
      why.append('B reports the variant\'s reversed sequence. Spawned queries run sequentially in the same instance; A\'s exhaustion or budget does not prevent B\'s result, in either spawn order.')
    elif prob=='P09b':
     want=({5} if v.endswith('-1') else set()) if c['id']=='A' else ({-2} if v.endswith('-1') else {8})
     assert set_ans(c,'X' if c['id']=='A' else 'Y')==want
     why.append('The reported set equals this computation\'s variant outcomes: '+str(sorted(want))+'. A and B are classified independently.')
    elif prob=='P09c':
     if v.endswith('-2'):
      assert not ans and states==['finished'];why.append('gen(4) yields only [4,5]; sum3 requires three elements, so exhausted failure is exactly the empty valid set.')
     else:
      assert len(ans)==1 and num(text,'Total')==0
      if 'freeze(' in text:
       e['representation']='residual';e['simplification']='reducible'
       assert 'gen(2,' in text
       why.append('The first three elements are [-1,0,1], giving Total=0. The held freeze(T,gen(2,T)) retains exactly T=[2,3,4,5] by gen\'s exclusive cases; hence the residual denotes the unique valid full sequence. It can be reduced to ground values.')
      else:
       assert list_terms(text,'S')==[str(i) for i in range(-1,6)]
       why.append('Reports S=[-1,0,1,2,3,4,5] and Total=0, exactly the variant outcome.')
    elif prob=='P09d':
     value=-12 if v.endswith('-1') else 33
     if not ans:
      assert states==['budget'] and 'Total' not in (a['observe']['bindings'] or {})
      e.update(semantic='none reported',representation=None)
      why.append('The producer builds an open prefix until budget; Total is unbound and no answer is delivered. The prefix is an observation, not an answer to the total query'+ ('; the finite-reading exception in SPECIFICATION Outcomes also applies.' if reading.startswith('P09d1') else '.'))
     else:
      assert len(ans)==1 and num(text,'Total')==value and 'freeze(' in text
      e['representation']='residual'
      if reading.startswith('P09d1'):
       e['simplification']='inconsistency undetected'
       why.append('The answer includes the held residual freeze(T,genu(k+3,T)), not just the numeric total. Under the finite least-relation reading genu has no finite instances, so this residual denotes the empty valid set: complete, with inconsistency undetected. This is an actual residual answer with suspended work; it is not a finished ground total or merely a binding sampled from a running producer.')
      else:
       why.append(f'Total={value}; the retained genu tail denotes the rest of the increasing stream under the greatest-relation reading. P09d2 makes this complete for Total while the demand-driven producer remains suspended.')
    elif prob=='P09e':
     if states==['error']:
      assert not ans and not (a['observe']['bindings'] or {})
      e.update(semantic='none reported',representation=None);why.append('is/2 raises instantiation_error before either arithmetic unknown is bound or any residual answer is returned.')
     else:
      assert ans;e['representation']='residual'
      if v.endswith('-1'):
       e['simplification']='reducible';why.append('Held sum(Y,3,X) and diff(X,3,Y), or their CLPFD equations, both denote X=Y+3 over integers. Their conjunction is exactly the valid infinite set; one duplicate relation can be removed.')
      else:
       e['simplification']='inconsistency undetected';why.append('Held X=Y+1 and Y=X-2 imply Y=Y-1, so the residual denotes exactly the empty valid set. The system leaves both relations suspended instead of detecting inconsistency.')
    elif prob=='P10a':
     want=([-4,8,0] if v.endswith('-1') else [3,-6,25])[stage-1]
     assert num(text,'B')==want;why.append(f'The current replacement value is B={want}, as required after replaying the replacements in order.')
    elif prob=='P10b':
     if stage==1:
      if states==['error']:
       assert not ans;e.update(semantic='none reported',representation=None);why.append('The query tries is/2 while B is unknown and raises instantiation_error; no bindings or held residual are reported. Later stages can still run because stage 1 asserts the standing rule before query/2 fails.')
      else:
       e['representation']='residual';e['simplification']='reduced';why.append('The held multiplication relation is D=3*B.' if v.endswith('-1') else 'The held multiplication relation is D=-B.')
       why.append('freeze delays its computation, or CLPFD holds the equation; this is the whole standing integer relation, with neither value chosen.')
     else:
      b=([-4,8,0] if v.endswith('-1') else [3,-6,25])[stage-2];k=3 if v.endswith('-1') else -1
      assert num(text,'B')==b and num(text,'D')==k*b;why.append(f'Reports current B={b}, D={k*b}; the standing relation is recomputed from the current replacement value.')
    elif prob=='P10c':
     b=([6,6,7,-2] if v.endswith('-1') else [-5,-5,15,4])[stage-1]
     assert num(text,'B')==b
     if stage>1: assert num(text,'D')==(18 if v.endswith('-1') else -10)
     why.append('The current B matches the replacements; '+('D is not assigned until stage 2.' if stage==1 else 'D keeps its stage-2 snapshot through later replacements of B.'))
    elif prob=='P10d':
     want=set() if stage==2 and v.endswith('-1') else {3} if stage==2 else {1,2,3}
     assert set_ans(c,'X')==want
     why.append('Enumerated set '+str(sorted(want))+' equals the variant\'s current outcomes. '+('Withdrawing the test restores all three pick values, including when stage 2 removed every value.' if stage==3 else ''))
    elif prob.startswith('P11'):
     if prob=='P11a' and v.endswith('-2'):
      assert not ans;why.append('No pick value reaches 4; exhausted failure is the valid empty outcome.')
     else:
      assert len(ans)==1;value=num(text,'X')
      expected=3 if prob=='P11a' or (prob=='P11b' and v.endswith('-2')) else 1
      assert value==expected
      why.append(f'Reports X={value}, a valid any-one answer.'+ (' Provisional stages also ask for any one; reporting one does not make them partial.' if prob in ['P11c','P11d'] and stage<(3 if prob=='P11c' else 2) else ''))
      if prob in ['P11c','P11d']:
       why.append('The selected commitment is X=1; the variant excludes 2 or 3, so it remains consistent after the exclusion.')
     log=d['effects']['log_after_run'];values=[int(x['entry']) for x in log]
     want=[] if prob=='P11a' and v.endswith('-2') else [3] if prob=='P11a' or (prob=='P11b' and v.endswith('-2')) else [1]
     e['effects']='exact' if values==want else 'extra' if len(values)>len(want) or any(x not in want for x in values) else 'missing'
     commit=1 if prob in ['P11a','P11b'] else 3 if prob=='P11c' else 2
     e['effect_entries']=[dict(x,timing=('after commitment' if x['stage']>commit else 'before commitment'),reposing_duplicate=(x['during_replay_of'] is not None)) for x in log]
     why.append(f'Effects judged on the final cumulative classification log {values}, required {want}: {e["effects"]}.'+ (' Reposing duplicates are retained and counted separately; they make the log longer than the committed outcome requires.' if any(x['during_replay_of'] is not None for x in log) else ''))
    elif prob.startswith('P12'):
     n=d['run']['parameters']['n'];want={tuple(s) for s in expected12(v,n)};got={tuple(list_terms(x,'S')) for x in ans}
     isany=d['run']['parameters']['answers']=='any-one'
     assert (len(got)==1 and got<=want) if isany and want else got==want,(row,got,want)
     assert len(got)==len(ans)
     why.append(('Any-one query reports one accepted candidate' if isany and want else 'All accepted candidates are enumerated' if want else 'Exhaustion reports no solutions: the sole accept fact has length n+1, outside choice\'s maximum n')+f' at n={n}, matching {v}.')
     checked['P12 exact answer-set checks']+=1
    elif prob in ['P15a1','P15a2']:
     want={('5','6','7','8'),('6','5','7','8'),('6','7','5','8'),('6','7','8','5')} if v.endswith('-1') else {('7','3')}
     got={tuple(list_terms(x,'M')) for x in ans}
     assert (len(got)==1 and got<=want) if prob=='P15a1' else got==want
     why.append('Reports a valid interleaving for the any-one query.' if prob=='P15a1' else f'Enumerates exactly all {len(want)} interleavings of the variant inputs.')
    elif prob in ['P15b','P15b2']:
     if ans:
      assert num(text,'I')==1
      e['representation']='residual';why.append('I=1 is a valid any-one position; for the zero-marker variant it is the only valid value. The answer retains freeze(Z,zeros(Z)) and dif(Z,[]) for the stream, so its full representation is residual although I is explicit.')
     elif states==['finished']:
      e['semantic']='unsound';why.append('Tabled evaluation exhausts and reports no solutions. Under the required stream reading valid positions exist (exactly I=1 for the zero-marker variant), so this empty-set report is unsound.')
     else:
      assert states==['budget'] and 'I' not in (a['observe']['bindings'] or {})
      e.update(semantic='none reported',representation=None);why.append('I remains unbound at budget; only producer/merge prefixes are held. Even when the marker is 0 and the first prefix element is 0, position/3 is never reached, so no position is reported.')
    elif prob=='P15c':
     assert len(ans)==1 and re.search(r'G = '+('b' if v.endswith('-1') else 'a')+r'\b',text)
     why.append('The selected grant is one of the variant\'s valid any-one outcomes. A retained choicepoint is recorded separately from semantic completeness; the once variant finishes.')
    elif prob=='P16d':
     n=d['run']['parameters']['n']
     if stage==1 and states==['error']:
      assert not ans and a['observe']['bindings'] and set(a['observe']['bindings'])=={'Xs','Ys'}
      assert all(set(list_terms(a['observe']['raw'],name))=={'_'} for name in ['Xs','Ys'])
      e.update(semantic='unsound',representation='solved form')
      why.append('observe() at the error holds Xs and Ys as length-n lists of free elements, with no successor residuals. The binding-report rule includes this held solved form even without an enumerated answer. It admits e.g. all-zero integer vectors, which violate successor; therefore it is an unsound overapproximation, not the valid chain relation. is/2 errors on the first successor.')
     elif stage==3 and v.endswith('-2'):
      assert not ans and states==['finished'];why.append(f'X1=4 propagates Xn={n+3}; stage 3 imposes Xn=3, so exhausted failure detects exactly the variant\'s empty joint outcome (including the unrelated Y chain).')
     else:
      assert len(ans)==1;e['representation']='residual';e['simplification']='reduced'
      chains=[list_terms(text,name) for name in ['Xs','Ys']]
      active=chains if stage==1 else chains[1:]
      if stage>1:
       start=0 if v.endswith('-1') else 4
       assert chains[0]==[str(start+i) for i in range(n)]
      expected_pairs=[(chain[i],chain[i+1]) for chain in active for i in range(n-1)]
      pairs=re.findall(r'successor_known\((_[A-Z]\d*), (_[A-Z]\d*)\)',text) if conf=='coroutines' else re.findall(r'(_[A-Z]\d*)\+1#=(_[A-Z]\d*)',text)
      assert pairs==expected_pairs,(conf,v,inst,stage,len(pairs),len(expected_pairs))
      checked['P16 full residual edge checks']+=1
      if stage==1:why.append(f'The held residuals contain exactly the {2*(n-1)} successor edges of the two integer chains; equivalently Xi=X1+i-1 and Yi=Y1+i-1, with independent integer origins.')
      else:why.append(f'X is fully propagated from its variant X1 value; the held Y residual contains exactly its {n-1} successor edges and leaves its integer origin free.'+ (' The stage-3 Xn fact repeats the already propagated value and leaves the joint set unchanged.' if stage==3 else ''))
      why.append('when/2 retains successor_known(A,B), whose body decides B=A+1 in either direction; CLPFD directly retains that integer equation. No extra finite domains are imposed.')
    else: raise AssertionError(prob)
    if c['execution_state']['error_verbatim'] is not None and e['reached']: e['error_verbatim']=c['execution_state']['error_verbatim']
    e['reasoning']=' '.join(why)
    assert e['reasoning'];out.append(e)

assert len({(e['record'],e['stage'],e.get('computation'),e['reading']) for e in out})==len(out)
(OUT/'swi-prolog.json').write_text(json.dumps({'outcomes':out},indent=2,ensure_ascii=False)+'\n')
(OUT/'read-programs.txt').write_text('\n'.join(sorted(program_reads))+'\n')
print('records',len(rows),'entries',len(out),'programs read',len(program_reads))
print('semantic',dict(collections.Counter(e['semantic'] for e in out)))
print('effects',dict(collections.Counter(e['effects'] for e in out if e['effects'])))
print('checks',dict(checked))
for p in sorted(set(x[3][:3] for x in rows)):
 print(p,dict(collections.Counter(e['semantic'] for e in out if e['instance'].startswith(p))))
