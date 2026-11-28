"""Independent P16 classifier. Reads permitted source, frozen tokens and records only.
Never imports or executes a study program. Does not tokenize source.
"""
import ast
import collections
import gzip
import json
from pathlib import Path
import re

ROOT = Path('~/cp-roles/classifier-1D-B')
OUT = Path(__file__).parent
CONFIGS = ('core', 'extended', 'stdlib-concurrency')

def read_tokens(key):
    rows = (ROOT / 'results/python/tokens' / (key + '.tokens.tsv')).read_text().splitlines()[1:]
    result = []
    for row in rows:
        i, line, token = row.split('\t', 2)
        result.append((int(i), int(line), token))
    assert [r[0] for r in result] == list(range(len(result)))
    return result

RULES = {
    'P': 'METRICS 1, 2, 3, 6, 8 and 19: given integer relations and stage information; evaluator arithmetic in every direction is P.',
    'C': 'METRICS C, 1, 10 and 12: explicit queue operation or external synchronisation call; implementation of the mechanism counted separately as S.',
    'R': 'METRICS 5 and 19: knownness/wait verdict, or representation of the problem unknowns not supplied by the core.',
    'S': 'METRICS 12 and 19: reusable relation-independent holding, dispatch, binding and propagation mechanism, supplied in the program.',
    'H': 'METRICS 13 and harnesses/python/README.md section 7: fixed harness interface or output adapter for already computed information.',
}

def class_tokens(key):
    config, file = key.split('/')
    source = (ROOT / 'programs/python' / key).read_text()
    tree = ast.parse(source)  # syntactic context only; not execution or tokenization
    rows = read_tokens(key)
    labels = [None] * len(rows)
    functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))]

    def context(line):
        ns = [n for n in functions if n.lineno <= line <= n.end_lineno]
        return min(ns, key=lambda n: n.end_lineno - n.lineno).name if ns else None

    def set_ids(ids, cls, desc, unique=None):
        ident = unique if unique is not None else (ids[0], desc)
        for i in ids:
            labels[i] = (cls, desc, RULES[cls], ident)

    # A logical statement/header consists of frozen tokens up to NEWLINE;
    # layout tokens are assigned separately to the suite they open/close.
    groups, pending = [], []
    for i, line, tok in rows:
        if tok in ('<INDENT>', '<DEDENT>'):
            continue
        pending.append(i)
        if tok == '<NEWLINE>':
            groups.append(pending)
            pending = []
    assert not pending
    for ids in groups:
        line = rows[ids[0]][1]
        toks = [rows[i][2] for i in ids]
        text = ' '.join(toks)
        fn = context(line)
        cls, desc = None, None
        if fn in ('succ', 'equal', 'plus'):
            if toks[0] == 'def':
                cls, desc = 'P', f'{fn}: integer relation evaluator declaration'
            elif toks[0] in ('if', 'elif'):
                cls, desc = 'R', f'{fn}: test which places are known (line {line})'
            elif toks[:2] == ['return', 'None']:
                cls, desc = 'R', f'{fn}: unresolved relation must wait'
            else:
                cls, desc = 'P', f'{fn}: compute a place or test the fully known relation (line {line})'
        elif fn in ('place', 'examine', 'propagate', 'post'):
            cls, desc = 'S', f'generic indexed relation store: {fn}, line {line}'
            if toks[0] == 'with':
                cls, desc = 'C', 'threading lock around shared store mutation'
        elif fn in ('Relation', '__init__', '__call__', 'unknown'):
            cls, desc = 'S', f'generic queued-relation adapter: {fn}, line {line}'
        elif fn == '__repr__':
            cls, desc = 'H', f'held-relation rendering adapter, line {line}'
        elif fn in ('x', 'y'):
            cls, desc = 'R', f'{fn} unknown-name/identity encoding, line {line}'
        elif fn == 'arrival':
            cls, desc = 'P', f'fixed P16 arrival-order definition, line {line}'
        elif fn == 'report':
            cls, desc = 'H', f'output adapter: render stored bindings or stored failure, line {line}'
            if toks[0] == 'with':
                cls, desc = 'C', 'threading lock around observation of shared store'
        elif fn in ('contribute', 'C1', 'C2', 'C3', 'C4'):
            cls, desc = 'P', f'given contributor segment: {fn}, line {line}'
            if toks[0] == 'report':
                cls, desc = 'H', 'render contributor information already computed'
            elif toks[:3] == ['q', '.', 'run']:
                cls, desc = 'C', 'run the suspension queue to quiescence'
        elif toks[0] == 'import':
            cls, desc = 'C', 'external mechanism threading import'
        elif toks[0] == 'from':
            cls, desc = 'C', 'select phase-4 suspension queue and logic variables'
        elif toks[:2] == ['q', '=']:
            cls, desc = 'C', 'instantiate the suspension queue'
        elif toks[0] in ('known', 'held', 'watching', 'failed', 'news', 'numbered', 'EVALUATOR'):
            cls, desc = 'S', f'generic relation store state/dispatch: {toks[0]}'
        elif toks[:2] == ['unknowns', '='] and toks[2] == '{':
            cls, desc = 'R', 'registry holding named problem unknowns'
        elif toks[:2] == ['sizes', '=']:
            cls, desc = 'P', 'given contributor partition parameters'
        elif toks[:2] == ['store', '=']:
            cls, desc = 'C', 'instantiate threading.Lock for contributors'
        elif toks[0] in ('VALUE', 'X_FIRST', 'Y_FIRST', 'X_LAST'):
            cls, desc = 'P', 'stage constant in the marked constants block'
        elif toks[:2] == ['cp', '.']:
            cls, desc = 'H', f'fixed harness {toks[2]} registration'
        elif toks[0] == 'while' or (toks[0] in ('if', 'elif') and 'st' in toks):
            cls, desc = 'H', 'fixed stage loop, stage dispatch or replay-output suppression'
        elif toks[:2] == ['n', '='] and 'params' in toks:
            cls, desc = 'H', 'read harness instance size'
        elif toks[0] in ('unknowns', 'names'):
            cls, desc = 'H', 'names of already computed bindings to render'
        elif toks[0] == 'report':
            cls, desc = 'H', 'render already computed stage information'
        elif toks[:3] == ['q', '.', 'run']:
            cls, desc = 'C', 'run the suspension queue to quiescence'
        elif toks[0] in ('for', 'post', 'q', 'm', 'sizes'):
            cls, desc = 'P', f'given stage relations or contributor partition, line {line}'
        else:
            raise AssertionError((key, line, fn, text))
        set_ids(ids, cls, desc)

        # H reads embedded in problem expressions. Separator before an
        # argument follows that argument, per rule 20.
        if fn not in ('report',) and cls in ('P',):
            for j in range(len(toks) - 3):
                if toks[j:j+3] == ['st', '.', 'params'] or toks[j:j+3] == ['st', '.', 'constants']:
                    end = j + 3
                    if toks[end] == '[':
                        depth = 0
                        while end < len(toks):
                            if toks[end] == '[': depth += 1
                            if toks[end] == ']':
                                depth -= 1
                                if depth == 0:
                                    end += 1
                                    break
                            end += 1
                        if end < len(toks) and toks[end] == '[':
                            end += 3  # [0] selecting the only arrival order
                    start = j - 1 if j and toks[j-1] == ',' else j
                    set_ids(ids[start:end], 'H', 'read this stage constant or instance parameter (separator follows argument, rule 20)')
        # A queue wait is a scheduling call, with the posted relation
        # classified on its own, and the explicit evaluator extra argument R.
        if cls == 'P' and toks[:4] == ['q', '.', 'wait', '(']:
            set_ids(ids[:4], 'C', 'queue a relation goal: wait call opener')
            set_ids(ids[-2:], 'C', 'queue a relation goal: wait call close and newline')
            assert toks[4:6] == ['Relation', '(']
            # Relation is an encoding constructor; its vocabulary and places
            # transcribe the posed relation; evaluator is an extra argument.
            set_ids(ids[4:6], 'R', 'construct a callable encoding of the posted relation')
            set_ids(ids[-3:-2], 'R', 'close callable relation encoding')
            assert toks[7] == ',' and toks[9] == ','
            set_ids(ids[7:9], 'R', 'explicit evaluator argument added to held-relation encoding (rules 5, 20)')

    # Attach INDENT/DEDENT to their own suite header, not to the adjacent
    # differently classed evaluator body or next function.
    stack = []
    last_header = None
    last_nonlayout = []
    for i, line, tok in rows:
        if tok == '<INDENT>':
            assert last_header is not None, (key, i)
            stack.append(last_header)
            cl, desc, rule, ident = last_header
            labels[i] = (cl, 'suite opening: ' + desc, rule, ('layout', i))
        elif tok == '<DEDENT>':
            cl, desc, rule, ident = stack.pop()
            labels[i] = (cl, 'suite closing: ' + desc, rule, ('layout', i))
        elif tok == '<NEWLINE>':
            if last_nonlayout and rows[last_nonlayout[-1]][2] == ':':
                last_header = labels[last_nonlayout[0]]
            last_nonlayout = []
        else:
            last_nonlayout.append(i)
    assert not stack
    assert all(labels)
    spans = []
    for i, lab in enumerate(labels):
        cl, desc, rule, ident = lab
        if spans and spans[-1]['_id'] == ident and spans[-1]['to'] == i-1:
            spans[-1]['to'] = i
        else:
            spans.append({'from': i, 'to': i, 'class': cl, 'construct': desc, 'rule': rule, '_id': ident})
    for s in spans: del s['_id']
    return spans

def load_record(path):
    with gzip.open(path, 'rt') if path.suffix == '.gz' else path.open() as f:
        return json.load(f)

def observation(a, extended):
    raw = a['observe']['raw']
    bindings = a['observe']['bindings'] or {}
    bound = {k: int(v) for k,v in bindings.items() if re.fullmatch(r'-?\d+', v)}
    free = {k: v for k,v in bindings.items() if k not in bound}
    assert all(k == v for k,v in free.items())
    line = next(l for l in raw.splitlines() if l.startswith('main.suspended['))
    heldraw = line.split(' = ',1)[1]
    if extended:
        held = []
        for name, args in re.findall(r'\d+: (succ|\+|=)\(([^()]*)\)', heldraw):
            parts = [p.strip() for p in args.split(',')]
            held.append((name, tuple(int(p) if re.fullmatch(r'-?\d+',p) else p for p in parts)))
        assert len(held) == len(re.findall(r'\d+: ', heldraw))
    else:
        held = list(ast.literal_eval(heldraw).values())
    failure = next(l for l in raw.splitlines() if l.startswith('main.held[')).split(' = ',1)[1]
    return bound, free, collections.Counter(held), failure

def expected(prob, n, stage):
    def chain(letter, count):
        return [('succ', (f'{letter}_{i}',f'{letter}_{i+1}')) for i in range(1,count)]
    bound = {}
    if prob == 'P16a':
        held = chain('x',n) if stage == 1 else []
        if stage == 2: bound = {f'x_{i}': i - (n+1)//2 for i in range(1,n+1)}
    elif prob == 'P16b':
        held = chain('x',n+1) if stage < 3 else []
        m=n//4
        if stage == 2:
            held += [('+',('x_1',f'x_{m+1}','t1')),('+',('t1',f'x_{2*m+1}','t2')),('+',('t2',f'x_{3*m+1}','t3')),('+',('t3',f'x_{4*m+1}','total'))]
        if stage == 3:
            bound = {f'x_{i}':i-1 for i in range(1,n+2)}
            bound.update(t1=m,t2=3*m,t3=6*m,total=10*m)
    else:
        held = chain('x',n)+chain('y',n) if stage == 1 or prob == 'P16d2' else chain('y',n)
        if prob == 'P16d2' and stage == 2: held += [('=',(f'x_{n}','x_1'))]
        elif stage >= 2:
            bound = {f'x_{i}': i-1 for i in range(1,n+1)}
            if prob == 'P16c' and stage == 3:
                held=[]
                bound.update({f'y_{i}':i+4 for i in range(1,n+1)})
    return bound, collections.Counter(held)

CHECKED_STAGES = {}

def validate_stage(d, s):
    cachekey = (d['run']['run_id'], s['stage'])
    if cachekey in CHECKED_STAGES:
        return CHECKED_STAGES[cachekey]
    a=s['attempts'][-1]
    c=d['run']['configuration'];prob=d['run']['subproblem'];n=d['run']['parameters']['n'];k=s['stage']
    assert len(s['attempts']) == 1 and not a['safety_limit']['hit']
    assert not d['harness_faults'] and not a['manual_actions'] and not d['manual_actions']
    assert a['posed']['how'] in ('fresh','incremental')
    assert not a['stderr'] and a['exit']['signal'] is None
    bound,free,held,failure=observation(a,c=='extended')
    eb,eh=expected(prob,n,k)
    assert bound==eb,(c,prob,n,k,'bindings')
    assert held==eh,(c,prob,n,k,'held')
    if c=='extended':
        names={f'x_{i}' for i in range(1,n+(2 if prob=='P16b' else 1))}
        if prob in ('P16c','P16d','P16d2'): names|={f'y_{i}' for i in range(1,n+1)}
        if prob=='P16b' and k>=2: names|={'t1','t2','t3','total'}
        assert set(free)==names-set(bound)
    else: assert not free
    fail=prob=='P16d' and k==3
    assert (failure!='[]')==fail
    if fail:
        assert a['print'].startswith('no solution:')
        assert (f'=({n-1}, 0)' in failure if c=='extended' else ast.literal_eval(failure)==[('=',(f'x_{n}',0))])
    comps=a['computations']
    assert comps[0]['id']=='main'
    states=['suspended'] if eh or fail else ['finished']
    assert comps[0]['execution_state']['states']==states
    assert sum(x['suspended']['at_boundary'] for x in comps)==sum(eh.values())
    assert all(x['alternatives']['at_boundary']==0 for x in comps)
    assert all(x['suspended']['peak'] is None for x in comps)
    if prob=='P16b' and k==1:
        assert [x['id'] for x in comps]==['main','C1','C2','C3','C4']
        assert all(x['side_by_side']==(c=='stdlib-concurrency') for x in comps[1:])
        assert all(x['execution_state']['states']==['finished'] for x in comps[1:])
    answers=[z['verbatim'] for x in comps for q in x['queries'] for z in q['answers']]
    reported={}
    if answers:
        assert len(answers)==1
        for name,val in re.findall(r'(x_\d+|y_\d+|total) = (-?\d+)',answers[0]): reported[name]=int(val)
        assert reported=={name:val for name,val in eb.items() if name not in ('t1','t2','t3')}
    assert bool(answers)==bool(eb and not fail)
    if not fail and not answers: assert not a['print']
    assert all(not x['steps']['budget_exhausted'] for x in comps)
    checked = (bound,free,held,failure,answers)
    CHECKED_STAGES[cachekey] = checked
    return checked

def classify_stage(d,s,path):
    bound,free,held,failure,answers=validate_stage(d,s)
    run=d['run']; c=run['configuration'];prob=run['subproblem'];n=run['parameters']['n'];k=s['stage'];a=s['attempts'][-1]
    h=sum(held.values()); fail=prob=='P16d' and k==3
    rep='explicit' if fail or not h else 'residual'
    simp=None if rep!='residual' else ('inconsistency undetected' if prob=='P16d2' and k==2 else 'reducible' if prob=='P16b' and k==2 else 'reduced')
    identical=not bound if rep=='residual' else None
    base=n if prob=='P16b' else n-1 if prob=='P16a' else 2*(n-1)
    inrels=base+(4 if prob=='P16b' and k>=2 else 0)+(1 if (prob=='P16a' and k==2) or (prob=='P16b' and k==3) or (prob in ('P16c','P16d') and k>=2) or (prob=='P16d2' and k==2) else 0)+(1 if prob in ('P16c','P16d') and k==3 else 0)
    inoccs=2*base+(12 if prob=='P16b' and k>=2 else 0)+(1 if (prob=='P16a' and k==2) or (prob=='P16b' and k==3) or (prob in ('P16c','P16d') and k>=2) else 0)+(1 if prob in ('P16c','P16d') and k==3 else 0)+(2 if prob=='P16d2' and k==2 else 0)
    if fail:
        reasoning=f'The stored x_n={n-1} conflicts with x_n=0, and the printed no-solution report denotes the empty valid set. Remaining y work does not create a solution.'
    elif prob=='P16d2' and k==2:
        reasoning=f'Telescoping the n-1 x successor equations gives x_n=x_1+{n-1}. The additional equality x_n=x_1 implies {n-1}=0, impossible. The held conjunction is exactly the input, hence equivalent to the empty valid set, although no inconsistency is reported.'
    elif prob=='P16a':
        reasoning='Telescoping successor equations gives x_i=x_1+i-1 for arbitrary integer x_1.' if k==1 else f'Every observed binding was checked against x_i=i-{(n+1)//2}; all {n} variables are fixed, with no held relation.'
    elif prob=='P16b':
        reasoning='The checked n successor relations give x_i=x_1+i-1 over all integers.'
        if k==2: reasoning+=' The four primitive sums, existentially projecting t1,t2,t3, give total=5*x_1+10*m. They can be shortened to the single primitive relation total=5*x_(2m+1), alongside the same chain; thus reducible.'
        if k==3: reasoning=f'All x_i=i-1, total=10*m={10*(n//4)}, and t1=m,t2=3m,t3=6m were checked; the explicit joint outcome is unique.'
    else:
        reasoning='Both complete successor chains are held, independently; telescoping gives x_i=x_1+i-1 and y_i=y_1+i-1 for arbitrary integer first elements.' if k==1 else f'The {n} checked x_i=i-1 bindings and the entire held y successor chain denote exactly the valid outcomes, for every integer y_1.'
        if prob=='P16c' and k==3: reasoning=f'All {2*n} checked bindings give x_i=i-1 and y_i=i+4; the explicit outcome is unique.'
    eq={'equivalent':True,'reasoning':reasoning,'check':'classify.py: expected(), validate_stage(); exact binding and held-relation multiset comparison, plus the integer argument stated here'}
    unknown_repr=('S.suspend.Var objects, unbound refs name themselves; numeric repr after binding' if c=='extended' else 'string place names in held relation tuples; absence from known means unbound; None is used only while evaluating')
    comps=a['computations']
    obs={
        'report_verbatim':a['print'],
        'answers_verbatim':answers,
        'raw_state_source':str(path.relative_to(ROOT))+f'#/stages/{k-1}/attempts/0/observe',
        'unknowns_representation':unknown_repr,
        'numeric_bindings_count':len(bound),
        'registered_unbound_variables':len(free) if c=='extended' else None,
        'bindings_description':reasoning if bound else 'No integer value is bound.',
        'alternatives':{'count':0,'held_as':'none','peak':None},
        'suspended':{'count':h,'kind':'queued callable Relation goals' if c=='extended' else 'indexed relation tuples','peak':None,'residual_description': 'successor relations plus four primitive total sums' if prob=='P16b' and k==2 else 'two successor chains and endpoint equality' if prob=='P16d2' and k==2 else 'both successor chains' if h==2*(n-1) else 'y successor chain' if prob in ('P16c','P16d') and k>=2 else 'x successor chain' if h else 'none'},
        'execution_by_computation':{x['id']:x['execution_state']['states'] for x in comps},
        'steps_by_computation':{x['id']:x['steps']['stage'] for x in comps},
        'repeated_work_measurement':None,
        'manual_actions':a['manual_actions'],
        'conclusion_withdrawn':('The new no-solution report supersedes the previous consistent residual; x bindings are retained without rollback, and the unbound y chain and its waiting relations remain. No earlier inferred integer value is changed.' if fail else 'No earlier reported conclusion is withdrawn.'),
        'measurements':'Null peaks and repeated-work figures are unavailable, not zero (AMENDMENTS 3.1).',
    }
    if prob=='P16b':
        obs['contributors']='Four computations share one module/store; side by side in stdlib-concurrency with threading.Lock; sequential spawn in core and extended. Stage classification is joint as P16b requires.'
        if k==1: obs['spawned']=[{'id':x['id'],'side_by_side':x['side_by_side'],'state':x['execution_state']['states']} for x in comps[1:]]
    if prob in ('P16c','P16d') and k>=2:
        obs['locality']='Code-index inference: a newly bound variable only visits its watchers; no other-chain succ is examined. Aggregate cost relation counts support this but records do not tag per-chain calls.'
    return {'configuration':c,'instance':run['instance'],'program':Path(run['program']['path']).name,'record':str(path.relative_to(ROOT)),'stage':k,'reached':True,'semantic':'complete','representation':rep,'simplification':simp,'identical_to_posed':identical,'residual_size':({'residual_relations':h,'residual_unknown_occurrences':sum(sum(isinstance(p,str) for p in ps)*cnt for (_,ps),cnt in held.items()),'input_primitive_relations':inrels,'input_unknown_occurrences':inoccs,'numeric_bindings':len(bound),'convention':'Count undecided primitive relations; bindings separately. succ is a+1=b; total is four binary additions, with fresh t1,t2,t3; equalities arriving as facts count in input.'} if rep=='residual' else None),'execution_state':comps[0]['execution_state']['states'],'residual_equivalence':eq,'observations':obs,'rule':'SPECIFICATION Outcomes 1-3 and reported residual rule; P16 valid outcomes; P07f for undetected inconsistency; AMENDMENTS 3.1-3.2. P16d stage 3 uses the explicit valid empty-set report in preference to retained state.'}

def main():
    texts=[]
    for line in (ROOT/'results/python/tokens/TEXTS-1D-P16.tsv').read_text().splitlines()[1:]:
        first,also=line.split('\t',1)
        texts.append((first,also.split() if also else []))
    tokens={key:class_tokens(key) for key,_ in texts}
    # Shared texts have identical mechanisms in these configurations;
    # retain the supplied first path only.
    for key,others in texts:
        for other in others:
            assert read_tokens(key)==read_tokens(other)
            assert (ROOT/'programs/python'/key).read_bytes()==(ROOT/'programs/python'/other).read_bytes()
    records={}
    for c in CONFIGS:
        for dirname in ('raw','raw-rerun-m2'):
            for path in sorted((ROOT/'results/python'/c/'P16'/dirname).glob('*.json*')):
                d=load_record(path)
                run=d['run']
                assert run['complete'] and run['incomplete_reason'] is None
                for s in d['stages']: validate_stage(d,s)
                key=(c,run['instance'],Path(run['program']['path']).name,run['mode'])
                assert key not in records
                records[key]=(path,d)
    outcomes=[]; differences=[]
    for (c,instance,program,mode),(path,d) in sorted(records.items()):
        if mode!='behaviour': continue
        for s in d['stages']:
            entry=classify_stage(d,s,path)
            costpath,cost=records[c,instance,program,'cost']
            cs=next(t for t in cost['stages'] if t['stage']==s['stage'])['attempts'][-1]
            entry['observations']['cost_problem_operations']={'record':str(costpath.relative_to(ROOT)),'by_computation':{x['id']:x['problem_operations'] for x in cs['computations']}}
            outcomes.append(entry)
        for othermode in ('cost','storage'):
            op,od=records[c,instance,program,othermode]
            assert len(d['stages'])==len(od['stages'])
            for s,os in zip(d['stages'],od['stages']):
                before=classify_stage(d,s,path);after=classify_stage(od,os,op)
                fields=('reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence')
                b={f:before[f] for f in fields}; t={f:after[f] for f in fields}
                if b!=t:
                    differences.append({'configuration':c,'instance':instance,'program':program,'mode':othermode,'record':str(op.relative_to(ROOT)),'stage':s['stage'],'behaviour':b,'this_mode':t,'note':'Classification differs from behaviour.'})
    express=[]
    mechanisms=[]
    for c in CONFIGS:
        for prob in ('P16a','P16b','P16c','P16d','P16d2'):
            file=prob+'.py'; key=c+'/'+file
            if key not in tokens: key='core/'+file
            spans=tokens[key]
            sr=[{'from':s['from'],'to':s['to']} for s in spans if s['class']=='S' and not (c=='extended' and ': unknown,' in s['construct'])]
            mechanisms.append({'configuration':c,'program':file,'mechanism':'program-supplied generic indexed relation store' if c!='extended' else 'program-supplied generic queued-relation adapter','listed_at_phase_4':False,'tokens':sum(s['to']-s['from']+1 for s in sr),'token_path':key,'token_ranges':sr,'configuration_consequence':'METRICS 19: S makes the effective configuration extended by this mechanism; configuration above preserves the raw record label.'})
            if c=='extended':
                interner=[{'from':s['from'],'to':s['to']} for s in spans if s['class']=='S' and ': unknown,' in s['construct']]
                if interner:
                    mechanisms.append({'configuration':c,'program':file,'mechanism':'program-supplied generic name-to-Var interning','listed_at_phase_4':False,'tokens':sum(s['to']-s['from']+1 for s in interner),'token_path':key,'token_ranges':interner})
                mechanisms.append({'configuration':c,'program':file,'mechanism':'S.suspend: logic variables, dereference and suspension queue','listed_at_phase_4':True,'tokens':537,'token_path':'harnesses/python/S/suspend.py (phase-4 frozen size; not part of TEXTS-1D-P16)','token_ranges':None,'counting':'537 once for the configuration, shared by all five programs; import/call-site tokens are C and are already in program classes.'})
            express.append({'configuration':c,'subproblem':prob,'direction':None,'expressibility':'not expressible' if c!='extended' else 'expressible with reformulation','reason':('The submitted generic store accepts an arbitrary evaluator registry and arbitrary arity place tuples; post/examine/propagate are relation-independent and reusable beyond P16, so they are S under METRICS 19, not a problem-specific R solver. Core/stdlib lack native undecided integer relations. These runs remain under their recorded labels but require an extended mechanism.' if c!='extended' else 'With the admitted suspension queue and the program-supplied generic goal adapter, the successor/equality/sum meaning is held over all integers. Knownness branches, callable relation encoding and variable-identity registry are reformulation (R); no finite domain or enumeration is imposed. P16d2 remains expressible as an equivalent residual even though inconsistency is not detected.')})
    result={'tokens':tokens,'outcomes':outcomes,'mode_differences':differences,'expressibility':express,'late_definition':[],'s_mechanisms':mechanisms}
    (OUT/'python.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    counts=collections.Counter()
    for key,ss in tokens.items():
        rows=read_tokens(key); cover=[]
        for s in ss:
            cover.extend(range(s['from'],s['to']+1));counts[s['class']]+=s['to']-s['from']+1
        assert cover==list(range(len(rows)))
    assert len(records)==189 and len(outcomes)==153
    assert not differences
    # Reconcile permitted job logs to every record rather than presuming
    # a directory's contents exhaust the jobs.
    logjobs=[]
    for c in CONFIGS:
        for line in (ROOT/f'results/python/logs/1D-{c}-P16.tsv').read_text().splitlines():
            cols=line.split('\t');logjobs.append((cols[1],cols[2],cols[3],cols[4]))
    assert collections.Counter(logjobs)==collections.Counter(list(records))
    summary={'distinct_texts':len(tokens),'tokens':dict(sorted(counts.items())),'records_checked':len(records),'behaviour_runs':63,'behaviour_stages':len(outcomes),'semantic':dict(collections.Counter(o['semantic'] for o in outcomes)),'representation':dict(collections.Counter(o['representation'] for o in outcomes)),'simplification':dict(collections.Counter(o['simplification'] for o in outcomes if o['simplification'])),'execution':dict(collections.Counter(tuple(o['execution_state']) for o in outcomes)),'mode_differences':len(differences)}
    summary['execution']={','.join(k):v for k,v in summary['execution'].items()}
    (OUT/'validation.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
