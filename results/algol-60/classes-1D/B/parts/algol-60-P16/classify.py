"""Independent classifier B, P16. Reads frozen tokens and permitted records only.

No ALGOL program, interpreter, harness, or tokenizer is executed.
Run: python3 classify.py
"""
from pathlib import Path
import collections
import csv
import difflib
import gzip
import json
import re

ROOT = Path('~/cp-roles/classifier-1D-B')
OUT = Path(__file__).resolve().parent
NAMES = ['P16a', 'P16b', 'P16c', 'P16d', 'P16d2']

def frozen(key):
    with (ROOT / 'results/algol-60/tokens' / (key + '.tokens.tsv')).open() as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    assert [int(r['index']) for r in rows] == list(range(len(rows)))
    return rows

def token_classes(name):
    key = 'report/' + name + '.alg'
    rows = frozen(key)
    ts = [r['token'] for r in rows]
    byline = collections.defaultdict(list)
    for i, r in enumerate(rows):
        byline[int(r['line'])].append(i)
    labels = [None] * len(rows)

    def put(a, b, c, what, rule):
        for i in range(a, b+1):
            labels[i] = (c, what, rule)

    def lines(a, b, c, what, rule):
        for l in range(a, b+1):
            if l in byline:
                ids = byline[l]
                put(ids[0], ids[-1], c, what + f' (source line {l})', rule)

    def find(pat, start=0, end=None):
        # Patterns match the supplied frozen token strings; never tokenize source.
        p = pat.split(' ')
        for i in range(start, len(ts) if end is None else end):
            if ts[i:i+len(p)] == p:
                return i, i+len(p)-1
        raise AssertionError((name, pat, start))

    def pattern(pat, c, what, rule, start=0, end=None, separator=False):
        a,b = find(pat, start, end)
        if separator and a and ts[a-1] == ';':
            a -= 1
        put(a,b,c,what,rule)
        return b+1

    def proc(pname, c, what, rule):
        a,_=find('procedure '+pname)
        # Names after end are included by the frozen tokenizer.
        if pname=='place':
            b,_=find('procedure values',a)
            e=b-1
        else:b,e=find('end '+pname, a)
        put(a,e,c,what,rule)
        return a,e

    # First give every source-line construct a role; more specific nested
    # constructs below override it under rule 10.
    lines(1,999,'R','P16-specific relation holding / store plumbing','METRICS rule 19 (problem-specific holding); rule 10')
    put(0,0,'P','outer problem program block','METRICS rules 1, 10')
    put(len(ts)-1,len(ts)-1,'P','outer problem program block closure','METRICS rules 1, 10')

    # Mixed declarations, with commas attributed to the following declarator.
    ids=byline[8]
    put(ids[0],ids[-1],'P','instance size and problem index declarations','METRICS rules 1, 7, 10')
    a,b=find(', cap , m , i , code , k')
    put(a,b,'H','harness-only instance/message words and message-loop index','harnesses/algol-60/README 2.7.5; METRICS rules 10, 13, 20')
    a,b=find(', nrmax')
    put(a,b,'R','capacity of the relation store','METRICS rules 19, 20')
    lines(10,12 if name=='P16a' else 11,'H','read instance line and arrival-order codes','harnesses/algol-60/README 2.7.1; METRICS rule 13')
    if name=='P16a':
        lines(13,13,'P','number of chain unknowns (nonpositive-size fallback unused by suite)','METRICS rules 1, 7')
    elif name=='P16b':
        lines(12,13,'P','m=n/4 and number of problem unknowns','METRICS rules 1, 7')
    else:
        lines(12,13,'P','two chains of n unknowns; integer index encoding','METRICS rules 1, 7')

    # Counters and problem-index declarators in the store declaration.
    line16=byline[16]
    for var in ['nheld','nknown','sx','sxx','sxy','sw','sd','tx','fx','mostx']:
        if var in ts[line16[0]:line16[-1]+1]:
            pattern(', '+var,'H','declaration of observation-only counter '+var,
                    'harnesses/algol-60/README 2.7.4; METRICS rules 13, 20',line16[0],line16[-1]+1)
    for var in ['kval','j','c','tot']:
        if name=='P16d2' and var=='kval':
            continue  # unused holding-template local; P16d2 has no value fact
        if var in ts[line16[0]:line16[-1]+1]:
            pattern(', '+var,'P','stage value or problem index '+var,'METRICS rules 1, 7, 20',line16[0],line16[-1]+1)
    lines(17,17,'P','flag recording a failed arithmetic/equality test','METRICS rules 1, 19 (fully known relation)')
    pattern(', ex','H','per-relation examination counter declaration (shared group bounds stay R)',
            'harnesses/algol-60/README 2.7.4; METRICS rules 10, 20',byline[18][0],byline[18][-1]+1)

    proc('occur','R','append P16 relation occurrence to its unknown list','METRICS rule 19 (P16-specific holding)')
    ga,ge=proc('give','R','record a newly known P16 unknown and enqueue it','METRICS rule 19 (P16-specific holding)')
    da,de=proc('decide','R','remove decided P16 relation from held work','METRICS rule 19 (P16-specific holding)')
    ea,ee=proc('examine','R','P16 relation evaluator: store lookup, known-place tests, holding verdicts','METRICS rules 19, 10')
    proc('propagate','R','follow occurrence lists from the queue of newly known P16 unknowns','METRICS rule 19 (P16-specific holding)')
    pa,pe=proc('pose','R','install a P16 relation, index its occurrences, examine and propagate','METRICS rule 19 (P16-specific holding)')
    for pname in ['num','uname','values','relations','binds'] + (['place'] if name=='P16b' else []):
        proc(pname,'H','output adapter '+pname+' renders already held state','METRICS rule 13; harnesses/algol-60/README 2.7.3')

    # Counter updates anywhere outside output adapters. Their separating
    # semicolon belongs to this following construct (rule 20).
    for var, rhs in [('nknown','nknown + 1'),('nheld','nheld - 1'),
                     ('ex [ r ]','ex [ r ] + 1'),('sx','sx + 1'),
                     ('sd','sd + 1'),('sw','sw + 1'),('fx','fx + 1'),('tx','tx + 1')]:
        pat=var+' := '+rhs
        cursor=0
        while True:
            try: a,b=find(pat,cursor,pe+1)
            except AssertionError: break
            if a and ts[a-1]==';':a-=1
            put(a,b,'H','observation-only counter update '+var,'harnesses/algol-60/README 2.7.4; METRICS rules 13, 20')
            cursor=b+1
    pattern('if ex [ r ] > mostx then mostx := ex [ r ]','H','maximum examination counter','harnesses/algol-60/README 2.7.4; METRICS rule 13',ea,ee,separator=True)
    pattern('ex [ nr ] := 0','H','initialize newly posed relation examination counter','harnesses/algol-60/README 2.7.4; METRICS rules 13, 20',pa,pe,separator=True)
    if name in ['P16c','P16d','P16d2']:
        pattern('if a ≤ nx then sxx := sxx + 1 else sxy := sxy + 1','H','examination counters by chain','harnesses/algol-60/README 2.7.4; METRICS rule 13',ea,ee,separator=True)
    # Every actual evaluation direction and fully known test is P by rule 19.
    for pat in ['if val [ b ] ≠ val [ a ] + 1 then inconsistent := true',
                'give ( b , val [ a ] + 1 )','give ( a , val [ b ] - 1 )']:
        pattern(pat,'P','succ evaluator: test or compute one place','METRICS rule 19 (evaluator exception); rules 10, 20',ea,ee,separator=True)
    if name=='P16d2':
        pats=['if val [ a ] ≠ val [ b ] then inconsistent := true',
              'give ( b , val [ a ] )','give ( a , val [ b ] )']
    else:
        pats=['if val [ a ] ≠ rc [ r ] then inconsistent := true','give ( a , rc [ r ] )']
    for pat in pats:
        pattern(pat,'P','equality evaluator: test or compute one place','METRICS rule 19 (evaluator exception); rules 10, 20',ea,ee,separator=True)
    if name=='P16b':
        # Local sum arithmetic is P; finding/counting absent places is R.
        pattern(', t , s','P','sum evaluator arithmetic/index local declarations','METRICS rules 7, 19, 20',ea,ee)
        pattern('s := 0','P','initialize the sum of known total operands','METRICS rules 7, 19',ea,ee,separator=True)
        pattern('for t := 1 step 1 until 5 do','P','sum the five problem operands','METRICS rules 7, 19, 10',ea,ee,separator=True)
        a,b=find('for t := 1 step 1 until 5 do',ea,ee)
        put(b+1,b+1,'P','sum aggregation block opener','METRICS rules 7, 10')
        a,b=find('end ; if unk = 0',a,ee)
        put(a,a,'P','sum aggregation block closure','METRICS rules 7, 10')
        for pat in ['s := s + val [ sp [ t ] ]',
                    'if val [ a ] ≠ s then inconsistent := true',
                    'give ( a , s )','give ( sp [ miss ] , val [ a ] - s )']:
            pattern(pat,'P','total evaluator: sum, fully known check, or compute missing place','METRICS rules 7, 19 (evaluator exception), 10, 20',ea,ee,separator=True)

    # Split chained initialization so pure instrumentation is H.
    init,_=find('nr := nheld := nknown :=',ee)
    endinit,_=find('for i := 1 while true do',init)
    for i in range(init,endinit):
        if ts[i] in ['nheld','nknown','sx','sxx','sxy','sw','sd','tx','fx','mostx'] and ts[i+1]==':=':
            put(i,i+1,'H','initialize observation-only counter '+ts[i],'harnesses/algol-60/README 2.7.4; METRICS rules 10, 13')
    # Literal 0 of a chained assignment is shared with the store initializer,
    # and stays R; semicolons follow the next statement.
    pattern('inconsistent := false','P','initialize failed-relation flag','METRICS rules 1, 19, 20',init,endinit,separator=True)
    if name=='P16b':pattern('tot := nu','P','index of problem unknown total','METRICS rules 1, 7, 20',init,endinit,separator=True)
    loop,_=find('for i := 1 while true do',init)
    answer,_=find('if ¬ inconsistent then',loop)
    put(loop,len(ts)-3,'H','harness message loop, dispatch and rendering of already computed state','harnesses/algol-60/README 2.7.2-3; METRICS rules 10, 13')
    # Stage bodies are the problem's own information, not H.
    mainlines={'P16a':[(181,189),(194,196)],
               'P16b':[(215,216),(221,222),(227,228)],
               'P16c':[(182,183),(188,189),(194,195)],
               'P16d':[(182,183),(188,189),(194,195)],
               'P16d2':[(184,185),(190,190)]}[name]
    for a,b in mainlines:
        lines(a,b,'P','pose the prescribed stage information, including its collection order','METRICS rules 1, 7, 10; harness README 2.7 (stage-constant reads are P)')
    # Stage dispatch's enclosing begin/end belong to H; collection-order
    # branches inside stage 1 of P16a belong to P.
    # Separators are corrected after all annotations (rule 20).
    for i,t in enumerate(ts):
        if t==';' and i+1<len(ts):
            labels[i]=labels[i+1]
    assert all(labels)
    return rows,labels

def spans(labels):
    result=[]
    for i,label in enumerate(labels):
        if not result or label!=(result[-1]['class'],result[-1]['construct'],result[-1]['rule']):
            result.append({'from':i,'to':i,'class':label[0],'construct':label[1],'rule':label[2]})
        else:result[-1]['to']=i
    return result

def classify_tokens():
    result={}
    for name in NAMES:
        rows,labels=token_classes(name)
        result['report/'+name+'.alg']=spans(labels)
        xr=frozen('x1/'+name+'.a60')
        xt=[r['token'] for r in xr]
        rt=[r['token'] for r in rows]
        mapped=[None]*len(xr)
        # Frozen texts differ solely in the dialect's input/output constructs.
        # Map equal frozen token subsequences; audit every changed hunk.
        for tag,a,b,c,d in difflib.SequenceMatcher(None,[x.lower() for x in rt],[x.lower() for x in xt],autojunk=False).get_opcodes():
            if tag=='equal':mapped[c:d]=labels[a:b]
            elif c<d:
                classes={x[0] for x in labels[a:b]}
                if not classes:classes={labels[min(a,len(labels)-1)][0]}
                assert len(classes)==1,(name,tag,a,b,c,d,classes)
                cls=next(iter(classes))
                assert cls in ['H','P'],(name,tag,a,b,c,d,classes)
                what='X1 input/output form of '+(labels[a][1] if a<len(labels) else labels[-1][1])
                mapped[c:d]=[(cls,what,'harness README 2.1, 2.7; METRICS rules 10, 13, 20' if cls=='H' else 'METRICS rules 1, 7; harness README 2.7: stage-constant read is P')]*(d-c)
        assert all(mapped)
        mapped[-4]=('H','X1 reporting block closure','METRICS rules 10, 13')
        mapped[-3]=('H','harness message loop closure','harness README 2.7.2; METRICS rules 10, 13')
        mapped[-2]=('R','P16 relation-store block closure','METRICS rules 10, 19')
        mapped[-1]=('P','outer problem program block closure','METRICS rules 1, 10')
        # Check byte identity of shared source texts without reading other notes.
        assert (ROOT/'programs/algol-60/x1'/(name+'.a60')).read_bytes()==(ROOT/'programs/algol-60/x1sim'/(name+'.a60')).read_bytes()
        result['x1/'+name+'.a60']=spans(mapped)
    return result

def read_record(p):
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:return json.load(f)

def ordered_edges(sub,n,order):
    if sub=='P16b':return [('x'+str(i),'x'+str(i+1)) for i in range(1,n+1)]
    indices=list(range(1,n))
    if order=='descending':indices=indices[::-1]
    if order=='interleaved':indices=list(range(1,n,2))+list(range(2,n,2))
    return [(v+str(i),v+str(i+1)) for v in (['x'] if sub=='P16a' else ['x','y']) for i in indices]

def check_report(run,s,a):
    """Exact comparison of every reported relation and binding, no sampling.

    The independent expected family follows P16's formulas. Equivalence
    arguments in the JSON/notes establish it for every integer parameter,
    rather than checking only a finite domain.
    """
    sub=run['subproblem'];n=run['parameters']['n'];order=run['parameters']['order'][0]
    c=a['computations'][0];answers=[v['verbatim'] for q in c['queries'] for v in q['answers']]
    raw=a['observe']['raw']
    if 'error' in c['execution_state']['states']:
        assert not answers and not raw
        return
    expected_bind={}
    if sub=='P16a' and s==2:expected_bind={f'x{i}':i-(n+1)//2 for i in range(1,n+1)}
    if sub=='P16b' and s==3:
        expected_bind={f'x{i}':i-1 for i in range(1,n+2)};expected_bind['total']=10*(n//4)
    if sub in ['P16c','P16d'] and s>=2:expected_bind={f'x{i}':i-1 for i in range(1,n+1)}
    if sub=='P16c' and s==3:expected_bind.update({f'y{i}':i+4 for i in range(1,n+1)})
    actual={k:int(v.strip()) for k,v in (a['observe']['bindings'] or {}).items()}
    assert actual==expected_bind,(run['run_id'],s,'bindings')
    edges=ordered_edges(sub,n,order)
    if expected_bind:
        edges=[(v,w) for v,w in edges if v not in expected_bind]
    if sub=='P16d' and s==3:
        assert not answers and 'no solution:' in raw
    else:
        assert len(answers)==1
        ans=answers[0]
        assert re.findall(r'succ\((x\d+|y\d+),\s*(x\d+|y\d+)\)',ans)==edges,(run['run_id'],s,'edges')
        vals={k:int(v) for k,v in re.findall(r'\b(x\d+|y\d+|total)\s*=\s*(-?\d+)\b',ans)}
        assert vals==expected_bind,(run['run_id'],s,'answer values')
        if sub=='P16b' and s==2:
            compact=re.sub(r'\s+','',ans)
            assert 'total='+ '+'.join(f'x{1+j*(n//4)}' for j in range(5)) in compact
        if sub=='P16d2' and s==2:assert re.search(rf'x{n}\s*=\s*x1\b',ans)
        parts=[f'{v}={w}' for v,w in expected_bind.items()]
        expected=','.join(parts) if parts else 'nounknownisknown'
        conditions=[f'succ({v},{w})' for v,w in edges]
        if sub=='P16b' and s==2:conditions.append('total='+'+'.join(f'x{1+j*(n//4)}' for j in range(5)))
        if sub=='P16d2' and s==2:conditions.append(f'x{n}=x1')
        if conditions:expected+=',where'+','.join(conditions)
        assert re.sub(r'\s+','',ans)==expected,(run['run_id'],s,'exact answer grammar')
    # The held report is independently read by observe(), not just printed
    # posed data. It is what later give/propagate acts on.
    assert re.findall(r'succ\((x\d+|y\d+),\s*(x\d+|y\d+)\)',raw)==edges
    held=len(edges)+(sub=='P16b' and s==2)+(sub=='P16d2' and s==2)
    recorded=c['suspended']['at_boundary']
    assert (recorded==held if held else recorded is None)
    base=n if sub=='P16b' else n-1 if sub=='P16a' else 2*(n-1)
    decided=(base if (sub=='P16a' and s==2) or (sub=='P16b' and s==3) or (sub=='P16c' and s==3) else n-1 if sub in ['P16c','P16d'] and s>=2 else 0)
    expected_ops={'succ-examined':base+decided,'succ-decided':decided,'succ-waited':base}
    expected_ops['equality-examined' if sub=='P16d2' else 'equation-examined']=(s-1 if sub!='P16b' else int(s==3))
    if sub=='P16b':expected_ops['total-examined']=[0,1,6][s-1]
    if sub in ['P16c','P16d','P16d2']:
        expected_ops['succ-x-examined']=(n-1)*(2 if sub!='P16d2' and s>=2 else 1)
        expected_ops['succ-y-examined']=(n-1)*(2 if sub=='P16c' and s==3 else 1)
    assert c['problem_operations']==expected_ops,(run['run_id'],s,'operation counters')
    return expected_bind,held

def sizes(sub,n,s):
    base=n if sub=='P16b' else n-1 if sub=='P16a' else 2*(n-1)
    adds=(4 if sub=='P16b' and s>=2 else 0)+(1 if sub=='P16b' and s>=3 else 0)
    if sub=='P16a':adds=s-1
    elif sub in ['P16c','P16d']:adds=s-1
    elif sub=='P16d2':adds=s-1
    input_rel=base+adds
    input_occ=2*base+(12 if sub=='P16b' and s>=2 else 0)+(1 if sub=='P16b' and s>=3 else 0)
    if sub in ['P16a','P16c','P16d']:input_occ=2*base+s-1
    elif sub=='P16d2':input_occ=2*base+2*(s-1)
    return {'primitive_relations':input_rel,'unknown_occurrences':input_occ}

def classify_stage(p,d,s,previous):
    run=d['run'];a=s['attempts'][-1];k=s['stage'];sub=run['subproblem'];n=run['parameters']['n']
    c=a['computations'][0];states=c['execution_state']['states'];fault='INVALID' in p.name or bool(d['harness_faults'])
    error='error' in states
    reached=not(error and k>1 and (any('during the replay' in t for t in a.get('notes',[])) or previous is False))
    # After a failed replay the INVALID records call an already dead process
    # incremental. That does not make the later stage reached.
    result={'configuration':run['configuration'],'instance':run['instance'],
            'program':Path(run['program']['path']).name,'record':str(p.relative_to(ROOT)),
            'stage':k,'reached':reached,'semantic':'none reported' if error else 'complete',
            'representation':None,'simplification':None,'identical_to_posed':None,'residual_size':None,
            'input_size':sizes(sub,n,k),'execution_state':states if reached else ['not reached'],
            'residual_equivalence':None,'harness_fault':fault,
            'rule':'SPECIFICATION Outcomes 1-3; P16 valid outcomes; METRICS rule 19'}
    answers=[v['verbatim'] for q in c['queries'] for v in q['answers']]
    obs={'answers_verbatim':answers,'observe_verbatim':a['observe']['raw'],
         'unknowns_representation':'Boolean kn[u] records knownness; integer val[u] holds a value only if kn[u] is true; x/y/total names are integer indices. No imposed finite integer domain.',
         'alternatives':c['alternatives'],'suspended':c['suspended'],
         'problem_operations_cumulative':c['problem_operations'],
         'problem_operations_this_stage':None,
         'conclusions_withdrawn':'none reported',
         'manual_actions':a['manual_actions']+d['manual_actions'],
         'posing':a['posed'],'steps':c['steps'],
         'store':a['store'], 'measurement_note':'Null measurements are unavailable, not zero. No steps/store measurement exists for x1sim.'}
    result['observations']=obs
    if sub=='P16b':obs['contributors']='Four contributions posed as one conjunction in main; no separate computations share unknowns (permitted P16b fallback).'
    if error:
        result['stopped_by']={'stage':1,'execution_state':['error'],'error_verbatim':c['execution_state']['error_verbatim'] if k<3 else 'Error: Index 0 is beyond limits for array [1:'+str(n+2 if sub=='P16b' else n if sub=='P16a' else 2*n)+']\n'}
        result['rule']='AMENDMENTS 3.2; harness ALGOL A4: failed replay or dead process does not reach the later stage' if not reached else 'SPECIFICATION Outcomes 1, 3: no report before the first-stage array-index error'
        obs['error_verbatim']=c['execution_state']['error_verbatim']
        obs['availability']='No answer, observe block, alternative count, suspension count or bindings was observable. First-stage error location within setup/stage processing is not identified by this record.'
        return result
    binds,held=check_report(run,k,a)
    obs['known_unknowns_count']=len(binds)
    obs['held_relations_count']=held
    obs['alternatives_interpretation']='No alternatives are held: the source has no alternative-holding structure or search. This is a source-based observation; a null raw counter remains unavailable as a measurement.'
    if not held:obs['suspended_interpretation']='No held relation remains: count 0 inferred from the completed observe block and held relations: none; the raw tag count is null.'
    empty=sub=='P16d' and k==3
    if empty:
        result['representation']='explicit'
        result['residual_equivalence']='Equivalent: observe explicitly reports no solution, since x_n=n-1 from stage 2 contradicts the new x_n=0 for n>1. Retained x bindings and y work are stale state, not a reported solution of the failed conjunction.'
        obs['contradiction_detected']=True
        obs['conclusions_withdrawn']='The joint solution family becomes empty; the program reports no solution. No stored x binding or y relation is withdrawn or changed.'
        obs['y_chain']='All n-1 y relations remain held and all y values unknown; no y relation is re-examined at the contradiction stage.'
        obs['contradiction_work']='One newly posed equality examination; no further succ examinations. See paired cost stage steps for interpreter work including reporting.'
    elif held:
        result['representation']='residual'
        result['identical_to_posed']=not bool(binds)
        result['simplification']='inconsistency undetected' if sub=='P16d2' and k==2 else 'reducible' if sub=='P16b' and k==2 else 'reduced'
        rels=held+3 if sub=='P16b' and k==2 else held
        occ=2*held+10 if sub=='P16b' and k==2 else 2*held
        result['residual_size']={'primitive_relations':rels,'unknown_occurrences':occ,'known_bindings':len(binds),
                                 'input':result['input_size'],'unit':'relations left to decide; unknown occurrences after primitive decomposition; bindings counted separately'}
        if sub=='P16d2' and k==2:
            reason='Equivalent to the empty valid outcome set: summing the x-chain successors gives x_n=x_1+n-1, and the held x_n=x_1 forces n-1=0, impossible for all three sizes. All 2(n-1)+1 relations are still held; the inconsistency is undetected.'
            obs['contradiction_detected']=False
            obs['y_chain']='n-1 y relations remain held and all y values unknown; only the new equality is examined at this stage.'
        else:
            reason='Equivalent over all integers: each held succ(a,b) means b=a+1, so induction gives x_i=x_1+i-1'+(' and independently y_i=y_1+i-1' if sub in ['P16c','P16d'] else '')+'.'
            if sub=='P16b':
                reason+=' total is free at stage 1.' if k==1 else ' The held total relation sums the five boundary positions, hence total=5*x_1+10*(n/4). Equivalently total=5*x_(2m+1), so the four additions can be reduced to one multiplication after using the chain.'
            if binds:reason+=' The known x bindings are exactly i-1, leaving only the original y chain free.'
            reason+=' A single free chain needs one primitive arithmetic relation per nonfirst unknown; expressing offsets from its first element keeps the same relation and unknown-occurrence counts, so the chain alone is reduced.'
        result['residual_equivalence']=reason+' Every displayed edge and binding is checked by classify.py/check_report, not by sampling integer values.'
    else:
        result['representation']='explicit'
        result['residual_equivalence']='Equivalent unique solution: '+({'P16a':'all x_i=i-ceil(n/2)', 'P16b':'all x_i=i-1 and total=10*(n/4)', 'P16c':'all x_i=i-1 and y_i=i+4'}[sub])+'. classify.py/check_report verifies every answer value and every observed binding, with no relation left held.'
    return result

def main():
    token_result=classify_tokens()
    with (ROOT/'results/algol-60/tokens/TEXTS-1D-P16.tsv').open() as f:
        manifest=list(csv.DictReader(f,delimiter='\t'))
    assert set(token_result)=={r['text'] for r in manifest}
    records=[]
    for cfg in ['report','x1','x1sim']:
        for directory in ['raw','raw-rerun-m2']:
            for p in sorted((ROOT/'results/algol-60'/cfg/'P16'/directory).glob('*.json*')):
                records.append((p,read_record(p)))
    outcomes=[];behaviour={};mode_comparisons=0
    for p,d in records:
        if d['run']['mode']!='behaviour':continue
        previous=None
        for s in d['stages']:
            r=classify_stage(p,d,s,previous);outcomes.append(r)
            previous=r['reached'] and 'error' not in r['execution_state']
        behaviour[(d['run']['configuration'],d['run']['instance'],d['run']['program']['path'])]=(p,d)
    differences=[]
    # Account for every job in the three permitted P16 logs, including INVALID.
    logged=[]
    for cfg in ['report','x1','x1sim']:
        with (ROOT/'results/algol-60/logs'/('1D-'+cfg+'-P16.tsv')).open() as f:
            for line in f:
                cols=line.rstrip('\n').split('\t')
                if len(cols)>=5 and cols[1]==cfg:
                    logged.append((cols[1],cols[2],cols[3],cols[4]))
    actual=[(d['run']['configuration'],d['run']['instance'],Path(d['run']['program']['path']).name,d['run']['mode']) for _,d in records]
    assert collections.Counter(logged)==collections.Counter(actual)
    for p,d in records:
        run=d['run']
        if run['mode']=='behaviour':continue
        bp,b=behaviour[(run['configuration'],run['instance'],run['program']['path'])]
        for s,t in zip(d['stages'],b['stages']):
            a=s['attempts'][-1];z=t['attempts'][-1]
            check_report(run,s['stage'],a)
            # Compare all classification-bearing observable state, not timings
            # or mode-specific measurements. Exact text equality here.
            def comparable(v):
                c=v['computations'][0]
                return [v['observe'],[[x['verbatim'] for x in q['answers']] for q in c['queries']],c['execution_state']['states'],c['alternatives'],c['suspended'],c['problem_operations']]
            assert comparable(a)==comparable(z),(p,s['stage'])
            mode_comparisons+=1
    # Incremental operation differences and locality, from the recorded counters.
    prev_ops={}
    for r in outcomes:
        o=r['observations'];ops=o['problem_operations_cumulative'];key=(r['configuration'],r['instance'],r['program'])
        if ops is not None:
            prior=prev_ops.get(key,{})
            o['problem_operations_this_stage']={k:v-prior.get(k,0) for k,v in ops.items()}
            prev_ops[key]=ops
            if r['instance'].startswith('P16c'):
                uninvolved='y' if r['stage']==2 else 'x' if r['stage']==3 else None
                if uninvolved:o['uninvolved_chain_examinations']=o['problem_operations_this_stage']['succ-'+uninvolved+'-examined']
    express=[]
    for cfg in ['report','x1','x1sim']:
        for name in NAMES:
            express.append({'configuration':cfg,'subproblem':name,'direction':None,
                            'expressibility':'expressible with reformulation',
                            'reason':'ALGOL 60 has no native unknown or retained relation. The program holds only the closed set of P16 relations in known/value arrays, relation records, occurrence lists and a value queue (R under METRICS rule 19); these preserve the integer relation meaning. The arithmetic evaluators are P under the evaluator exception. '+('The four contributors use the explicitly allowed one-conjunction fallback.' if name=='P16b' else 'No extra direction-specific function is introduced; succ is evaluated in both directions and checked when ground.')+(' Failure to derive the contradiction leaves an equivalent empty residual and does not change expressibility.' if name=='P16d2' else '')})
    result={'tokens':token_result,'outcomes':outcomes,'mode_differences':differences,
            'expressibility':express,'late_definition':[],'s_mechanisms':[]}
    # Empty S list is intentional: all holding is problem-specific R, no S
    # mechanism was supplied at phase 4 or by any P16 program.
    for key,ss in token_result.items():
        n=len(frozen(key));ix=[i for s in ss for i in range(s['from'],s['to']+1)]
        assert ix==list(range(n)),key
    assert len(records)==147 and len(behaviour)==63 and len(outcomes)==153
    assert mode_comparisons==204
    (OUT/'algol-60.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    totals={key:dict(collections.Counter({c:sum(s['to']-s['from']+1 for s in ss if s['class']==c) for c in 'PCRSH'})) for key,ss in token_result.items()}
    report={'texts':len(token_result),'records':len(records),'behaviour_records':len(behaviour),
            'outcomes':len(outcomes),'mode_stage_comparisons':mode_comparisons,
            'mode_differences':len(differences),'token_totals':totals,
            'semantic':dict(collections.Counter(r['semantic'] for r in outcomes)),
            'representation':dict(collections.Counter(str(r['representation']) for r in outcomes)),
            'simplification':dict(collections.Counter(str(r['simplification']) for r in outcomes)),
            'execution_state':dict(collections.Counter(', '.join(r['execution_state']) for r in outcomes)),
            'harness_fault_entries':sum(r['harness_fault'] for r in outcomes)}
    (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
