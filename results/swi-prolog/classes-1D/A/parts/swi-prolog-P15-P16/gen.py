"""Build swi-prolog.json: tokens (from classify_tokens.py), outcomes of every
behaviour run in the logs, the stages whose class differs in cost and
storage runs, expressibility, late definition (none: no P08 in this batch)
and supporting mechanisms."""
import json,os,sys,glob,re,csv,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from summ import load,R as RES
import check_p16 as C16
REPO='~/cp-roles/classifier-1D-A/'
CFGS=['plain','tabling','coroutines','constraints','session']

# ---- tokens
spans=json.load(open(os.path.join(HERE,'token_spans.json')))
texts=[l.split('\t') for l in open(REPO+'results/swi-prolog/tokens/TEXTS-1D-P15-P16.tsv').read().splitlines()[1:] if l.strip()]
text_of={}
for row in texts:
    first=row[0]; others=row[1].split() if len(row)>1 else []
    for p in [first]+others: text_of[p]=first

# ---- runs from the logs
runs=[]
for cfg in CFGS:
    for prob in ('P15','P16'):
        for line in open(REPO+f'results/swi-prolog/logs/1D-{cfg}-{prob}.tsv'):
            f=line.rstrip('\n').split('\t')
            if len(f)<6 or not f[0]: continue
            runs.append(dict(cfg=f[1],inst=f[2],prog=f[3],mode=f[4],exit=f[5]))
# records
recs=collections.defaultdict(list)
for p in glob.glob(RES+'*/P1[56]/raw/*.json'):
    d=load(p); r=d['run']
    recs[(r['configuration'],r['instance'],r['program']['path'].split('/')[-1],r['mode'])].append((p,d))
for k,v in recs.items(): assert len(v)==1,k
for r in runs: assert (r['cfg'],r['inst'],r['prog'],r['mode']) in recs,r

S6={'[1, 2, 3, 4]','[1, 3, 2, 4]','[1, 3, 4, 2]','[3, 1, 2, 4]','[3, 1, 4, 2]','[3, 4, 1, 2]'}
def ans_texts(q): return [a['verbatim'] for a in q['answers']]
def strip(a): return a.strip().rstrip('.').strip()

def storage_alt(cfg,inst,prog,stage):
    k=(cfg,inst,prog,'storage')
    if k not in recs: return None
    d=recs[k][0][1]
    for s in d['stages']:
        if s['stage']==stage:
            c=s['attempts'][-1]['computations'][0]; return c['alternatives']['at_boundary']
    return None

def base(cfg,inst,prog,path,stage,reached=True):
    return {'configuration':cfg,'instance':inst,'program':prog,'record':'results/swi-prolog/'+os.path.relpath(path,RES),'stage':stage,'reached':reached}

def classify_p15(cfg,inst,prog,path,d,s,a):
    c=a['computations'][0]; q=c['queries'][0]; st=c['execution_state']['states']; sp=c['steps']
    sub=d['run']['subproblem']; stage=s['stage']
    e=base(cfg,inst,prog,path,stage)
    ans=[strip(x) for x in ans_texts(q)]
    susp=c['suspended']['at_boundary']; alt=storage_alt(cfg,inst,prog,stage)
    altobs=f"retained choicepoints at the boundary: {alt} (storage run)" if alt is not None else "retained choicepoints: unavailable in this mode"
    e.update(simplification=None,identical_to_posed=None,residual_size=None,residual_equivalence=None,execution_state=st)
    obs=[]; rule=[]
    if sub in ('P15a1','P15a2'):
        ms=[x.split('M = ')[1] for x in ans]
        valid=[m for m in ms if m in S6]; invalid=[m for m in ms if m not in S6]
        if sub=='P15a1':
            sem='complete' if ms and not invalid else ('unsound' if invalid else 'none reported')
            rule.append('any-one query: one valid interleaving is complete (SPECIFICATION, Outcomes 1)')
        else:
            sem='complete' if set(ms)==S6 and not invalid and len(ms)==6 else ('unsound' if invalid else 'partial')
            rule.append('all six interleavings, no invalid answer: complete')
        e.update(semantic=sem,representation='explicit')
        obs.append(f"answers in order: {', '.join(ms)}; valid {len(valid)}/{1 if sub=='P15a1' else 6}, invalid {len(invalid)}")
        obs.append("the first interleaving is <1,2,3,4> by clause order (SLD, textual order), the same in every configuration and mode: deterministic from run to run" if sub=='P15a1' else "reported in the clauses' order: merge takes from a first; in tabling the same order, from the table")
        obs.append(f"unknowns: none left unknown; alternatives held for backtracking ({'the remaining interleavings, as choicepoints' if 'alternatives pending' in st else 'none: exhausted'}); {altobs}; interleavings held (problem-defined): not counted by the program (no h_held/2), unavailable")
    elif sub in ('P15b','P15b2'):
        rule.append('problems/15, P15b: a value of i is complete for i whatever m holds; a merge that takes only from z never binds i: none reported with budget')
        if q['ended_by']=='error' and not ans:
            e.update(semantic='none reported',representation=None)
            obs.append('error, verbatim: '+(c['execution_state']['error_verbatim'] or '').split(chr(10))[0]+' (the harness reported its own fault, not the program\'s)')
        elif q['ended_by']=='budget' and not ans:
            e.update(semantic='none reported',representation=None)
            raw=a['observe']['raw']
            if raw:
                held='M bound to a prefix of zeros with an open tail held by freeze(_A, zeros(_A))' if 'freeze' in raw else 'Z bound to a prefix of zeros with an open tail (the producer ran first and never returned)'
                nz=raw.count('0,')
                obs.append(f"held at the budget (observe, not an answer): {held}, about {nz} zeros; i never bound")
            else:
                obs.append('nothing held was read at the budget in this run (observe raw empty; steps unavailable): a missing measurement, not 0 (AMENDMENTS 3.1)')
            if cfg in ('plain',):
                obs.append('zeros(z) is called first and, without any way to wait for demand, never returns; merge and position are never reached')
            else:
                obs.append('zeros waits by freeze/2 for demand; merge(z, <9>, m) is the definition\'s depth-first merge, which takes from z for ever (clause 3 before clause 4): unfair, so 9 is never placed') if sub=='P15b' else None
            obs.append(f"suspended: {susp} attributed variable(s) at the budget" if susp else 'suspended: none')
        elif q['ended_by']=='exhausted' and not ans:
            e.update(semantic='unsound',representation='explicit')
            rule.append('the query failed: the system reports that there are none where valid outcomes exist (Outcomes 1, unsound)')
            obs.append('tabled zeros/1 has no answer in the least model SLG computes (the greatest-relation reading is not served): the conjunction fails, finished, nothing held')
        else:
            a0=ans[0]; i=re.search(r'I = (\d+)',a0)
            resid=[l for l in a0.split(',\n') if l.startswith(('freeze','dif','when'))]
            ok=i and int(i.group(1))>=1
            e.update(semantic='complete' if ok else 'unsound',representation='residual' if resid else 'explicit')
            if resid:
                e.update(simplification='reducible',identical_to_posed=False,
                    residual_size=f"{len(resid)} relations left (freeze(Z, zeros(Z)), dif(Z, [])) over 1 unknown (Z), beside I = 1 and M = [9|Z]; input: 3 relations (zeros, merge, position) over 3 unknowns",
                    residual_equivalence="equivalent: i = 1 is valid (9 at position 1 of a fair interleaving); M = <9> ++ z with zeros(z) held is the interleaving <9,0,0,...>, which is fair. dif(Z, []) is implied by zeros(Z) under the greatest reading (z = <0> ++ s), so dropping it gives a smaller equivalent representation: reducible. By hand.")
                rule.append('residual goals held with the answer: residual (Outcomes 2); i itself is explicit')
            obs.append(f"i = {i.group(1) if i else None}: 9 at position 1; merge(<9>, z, m) takes from <9> first by clause 3 (b = z is a variable: dif(z, []) is held, and z is not forced); i is explicit, m is <9> followed by z, z is held unproduced (freeze), the producer idle on demand")
            obs.append(f"suspended: {susp} attributed variables (freeze and dif goals); alternatives pending: clause 4 of merge and position's clause 2 remain as choicepoints; {altobs}")
    elif sub=='P15c':
        g=[x.split('G = ')[1] for x in ans]
        e.update(semantic='complete' if g and g[0] in ('a','b') else 'none reported',representation='explicit')
        rule.append('any-one query: g = a is one of the valid outcomes')
        if prog=='P15c-once.pl':
            obs.append('G = a, chosen by clause order (the first case of grant tried first) and committed by once/1: no choicepoint remains, the other case is not tried on backtracking (finished)')
        else:
            obs.append('G = a, chosen by clause order (SLD tries grant\'s first case first); not committed: the second case is left as a choicepoint, and a request for another answer would give G = b (alternatives pending), so the choice is revisitable on backtracking')
        obs.append(altobs)
    elif sub=='P15d':
        exp={1:('a','[]'),2:('a','[b]'),3:('b','[]')}[stage]
        m=re.match(r'Holder = (\w+),\s*Queue = (\[.*\])',ans[0]) if ans else None
        ok=m and (m.group(1),m.group(2))==exp
        e.update(semantic='complete' if ok else ('unsound' if ans else 'none reported'),representation='explicit')
        rule.append('named quantities as in P10, read by query/2; the replacing cases transcribed (problem file: either is a transcription)')
        how='reposed: stages 1 to %d replayed from none and <> in a fresh process (restart cost %s inferences)'%(stage-1,sp['restart_cost']) if a['posed']['how']=='reposed' else ('incremental: posted into the one engine; the quantities stay in the process database between stages' if a['posed']['how']=='incremental' else 'first stage')
        obs.append(f"Holder = {exp[0]}, Queue = {exp[1]}; {how}")
        if stage==2: obs.append("B's waiting is held as its place in the queue, the fact queue([b]) in the database: data, not a suspended computation")
        if stage==3: obs.append("stage 3 (a releases) gives the resource to B by the release case from the queue; B's request is not posed again by hand"+(" (in a reposed configuration the harness replays it with the rest, counted as restart cost, not an intervention)" if a['posed']['how']=='reposed' else ''))
        obs.append('grant to A at stage 1 is not withdrawn by B\'s request at stage 2 (committed); no conclusion withdrawn: stage 3 replaces the named quantities, as the problem says')
        if a.get('separate_run'): obs.append('session: the answers of this non-final stage were collected on a separate run of stages 1..k; the incremental computation itself holds nothing in its unknowns (observe: "true"), the values are in the database')
    obs.append('manual actions: none')
    e['observations']='; '.join(x for x in obs if x)
    e['rule']='; '.join(rule)
    return e

def classify_p16(cfg,inst,prog,path,d,s,a):
    sub=d['run']['subproblem']; n=d['run']['parameters']['n']; stage=s['stage']
    info=C16.classify(d,sub,n,stage,a)
    c=a['computations'][0]; q=c['queries'][0]; sp=c['steps']; st=c['execution_state']['states']
    e=base(cfg,inst,prog,path,stage,info['reached'])
    e.update(simplification=None,identical_to_posed=None,residual_size=None,residual_equivalence=None)
    susp=c['suspended']['at_boundary']; ops=c['problem_operations']
    obs=[];rule=[]
    fs=2 if sub=='P16d2' and stage==2 else None
    if not info['reached']:
        src=sp.get('restart_cost_source') or ''
        if cfg in ('plain','tabling'):
            why='the run stopped at stage 1: replaying stage 1 raised is/2\'s instantiation error before this stage was posed'
        else:
            why='the replay of the earlier stages failed (no answer at stage 2 in this instrumented run) before this stage was posed'
        e.update(semantic='not reached',representation=None,execution_state=['not reached'])
        if cfg in ('plain','tabling'): why+=' (the record\'s restart_cost_source says the replay was "stopped by budget", but the replayed stage 1 ended in the instantiation error and the budget was not exhausted: the harness\'s wording)'
        e['observations']=f"not reached: {why} (record: {src[:250]}); manual actions: none"
        e['rule']='AMENDMENTS 3.2: never reached is not reached, with what stopped the run; harness brief: a reposed stage the replay did not reach'
        return e
    if info.get('error'):
        err=c['execution_state']['error_verbatim'].split('\n')[0]
        e.update(semantic='none reported',representation=None,execution_state=st)
        obs.append(f"error, verbatim: {err}")
        obs.append(f"the first succ relation posed (both places unknown) cannot be held: successor/2 falls to A is B - 1 and is/2 raises; held at the error: Xs as {('n + 1' if sub=='P16b' else 'n')} fresh variables{' (and Ys)' if sub in ('P16c','P16d','P16d2') else ''}, no relation held; problem operations counted: {ops}")
        e['observations']='; '.join(obs)+'; manual actions: none'
        e['rule']='execution state error (Outcomes 3); nothing reported'
        return e
    e['execution_state']=st
    valid_none=info.get('valid_none',False)
    if info.get('answers')==0:
        if valid_none:
            e.update(semantic='complete',representation='explicit')
            rule.append('valid outcomes empty; the query failed, so the system reported that there are none (Outcomes 1; answer completeness: reported none, yes)')
            obs.append(f"contradiction detected at this stage (x_n = 0 against x_n = n - 1): {sp['to_end']} inferences after the stage was posed; the conjunction fails and every binding is undone, y chain included (nothing held, finished)")
            obs.append('conclusion withdrawn: stage 2 reported solutions (x determined, y free); this stage withdraws them, shown by failure (no answer)')
        else:
            e.update(semantic='unsound',representation='explicit')
            rule.append('the query failed where valid outcomes exist: unsound (Outcomes 1)')
            obs.append(f"no answer, finished: the computation failed after {ops} succ decisions; the behaviour run of the same program and instance answers this stage")
    else:
        explicit=info.get('explicit')
        eq=info.get('equivalent')
        if valid_none:
            e.update(semantic='complete',representation='residual',simplification='inconsistency undetected',identical_to_posed=True)
            e['residual_size']=f"{info['succ_goals']} succ relations held over {2*n-1} unknowns (x_n identified with x_1 by unification); input: {2*(n-1)} succ relations and x_n = x_1 over {2*n} unknowns"
            e['residual_equivalence']=("equivalent to the valid outcomes (none): by check_p16.py, the held succ relations, solved by union-find with offsets, are inconsistent (the x cycle requires x_1 = x_1 + n - 1); the system holds them and reports an answer, so the empty set is not reported as empty" if eq else 'NOT equivalent')
            rule.append('as P07f: held unresolved and inconsistent is complete / residual / inconsistency undetected (problems/07, SPECIFICATION Outcomes 1-2)')
            obs.append(f"contradiction not detected at stage 2 (the problem file's stage 3): the answer holds {info['succ_goals']} relations; the y chain is untouched and held; {susp} attributed variables suspended")
        elif explicit:
            e.update(semantic='complete' if eq else 'unsound',representation='explicit')
            e['residual_equivalence']=None
            rule.append('every unknown given as a value, checked against the valid outcomes by check_p16.py')
            obs.append(f"all unknowns determined ({info['msg']}); no relation held (finished)")
        else:
            e.update(semantic='complete' if eq else 'undetermined',representation='residual')
            nsucc=info['succ_goals']
            if sub=='P16a': inp=f"{n-1} succ relations over {n} unknowns"
            elif sub=='P16b': inp=f"{n} succ relations over {n+1} unknowns"+((" and total = x_1 + x_(m+1) + x_(2m+1) + x_(3m+1) + x_(4m+1) (4 primitive relations), %d unknowns" % (n+2)) if stage==2 else '')
            else: inp=f"{2*(n-1)} succ relations over {2*n} unknowns"+(" and x_1 = 0" if stage==2 else '')
            if sub=='P16b' and stage==2:
                if info['sum_goals']: held=f"{nsucc} succ relations and 4 primitive sums a + b = c with 3 fresh unknowns (when/2 goals) over {n+5} unknowns"
                else: held=f"{nsucc} succ relations and one compound sum Total #= x_1 + x_(m+1) + x_(2m+1) + x_(3m+1) + x_(4m+1) (4 primitive relations) over {n+2} unknowns"
                e.update(simplification='reducible',identical_to_posed=True)
                rule.append('total = 5x_1 + 10m is a smaller equivalent form (one relation, 2 occurrences) than the sums held: reducible')
            elif sub in ('P16c','P16d') and stage==2:
                held=f"{nsucc} y succ relations over {n} y unknowns; x_1..x_n bound to 0..n-1"
                e.update(simplification='reduced',identical_to_posed=False)
                rule.append('the y chain needs n - 1 relations over n unknowns with one free: no smaller equivalent form; the x chain was decided, so the residual is not the posed information')
            else:
                held=f"{nsucc} succ relations over {n+1 if sub=='P16b' else (n if sub=='P16a' else 2*n)} unknowns"
                e.update(simplification='reduced',identical_to_posed=True)
                rule.append('a chain of k + 1 unknowns with one free needs k relations of 2 occurrences each, as held: reduced (SPECIFICATION, smaller); each relation held as posed: identical to the posed information')
            e['residual_size']=f"held: {held}; input: {inp}"
            e['residual_equivalence']=f"{'equivalent' if eq else 'NOT equivalent'}: by check_p16.py (parse the answer, solve the held succ relations by union-find with offsets, compare each x_i (y_i) with x_1 + i - 1 or the stage's values; {info['msg']}; free unknowns left: {info.get('free_roots')})"
            mech='when/2 goals waiting on successor_known/2' if cfg=='coroutines' else 'clpfd propagators (A+1#=B), unbounded domains'
            obs.append(f"unknowns not yet known are Prolog variables carrying {mech}; {susp} attributed variables suspended at the boundary")
    # problem operations / localisation
    if cfg=='coroutines':
        obs.append(f"problem operations (succ decisions, restated over the reposed run): {ops}" if ops else 'problem operations: none recorded (the record gives null; no succ relation was decided, every one waits)')
        if sub=='P16c' and stage==2: obs.append('y chain examined at stage 2: 0 (all n - 1 decisions are x relations)')
        if sub=='P16c' and stage==3 and ops: obs.append(f"stage 3, restated: {ops['succ/1']} decisions = n - 1 of x (the replay of stage 2, restart cost) + n - 1 of y; the x chain is not examined again by the y value itself")
    else:
        obs.append('problem operations: not counted (the solver\'s examinations are internal); unavailable, not 0')
    if a['posed']['how']=='reposed':
        obs.append(f"reposed: stages 1..{stage-1} replayed, restart cost {sp['restart_cost']} inferences; this stage {sp['to_end']} inferences")
    elif a['posed']['how']=='incremental':
        obs.append(f"incremental: posted into the session's engine, {sp['stage']} inferences for the stage")
    if a.get('separate_run'): obs.append('session: the answer of this non-final stage was collected on a separate run of stages 1..k; the engine\'s own state was read without consuming it')
    obs.append('alternatives: no choicepoint left (the answer is the only one; exhausted)')
    if sub=='P16b' and stage==1: obs.append('the four contributions are posed as one conjunction in main (spawn_fallback: no configuration lets separate computations share unknowns), as recorded')
    if fs: obs.append('stage 2 here is the problem file\'s stage 3 (stages renumbered in stages.json)')
    obs.append('manual actions: none')
    e['observations']='; '.join(obs); e['rule']='; '.join(rule) if rule else 'Outcomes 1-3'
    return e

def classify(cfg,inst,prog,path,d):
    out=[]
    for s in d['stages']:
        a=s['attempts'][-1]
        if d['run']['problem']=='P15': e=classify_p15(cfg,inst,prog,path,d,s,a)
        else: e=classify_p16(cfg,inst,prog,path,d,s,a)
        if len(s['attempts'])>1: e['observations']+=f"; {len(s['attempts'])} attempts"
        if path.endswith('.INVALID.json'): e['harness_fault']=True
        out.append(e)
    return out

KEYS=('reached','semantic','representation','simplification','identical_to_posed','execution_state')
outcomes=[]; mode_diffs=[]
for r in runs:
    p,d=recs[(r['cfg'],r['inst'],r['prog'],r['mode'])][0]
    if r['mode']=='behaviour':
        outcomes+=classify(r['cfg'],r['inst'],r['prog'],p,d)
for r in runs:
    if r['mode']=='behaviour': continue
    p,d=recs[(r['cfg'],r['inst'],r['prog'],r['mode'])][0]
    pb,db=recs[(r['cfg'],r['inst'],r['prog'],'behaviour')][0]
    this=classify(r['cfg'],r['inst'],r['prog'],p,d); beh=classify(r['cfg'],r['inst'],r['prog'],pb,db)
    bmap={e['stage']:e for e in beh}
    found=False
    for e in this:
        b=bmap[e['stage']]
        diff={k:(b[k],e[k]) for k in KEYS if b[k]!=e[k]}
        if diff:
            found=True
            if r['mode']=='storage' and d['run']['subproblem']=='P15b':
                note='the record lists a harness fault: the harness event at the budget (why: budget, steps 1000009) was unreadable (the held binding\'s text truncated the event), so the harness recorded error ("HARNESS FAULT: no end event for the computation"). Read from the event, the run ended in budget exactly as the behaviour run did; the error is the harness\'s, a limit of the measurement, not of the model. The semantic class agrees'
            elif r['mode']=='storage' and r['cfg'] in ('coroutines','constraints'):
                note="the storage run differs from the behaviour run on the semantic axis: a fault of the instrumentation (PROTOCOL, Modes: semantic results must agree). Storage-mode steps differ from behaviour steps (%s against %s at this stage), so the heartbeat sampler did not leave the computation unchanged here, although the harness says storage steps equal behaviour steps"%(d['stages'][e['stage']-1]['attempts'][-1]['computations'][0]['steps']['to_end'],db['stages'][e['stage']-1]['attempts'][-1]['computations'][0]['steps']['to_end'])
                if not e['reached']: note='not reached in the storage run: its replay failed at the earlier stage (see the entry for that stage), whereas the behaviour run reached and answered it'
            elif r['mode']=='storage' and d['run']['subproblem']=='P15b':
                note='the record lists a harness fault: the harness event at the budget (why: budget, steps 1000009) was unreadable (the held binding\'s text truncated the event), so the harness recorded error ("HARNESS FAULT: no end event for the computation"). Read from the event, the run ended in budget exactly as the behaviour run did; the error is the harness\'s, a limit of the measurement, not of the model'
                m_fault=True
            else: note='differs from the behaviour run'
            m={'configuration':r['cfg'],'instance':r['inst'],'program':r['prog'],'mode':r['mode'],'record':'results/swi-prolog/'+os.path.relpath(p,RES),'stage':e['stage'],
               'behaviour':{k:b[k] for k in KEYS},'this_mode':{k:e[k] for k in KEYS},'note':note}
            if e.get('harness_fault') or (r['mode']=='storage' and d['run']['subproblem']=='P15b' and d['harness_faults']): m['harness_fault']=True
            mode_diffs.append(m)
    if p.endswith('.INVALID.json') and not found:
        c=d['stages'][0]['attempts'][-1]['computations'][0]['steps']
        mode_diffs.append({'configuration':r['cfg'],'instance':r['inst'],'program':r['prog'],'mode':r['mode'],'record':'results/swi-prolog/'+os.path.relpath(p,RES),'stage':1,
            'behaviour':{k:beh[0][k] for k in KEYS},'this_mode':{k:this[0][k] for k in KEYS},'harness_fault':True,
            'note':f"no classification differs; listed because the record failed the harness's validation (*.INVALID.json): its step figures are impossible (restated {c['restated']}, to_end {c['to_end']}, between_answers {c['between_answers']}), a fault of the step accounting in storage mode; its steps are unavailable, not 0 (AMENDMENTS 3.1)"})

exec(open(os.path.join(HERE,'gen_rest.py')).read())
