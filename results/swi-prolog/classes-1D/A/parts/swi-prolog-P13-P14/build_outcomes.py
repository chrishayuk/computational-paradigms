"""Classifies every stage of every P13/P14 record (swi-prolog, batch 1D) and
writes swi-prolog.json together with tokens.json (build_tokens.py).
Read-only over the records."""
import json, glob, os, re, gzip, csv
REPO='~/cp-roles/classifier-1D-A'
OUT='~/cp-roles/classes-1D-A/swi-prolog-P13-P14/'
STATUS={}
for row in csv.reader(open(REPO+'/results/P13-STATUS.tsv'),delimiter='\t'):
    if row and row[0]=='swi-prolog':
        STATUS[row[7]]=(row[5],row[6])
def parse(verb):
    t=re.sub(r'\s*(;|\.)\s*$','',verb.strip()); d={}
    for part in re.split(r',\n',t):
        if ' = ' in part:
            k,v=part.split(' = ',1); d[k.strip()]=v.strip()
    return d
def val(v):
    try: return json.loads(v)
    except Exception: return v
P14V={'P14a':{1:{},2:{},3:{'R1':2},4:{'R1':2},5:{'R1':2,'R2':3}},
      'P14b':{1:{'R1':2,'R2':3}},
      'P14c':{1:{},2:{},3:{'R1':2},4:{'R1':2},5:{'R1':2,'R2':3},6:{'R1':2,'R2':3},7:{'R1':2,'R2':3,'R3':4}}}
def valid(inst,stage):
    sub,_,nn=inst.partition('.n')
    if sub.startswith('P13'):
        n=int(nn); s=list(range(1,n+1)); k=n*(n+1)//2
        return {'P13a':{'S':s},'P13b':{'S':s,'K':k},'P13c':{'S':s,'R':s[::-1]},'P13d':{'S':s,'R':s[::-1]},
                'P13e':{'K':k},'P13f':{'R':s[::-1]}}[sub]
    return P14V[sub][stage]
def expops(sub,n):
    return {'P13a':{'range/1':1,'range/2':n},'P13b':{'range/1':1,'range/2':n,'sum/1':1,'sum/2':n},
            'P13c':{'range/1':1,'range/2':n,'rev/1':1,'rev/2':n,'conc/1':n,'conc/2':n*(n-1)//2},
            'P13d':{'range/1':1,'range/2':n,'revacc/1':1,'racc/2':1,'racc/3':n}}.get(sub)

TABSTORE={}
for f in glob.glob(REPO+'/results/swi-prolog/tabling/P1[34]/raw/*.storage.*.json'):
    rr=json.load(open(f)); qq=rr['stages'][-1]['attempts'][-1]['store']['quantities']
    if qq.get('tables',{}).get('boundary'):
        TABSTORE[(rr['run']['subproblem'],rr['run']['instance'])]=(qq['tables']['boundary'],qq['table_answers']['boundary'],qq['table_space_used_bytes']['boundary'])
def classify(r, st, at):
    run=r['run']; inst=run['instance']; sub=run['subproblem']; cfg=run['configuration']
    prog=os.path.basename(run['program']['path'])
    c=at['computations'][0]; q=c['queries'][0]
    ans=[a['verbatim'] for a in q['answers']]
    V=valid(inst, st['stage'])
    es=c['execution_state']; states=es['states']
    obs=[]; e={}
    sl=at['safety_limit']
    if ans:
        d={k:val(v) for k,v in parse(ans[-1]).items()}
        ok = d==V
        e['semantic']='complete' if ok else 'unsound'
        e['representation']='explicit'
        e['residual_equivalence']=('explicit values; check_answers.py compares the rendered answer with the valid outcome (%s): equal' % (
            ', '.join('%s = %s'%(k,('<1..%d>'%len(v) if v==list(range(1,len(v)+1)) else '<%d..1>'%len(v)) if isinstance(v,list) else v) for k,v in V.items()) or 'no unknowns: "true"')) if ok else 'differs from the valid outcome'
        e['execution_state']=list(states)
        if len(ans)!=1: obs.append('%d answers'%len(ans))
        if ans[-1].rstrip().endswith(';') or (at['print'] or '').rstrip().endswith('false.'):
            obs.append("one answer; it left a choicepoint (the toplevel rendering offers ';'), the harness asked for another and the request failed ('false.'), so no alternative is held at the boundary (finished)")
        else:
            obs.append('one answer, without a choicepoint (rendered with a full stop); no alternative held')
    else:
        if es['error_verbatim'] and 'HARNESS FAULT' in es['error_verbatim']:
            e.update(semantic='none reported',representation=None,execution_state=['error'],
                     residual_equivalence=None)
            obs.append('no answer; the process ended by %s with no SWI-Prolog message (exit status %s, stderr empty), max RSS %s kB, %s s CPU; the record\'s basis reads "HARNESS FAULT: no end event for the computation", but harness_faults is empty and the record validated (not *.INVALID.json); read as an error of the run (the process was killed, most likely out of memory), recorded verbatim: %r' % (at['exit']['signal'], at['exit']['status'], at['max_rss_kb'], at['cpu_time_s'], es['error_verbatim']))
        elif 'error' in states:
            e.update(semantic='none reported',representation=None,execution_state=['error'],residual_equivalence=None)
            obs.append('no answer; error, verbatim: %r' % es['error_verbatim'].split('% term:')[0].strip())
        elif 'timeout' in states:
            e.update(semantic='none reported',representation=None,execution_state=['timeout'],residual_equivalence=None)
            b=at['observe'].get('bindings') or {}
            held=[]
            for k,v in b.items():
                vv=val(v); held.append('%s = %s'%(k, ('<1..%d> (equal to the valid s)'%len(vv) if vv==V.get(k) and isinstance(vv,list) else v[:40])))
            obs.append('no answer before the fixed 600 s safety limit (no rerun, QUESTIONS Q11; %s steps of the 10^8 budget); observe() at the timeout read %s, R unbound: the input sequence was built and rev had not finished; this held binding of s is recorded as an observation, not as an answer to the query' % (c['steps']['restated'], '; '.join(held) or 'nothing'))
        elif q['ended_by']=='exhausted' and states==['finished']:
            e.update(semantic='unsound',representation=None,execution_state=['finished'],residual_equivalence='reports that there are no solutions (false.) where exactly one exists')
            obs.append('the posed goal failed ("false.") after %s steps, problem operations %s' % (c['steps']['restated'], json.dumps(c.get('problem_operations'))))
        else:
            raise Exception('unhandled %s %s'%(inst,states))
    e.update(simplification=None, identical_to_posed=None, residual_size=None)
    ops=c.get('problem_operations')
    if sub.startswith('P13'):
        n=int(inst.split('.n')[1])
        eo=expops(sub,n)
        if ops is not None and eo:
            obs.append('problem operations %s: %s the problem\'s counts' % (json.dumps(ops,sort_keys=True), 'equal to' if ops==eo else 'not equal to (stopped part way)'))
        u=lambda v,unit='': 'unavailable' if v is None else '%s%s'%(v,unit)
        obs.append('steps (inferences) %s; CPU time %s; max RSS %s' % (u(c['steps']['restated']), u(at['cpu_time_s'],' s'), u(at['max_rss_kb'],' kB')))
    sus=c['suspended']
    obs.append('unknowns left unknown: %s' % ('none' if e['semantic']=='complete' else ('R (unbound at the stop)' if e['execution_state']==['timeout'] else 'all: nothing was reported')))
    obs.append('suspended work: %s attributed variable(s) reachable from the unknowns' % sus['at_boundary'] if sus['at_boundary'] is not None else 'suspended work: unavailable (not read)')
    if cfg=='tabling' and sub in ('P13a','P13b','P13c','P13d','P14b') and e['semantic']=='complete':
        sq=TABSTORE.get((sub,inst))
        obs.append('store retained after the answer: the answer tables of the tabled relations, one per call variant' + (' (storage run, at the boundary: %s tables, %s answers, %s bytes of table space)' % sq if sq else ''))
    e['observations']=obs
    return e

def p14_obs(r, st, at, e, prog):
    run=r['run']; cfg=run['configuration']; sub=run['subproblem']; k=st['stage']
    o=[]
    engine='engine' in prog
    if cfg=='session':
        o.append('posed %s into the one engine of the session (no restart cost); %s' % ('fresh' if k==1 else 'incrementally', 'answers on a separate run of stages 1..%d (collected_on separate-run); the incremental computation\'s own state: %s' % (k, '; '.join(at.get('notes') or [])) if at['computations'][0]['queries'][0].get('collected_on')=='separate-run' else 'answers collected in the incremental computation itself (last stage)'))
    else:
        if k>1: o.append('posed by reposing stages 1..%d in a fresh process (restart cost %s steps, in-run)' % (k, at['computations'][0]['steps']['restart_cost']))
    if sub in ('P14a','P14c'):
        if engine:
            o.append('the count is a process\'s state: the counter engine, created at stage 1 holding 0, waits in engine_yield/1 between messages and takes the next with engine_fetch/1; one engine held, waiting for the next message (the program\'s suspended process)')
        else:
            o.append('the count is a value replaced: the fact count(C) in the database, replaced by retractall/assertz at each INC' + ('' if cfg=='session' else '; in a reposed run it is recomputed from all the messages so far by the replay'))
        if k==3: o.append('r1 reported at stage 3, before later messages: R1 = 2')
        if sub=='P14c': o.append('the stream stays open: no stage closes it; ' + ('the session engine persists and receives the next stage' if cfg=='session' else 'the computation finishes each stage and the next is a restart (reposed)'))
    else:
        o.append('one stage: run/2 over the whole sequence, the count carried as run\'s second argument')
    o.append('no conclusion withdrawn; no manual action')
    return o

outcomes=[]; mode_diff=[]
recs=sorted(glob.glob(REPO+'/results/swi-prolog/*/P1[34]/raw/*.json*'))
def load(f):
    op=gzip.open if f.endswith('.gz') else open
    return json.load(op(f,'rt'))
beh={}
allcls={}
for f in recs:
    r=load(f); run=r['run']
    prog=os.path.basename(run['program']['path']); rel=os.path.relpath(f,REPO)
    key=(run['configuration'],run['instance'],prog)
    per=[]
    for st in r['stages']:
        at=st['attempts'][-1]
        e=classify(r,st,at)
        if run['problem']=='P14':
            e['observations']+=p14_obs(r,st,at,e,prog)
            if 'engine' in prog and e['semantic']=='complete':
                e['execution_state']=['suspended']
                e['rule']='SPECIFICATION Outcomes 1-3; P14 valid outcomes. Execution state read as suspended, not the harness\'s finished: the program\'s counter engine is stopped in engine_yield/1 holding the count, and the next stage\'s message resumes it (SPECIFICATION 3, suspended)'
        if 'rule' not in e:
            e['rule']='SPECIFICATION Outcomes 1-3; %s valid outcome%s' % (run['problem'], '' if run['problem']=='P13' else 's')
            if e['execution_state']==['timeout']: e['rule']+='; timeout as SPECIFICATION 3 (no answer before the limit), P13 Budget and QUESTIONS Q11 (fixed limit, no rerun)'
            if e['execution_state']==['error']: e['rule']+='; error, recorded verbatim (SPECIFICATION 3)'
        stt=STATUS.get(os.path.basename(f),(None,None))[0]
        rec=dict(configuration=run['configuration'],instance=run['instance'],program=prog,record=rel,stage=st['stage'],reached=True)
        rec.update({k:e[k] for k in ['semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence']})
        rec['observations']='; '.join(e['observations'])
        rec['rule']=e['rule']
        rec['harness_fault']=f.endswith('.INVALID.json')
        if stt=='executed outside protocol': rec['outside_protocol']=True
        per.append(rec)
    allcls[(key,run['mode'],rel)]=per
    if run['mode']=='behaviour': beh[key]=per

AX=['semantic','representation','execution_state']
for (key,mode,rel),per in allcls.items():
    if mode=='behaviour':
        outcomes.extend(per); continue
    b=beh[key]
    stt=STATUS.get(os.path.basename(rel),(None,None))[0]
    any_diff=False
    for p,q in zip(per,b):
        if any(p[a]!=q[a] for a in AX):
            any_diff=True
            note=[]
            if p['semantic']=='unsound' and mode=='storage':
                note.append('fault of the instrumentation (PROTOCOL, Modes of running: semantic results of two modes must agree): in storage mode, with the heartbeat sampler on (QUESTIONS S17: not in tabling), the posed goal fails ("false.") after %s; the behaviour and cost runs give the valid answer. Every P13a-d storage run in plain, coroutines, constraints and session fails this way except P13b and P13d at n = 100 in plain, coroutines and constraints; P13e and P13f (no h_count/1 calls) do not. The store figures of these records are of a failed computation' % re.search(r'after (\d+ steps)', p['observations']).group(1))
            if p['execution_state']==['timeout'] and q['semantic']=='complete':
                note.append('the behaviour run finished in time and this one reached the fixed 600 s limit: a limit of the measurement, not evidence that the configuration cannot complete n (PROTOCOL, Modes of running); the instrumentation is the same as behaviour (step counting is the budget counter), so the difference is time near the limit (behaviour CPU %s)' % re.search(r'CPU time ([0-9.]+ s)', q['observations']).group(1))
            if q['execution_state']==['timeout'] and p['semantic']!='none reported':
                note.append('the behaviour run timed out; this run\'s goal failed early (storage-mode fault above), so it is not evidence either way')
            d=dict(configuration=key[0],instance=key[1],program=key[2],mode=mode,record=rel,stage=p['stage'],
                   behaviour={a:q[a] for a in AX},this_mode={a:p[a] for a in AX},note=' '.join(note) or 'classification differs')
            if stt=='executed outside protocol': d['outside_protocol']=True
            mode_diff.append(d)
    if not any_diff and stt=='executed outside protocol':
        mode_diff.append(dict(configuration=key[0],instance=key[1],program=key[2],mode=mode,record=rel,stage=1,
                   behaviour={a:b[0][a] for a in AX},this_mode={a:per[0][a] for a in AX},
                   note='no classification differs from the behaviour run; listed only to carry outside_protocol (P13-STATUS: executed outside protocol, the smaller n of the same mode stopped at the limit)',outside_protocol=True))

# tabling storage notes on store
for d in []: pass

CF=['plain','tabling','coroutines','constraints','session']
expr=[]
R13={'P13a':'range transcribed by its two cases in the order written, with the query range(1, n, s) in the direction it poses (rule 3); lists give <h> ++ t in constant time',
     'P13b':'range and sum transcribed by their cases; sum by recursion on the tail with k = h + j by is/2 in the direction the query uses (rules 3, 8)',
     'P13c':'range, conc and rev transcribed by their cases, with rev\'s conjuncts in the order written; rev and conc used in one direction each (first argument known), which a transcription serves (rule 3)',
     'P13d':'range, revacc and racc transcribed by their cases; the accumulator is the problem\'s own definition, not an added argument',
     'P13e':'native: numlist/3 and sum_list/2 of library(lists) (rule 18: a native algorithm is not reformulation); the list is built and held before it is summed',
     'P13f':'native: numlist/3 and reverse/2 of library(lists) (rule 18); the list is built and held before it is reversed',
     'P14a':'the counter as a process holding its count, which the problem names as a transcription: the count a database fact replaced at INC, READ by its head; no R tokens',
     'P14b':'run/2 transcribed by its three cases, posed as run(m, 0); no R tokens',
     'P14c':'as P14a, with stages 6 and 7; nothing closes the stream; no R tokens'}
for c in CF:
    for s in ['P13a','P13b','P13c','P13d','P13e','P13f','P14a','P14b','P14c']:
        reason=R13[s]
        if c=='tabling' and s in ('P13a','P13b','P13c','P13d','P14b'):
            reason+='; tabling adds only its table/1 directive (C), which changes no solution'
        if c=='session' and s in ('P14a','P14c'):
            reason+='; the named variant %s-engine.pl (a counter engine: engine calls C, and 2 R tokens for the INC reply argument) is also expressible, but is not the program of record' % s
        expr.append(dict(configuration=c,subproblem=s,direction=None,expressibility='expressible',reason=reason))

late=[]
progs=[]
for c in CF:
    for s in ['P13a','P13b','P13c','P13d','P13e','P13f','P14a','P14b','P14c']: progs.append((c,s+'.pl'))
progs+= [('session','P14a-engine.pl'),('session','P14c-engine.pl')]
smech=[]
for c,p in progs:
    if c=='session':
        smech.append(dict(configuration=c,program=p,mechanism='wait for an undefined procedure (harnesses/swi-prolog/S/session-wait.pl), loaded by the harness in every session run; this program calls no undefined procedure, so the mechanism is loaded but not used',listed_at_phase_4=True,tokens=0,used=False))
    else:
        smech.append(dict(configuration=c,program=p,mechanism='none',listed_at_phase_4=None,tokens=0,used=False))
tok=json.load(open(OUT+'tokens.json'))
out=dict(tokens=tok,outcomes=outcomes,mode_differences=mode_diff,expressibility=expr,late_definition=late,s_mechanisms=smech)
json.dump(out,open(OUT+'swi-prolog.json','w'),indent=1,ensure_ascii=False)
from collections import Counter
print(len(outcomes), Counter((o['semantic'],tuple(o['execution_state'])) for o in outcomes))
print(len(mode_diff), Counter((d['mode'],d['this_mode']['semantic'],tuple(d['this_mode']['execution_state'])) for d in mode_diff))
print(sum(1 for o in outcomes if o.get('outside_protocol')), sum(1 for d in mode_diff if d.get('outside_protocol')))
