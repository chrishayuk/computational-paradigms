"""Read raw records, check their algebra/answers, and build independent classifications.
No program or Prolog interpreter is executed. See notes for judgement choices.
"""
from inspect_records import BASE,OUT,CONFIGS,records
from classify_tokens import TEXTS,main as tokens_main
from pathlib import Path
import json,re,collections,hashlib,csv
CHECKS=collections.Counter()

def ref_text(text,record,pointer):
 if len(text)<=1200:return text
 return dict(record=record,json_pointer=pointer,characters=len(text),sha256=hashlib.sha256(text.encode()).hexdigest(),excerpt=text[:180],tail=text[-180:])

def lists(text):
 out={}
 for name,content in re.findall(r'\b(Xs|Ys) = \[([^\]]*)\]',text):
  out[name]=[s.strip() for s in content.split(',')] if content else []
 return out

def valid_empty(sub,k):return (sub=='P16d' and k==3) or (sub=='P16d2' and k==2)

def check_p16(text,sub,k,n,config):
 """Check every element and native residual edge, not a sample or prefix."""
 ls=lists(text);assert len(ls.get('Xs',[]))==(n+1 if sub=='P16b' else n),(sub,k,n,config,'Xs length')
 if sub in ['P16c','P16d','P16d2']:assert len(ls.get('Ys',[]))==n
 wanted=[]
 for name,vs in ls.items():
  determined=(sub=='P16a' and k==2) or (sub=='P16b' and k==3) or (sub in ['P16c','P16d'] and ((name=='Xs' and k>=2) or (name=='Ys' and sub=='P16c' and k==3)))
  if determined:
   offset=-(n+1)//2+1 if sub=='P16a' else (5 if name=='Ys' else 0)
   # All study n are even; j=ceil(n/2), first x=1-j.
   if sub=='P16a':offset=1-(n+1)//2
   assert vs==[str(i+offset) for i in range(len(vs))],(sub,k,n,config,name,'values')
   CHECKS['complete_numeric_chain']+=1
  else:
   assert all(re.fullmatch(r'_[A-Za-z0-9]*',v) for v in vs),(sub,k,n,'unknown names')
   if sub=='P16d2' and k==2 and name=='Xs':
    assert vs[-1]==vs[0] and len(set(vs))==n-1
   else:assert len(set(vs))==len(vs),(sub,k,n,name,'unexpected alias')
   wanted.extend(zip(vs,vs[1:]))
 if config=='coroutines':
  actual=re.findall(r'successor_known\((\w+),\s*(\w+)\)',text)
 else:
  actual=re.findall(r'(\w+)\+1#=(\w+)',text)
 assert collections.Counter(actual)==collections.Counter(wanted),(sub,k,n,config,'residual edge mismatch',len(actual),len(wanted))
 CHECKS['residual_edges_verified']+=len(actual)
 if sub=='P16b':
  if k==3:
   assert re.search(r'\bTotal = '+str(10*(n//4))+r'\b',text)
   CHECKS['total_values_verified']+=1
  elif k==2:
   xs=ls['Xs'];bs=[xs[i*(n//4)] for i in range(5)]
   if config=='coroutines':
    sums=re.findall(r'sum_known\((\w+),\s*(\w+),\s*(\w+)\)',text)
    assert len(sums)==4
    # projected residual order is arbitrary; follow the actual partial-sum dependency.
    start=bs[0];unused=list(sums)
    for nxt in bs[1:]:
     found=[s for s in unused if s[:2]==(start,nxt)]
     assert len(found)==1,(sub,k,n,'sum link',start,nxt)
     s=found[0];unused.remove(s);start=s[2]
    assert start=='Total' and not unused
   else:
    found=re.search(r'\bTotal#=([^,\n]+)',text);assert found
    assert collections.Counter(found[1].strip(' .\n').split('+'))==collections.Counter(bs)
   CHECKS['five_boundary_sum_verified']+=1
 return ls

def p16_sizes(sub,k,n,residual):
 if sub=='P16a':ir=n-1+(k>=2);io=2*(n-1)+(k>=2);br=n if k==2 else 0
 elif sub=='P16b':ir=n+(4 if k>=2 else 0)+(k>=3);io=2*n+(12 if k>=2 else 0)+(k>=3);br=n+2 if k==3 else 0
 else:
  ir=2*(n-1)+(k-1);io=4*(n-1)+(2 if sub=='P16d2' and k==2 else k-1)
  br=n if k>=2 and sub in ['P16c','P16d'] else 0
  if sub=='P16c' and k==3:br=2*n
 if not residual:rr=ro=0
 elif sub=='P16a':rr=n-1;ro=2*rr
 elif sub=='P16b':rr=n+(4 if k==2 else 0);ro=2*n+(12 if k==2 else 0)
 else:rr=(n-1) if k==2 and sub in ['P16c','P16d'] else 2*(n-1);ro=2*rr
 return dict(unit='primitive arithmetic/equality relations left to decide and their unknown occurrences; values already bound are not undecided relations',input=dict(relations=int(ir),unknown_occurrences=int(io)),residual=dict(relations=int(rr),unknown_occurrences=int(ro)),bound_problem_values=br)

def equivalence(sub,k,n,residual):
 if sub=='P16a':
  return f'Equivalent over all integers: each checked edge is x[i+1]=x[i]+1, so induction gives x[i]=x[1]+i-1. '+(f'Binding x[{(n+1)//2}]=0 gives exactly x[i]=i-{(n+1)//2}; every one of the {n} reported values was checked.' if k==2 else 'Conversely every choice of integer x[1] satisfies every checked edge. The chain has n-1 independent relations on n integer unknowns; this residual is reduced under the primitive size measure.')
 if sub=='P16b':
  return 'Equivalent over all integers: all n successive edges over n+1 distinct unknowns were checked, including contributor boundaries. '+('Total is free at this stage; x[i]=x[1]+i-1.' if k==1 else (f'The four additions were checked against the five shared boundary unknowns. Substituting the chain gives total=5*x[1]+{10*(n//4)}. The residual is reducible: the four primitive additions can become a multiplication and addition, with fewer relations and unknown occurrences.' if k==2 else f'Every x[i]=i-1 and total={10*(n//4)} was checked.'))
 if sub=='P16d2' and k==2:
  return f'Equivalent to the empty valid set: the checked x list identifies x[n] with x[1], while retaining all {n-1} successive +1 edges, so x[1]=x[1]+{n-1}, impossible over integers. The y chain is disjoint and has solutions but cannot make the conjunction consistent. Neither when nor unbounded clpfd combines this cycle to detect it; complete residual / inconsistency undetected.'
 if sub=='P16d' and k==3:
  return f'Equivalent empty outcome: the x chain plus x[1]=0 forces x[n]={n-1}, incompatible with x[n]=0. Failure discards the conjunction, including the y chain.'
 if k==1:return 'Equivalent: both complete lists of successive +1 edges were checked, with no shared unknown between x and y; independently x[i]=x[1]+i-1 and y[i]=y[1]+i-1. Two free origins, 2(n-1) independent primitive equations: reduced.'
 if k==2:return 'Equivalent: every x[i]=i-1 was checked; precisely the n-1 y successor equations remain. The x relations have been decided and no unrelated y value was assigned; reduced.'
 return 'Equivalent: all x[i]=i-1 and y[i]=i+4 were checked element by element; no undecided relation remains.'

def classify_stage(f,d,s,a):
 r=d['run'];config=r['configuration'];sub=r['subproblem'];k=s['stage'];n=r['parameters'].get('n');rec=str(f.relative_to(BASE));c=a['computations'][0]
 assert len(a['computations'])==1
 queries=c['queries'];ans=[v['verbatim'] for q in queries for v in q['answers']]
 state=list(c['execution_state']['states']);raw=a['observe']['raw'];source=c['steps'].get('restart_cost_source') or ''
 reached='before stage '+str(k)+' was posed' not in source
 entry=dict(configuration=config,instance=r['instance'],program=Path(r['program']['path']).name,record=rec,stage=k,attempt=a['attempt'],reached=reached,semantic='none reported',representation=None,simplification=None,identical_to_posed=None,residual_size=None,execution_state=state,residual_equivalence=None,observations={},rule='SPECIFICATION Outcomes axes 1–3; problem-specific valid outcomes; AMENDMENTS 3.')
 hf=bool(d['harness_faults']) or '.INVALID.' in f.name
 if hf:entry['harness_fault']=True
 if d['harness_faults'] and any('unreadable harness event' in x for x in d['harness_faults']):
  # This is the capture failure the record calls error, not an error of the model.
  # The unreadable event fragment independently records why:"budget".
  entry['execution_state']=['budget']
  entry['execution_state_evidence']='Unreadable at_exception event explicitly contains why:"budget". The computation.execution_state error is a HARNESS FAULT with determined:false, not a system error. Full boundary observation/counts are unavailable.'
 if not reached:
  entry['status']='not reached'
  entry['semantic']=None
  entry['execution_state']=None
  entry['stopped_by']=dict(stage=int(re.search(r'during stage (\d+)',source)[1]),execution_state=state,error_verbatim=c['execution_state']['error_verbatim'],record_evidence=source)
  # For plain/tabling the source's stock wording incorrectly says budget even though the execution exception is is/2 instantiation_error.
  if config in ['plain','tabling']:
   entry['stopped_by']['execution_state']=['error']
   entry['stopped_by']['explanation']='The actual exception is is/2 instantiation_error in replay of stage 1; the restart_cost_source stock text incorrectly calls this budget.'
  entry['rule']='AMENDMENTS 3.2 and brief Harness faults: not reached; the replay stop is not this stage’s result.'
 elif sub.startswith('P16'):
  if 'error' in state or 'budget' in state or 'timeout' in state:
   assert not ans
   entry['residual_equivalence']='Not applicable: no solution/residual report was obtained. Allocating Xs/Ys lists before an exception is recorded as partial execution state, not as a free solution of the posed relations.'
  elif not ans:
   assert queries[0]['ended_by']=='exhausted'
   entry['semantic']='complete' if valid_empty(sub,k) else 'unsound'
   entry['representation']='explicit'
   entry['residual_equivalence']=equivalence(sub,k,n,False) if valid_empty(sub,k) else 'Not equivalent: the storage run reports the empty solution set (false), but the valid stage has solutions; its behaviour run reports them. This is an instrumentation disagreement, not a model limitation.'
  else:
   assert len(ans)==1
   text=ans[0]
   check_p16(text,sub,k,n,config)
   # Check the held incremental state too, independently of the separate answer run.
   if raw and (k<len(d['stages']) and config=='session'):
    check_p16(raw,sub,k,n,config)
   residual=('suspended' in state)
   entry.update(semantic='complete',representation='residual' if residual else 'explicit',residual_equivalence=equivalence(sub,k,n,residual))
   if residual:
    entry['simplification']='inconsistency undetected' if valid_empty(sub,k) else ('reducible' if sub=='P16b' and k==2 else 'reduced')
    entry['identical_to_posed']=(k==1 or (sub=='P16b' and k==2))
    entry['residual_size']=p16_sizes(sub,k,n,True)
 elif sub in ['P15a1','P15a2']:
  vals=[]
  for text in ans:
   match=re.search(r'M = \[([^\]]+)\]',text);assert match
   vals.append(tuple(map(int,match[1].split(','))))
  valid={(1,2,3,4),(1,3,2,4),(1,3,4,2),(3,1,2,4),(3,1,4,2),(3,4,1,2)}
  assert (len(vals)==1 and vals[0] in valid) if sub=='P15a1' else (len(vals)==6 and set(vals)==valid)
  entry.update(semantic='complete',representation='explicit',residual_equivalence='All listed interleavings preserve both input orders; checked against the six-element valid set. '+('Any one query: one valid answer is complete.' if sub=='P15a1' else 'Exactly all six, without duplicates.'))
 elif sub in ['P15b','P15b2']:
  im=re.search(r'\bI = (\d+)\b','\n'.join(ans)+raw)
  if im:
   assert int(im[1])>=1
   entry.update(semantic='complete',representation='explicit',residual_equivalence='Complete for the designated any-one observable i under P15b’s explicit rule: I=1 is positive. M=[9|Z] and the frozen zeros tail are additional held state; the nonempty Z guard is satisfied by an infinite zeros stream. No finite enumeration of all positions is required.')
  elif 'finished' in state:
   assert not ans
   entry.update(semantic='unsound',representation='explicit',residual_equivalence='Not equivalent: SLG computes the least fixed point of zeros(S):-zeros(tail), finds no base case and reports false. The required greatest-relation stream reading admits every positive position. A finished empty answer is unsound, distinct from no i before budget.')
  else:
   entry['residual_equivalence']='No i was bound or answered. Prefixes of Z (and sometimes M) are observations of producer/merge progress, not an answer to the position query. P15b explicitly classes this as none reported / budget.'
 elif sub=='P15c':
  assert len(ans)==1 and 'G = a' in ans[0]
  entry.update(semantic='complete',representation='explicit',residual_equivalence='G=a is one of the two valid grants, so complete for answers(1). Commitment is recorded separately: '+('once/1 removes the alternative.' if entry['program']=='P15c-once.pl' else 'the primary retains the second grant for backtracking and has not committed.'))
 elif sub=='P15d':
  expected={1:('a','[]'),2:('a','[b]'),3:('b','[]')}[k]
  assert len(ans)==1 and 'Holder = '+expected[0] in ans[0] and 'Queue = '+expected[1] in ans[0]
  entry.update(semantic='complete',representation='explicit',residual_equivalence=f'Exactly the replacing-stage valid state: holder={expected[0]}, queue={expected[1]}. Request/release cases transcribe the specified replacement transition; stage 3 consumes the queued b without a second request.')
 else:raise AssertionError(sub)
 obs=entry['observations']
 obs['answers']=[dict(query=q['id'],cap=q['cap'],ended_by=q['ended_by'],collected_on=q['collected_on'],verbatim=[ref_text(v['verbatim'],rec,f'/stages/{k-1}/attempts/{a["attempt"]-1}/computations/0/queries/{qi}/answers/{vi}/verbatim') for vi,v in enumerate(q['answers'])]) for qi,q in enumerate(queries)]
 obs['held_state']=ref_text(raw,rec,f'/stages/{k-1}/attempts/{a["attempt"]-1}/observe/raw')
 obs['observation_method']=a['observe']['method'];obs['observation_taken_on']=a['observe']['taken_on']
 obs['unknowns_representation']='No state of this stage: replay never reached it.' if not reached else ('Lists of ordinary free Prolog variables were allocated before arithmetic errored; no succ residual is held.' if sub.startswith('P16') and config in ['plain','tabling'] else ('Integer unknowns as list elements with native when/2 attributed variables and delayed arithmetic evaluators.' if sub.startswith('P16') and config=='coroutines' else ('Integer unknowns as list elements with unbounded clpfd attributes; no finite domain and no labeling imposed.' if sub.startswith('P16') else 'Prolog values/lists and unbound logic variables; see held state and native residuals.')))
 obs['alternatives']=c['alternatives'];obs['suspended']=c['suspended'] if reached else None
 obs['posed']=a['posed'];obs['manual_actions']=d['manual_actions']+a['manual_actions']
 obs['recorded_execution_state']=c['execution_state'];obs['harness_faults']=d['harness_faults']
 obs['incidental_steps']=c['steps'] if not hf else None;obs['incidental_problem_operations']=c['problem_operations'] if not hf else None;obs['store_as_recorded']=a['store'] if not hf else None
 if hf:
  obs['alternatives']=None;obs['suspended']=None
  obs['measurement_availability']='Unavailable for classifier use: invalid accounting or unreadable boundary event. Raw values remain only in the cited original record; zeros/negative values are not treated as measurements.'
 obs['conclusions_withdrawn']='None reported; additional monotone information restricts prior residuals.'
 if not reached:obs['conclusions_withdrawn']='No new conclusion: this stage was not reached.'
 if sub=='P15c':obs['committed']=entry['program']=='P15c-once.pl';obs['choice_basis']='First textual grant clause; a was returned. Only one behaviour trial per program/configuration, so repeat-run determinism was not empirically established.'
 if sub=='P15d':
  obs['named_state']='holder/1 and queue/1 dynamic database facts; retractall/assertz perform replacement. At stage 2 b is a value in queue=[b], not a suspended goal.'
  obs['conclusions_withdrawn']='Stage 1: no earlier conclusion.' if k==1 else ('holder=a remains granted; empty queue is replaced by [b].' if k==2 else 'Authorized release replaces holder=a by holder=b and dequeues b. This is specified replacement, not withdrawal of a tentative grant.')
  if config=='session' and k<3:obs['incremental_state_note']='The incremental unknowns render as true until query reads the database; the separate answer run reads the held named quantities. Do not mistake true for loss of database state.'
 if sub in ['P15b','P15b2']:
  obs['position_of_9']=int(im[1]) if im else None
  obs['producer_state']='Demand-driven zeros tail is frozen and idle at I=1.' if im else ('Least-fixed-point table exhausted with no producer instance.' if config=='tabling' else 'Producer/merge runs until the inference budget; I remains unknown.')
 if sub=='P16b':obs['contributors']='All four contributions are one main conjunction (SWI spawn_fallback); separate computations/engines cannot share these unknowns. Joint outcomes are classified, not four fictional spawned results.'
 if sub in ['P16d','P16d2']:
  obs['contradiction_detected']=None if not reached or ('error' in state) else (valid_empty(sub,k) and not ans)
  obs['y_chain']='No state of this stage.' if not reached else ('No bindings/residuals remain held after the conjunction fails; y is discarded with x.' if valid_empty(sub,k) and not ans and 'finished' in state else 'Y remains an independent chain with no numeric origin; the residual equivalence check includes all its edges.')
 if sub.startswith('P16') and reached and 'error' not in state:
  obs['relation_examinations']='Only explicit h_count(succ/1) counters measure problem operations. Solver-internal examinations and examinations without new information are unavailable; projected residual-goal counts are not propagator counts.'
  if sub=='P16c':obs['localisation']='One computation holds both chains. In the coroutine program waking an x variable traverses x delays only, but the counters do not distinguish x from y; clpfd internal per-chain work is unavailable. Reposed runs rebuild both chains; session extends its existing store.'
 # Attach expected information even for not reached stages, without classifying it as a report.
 if sub.startswith('P16'):obs['input_size']=p16_sizes(sub,k,n,False)['input']
 if a.get('notes'):obs['record_notes']=a['notes']
 return entry

AXES=['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence','harness_fault']
def signature(e):return {k:e.get(k) for k in AXES if k!='residual_equivalence'}

def expressibility(tokens):
 out=[]
 for config in CONFIGS:
  for sub in ['P15a1','P15a2','P15b','P15b2','P15c','P15d','P16a','P16b','P16c','P16d','P16d2']:
   if sub.startswith('P16') and config in ['plain','tabling']:
    ex='expressible with reformulation';reason='The source’s separately written arithmetic evaluators (R, rules 8/14) cannot transcribe the all-unknown integer relation: they error in stage 1. A problem-specific symbolic offset representation can preserve these chain relations exactly: retain an integer origin plus an index offset for each chain element, and check/propagate later origin values and endpoint identifications. This adds representation/holding code (R under rules 5/19), rather than requiring a general solver (S), and does not impose a finite domain. The supplied evaluator is an unsuccessful reformulation, so this positive capability judgement is by the stated relation’s structure, not a claim that its program-of-record succeeded; no corrected program was written or run.'
   else:
    ex='expressible'
    if sub.startswith('P16'):
     reason=('Native when/2 holds the arithmetic primitive until a place is known; arithmetic evaluator branches preserve the relation over the problem’s integers. ' if config=='coroutines' else 'Unbounded clpfd #=/2 transcribes integer successor and sums without a finite-domain restriction. ')
     reason+='Collection traversal transcribes the staged indexed conjunction. Its extra carried traversal arguments are incidental efficiency R (rule 5); they are not required to express the problem, since adjacent-list pattern recursion can pose the same conjunction. '
     if sub=='P16b':reason+='The problem explicitly permits a conjunction fallback when separate computations cannot share unknowns; this is used in every SWI configuration.'
     if sub=='P16d2':reason+='A complete but inconsistent residual is still an expression of the specified relations; failure to combine the cycle is a simplification result.'
    elif sub=='P15d':reason='The problem explicitly allows named-quantity replacement. Database facts and request/release case dispatch preserve the transition semantics; no indexing by time, alternate algorithm or new mechanism is necessary.'
    elif sub=='P15c':reason='The two grant clauses transcribe the relation. Native once/1 in the named variant adds commitment (C, not R); the primary is complete for any one grant but leaves a revisitable alternative.'
    elif sub in ['P15b','P15b2']:
     reason='Native freeze/2 can hold the exact recursive zeros relation as a demand-driven stream, without changing its case. Merge and position are transcribed, and scheduling/commitment wrappers are C. This does not promise fair depth-first execution in both argument orders: P15b budgets, whereas P15b2 reports I=1.'
     if config in ['plain','tabling']:
      ex='expressible with reformulation'
      reason='The direct zeros recursion in the supplied primary does not implement the required greatest-relation stream operationally: plain budgets, and tabling computes its empty least fixed point. A rational-tree equation Z=[0|Z] gives the exact all-zero stream using native unification but changes the zeros algorithm (R). Selecting the finite singleton before continuing that stream supplies a fair any-one merge; the required case-order change would also be R (rule 4). No generic scheduler or finite-domain truncation is necessary. This is a structural expressibility judgement; that successful reformulation is not supplied as a program-of-record and has not been run. The frozen primary retains P case tokens and its adverse outcomes.'
    else:reason='The four merge cases, their stated disequality guards and the query are transcribed; table/1 is C where used, and dif/2 or the ground \\=/2 guards are P. The answer cap is the fixed harness’s.'
   direction='both unknown initially; staged binding/aliasing' if sub.startswith('P16') else ('forward merge, output m' if sub in ['P15a1','P15a2'] else ('stream merge and position of 9' if sub in ['P15b','P15b2'] else None))
   out.append(dict(configuration=config,subproblem=sub,direction=direction,expressibility=ex,reason=reason))
 return out

def main():
 tokens=tokens_main();ds=list(records());classified={};beh=[];diff=[]
 for f,d in ds:
  es=[]
  for s in d['stages']:
   for a in s['attempts']:es.append(classify_stage(f,d,s,a))
  classified[str(f.relative_to(BASE))]=es
  if d['run']['mode']=='behaviour':beh.extend(es)
 lookup={(e['configuration'],e['instance'],e['program'],e['stage'],e['attempt']):e for e in beh}
 for f,d in ds:
  r=d['run']
  if r['mode']=='behaviour':continue
  for e in classified[str(f.relative_to(BASE))]:
   b=lookup[(e['configuration'],e['instance'],e['program'],e['stage'],e['attempt'])]
   if signature(e)!=signature(b):
    note='Classification differs from the behaviour run; this is an instrumentation/capture difference. The behaviour result remains the result of record.'
    if not e['reached']:note+=' This stage never executes: its replay stops at an earlier stage; no new failure is attributed to it.'
    if e.get('harness_fault'):note+=' Harness fault: unreliable measurements are unavailable.'
    if '.INVALID.' in e['record']:note+=' INVALID solely concerns negative step accounting; answers and outcome axes agree.'
    diff.append(dict(configuration=e['configuration'],instance=e['instance'],program=e['program'],mode=r['mode'],record=e['record'],stage=e['stage'],attempt=e['attempt'],behaviour=b,this_mode=e,note=note,**({'harness_fault':True} if e.get('harness_fault') else {})))
 # Measurement figures from the cost record, with original storage independently labelled.
 mode_lookup={}
 for f,d in ds:
  r=d['run'];mode_lookup[(r['configuration'],r['instance'],Path(r['program']['path']).name,r['mode'])]=(f,d)
 for e in beh:
  measurements={}
  for mode in ['cost','storage']:
   f,d=mode_lookup[(e['configuration'],e['instance'],e['program'],mode)]
   a=d['stages'][e['stage']-1]['attempts'][e['attempt']-1];c=a['computations'][0];ce=classified[str(f.relative_to(BASE))][e['stage']-1]
   measurements[mode]=dict(record=str(f.relative_to(BASE)),agrees_on_classification=signature(ce)==signature(e),harness_fault=bool(ce.get('harness_fault')),measurements_available=ce['reached'] and not bool(ce.get('harness_fault')))
   if mode=='cost' and ce['reached']:
    measurements[mode].update(steps=c['steps'],problem_operations=c['problem_operations'],repeated_work=c['steps'].get('repeated_work'))
   if mode=='storage':
    measurements[mode]['note']='Read this storage run’s vector/alternatives as its own measurements, not proof of behaviour-state identity. Null readings are unavailable. Sampled maxima are not true peaks.'
    if ce.get('harness_fault'):measurements[mode]['note']+=' INVALID step values or missing unreadable events must not be used as zero measurements.'
  e['observations']['measurement_comparison']=measurements
 # No batch P08, and no P13 records/status cases in the scoped record set.
 s_mechanisms=[]
 programs=sorted({(d['run']['configuration'],Path(d['run']['program']['path']).name) for f,d in ds})
 for config,program in programs:
  if config=='session':s_mechanisms.append(dict(configuration=config,program=program,mechanism='wait for an undefined procedure (loaded as part of session, not activated by these programs)',listed_at_phase_4=True,tokens=None,phase_4_declared_tokens=158,token_count_basis='No frozen token TSV for harnesses/swi-prolog/S/session-wait.pl is supplied. The phase-4 declared 158 is kept separately, not relabelled a classifier token count; no re-tokenization was performed.',invoked_in_this_batch=False,count_once_per_configuration=True))
 result=dict(tokens=tokens,outcomes=beh,mode_differences=diff,expressibility=expressibility(tokens),late_definition=[],s_mechanisms=s_mechanisms)
 (OUT/'swi-prolog.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
 (OUT/'equivalence-checks.json').write_text(json.dumps(dict(CHECKS),indent=2)+'\n')
 print('Behaviour entries',len(beh),'mode differences',len(diff),'expressibility',len(result['expressibility']),'S program uses',len(s_mechanisms))
 print('Semantics',dict(collections.Counter(e['semantic'] for e in beh)))
 print('Reached',dict(collections.Counter(e['reached'] for e in beh)))
 print('Simplification',dict(collections.Counter(e['simplification'] for e in beh)))
 print('Equivalence checks',dict(CHECKS))
 print('Mode difference groups',dict(collections.Counter((v['configuration'],v['mode']) for v in diff)))
 return result
if __name__=='__main__':main()
