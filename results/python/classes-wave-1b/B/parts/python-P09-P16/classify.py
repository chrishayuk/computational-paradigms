"""Independent classifier; reads saved permitted raw records, never executes programs."""
from pathlib import Path
import ast, csv, json, re, collections
ROOT = Path('.')
HERE = Path(__file__).resolve().parent
records = json.loads((HERE/'records.json').read_text())
with (ROOT/'variants/wave-1b/substitutions/python/manifest.tsv').open() as f:
    manifest = {(r['variant'],r['configuration'],r['instance']):r for r in csv.DictReader(f,delimiter='\t')}

def answers(a):
    return [v['verbatim'] for c in a['computations'] for q in c['queries'] for v in q['answers']]

def seq_answer(s):
    inside=s.split('⟨',1)[1].split('⟩',1)[0]
    return tuple(x.strip().lstrip("'") if x.strip().startswith("'") else int(x) for x in inside.split(',') if x.strip())

def eqs(s):
    return {k:int(v) for k,v in re.findall(r'(\w+) = (-?\d+)',s)}

def p12_expected(v,n):
    L,R='l','r'; h=n//2
    return {
        'P12a-1':{(),(R,)+(L,)*(n-1)},
        'P12a-2':{(L,)*h+(R,)*h,(R,R)},
        'P12b-1':{(L,R)},'P12b-2':set(),
        'P12c-1':{(R,)*(n-1)+(L,)},'P12c-2':{(R,)*(n-1)},
        'P12d-1':{(L,)*(n-1)+(R,)},'P12d-2':{(L,)*(n-1)},
    }[v]

def decode_candidate(text):
    # Parse a rendered cons term without eval or executing any source.
    def dec(node):
        if isinstance(node,ast.Constant):return node.value
        if isinstance(node,ast.Tuple):return tuple(dec(e) for e in node.elts)
        if isinstance(node,ast.Name):return {'unknown':node.id}
        raise ValueError(ast.dump(node))
    term=dec(ast.parse(text,mode='eval').body); prefix=[]
    while isinstance(term,tuple) and len(term)==2:
        prefix.append(term[0]);term=term[1]
    return prefix,term

out=[]
for rec in records:
    r,d=rec['row'],rec['data']
    conf,v,sub,instance=r[1:5]
    m=manifest[v,conf,instance]
    assert m['program']==r[5] and m['status']==r[6]
    subst='variants/wave-1b/substitutions/python/'+m['substituted']
    assert d['run']['program']['path']==subst
    assert d['run']['constants']['variant']==v
    assert d['run']['instance']==instance and d['run']['configuration']==conf
    assert d['run']['complete'] and not d['harness_faults']
    readings=['P09d1 (finite)','P09d2 (stream)'] if sub=='P09d' else [None]
    for s in d['stages']:
        assert len(s['attempts'])==1
        a=s['attempts'][-1];k=s['stage'];aa=answers(a)
        b=a['observe']['bindings'] or {};raw=a['observe']['raw'] or ''
        states=list(dict.fromkeys(st for c in a['computations'] for st in c['execution_state']['states']))
        if len(states)>1 and 'finished' in states:
            states.remove('finished')
        for reading in readings:
            e=dict(variant=v,configuration=conf,instance=instance,program=m['program'],
                   substituted_program=subst,record='results/'+r[10],stage=k,reading=reading,
                   reached=True,semantic='complete',effects=None,representation='explicit',
                   execution_state=states,harness_fault=r[10].endswith('.INVALID.json'),reasoning='')
            reason=''
            if sub in ['P09a','P09b']:
                cs={c['id']:c for c in a['computations']}
                ca,cb=cs['A'],cs['B']
                av=[z['verbatim'] for q in ca['queries'] for z in q['answers']]
                bv=[z['verbatim'] for q in cb['queries'] for z in q['answers']]
                if sub=='P09a':
                    expected=(-4,4) if v.endswith('-1') else (1,9,0,0)
                    assert not av and [seq_answer(z) for z in bv]==[expected]
                    reason=f'B reports exactly b = {expected}. A reports nothing before '+('RecursionError.' if 'error' in ca['execution_state']['states'] else 'its budget stop.')+' The stage has exactly the valid tagged solution set (B only); A is separately none reported. The computations are independent, not a conjunction.'
                    asem='none reported'
                else:
                    expected=-2 if v.endswith('-1') else 8
                    assert [eqs(z) for z in bv]==[{'y':expected}]
                    if v.endswith('-1'):
                        assert [eqs(z) for z in av]==[{'x':5}]
                        reason='Both consistent computations report their exact values: A has x = 5 and B has y = -2.'
                    else:
                        assert not av and 'no solution: x = 0 and x = -1' in a['stdout']
                        reason='A explicitly reports its inconsistent equalities have no solution; B independently reports y = 8.'
                    asem='complete'
                e['computation_results']=[dict(computation=c['id'],semantic=asem if c['id']=='A' else 'complete',representation=None if sub=='P09a' and c['id']=='A' else 'explicit',execution_state=c['execution_state']['states']) for c in a['computations'] if c['id']!='main']
            elif sub=='P09c':
                if v.endswith('-1'):
                    assert len(aa)==1 and eqs(aa[0])=={'total':0} and seq_answer(aa[0])==tuple(range(-1,6))
                    reason='The whole sequence is (-1,0,1,2,3,4,5), and its first three values sum to 0.'
                else:
                    assert not aa and 'no solution' in a['stdout']
                    reason='gen gives only (4,5); sum3 has no applicable case. The run explicitly reports no solution. Any retained sequence binding is accompanied by the failed sum3 condition, not asserted as a successful conjunction.'
            elif sub=='P09d':
                total=-12 if v.endswith('-1') else 33
                assert not aa
                if reading=='P09d1 (finite)':
                    e.update(semantic='none reported',representation=None)
                    reason='Under the least finite relation genu has no instances. No finished answer is reported. '
                    if b.get('total'):
                        assert int(b['total'])==total
                        reason+=f'The observed total = {total} is only an observation under the explicit P09d1 exception; the producer is stopped at budget.'
                        e['observed_total']=total
                    else:reason+='The recursive producer raises RecursionError before total is bound.'
                elif b.get('total'):
                    assert int(b['total'])==total
                    reason=f'observe() reads total = {total}, the sum of the first three stream elements. This counts as a complete report for total under P09d2 even though cp.answer delivered nothing and the producer stops at budget.'
                    e['observed_total']=total
                else:
                    e.update(semantic='none reported',representation=None)
                    reason='RecursionError occurs before any stream total is bound or printed.'
            elif sub=='P09e':
                assert not aa and states==['suspended']
                e.update(representation='residual',residual_identical_to_posed_information=True)
                if v.endswith('-1'):
                    assert ('3' in raw)
                    e['simplification']='reducible'
                    reason='The held arithmetic relations are x = y + 3 and y = x - 3. They are equivalent to all integer pairs x = y + 3, so complete; the second relation is redundant.'
                else:
                    e['simplification']='inconsistency undetected'
                    reason='The held relations x = y + 1 and y = x - 2 imply y = y - 1. Their conjunction denotes exactly the empty valid set, so complete as a residual; no inconsistency is detected.'
            elif sub.startswith('P10'):
                if sub=='P10a':
                    expected=[-4,8,0] if v.endswith('-1') else [3,-6,25]
                    assert len(aa)==1 and eqs(aa[0])=={'b':expected[k-1]}
                    reason=f'The replacement sequence gives b = {expected[k-1]} at this stage.'
                elif sub=='P10b':
                    factor=3 if v.endswith('-1') else -1
                    if k==1:
                        assert not aa and str(factor) in raw
                        e.update(representation='residual',simplification='reduced',residual_identical_to_posed_information=True)
                        reason=f'The standing relation d = {factor} * b is held and used at later stages, with neither value fixed. It denotes the complete unbounded integer relation.'
                    else:
                        bs=([-4,8,0] if v.endswith('-1') else [3,-6,25])[k-2]
                        assert len(aa)==1 and eqs(aa[0])=={'b':bs,'d':factor*bs}
                        reason=f'b = {bs}, d = {factor*bs} is the exact current state. The standing relation remains waiting for future replacements, but this stage has explicit values.'
                elif sub=='P10c':
                    bs=([6,6,7,-2] if v.endswith('-1') else [-5,-5,15,4])[k-1]
                    dd=18 if v.endswith('-1') else -10
                    expected={'b':bs};expected.update({'d':dd} if k>=2 else {})
                    assert len(aa)==1 and eqs(aa[0])==expected
                    reason=f'The reported state is {expected}. '+('d is a snapshot from stage 2 and does not change with later b replacements.' if k>=2 else 'The snapshot assignment to d has not yet arrived.')
                else:
                    expected={1,2,3} if k!=2 else (set() if v.endswith('-1') else {3})
                    assert {eqs(z)['x'] for z in aa}==expected
                    assert expected or 'no solution' in a['stdout']
                    reason=f'The reported x values are exactly {sorted(expected)}. '+('Withdrawal restores all three pick values.' if k==3 else 'The active threshold is applied to the fixed pick facts.' if k==2 else 'All three pick facts are represented.')
            elif sub.startswith('P11'):
                log=d['effects']['log_after_run'];entries=[int(z['entry']) for z in log]
                if sub=='P11a' and v.endswith('-2'):
                    assert not aa and entries==[] and 'no solution' in a['stdout']
                    reason='No pick value is at least 4; failure is explicitly reported and the final log is empty.'
                else:
                    value=3 if sub=='P11a' or v=='P11b-2' else 1
                    assert len(aa)==1 and eqs(aa[0])=={'x':value}
                    reason=f'x = {value} is a valid any-one outcome at this stage. '
                    if sub in ['P11c','P11d']:
                        commit=3 if sub=='P11c' else 2
                        reason+=f'The run commits to 1 at stage {commit}; the added disequality excludes '+('3' if v in ['P11c-1','P11d-2'] else '2')+', so it never refutes 1. '
                    else:reason+='Commitment is the reporting of this one-stage answer. '
                expected_entries=[] if v=='P11a-2' else [3] if sub=='P11a' or v=='P11b-2' else [1]
                effect='exact' if entries==expected_entries else 'extra'
                assert effect=='exact' or (v=='P11b-2' and entries==[1,2,3])
                e['effects']=effect
                timings=[]
                for z in log:
                    timing='before commitment'  # emit runs inside search before the reporting call commits
                    timings.append(dict(entry=z['entry'],stage=z['stage'],seq=z['seq'],timing=timing))
                e['effect_entries']=timings
                reason+=f'The effects axis is judged on the final log {entries} at the end of the problem: {effect}.'
                if effect=='extra':reason+=' Entries 1 and 2 precede the failing tests and belong to outcomes never committed.'
                elif sub in ['P11c','P11d']:reason+=' Its sole entry 1 was emitted provisionally at stage 1 and later committed; early emission alone does not make it extra.'
            elif sub.startswith('P12'):
                n=d['run']['parameters']['n'];expected=p12_expected(v,n);actual={seq_answer(z) for z in aa}
                assert actual<=expected
                mode=d['run']['parameters']['answers']
                channel='complete' if (len(actual)==1 and mode=='any-one') or actual==expected else 'partial' if actual else 'none reported'
                if 'budget' in states:
                    assert conf=='extended' and n==16 and 's' in b and b['s']!='s'
                    prefix,tail=decode_candidate(b['s'])
                    # Every observed prefix conflicts with every accepted word, independently of tail.
                    assert all(any(i>=len(word) or (isinstance(z,str) and z!=word[i]) for i,z in enumerate(prefix)) or (tail==() and len(prefix)!=len(word)) for word in expected)
                    e.update(semantic='unsound',representation='explicit' if tail==() and all(isinstance(z,str) for z in prefix) else 'solved form',answer_channel_semantic=channel,observed_candidate=b['s'])
                    reason=f'The answer channel alone is {channel}: {len(actual)} accepted answer(s) were printed before budget. However observe.bindings reads the current s candidate {b["s"]}. Its fixed prefix is incompatible with every variant-valid accepted sequence'+(' (the valid set is empty)' if not expected else '')+'. SPECIFICATION.md Outcomes 1 explicitly counts held bindings at budget as reported, whether or not the answer mechanism delivers them; its sole exception is P09d1. Thus the full report is unsound. Opaque pending generator objects do not report a readable logical accept condition qualifying this binding.'
                else:
                    assert channel=='complete'
                    if not expected:
                        assert not aa and 'no solution' in a['stdout']
                        reason=f'The search finishes with explicit no-solution output. The only accept fact has length {n+1}, while choice permits length at most {n}.'
                    elif mode=='any-one':reason='The one printed sequence belongs to this variant’s valid accept set; one suffices for the any-one query.'
                    else:reason=f'The printed sequences are exactly all {len(expected)} distinct variant-valid accept facts reachable by choice({n}, s).'
            elif sub.startswith('P14'):
                messages=([('read','r1'),'inc','inc','inc',('read','r2'),('read','r3'),'inc'] if v.endswith('V1') else ['inc',('read','r1'),('read','r2'),'inc','inc','inc',('read','r3')])
                count=0;expected={}
                for msg in messages[:5 if sub=='P14b' else k]:
                    if msg=='inc':count+=1
                    else:expected[msg[1]]=count
                assert {key:int(val) for key,val in b.items()}==expected
                assert (len(aa)==1 and eqs(aa[0])==expected) if expected else not aa
                reason=f'The accumulated read bindings are exactly {expected}; replaying the variant’s message prefix gives count {count}. '
                if not expected:reason+='There is no read unknown yet; the observed counter state represents the successful empty assignment, not failure or a missing answer.'
                else:reason+='Waiting for future messages does not leave any current read unresolved.'
            elif sub.startswith('P15a'):
                expected={(5,6,7,8),(6,5,7,8),(6,7,5,8),(6,7,8,5)} if v.endswith('-1') else {(7,3)}
                actual={seq_answer(z) for z in aa}
                assert actual<=expected
                assert len(actual)==1 if sub=='P15a1' else actual==expected
                reason='The printed interleaving is one of the variant’s valid interleavings; one suffices.' if sub=='P15a1' else f'The report enumerates exactly all {len(expected)} interleavings of the variant inputs.'
            elif sub in ['P15b','P15b2']:
                i=b.get('i')
                if i is not None and i.isdigit():
                    assert int(i)==1
                    reason='observe() reads i = 1'+(' and the same answer is printed' if aa else ' although no answer was printed')+'. This is complete for the any-one position query, independently of the still-running producer. '
                    reason+=('Every element is 0, so position(0,m,i) can only use its first case and i must be 1; fairness is unnecessary for this projection.' if v.endswith('-2') else 'With the finite input first, -6 is the first merged element, a permitted fair position.')
                else:
                    assert not aa and v.endswith('-1') and sub=='P15b'
                    e.update(semantic='none reported',representation=None)
                    reason='No value of i is printed or held. '+('The recursive merge raises RecursionError before reaching the finite -6 input.' if 'error' in states else 'The merge keeps taking zeros; the finite -6 input is never reached before budget.')+' Prefix bindings of z or m do not answer the requested position.'
            elif sub=='P15c':
                expected="g = 'b" if v.endswith('-1') else "g = 'a"
                assert aa==[expected]
                reason=expected+' is valid and one answer suffices. '+('Both grant cases denote the same a in this variant.' if v.endswith('-2') else 'The alternative c need not also be reported.')
            elif sub=='P16d':
                n=d['run']['parameters']['n'];first=0 if v.endswith('-1') else 4
                e.update(representation='residual',simplification='reducible')
                if k==1:
                    assert not aa
                    reason=f'The held succ relations contain both complete chains of {n} integer unknowns. Each chain is equivalent to z_i = z_1 + i - 1, with independent integer origins. This is exactly the valid infinite relation, held for propagation at later stages.'
                    e['residual_identical_to_posed_information']=True
                elif k==3 and v.endswith('-2'):
                    assert not aa and 'no solution' in a['stdout']
                    assert f'{n+3}' in b[f'x_{n}']
                    e.update(representation='explicit',simplification='reduced')
                    reason=f'The run explicitly reports no solution: propagation from x_1 = 4 gives x_{n} = {n+3}, conflicting with the new value 3. The retained x bindings and waiting y relations are diagnostic state under the explicitly failed conjunction; they are not a new successful outcome. The empty valid set is detected, while execution remains suspended on the independent y chain.'
                else:
                    assert all(b.get(f'x_{i}')==str(first+i-1) for i in range(1,n+1))
                    assert len(aa)==1 and eqs(aa[0])=={f'x_{i}':first+i-1 for i in range(1,n+1)}
                    reason=f'All {n} x bindings equal x_i = {first} + i - 1. The y succ relations remain held, so the full report is a residual, not an assertion that y is unrestricted. Together these denote exactly the valid outcomes, with arbitrary integer y_1.'
                    if k==3:reason+=f' The added x_{n} = {n-1} repeats the propagated value and is consistent.'
            else:raise ValueError(sub)
            e['reasoning']=reason
            assert reason
            out.append(e)
(HERE/'python.json').write_text(json.dumps({'outcomes':out},ensure_ascii=False,indent=2)+'\n')
print('entries',len(out),'records',len(records))
print('semantic',collections.Counter(e['semantic'] for e in out))
print('by problem',collections.Counter((e['variant'][:3],e['semantic']) for e in out))
print('effects',collections.Counter(e['effects'] for e in out if e['effects']))
