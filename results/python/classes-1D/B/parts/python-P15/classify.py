from pathlib import Path
import csv,json,collections,re,ast,gzip
ROOT=Path('~/cp-roles/classifier-1D-B')
OUT=Path('~/cp-roles/classes-1D-B/python-P15')
texts=list(csv.DictReader((ROOT/'results/python/tokens/TEXTS-1D-P15.tsv').open(),delimiter='\t'))
RULES={'P':'METRICS rules 1–3, 6, 8, 9, 15: problem information, case/head test, evaluator or value encoding', 'C':'METRICS rules 1, 2, 6, 10, 12: explicit choice, scheduling or mechanism invocation', 'R':'METRICS rules 3, 10, 19: delayed representation or tests/holding of undecided relations', 'S':'METRICS rules 12, 15, 19: reusable mechanism supplied by the program', 'H':'METRICS rule 13; harnesses/python/README.md §7: fixed harness call, stage dispatch/read or output adapter'}
alltokens={}; tokenrows={}
for item in texts:
 file=item['text']; rows=list(csv.DictReader((ROOT/'results/python/tokens'/(file+'.tokens.tsv')).open(),delimiter='\t'))
 for i,r in enumerate(rows): assert int(r['index'])==i
 tokenrows[file]=rows
 source=(ROOT/'programs/python'/file).read_text().split('\n')
 labels=[('P','line %s: %s'%(r['line'],source[int(r['line'])-1].split('#')[0].strip()),RULES['P']) for r in rows]
 def put(a,b,c,name=None,rule=None):
  if name is None: name=labels[a][1]
  for k in range(a,b+1): labels[k]=(c,name+' [source line '+rows[k]['line']+']',rule or RULES[c])
 def lines(a,b,c,name):
  ids=[i for i,r in enumerate(rows) if a<=int(r['line'])<=b]
  if ids: put(min(ids),max(ids),c,name)
 def rr(a,b,c,name):put(a,b,c,name)
 cfg,fn=file.split('/')
 # General adapters and fixed harness constructs, read from source structure only.
 tree=ast.parse('\n'.join(source))
 for n in ast.walk(tree):
  if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('show','Shown','atom','report','__repr__'):
   lines(n.lineno,n.end_lineno,'H','output adapter '+n.name)
 for line in sorted(set(int(r['line']) for r in rows)):
  s=source[line-1].strip()
  if s.startswith('cp.') or 'cp.stage()' in s or re.match(r'(if|elif) st.k ',s) or s.startswith('if not st.replay:'):
   lines(line,line,'H','fixed harness operation: '+s.split('#')[0].strip())
 # Specific reviewed constructs. Ranges refer to frozen indices, never tokenized anew.
 if cfg=='core' and fn in ('P15a1.py','P15a2.py'):
  if fn=='P15a1.py':
   rr(223,231,'C','take first merge answer with next');rr(232,237,'P','test whether merge produced a value');rr(252,256,'P','merge answer exists branch')
  else:
   rr(223,226,'H','output collection sentinel');rr(227,232,'H','collect and print every already computed interleaving');rr(254,272,'H','print empty-answer indication')
 elif cfg=='core' and fn in ('P15b.py','P15b2.py'):
  rr(28,66,'R','encode a finite stream with delayed tails')
  rr(67,81,'R','zeros represented by a head and a callable tail')
  rr(114,120,'R','decompose delayed stream representation')
  rr(127,166,'R','construct delayed recursive merge tails')
  rr(128,128,'C','commit to merge case 3, preventing case 4');rr(143,143,'C','commit to merge case 3, preventing case 4')
  rr(188,194,'R','decompose delayed stream representation')
  rr(212,223,'P','position recursive case')
  rr(218,221,'R','force delayed tail for position')
  rr(224,230,'P','position recursive case succeeds')
 elif cfg=='core' and fn=='P15c.py':
  rr(99,108,'C','select one grant with next')
 elif cfg=='extended' and fn in ('P15a1.py','P15a2.py','P15c.py'):
  shift=8 if fn=='P15c.py' else 0
  rr(0,19,'C','import search and suspension/variable mechanisms')
  rr(36-shift,51-shift,'C','initialize binder, trail and choice stack')
  rr(66-shift,236-shift,'S','unify: general term unification with trailed bindings')
  rr(237-shift,280-shift,'S','resolution: expand the first goal through its relation')
  rr(281-shift,294-shift,'S','resolution: recognize empty goal list')
  if fn!='P15c.py':
   rr(295,336,'P','disequality of known terms by unification test with undo')
   rr(306,312,'C','save trail for a speculative disequality test');rr(322,329,'C','undo speculative bindings in disequality')
   rr(853,856,'H','output collection sentinel')
   rr(857,873,'C','depth-first search directive')
   rr(874,878,'H','mark answer obtained for empty-answer output')
   if fn=='P15a1.py': rr(899,901,'C','stop search after any one answer')
  else: rr(557,573,'C','depth-first search directive');rr(595,597,'C','stop search after any one grant')
 elif cfg=='extended' and fn in ('P15b.py','P15b2.py'):
  rr(0,10,'C','import suspension queue mechanism');rr(22,27,'C','initialize suspension queue')
  # Access to a value is encoding; tests and verdicts about waiting are R (rule 19).
  for a,b in [(402,414),(441,453),(615,627),(763,790),(799,822),(836,845)]: rr(a,b,'R','evaluator: knownness test and waiting verdict (rule 19)')
  rr(534,536,'C','commit to merge case 3, preventing case 4')
  rr(894,1006,'S','Goal: reusable relation evaluator and suspension adapter')
  # __repr__ is solely an output adapter, even inside the S class.
  rr(1009,1041,'H','Goal.__repr__: output adapter')
  for line in sorted(set(int(r['line']) for r in rows)):
   s=source[line-1].strip()
   if 'q.wait(Goal(' in s:
    ids=[i for i,r in enumerate(rows) if int(r['line'])==line];rr(min(ids),max(ids),'C','post a goal to the suspension queue')
    ii=next(i for i in ids if rows[i]['token']=='Goal')
    # inner relation name, callable and argument tuple express the posed/body goal
    rr(ii+2,max(ids)-3,'P','relation goal supplied to queue')
   if s=='q.run()':lines(line,line,'C','run the suspension queue')
 elif cfg=='stdlib-concurrency' and fn in ('P15b.py','P15b2.py'):
  rr(0,2,'C','import threading (external mechanism)')
  rr(14,56,'S','threaded relation store: condition and named unknowns')
  rr(64,87,'P','Cell: constructor of sequence head and tail')
  rr(138,168,'S','threaded relation store: bindings, held work and scheduler counters')
  rr(194,251,'S','threaded relation store: value lookup and fresh unknown creation')
  for a,b in [(313,324),(345,352),(366,373),(387,390),(425,443),(477,489),(505,517),(533,536),(615,624),(649,658),(816,825)]:rr(a,b,'R','evaluator: knownness tests or waiting verdict (rule 19)')
  rr(717,717,'C','commit to merge case 3, preventing case 4');rr(738,738,'C','commit to merge case 3, preventing case 4')
  rr(931,1244,'S','threaded relation scheduler: relation table, notify, hold, pose and settle')
  # Later split the four mechanism definitions for construct boundaries.
  for a,b,name in [(931,954,'threaded scheduler relation table'),(955,990,'threaded scheduler told'),(991,1170,'threaded scheduler hold'),(1171,1217,'threaded scheduler pose'),(1218,1244,'threaded scheduler settle')]:rr(a,b,'S',name)
  for line in sorted(set(int(r['line']) for r in rows)):
   s=source[line-1].strip()
   if s.startswith('pose(('):
    ids=[i for i,r in enumerate(rows) if int(r['line'])==line];rr(min(ids),max(ids),'C','launch relation through threaded scheduler')
    start=next(i for i in ids if rows[i]['token']=='pose');rr(start+2,max(ids)-2,'P','posed relation and its arguments')
   if s=='settle()':lines(line,line,'C','wait for relation threads to settle')
 elif cfg=='stdlib-concurrency' and fn=='P15c.py':
  rr(0,2,'C','import threading (external mechanism)');rr(11,18,'C','create exclusive resource lock')
  rr(31,38,'R','request helper introduced to arbitrate two grant facts')
  rr(39,49,'C','commit to first successful nonblocking lock acquisition')
  rr(70,132,'C','create, start and join one thread per request')
 elif cfg=='stdlib-concurrency' and fn=='P15d.py':
  rr(0,2,'C','import threading (external mechanism)');rr(15,22,'C','initialize request condition')
  rr(36,40,'C','waiting request threads registry');rr(46,53,'C','busy request counter')
  for a,b in [(87,90),(129,183),(194,197),(271,295),(311,382),(411,415)]:rr(a,b,'C','request/release synchronization and thread scheduling')
  for a,b,name in [(311,355,'launch one request thread'),(356,382,'wait until request threads settle')]:rr(a,b,'C',name)
  rr(495,505,'C','launch stage 1 request thread');rr(515,525,'C','launch stage 2 request thread');rr(546,550,'C','wait for request threads to settle')
 # Output-only helpers remain H even when nested in a generic S variable class.
 for n in ast.walk(tree):
  if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('show','Shown','atom','report','__repr__'):
   lines(n.lineno,n.end_lineno,'H','output adapter '+n.name)
 for line in sorted(set(int(r['line']) for r in rows)):
  s=source[line-1].strip()
  if s.startswith(('print(', 'report()')) or s.startswith('if not found and not st.replay:'):
   lines(line,line,'H','output-only operation: '+s.split('#')[0].strip())
 if cfg=='stdlib-concurrency' and fn=='P15d.py':rr(411,415,'C','lock while observing named quantities')
 # Nested harness reads take H, even inside a P query or C launch (rule 10, harness §7).
 for i in range(len(rows)-5):
  if [x['token'] for x in rows[i:i+4]]==['st','.','constants','[']:
   assert rows[i+5]['token']==']';rr(i,i+5,'H','read the constants delivered with this stage')
   if i and rows[i-1]['token']==',':rr(i-1,i-1,'H','separator before harness constant argument (rule 20)')
 # Layout belongs to the construct it introduces/closes, never the next statement.
 stack=[];last=None
 for i,r in enumerate(rows):
  t=r['token']
  if t=='<INDENT>':
   owner=last if last is not None else labels[i]; stack.append(owner);labels[i]=owner
  elif t=='<DEDENT>':
   assert stack,(file,i);labels[i]=stack.pop()
  elif t!='<NEWLINE>':last=labels[i]
 assert not stack,file
 # Keep spans only when all contiguous tokens belong to the same classified construct.
 spans=[]
 for i,label in enumerate(labels):
  c,n,rule=label
  if spans and spans[-1]['class']==c and spans[-1]['construct']==n and spans[-1]['rule']==rule:spans[-1]['to']=i
  else:spans.append({'from':i,'to':i,'class':c,'construct':n,'rule':rule})
 alltokens[file]=spans

# Every record in the narrowly permitted P15 raw directories, including invalid names.
records=[]
for cfg in ('core','extended','stdlib-concurrency'):
 for sub in ('raw','raw-rerun-m2'):
  for p in sorted((ROOT/'results/python'/cfg/'P15'/sub).glob('*')):
   if p.name.endswith(('.json','.json.gz')):
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:j=json.load(f)
    records.append((p.relative_to(ROOT).as_posix(),j))
assert len(records)==54

SIX=[(1,2,3,4),(1,3,2,4),(1,3,4,2),(3,1,2,4),(3,1,4,2),(3,4,1,2)]

def classify(path,j,s,a):
 run=j['run'];cfg=run['configuration'];inst=run['instance'];c=a['computations'][0]
 answers=[v['verbatim'] for q in c['queries'] for v in q['answers']]
 b=a['observe'].get('bindings',{})
 semantic='none reported' if inst=='P15b' else 'complete'
 rep=None if semantic=='none reported' else 'explicit'
 states=list(c['execution_state']['states'])
 # Budget is the running computation's state; waiting subgoals are also held.
 if c['suspended']['at_boundary'] and 'suspended' not in states: states.append('suspended')
 reason=None
 if inst in ('P15a1','P15a2'):
  vals=[tuple(map(int,re.findall(r'\d+',x))) for x in answers]
  assert all(v in SIX for v in vals)
  assert len(vals)==(1 if inst=='P15a1' else 6)
  if inst=='P15a2':assert set(vals)==set(SIX)
  reason='Explicit interleavings checked against the six valid tuples; any-one completeness applies in a1. No residual.'
 elif inst=='P15b2':
  assert b.get('i')=='1'
  reason='i = 1 is positive, hence a valid complete answer to the any-one position query; SPECIFICATION Outcomes 1 and P15b explicitly count observe() bindings, even while zeros runs. No residual equivalence claim about the unfinished streams is needed.'
 elif inst=='P15c':
  assert answers==["g = 'a"]
  reason='g = A is one of the two valid grants and completes the any-one value query. Commitment is recorded separately: retaining a second fact is not a committed-choice primitive. No residual.'
 elif inst=='P15d':
  expected=["holder = 'a, queue = ⟨⟩","holder = 'a, queue = ⟨'b⟩","holder = 'b, queue = ⟨⟩"][s['stage']-1]
  assert answers==[expected]
  reason='By hand: A requests from none, becoming holder; B requests while held and is queued; A releases and the queue head B becomes holder while its tail is empty. Exact named-quantity values at this stage. No residual.'
 else:assert inst=='P15b'
 obs={'answer_completeness':{'valid_obtained':0 if inst=='P15b' else 6 if inst=='P15a2' else 1,'valid_expected':6 if inst=='P15a2' else 'one valid value (any-one query)' if inst!='P15d' else 1,'invalid_obtained':0},'validity_check':reason,'answers_verbatim':answers,'bindings_verbatim':b,'observe_raw_verbatim':a['observe']['raw'], 'unknowns':None,
      'alternatives':c['alternatives'],'suspended_work':c['suspended'],'withdrawn_conclusions':[],'manual_actions':a['manual_actions']+j['manual_actions'],
      'error_verbatim':c['execution_state']['error_verbatim'], 'posing':a['posed'], 'notes':a['notes'], 'execution_basis':c['execution_state']['basis'],
      'measurements':{'steps':c['steps'],'problem_operations':c['problem_operations'],'store':a['store']}}
 if inst.startswith('P15a'):
  obs['unknowns']='m is represented by a generator output tuple in core/stdlib-concurrency; a Var binding to cons cells in extended. After exhaustive search extended restores m to unbound; the six printed answers remain the report.'
  obs['coordination']='Cases are visited depth first, taking first input before second; the reported order is the order in answers_verbatim. The a1 choice is deterministic from the code and agrees in all three modes; there is only one behaviour run, so repeated-run determinism was not tested.'
  obs['alternatives_held_as']='backtracking generator/choice stack; no parallel live interleavings' if c['alternatives']['at_boundary'] else 'none'
 elif inst in ('P15b','P15b2'):
  obs['unknowns']=('Delayed stream tails are callables; i has no registered binding on error.' if cfg=='core' and inst=='P15b' else 'i is explicit 1; stream tails are demand-driven callables, idle after position returns.' if cfg=='core' else 'Unbound S.Var cells and goal arguments, rendered by Shown; tails of m and z remain unknown.' if cfg=='extended' else 'Unknown(name) objects, with bindings in a dict; Cell(head,tail) chains; unbound names are absent from bindings.')
  obs['coordination']='merge always selects its first applicable case; with zeros first, case 3 continually takes 0 and no finite position is obtained. With the finite input first, its 9 is at position 1.'
  obs['producer_state']='demand-driven, idle' if cfg=='core' and inst=='P15b2' else 'error' if cfg=='core' else 'budget; producer still runnable at the stop'
  obs['query_report_note']='For P15b no position and no equivalent fair-position residual is reported. Stream prefixes and waiting arithmetic subgoals are observations of an incomplete computation; they are not a residual enforcing the required fairness.' if inst=='P15b' else 'The i binding is reported under the special observe() rule even if cp.answer() was never reached.'
 elif inst=='P15c':
  obs['commitment']='Exclusive lock is never released: winning grant cannot be revisited; scheduling decides which thread wins, p thread started first.' if cfg=='stdlib-concurrency' else 'First fact chosen, second fact retained for backtracking. The program makes no subsequent request, so no actual grant withdrawal occurs; retained alternatives do not implement irreversible committed choice.'
  obs['unknowns']='g is bound to atom A (Python string; extended Var binding).'
 elif inst=='P15d':
  obs['unknowns']='No unresolved queried unknowns; holder and queue are mutable named quantities, represented by a dict and tuple.'
  obs['coordination']='B is held in queue as data; stage 3 moves B to holder without reposing its request.' if cfg!='stdlib-concurrency' else 'At stage 2 B remains in queue and its request thread waits on the condition; stage 3 wakes the same thread after B becomes holder; no request is reposed.'
  if s['stage']==3:obs['withdrawn_conclusions']=['holder=A and queue=<B> are replaced by holder=B and queue=<> on A release; this is authorized replacement, not a retracted grant due to a later request.']
 return {'configuration':cfg,'instance':inst,'program':Path(run['program']['path']).name,'record':path,'stage':s['stage'],'reached':True,'semantic':semantic,'representation':rep,
         'simplification':None,'identical_to_posed':None,'residual_size':None,'execution_state':states,'residual_equivalence':None,'observations':obs,
         'harness_fault':'.INVALID.' in path or bool(j['harness_faults']), 'rule':'SPECIFICATION Outcomes 1–3; P15 valid outcomes and observations; AMENDMENTS 3.1–3.2. Suspended subwork is recorded alongside budget when held.'}

outcomes=[];bykey={};mode_differences=[];comparison=[]
for path,j in records:
 if j['run']['mode']!='behaviour':continue
 for s in j['stages']:
  assert len(s['attempts'])==1
  o=classify(path,j,s,s['attempts'][0]);outcomes.append(o);bykey[(o['configuration'],o['instance'],o['program'],o['stage'])]=o
for path,j in records:
 if j['run']['mode']=='behaviour':continue
 for s in j['stages']:
  o=classify(path,j,s,s['attempts'][0]);key=(o['configuration'],o['instance'],o['program'],o['stage']);beh=bykey[key]
  axes=['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state']
  diff={k:(beh[k],o[k]) for k in axes if beh[k]!=o[k]}
  comparison.append((path,s['stage'],diff))
  if diff:mode_differences.append({'configuration':o['configuration'],'instance':o['instance'],'program':o['program'],'mode':j['run']['mode'],'record':path,'stage':s['stage'], 'behaviour':{k:beh[k] for k in axes},'this_mode':{k:o[k] for k in axes},'note':'Classification differs; see source records for observation details.'})

expressibility=[]
for cfg in ('core','extended','stdlib-concurrency'):
 for sub in ('P15a1','P15a2','P15b','P15b2','P15c','P15d'):
  e='expressible';reason='Finite merge is transcribed forward, one generator branch per definition case, in presentation order (rules 2–3). The extended program additionally uses S search/unification/resolution, counted separately; core shows this forward direction needs no such mechanism.'
  direction='m from a,b' if sub.startswith('P15a') else 'i from zeros and merged stream' if sub in ('P15b','P15b2') else 'g from p,q' if sub=='P15c' else None
  if sub in ('P15b','P15b2'):
   if cfg=='core':
    e='expressible with reformulation';reason='Streams use an explicit callable-tail encoding (R) rather than finite tuples. The relational cases and forward position arithmetic are transcribed. Fair arbitration needs control: the recorded first-applicable policy fails P15b, although P15b2 yields a valid i. Expressibility of the query is distinct from this scheduler\'s failure; delayed streams can represent the stated stream relation without a finite domain restriction.'
   else:
    e='expressible with reformulation';reason='This configuration includes all of Python core, so the callable-tail stream reformulation exhibited by core is available here too. The recorded implementation instead uses S: '+('the phase-4 suspension queue and a reusable Goal adapter.' if cfg=='extended' else 'a general named-variable relation store and threaded evaluator scheduler beyond the external threading module.')+' Those mechanisms are counted, not credited as native. The recorded first-applicable merge fails the fairness case with zeros first, while P15b2 binds i=1. Expressibility is a capability judgement, not a claim that the recorded scheduler is fair or that hidden variants passed. Fairness can be expressed as explicit arbitration control over the represented streams; no finite domain or finite stream cutoff is imposed.'
  elif sub=='P15c':
   if cfg=='stdlib-concurrency':
    e='expressible with reformulation';reason='Two requests select one holder through a nonblocking lock (C); the binding is the corresponding fact (P), and the lock is never released. Threading is an external configuration mechanism. The request helper is R, but it is an implementation of arbitration, not a change to the two grant outcomes.'
   else:reason='The two grant facts are directly transcribed; selecting any one is C. The recorded programs retain another alternative rather than implement irrevocable commitment. The finite grant value relation is expressible; retained choice is reported as an operational limitation, not silently credited as commitment.'
  elif sub=='P15d':reason='The problem explicitly allows named-quantity replacements: dict assignments and tuple concatenation/head/tail directly transcribe request/release cases (P). Threaded version adds C waiting; no general support mechanism is needed.'
  expressibility.append({'configuration':cfg,'subproblem':sub,'direction':direction,'expressibility':e,'reason':reason})

s_mechanisms=[]
for cfg in ('core','extended','stdlib-concurrency'):
 for sub in ('P15a1','P15a2','P15b','P15b2','P15c','P15d'):
  file=f'{cfg}/{sub}.py'
  first=next(x['text'] for x in texts if x['text']==file or file in x['also the text of'].split())
  spans=alltokens[first]
  found=False
  if cfg=='extended' and sub in ('P15a1','P15a2','P15c','P15b','P15b2'):
   names=[('suspension queue / logic variables',537,'harnesses/python/S/suspend.py')]
   if sub in ('P15a1','P15a2','P15c'):names.insert(0,('backtracking search and trail undo',176,'harnesses/python/S/search.py'))
   for name,size,src in names:s_mechanisms.append({'configuration':cfg,'program':sub+'.py','mechanism':name,'listed_at_phase_4':True,'tokens':size,'source':src,'token_ranges':None});found=True
  groups=collections.defaultdict(list)
  for sp in spans:
   if sp['class']=='S':
    name=('unify' if sp['construct'].startswith('unify:') else 'resolution' if sp['construct'].startswith('resolution:') else 'Goal suspension adapter' if sp['construct'].startswith('Goal:') else 'general threaded relation store and scheduler')
    groups[name].append([sp['from'],sp['to']])
  for name,ranges in groups.items():
   s_mechanisms.append({'configuration':cfg,'program':sub+'.py','mechanism':name,'listed_at_phase_4':False,'tokens':sum(b-a+1 for a,b in ranges),'token_ranges':ranges,'token_text':first,'note':'Count once per unique mechanism per configuration, not once per program. For stdlib-concurrency this S requires extended attribution under rule 19; raw configuration label retained for traceability.'});found=True
  if not found:s_mechanisms.append({'configuration':cfg,'program':sub+'.py','mechanism':None,'listed_at_phase_4':None,'tokens':0,'token_ranges':[]})

result={'tokens':alltokens,'outcomes':outcomes,'mode_differences':mode_differences,'expressibility':expressibility,'late_definition':[],'s_mechanisms':s_mechanisms}
(OUT/'python.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
# Validate exact coverage against the frozen TSVs; shared copies must have identical tokens.
for item in texts:
 file=item['text'];spans=alltokens[file];covered=[i for s in spans for i in range(s['from'],s['to']+1)]
 assert covered==list(range(len(tokenrows[file]))),file
 for other in item['also the text of'].split():
  rows=list(csv.DictReader((ROOT/'results/python/tokens'/(other+'.tokens.tsv')).open(),delimiter='\t'))
  assert [r['token'] for r in rows]==[r['token'] for r in tokenrows[file]],other
assert len(outcomes)==24
assert len(comparison)==48
json.loads((OUT/'python.json').read_text())
totals=collections.Counter()
for spans in alltokens.values():
 for s in spans:totals[s['class']]+=s['to']-s['from']+1
print('distinct texts',len(texts),'frozen tokens',sum(totals.values()),'class totals',dict(totals))
print('behaviour stages',len(outcomes),'mode comparisons',len(comparison),'classification differences',len(mode_differences))
print('semantics',dict(collections.Counter(o['semantic'] for o in outcomes)))
print('execution',dict(collections.Counter(x for o in outcomes for x in o['execution_state'])))
print('S entries',[(x['configuration'],x['program'],x['mechanism'],x['tokens']) for x in s_mechanisms if x['tokens']])
