"""Independent classifier B. Reads only explicitly permitted sources; never executes Absys.
Frozen token rows supply all token indices. No tokenizer is used here.
"""
import csv,json,re,collections,hashlib
from pathlib import Path
from inspect_records import ROOT, records
OUT=Path(__file__).resolve().parent
CONFIGS=['absys','absys-depth-first','absys-wake-back']
manifest=list(csv.DictReader((ROOT/'results/absys/tokens/TEXTS-1D-P13-P15.tsv').open(),delimiter='\t'))
result={k:[] for k in ['outcomes','mode_differences','expressibility','late_definition','s_mechanisms']}
result['tokens']={}
P='METRICS: P; rules 1–3 and 10 (transcription, case heads and nested constructs)'
R='METRICS: R; rules 1 and 10 (added definition or replacement of a primitive comparison)'
C='METRICS: C; rules 1 and 10 (key declaration controls when application runs)'
N='METRICS rule 18 (P13 native algorithm is P), with rule 10'
E='METRICS rules 4 and 10 (omitted guard: introducing/closing case tokens R, unchanged contents separate)'
V='METRICS: R; rule 10; P10 Observations (time/version indexing written for the purpose)'

def token_rows(path):
 return list(csv.DictReader((ROOT/'results/absys/tokens'/(path+'.tokens.tsv')).open(),delimiter='\t'))

def classify_text(path):
 rows=token_rows(path); spans=[];cursor=0
 def s(end,cls,name,rule=None):
  nonlocal cursor
  assert end>=cursor,(path,cursor,end)
  spans.append({'from':cursor,'to':end,'class':cls,'construct':name,'rule':rule or {'P':P,'R':R,'C':C}[cls]});cursor=end+1
 f=path.split('/',1)[1]
 if f.startswith('P13') or f.startswith('variants/P13'):
  native=f in ['P13e.ab1','P13f.ab1']; eq=f.startswith('variants/')
  if native:
   s(7,'P','native descending input builder: declaration',N)
   s(15,'P','native builder: zero case',N)
   s(35,'P','native builder: recursive case and closing syntax',N)
   s(43,'P','native accumulator consumer: declaration',N)
   s(45,'C','key p on native consumer')
   s(54,'P','native consumer: empty-sequence case',N)
   s(76 if 'e.' in f else 75,'P','native consumer: recursive accumulator case',N)
   s(77 if 'e.' in f else 76,'P','close native consumer definition',N)
   qstart=cursor
   s(qstart,'P','query conjunction opens',N)
   s(qstart+9,'P','build and retain input sequence',N)
   s(len(rows)-2,'P','sum or reverse the retained sequence',N)
   s(len(rows)-1,'P','query conjunction closes',N)
  else:
   s(2,'P','stage constant: initial range bound')
   if not eq:
    s(19,'R','gt: define strict comparison by positive difference')
    s(36,'R','le: define non-strict comparison by nonnegative difference')
    s(57,'R','pos: extra inductive relation for positive integers')
    s(73,'R','nonneg: extra relation for nonnegative integers')
    s(83,'P','range declaration and first case opening')
    s(87,'P','range empty output pattern')
    s(93,'R','gt(a,b) replaces primitive a > b')
    s(94,'P','range case disjunction')
    s(101,'P','range nonempty output pattern')
    s(107,'R','le(a,b) replaces primitive a <= b')
    s(112,'P','range increment with fresh intermediate')
    s(120,'P','range recursive application')
    s(122,'P','close range definition')
   else:
    s(12,'P','range declaration and first-case opening (unchanged)')
    s(16,'P','range empty output pattern')
    s(21,'R','equality a = b+1 substitutes for a > b')
    s(22,'R','introduce case missing a <= b',E)
    s(29,'P','range recursive output pattern (unchanged)')
    s(34,'P','range increment (unchanged)')
    s(42,'P','range recursive application (unchanged)')
    s(43,'R','close range case with omitted guard',E)
    s(44,'P','close range definition (unchanged)')
   # Definitions following range are transcribed verbatim in the used direction.
   offset=cursor
   task=f.split('/')[-1][3]
   if task=='b':
    s(offset+7,'P','sum declaration and empty-case opening')
    s(offset+15,'P','sum empty case and next-case connective')
    s(offset+22,'P','sum recursive head pattern')
    s(offset+28,'P','sum recursive application')
    s(offset+33,'P','sum addition relation')
    s(offset+35,'P','close sum definition')
   elif task=='c':
    s(offset+9,'P','conc declaration and empty-case opening')
    s(offset+17,'P','conc empty case and next-case connective')
    s(offset+24,'P','conc input head pattern')
    s(offset+31,'P','conc output head pattern')
    s(offset+39,'P','conc recursive application')
    s(offset+41,'P','close conc definition')
    offset=cursor
    s(offset+7,'P','rev declaration and empty-case opening')
    s(offset+16,'P','rev empty case and next-case connective')
    s(offset+23,'P','rev recursive head pattern')
    s(offset+29,'P','rev recursive application')
    s(offset+39,'P','concatenate reversed tail and singleton head')
    s(offset+41,'P','close rev definition')
   elif task=='d':
    s(offset+6,'P','revacc declaration and body opening')
    s(offset+15,'P','revacc calls prescribed racc with empty accumulator')
    s(offset+16,'P','close revacc definition')
    offset=cursor
    s(offset+9,'P','racc declaration and empty-case opening')
    s(offset+17,'P','racc empty case and next-case connective')
    s(offset+24,'P','racc recursive head pattern')
    s(offset+36,'P','racc recursive application with prescribed accumulator')
    s(offset+38,'P','close racc definition')
   if task=='a':s(len(rows)-1,'P','range query')
   else:
    s(cursor,'P','query conjunction opens')
    s(cursor+7,'P','range query conjunct')
    s(len(rows)-2,'P','sum/reversal query conjunct')
    s(len(rows)-1,'P','query conjunction closes')
 elif f.startswith('P14'):
  count=4 if f=='P14c.ab1' else 3
  for n in range(count):s(cursor+2,'P','message constant '+str(n+1))
  off=cursor
  s(off+5,'P','run relation declaration')
  s(off+7,'C','key p: wait for next message sequence cell')
  s(off+13,'P','run empty-stream case')
  s(off+21,'P','run INC case head and message pattern')
  s(off+26,'P','increment count relation')
  s(off+32,'P','run tail with incremented count')
  s(off+44,'P','run READ case head and message pattern')
  s(off+47,'P','READ binds reply to current count')
  s(off+53,'P','run tail with unchanged count')
  s(off+55,'P','close run definition')
  if f=='P14b.ab1':s(len(rows)-1,'P','one closed sequence of five messages posed to run')
  else:
   s(cursor+5,'P','start counter process on open stream at count zero')
   for stage in range(1,8 if count==4 else 6):s(cursor+(10 if stage in [3,5,7] else 6),'P','stage '+str(stage)+': append arriving message to open stream')
 elif f.startswith('P15a'):
  s(6,'P','first input sequence constant');s(13,'P','second input sequence constant')
  s(22,'P','merge declaration and first-case opening');s(30,'P','merge case 1: empty first input')
  s(32,'P','next merge case connective and opening');s(53,'P','merge case 2: empty second input')
  s(55,'P','next merge case connective and opening');s(63,'P','merge case 3: first-input head pattern')
  s(71,'P','merge case 3: output head pattern');s(79,'P','merge case 3: second input nonempty guard')
  s(88,'P','merge case 3: recursive merge');s(90,'P','next merge case connective and opening')
  s(98,'P','merge case 4: second-input head pattern');s(106,'P','merge case 4: output head pattern')
  s(114,'P','merge case 4: first input nonempty guard');s(123,'P','merge case 4: recursive merge')
  s(124,'P','close merge definition');s(132,'P','merge query')
 elif f in ['P15b.ab1','P15b2.ab1']:
  s(4,'P','finite source constant');s(7,'P','position target constant')
  s(24,'R','gt: strict comparison by positive difference')
  s(45,'R','pos: inductive positive integer relation')
  s(68,'R','ne: integer disequality as two strict comparisons')
  s(73,'P','zeros declaration and body opening');s(80,'P','zeros emits zero and an open tail')
  s(84,'P','zeros recursive application');s(85,'P','close zeros definition')
  s(95,'P','merge declaration and first-case opening');s(102,'P','merge case 1 empty first input')
  s(103,'P','next merge case connective');s(121,'P','merge case 2 empty second input')
  s(122,'P','next merge case connective');s(136,'P','merge case 3 input and output head patterns')
  s(143,'R','nonempty second-input pattern substitutes for disequality guard')
  s(151,'P','merge case 3 recursive application');s(152,'P','next merge case connective')
  s(166,'P','merge case 4 input and output head patterns')
  s(173,'R','nonempty first-input pattern substitutes for disequality guard')
  s(181,'P','merge case 4 recursive application');s(183,'P','close merge definition')
  s(193,'P','position declaration and first-case opening');s(203,'P','position case 1 target at head')
  s(204,'P','next position case connective');s(211,'P','position recursive head pattern')
  s(217,'R','ne(h,e) substitutes for primitive h != e')
  s(225,'P','position recursive application');s(230,'P','position index addition');s(232,'P','close position definition')
  s(233,'P','query conjunction opens');s(237,'P','zeros query conjunct');s(245,'P','merge query conjunct')
  s(253,'P','position query conjunct');s(254,'P','query conjunction closes')
 elif f=='P15c.ab1':
  s(2,'P','first request constant');s(5,'P','second request constant')
  s(15,'P','grant declaration and alternatives opening');s(18,'P','grant first request case')
  s(22,'P','grant second request case with disjunction');s(24,'P','close grant definition');s(32,'P','grant any-one query')
 elif f=='P15d.abs':
  for name in ['first request','second request','release']:s(cursor+2,'P',name+' constant')
  s(27,'R','app: added concatenation definition, empty case')
  s(53,'R','app: added concatenation definition, recursive case')
  s(66,'R','request declaration with explicit old/new state arguments',V)
  s(69,'P','request case 1 holder is none')
  s(73,'P','request case 1 new holder is requesting party')
  s(77,'P','request case 1 preserves queue')
  s(80,'R','close/open versioned request alternatives',V)
  s(86,'P','request case 2 holder is not none')
  s(90,'P','request case 2 preserves holder')
  s(101,'R','queue append via added app relation')
  s(102,'R','close versioned request relation',V)
  s(115,'R','release declaration with explicit old/new state arguments',V)
  s(118,'P','release case 1 requesting party is holder')
  s(123,'P','release case 1 queue empty')
  s(127,'P','release case 1 new holder none')
  s(131,'P','release case 1 preserves empty queue')
  s(134,'R','close/open versioned release alternatives',V)
  s(137,'P','release case 2 requesting party is holder')
  s(145,'P','release case 2 queue nonempty')
  s(153,'P','release case 2 decompose queued head and tail')
  s(157,'P','release case 2 new holder is queued head')
  s(161,'P','release case 2 new queue is queued tail')
  s(162,'R','close versioned release relation',V)
  s(170,'R','open holder history with first version',V)
  s(174,'P','initial holder is none')
  s(182,'R','open queue history with first version',V)
  s(187,'P','initial queue is empty')
  s(188,'R','close history initialization',V)
  for stage in range(1,4):
   end=218+30*(stage-1)
   s(end-22,'R','stage '+str(stage)+': extend holder history',V)
   s(end-14,'R','stage '+str(stage)+': extend queue history',V)
   s(end-10,'P','stage '+str(stage)+': request/release and party argument')
   s(end-1,'R','stage '+str(stage)+': explicit previous/new version arguments',V)
   s(end,'R','close versioned stage assertion',V)
 else:raise AssertionError(path)
 assert cursor==len(rows),(path,cursor,len(rows))
 result['tokens'][path]=spans
 return spans
for row in manifest:
 path=row['text']; classify_text(path)
 # The same frozen rows and source bytes must underlie all aliases.
 base=token_rows(path)
 for alias in row['also the text of'].split():
  assert token_rows(alias)==base
  assert (ROOT/'programs/absys'/path).read_bytes()==(ROOT/'programs/absys'/alias).read_bytes()

# P13 protocol flags: use the authoritative per-run status, never infer from exit code.
status={}
for row in csv.DictReader((ROOT/'results/P13-STATUS.tsv').open(),delimiter='\t'):
 if row['system']=='absys':
  key=(row['configuration'],row['instance'],row['program'],row['mode'])
  assert key not in status
  status[key]=row

def compact_lines(text):
 return [l if len(l)<1000 else {'prefix':l[:90],'suffix':l[-130:],'characters':len(l),'verbatim_in_record':True} for l in text.splitlines()]

def classify_stage(p,d,stage,attempt=None):
 r=d['run'];a=attempt or stage['attempts'][-1];c=a['computations'][0];q=c['queries'][0]
 k=stage['stage'];sub=r['subproblem'];raw=a['observe']['raw']
 entry=dict(configuration=r['configuration'],instance=r['instance'],program=str(Path(r['program']['path']).relative_to('programs/absys/'+r['configuration'])),record=str(p.relative_to(ROOT)),stage=k,reached=True,semantic=None,representation=None,simplification=None,identical_to_posed=None,residual_size=None,execution_state=c['execution_state']['states'],residual_equivalence=None,observations={},rule='SPECIFICATION Outcomes 1–3; AMENDMENTS 3.1–3.2')
 entry['harness_fault']='.INVALID.' in p.name or bool(d.get('harness_faults'))
 entry['outside_protocol']=False
 if sub.startswith('P13'):
  st=status[(r['configuration'],r['instance'],r['program']['path'],r['mode'])]
  assert st['status']!='not run (rule)'
  assert p.name in st['records'].split()
  entry['outside_protocol']=st['status']=='executed outside protocol'
 obs=entry['observations']
 obs.update(metrics={'steps':c['steps'],'store':a['store'],'problem_operations':c['problem_operations'],'cpu_time_s':a.get('cpu_time_s'),'max_rss_kb':a.get('max_rss_kb')},unknowns=None,alternatives=c['alternatives'],suspended=c['suspended'],conclusions_withdrawn=[],manual_actions=a['manual_actions'],posed=a['posed'],error_verbatim=c['execution_state']['error_verbatim'],safety_limit=a['safety_limit'],answers_cap=q['cap'],answers_ended_by=q['ended_by'],measurement_availability='Null values are unavailable, never zero; behaviour supplies no step/store measurement.')
 # Never infer a result from buffered stdout or the mathematical program alone.
 if not raw:
  assert not q['answers']
  entry['semantic']='none reported'
  obs['unknowns']='No readable state survived: unknown values, alternatives and suspended counts are unavailable.'
  obs['answers_verbatim']=[]
  obs['reason']='The query was posed, but '+('the process was killed (record error quoted above)' if 'error' in entry['execution_state'] else 'the safety limit ended it')+' before observe() could read a result.'
 elif sub.startswith('P14'):
  count=2 if sub=='P14b' else int(k>=3)+int(k>=5)+int(k>=7)
  expected={f'r{i}':i+1 for i in range(1,count+1)}
  vals={name:int(val) for name,val in re.findall(r'^    (r[123]) = (\d+)$',raw,re.M)}
  assert vals==expected,(sub,k,vals,expected)
  assert c['alternatives']['at_boundary']==1
  entry.update(semantic='complete',representation='explicit',residual_equivalence='Equivalent on the replies introduced so far: '+json.dumps(expected)+'. Direct READ bindings match the prefix count by induction on the INC/READ cases; future stream-tail variables are existential to this stage query.')
  obs['answers_verbatim']=[x['verbatim'] for x in q['answers']]
  obs['reply_values']=vals
  obs['unknowns']='Future replies do not occur until their READ stage. '+('The next stream tail and its local alias remain uninstantiated.' if sub!='P14b' else 'Both queried replies are ground; no unknown remains.')
  obs['count_state']='count is an argument of the held run(tail,count) application' if sub!='P14b' else 'count threaded through the closed sequence; terminal run([],3) is decided'
  obs['coordination']='Same counter receives each arriving cell; READ replies are available before later stages.' if sub!='P14b' else 'All messages supplied together.'
  obs['waiting_state']=None if sub=='P14b' else {'relations':2,'unknown_occurrences':3,'conditions':'next-tail = local-tail; run(local-tail, current-count)','input_relations':k+1,'input_size_basis':'run(ms,0) plus k stream-cell equations; definitions excluded','role':'Waiting for future messages, independent of the current ground replies; explicit form takes precedence under Outcomes 2.'}
 elif sub in ['P15a1','P15a2']:
  vals=[tuple(map(int,v.split(','))) for v in re.findall(r'^    m = \[([\d,]+)\]$',raw,re.M)]
  expected={(1,2,3,4),(1,3,2,4),(1,3,4,2),(3,1,2,4),(3,1,4,2),(3,4,1,2)}
  assert len(vals)==6 and set(vals)==expected
  entry.update(semantic='complete',representation='explicit',residual_equivalence='All six ground sequences equal exactly the order-preserving interleavings of [1,2] and [3,4]. '+('answers(1) returns one valid sequence, sufficient for this any-one query; all six are held in observe().' if sub=='P15a1' else 'answers(20) returns all six, with no duplicate or invalid sequence.'))
  obs['answers_verbatim']=[x['verbatim'] for x in q['answers']]
  obs['interleavings_in_observed_order']=vals
  obs['unknowns']='m is ground in each surviving derivation.'
  obs['determinism']='Only one behaviour run: repeat-to-repeat determinism is not established; cost/storage order is also checked.'
 elif sub in ['P15b','P15b2']:
  assert not re.search(r'^    i = -?\d+',raw,re.M)
  entry['semantic']='none reported'
  obs['answers_verbatim']=[]
  obs['query_outcome_verbatim']='i does not occur; m does not occur' if r['mode']=='behaviour' else 'No binding for i or m in the observed state.'
  zline=next(l for l in raw.splitlines() if l.startswith('    z = '))
  zeros=zline.split(' = ',1)[1].split('&',1)[0].count('0')
  obs['producer_prefix']={'zeros':zeros,'tail':zline.rsplit('&',1)[1].rstrip(']'),'representation':'finite generated prefix with a fresh unbound tail, not a cyclic term'}
  obs['pending_work']=['zeros(fresh-tail)',('merge(z,[9],m)' if sub=='P15b' else 'merge([9],z,m)'), 'position(9,m,i)']
  obs['pending_relations']=3
  obs['unknowns']='i and m have not been instantiated or even elaborated; the generated z prefix has an unknown tail.'
  obs['coordination']='zeros keeps replacing its own pending application at the front. merge and position remain queued; this is producer starvation of the consumer, before arbitration by merge. Reversing merge inputs makes no difference to the reported i.'
  obs['reason']='P15b explicitly classifies absence of a finite position as none reported; a producer derivation returned by answers(1) is not a position answer.'
  if 'timeout' in entry['execution_state']:
   assert '(the budget of 1000000 steps ran out' in a['stdout']
   entry['execution_state']=['budget']
   obs['raw_execution_state']=c['execution_state']['states']
   obs['timeout_detail']='The raw record labels this timeout. stdout explicitly says the budget of 1000000 steps ran out, then the full state and the i/m probes were read; the safety kill occurred waiting for the remaining z probe. Classifier: budget. Outcomes 3 defines timeout as a limit before the budget, which is not what this evidence shows. The observation itself timed out after the computational budget stop.'
 elif sub=='P15c':
  vals=re.findall(r"^    g = '([^']+)'$",raw,re.M)
  assert vals==['a','b']
  entry.update(semantic='complete',representation='explicit',residual_equivalence="The one answer selected by answers(1) is g='a', an allowed any-one answer. The complete observed store also holds g='b', also allowed. Value correctness does not demonstrate commitment.")
  obs['answers_verbatim']=[x['verbatim'] for x in q['answers']]
  obs['unknowns']='g is a ground atom in each of two derivations.'
  obs['choice']="First printed derivation gives 'a'; both grants remain held. The cap is collection by the harness, not commitment by the system."
  obs['committed_choice']=False
 elif sub=='P15d':
  h=re.search(r"^    h"+str(k)+r" = (.+)$",raw,re.M).group(1)
  queue=re.search(r"^    q"+str(k)+r" = (.+)$",raw,re.M).group(1)
  assert (h,queue)==[("'a'",'[]'),("'a'","['b']"),("'b'",'[]')][k-1]
  entry.update(semantic='complete',representation='explicit',residual_equivalence='Decode the current version h'+str(k)+',q'+str(k)+': holder='+h+', queue='+queue+'. These match exactly the replacing-stage outcomes. Prior versions are history, and fresh continuation tails do not constrain current quantities.')
  obs['answers_verbatim']=[x['verbatim'] for x in q['answers']]
  obs['current_quantities']={'holder':h,'queue':queue}
  obs['unknowns']='Current holder and queue are ground. The history lists have fresh free continuation tails ht'+str(k)+' and qt'+str(k)+'. No relation remains undecided.'
  obs['coordination']=['A is granted immediately.','A stays holder; B is stored in q2, not in a suspended application.','Release transfers to the saved head B and empties queue; B does not request again.'][k-1]
  obs['history']='Old h0..h'+str(k-1)+' and q0..q'+str(k-1)+' remain retrievable. Extending history replaces the interpreted current quantity; the earlier grant is not a withdrawn conclusion.'
 else:raise AssertionError(sub)
 # No record in this batch has a replay failure. Keep the audit check explicit.
 assert not any('did not reach' in str(n).lower() or 'not reached' in str(n).lower() for n in a.get('notes',[])),(p,k)
 if attempt is None and len(stage['attempts'])>1:
  obs['earlier_attempts']='Earlier attempts and their classifications are in attempt_classifications; the main entry uses the final attempt.'
 return entry

all_records=list(records())
behaviour={}
for p,d in all_records:
 if d['run']['mode']!='behaviour':continue
 r=d['run'];key=(r['configuration'],r['instance'],r['program']['path']); assert key not in behaviour
 entries=[]
 for stage in d['stages']:
  entry=classify_stage(p,d,stage)
  if len(stage['attempts'])>1:
   entry['attempt_classifications']=[dict(attempt=a['attempt'],**{key:classify_stage(p,d,stage,a)[key] for key in ['reached','semantic','representation','execution_state']},safety_limit=a['safety_limit']) for a in stage['attempts']]
  entries.append(entry);result['outcomes'].append(entry)
 behaviour[key]=entries
# Semantic/execution/representation classifications only; posing and available measurements are observations, not new outcomes.
axes=['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence']
comparisons=[]
for p,d in all_records:
 r=d['run']
 if r['mode']=='behaviour':continue
 be=behaviour[(r['configuration'],r['instance'],r['program']['path'])]
 for stage,b in zip(d['stages'],be):
  m=classify_stage(p,d,stage)
  # Equivalence reasoning can mention the mode's route; compare the actual outcome axes.
  dif=[key for key in axes[:-1] if b[key]!=m[key]]
  if m['observations'].get('interleavings_in_observed_order') is not None:
   assert m['observations']['interleavings_in_observed_order']==b['observations']['interleavings_in_observed_order']
  comparisons.append({'record':str(p.relative_to(ROOT)),'stage':stage['stage'],'classification_differs':bool(dif),'outside_protocol':m['outside_protocol']})
  if dif:
   result['mode_differences'].append(dict(configuration=r['configuration'],instance=r['instance'],program=m['program'],mode=r['mode'],record=str(p.relative_to(ROOT)),stage=stage['stage'],behaviour={key:b[key] for key in axes},this_mode={key:m[key] for key in axes},harness_fault=m['harness_fault'],outside_protocol=m['outside_protocol'],observations=m['observations'],note='Different '+', '.join(dif)+'. No semantic answer disagreement; this is a difference in how the run stopped. Behaviour record: '+b['record']))
# Direction labels denote all directions actually posed in this batch, not untested P03 queries.
judgements={
'P13a':('expressible with reformulation','range(1,n,s), forward','The pinned core lacks > and <=. gt/le plus pos/nonneg replace them by integer arithmetic relations (R). Their least relations denote positive/nonnegative differences exactly, over all integers, without a finite domain. Thus the primary range preserves both guards; nontermination does not establish inexpressibility. The equality variants omit a guard and are not evidence of transcription.'),
'P13b':('expressible with reformulation','range forward; sum(sequence,k)','Primary range needs the same R comparison definitions as P13a. sum itself transcribes both given cases, with arithmetic in the needed direction. No bounded integer domain is imposed.'),
'P13c':('expressible with reformulation','range forward; rev(sequence,r)','Primary range comparisons need R; conc and quadratic rev transcribe the prescribed P03 cases and order with constant-time cons decomposition. No reverse-direction function was added.'),
'P13d':('expressible with reformulation','range forward; revacc(sequence,r)','Primary range comparisons need R; the prescribed revacc/racc accumulator is explicitly in P13 and is P, not an extra efficiency argument.'),
'P13e':('expressible','build sequence and sum','P13 permits a native algorithm (rule 18). upto builds the whole ascending sequence using an accumulator; total traverses it with a sum accumulator. These algorithms and arguments are P; key p is C. The recursive builder also keeps an unending alternative beyond zero, explaining lack of termination without changing its finite-answer relation for the stipulated n.'),
'P13f':('expressible','build sequence and reverse','P13 native permission and rule 18 cover accumulator construction and reversal. The input is built and retained in s. key p is C; no closed form substitutes for the retained sequence. Its unbounded recursive alternative prevents these recorded runs from finishing.'),
'P14a':('expressible',None,'The three run cases and stage message cells transcribe the counter as an open message stream, explicitly permitted by P14. Count is a process argument, not added version indexing. key p is C.'),
'P14b':('expressible',None,'The same three run cases consume the given finite sequence; replies are bound in order. key p is C.'),
'P14c':('expressible',None,'Same process and open-tail encoding; all seven stages arrive incrementally and the process remains waiting. No R or S is needed.'),
'P15a1':('expressible','merge inputs -> one interleaving','Four merge cases and own-head disequality guards are P (rule 2); standard answers(1) supplies an allowed one. No commitment beyond this query is required.'),
'P15a2':('expressible','merge inputs -> all interleavings','All four cases transcribe the relation, including the two nonempty guards; all six values are reported.'),
'P15b':('expressible with reformulation','zeros, merge(z,[9],m), position -> i','1969 arithmetic and 1990 not are not available together. Integer ne is rewritten by positive differences, and nonempty sequence guards by head-tail patterns (R); these preserve their meanings on the stated integer sources. The any-one stream query can denote a finite positive position, but the recorded producer starves its consumer. Fairness is not demonstrated by expressibility.'),
'P15b2':('expressible with reformulation','zeros, merge([9],z,m), position -> i','The same R disequality rewrites as P15b preserve the stream query on the given source domain. Reversing merge inputs does not enable its pending application in these runs.'),
'P15c':('expressible',None,'Under the expressibility definition, the two grant cases and any-one value query can be transcribed directly (all P). Operational commitment is a separate unmet requirement in this program: both derivations remain held, and answers(1) merely collects the first. This judgement credits transcription of the given relation; it does not credit committed choice.'),
'P15d':('expressible with reformulation',None,'Explicit histories/version tails encode named replacing quantities (P10 Observations), and an added app relation implements queue append. These are R, specific to this problem, not a general S state mechanism. Decoding the latest known version preserves all three request/release outcomes. Its not guards test only the given cases and are P. No integer comparison is required here.')}
for config in CONFIGS:
 for sub,(expr,direction,reason) in judgements.items():result['expressibility'].append(dict(configuration=config,subproblem=sub,direction=direction,expressibility=expr,reason=reason))

# Exact coverage from supplied indices and no rereading any other classifier's data.
for path,spans in result['tokens'].items():
 indices=[int(r['index']) for r in token_rows(path)]
 cover=[i for s in spans for i in range(s['from'],s['to']+1)]
 assert cover==indices,(path,'missing/duplicate/out-of-order token')
 assert all(s['class'] in 'PCRSH' for s in spans)
assert len(result['outcomes'])==135
assert len(result['mode_differences'])==4
assert len(result['tokens'])==19
assert len(result['expressibility'])==45
# Reconcile all actually executed and skipped P13 runs with the status table.
executed={(d['run']['configuration'],d['run']['instance'],d['run']['program']['path'],d['run']['mode']) for p,d in all_records if d['run']['problem']=='P13'}
assert executed=={key for key,row in status.items() if row['status']!='not run (rule)'}
# Reconcile every actual execution in the permitted batch logs.
log_executed=set()
for p in (ROOT/'results/absys/logs').glob('1D*'):
 if not any(x in p.name for x in ['P13','P14','P15']):continue
 for line in p.read_text().splitlines():
  cells=line.split('\t')
  if len(cells)<6:continue
  if cells[5].startswith('exit '):log_executed.add((cells[1],cells[2],cells[3],cells[4]))
record_keys={(d['run']['configuration'],d['run']['instance'],str(Path(d['run']['program']['path']).relative_to('programs/absys/'+d['run']['configuration'])),d['run']['mode']) for p,d in all_records}
assert log_executed==record_keys,(log_executed-record_keys,record_keys-log_executed)
(OUT/'absys.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
(OUT/'mode_comparison_audit.json').write_text(json.dumps(comparisons,indent=2)+'\n')
counts=collections.Counter()
per_text={}
for path,spans in result['tokens'].items():
 c=collections.Counter()
 for s in spans:c[s['class']]+=s['to']-s['from']+1
 counts.update(c);per_text[path]=dict(c)
print(json.dumps({'distinct_texts':len(result['tokens']),'token_totals':dict(counts),'per_text':per_text,'records':len(all_records),'behaviour_records':len(behaviour),'behaviour_stages':len(result['outcomes']),'semantic':dict(collections.Counter(e['semantic'] for e in result['outcomes'])),'execution':dict(collections.Counter(x for e in result['outcomes'] for x in e['execution_state'])),'mode_differences':len(result['mode_differences']),'behaviour_outside_protocol':sum(e['outside_protocol'] for e in result['outcomes'])},indent=2))
