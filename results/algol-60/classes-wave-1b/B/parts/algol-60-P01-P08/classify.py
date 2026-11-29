"""Independent classification from allowed variant outcomes and run evidence only.
Reads the local evidence extracted by inspect_records.py; runs no ALGOL program.
"""
import collections,csv,json,pathlib,re
HERE=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('.')
evidence=json.loads((HERE/'record-evidence.json').read_text())
manifest=json.loads((HERE/'scope-manifest.json').read_text())
spec=json.loads((ROOT/'harnesses/stages.json').read_text())
structure={s['id']:s for p in spec['problems'] for s in p['subproblems'] if p['problem'] in {f'P{i:02}' for i in range(1,9)}}

def normalized(s):
    return re.sub(r'\s+','',s).replace('+','')

def numbers(s):
    return [int(v) for v in re.findall(r'[+-]?\d+',re.sub(r'([+-])\s+(?=\d)',r'\1',s))]

def values(s):
    return {k:numbers(v) for k,v in (s['observe'].get('bindings') or {}).items()}

# Explicit finite outcomes, independently transcribed from set/p03.md and p06.md.
seq_expected={
 'P03a-1':('c',[7,-2]), 'P03a-2':('c',[4,4,9]),
 'P03c-2':('b',[]), 'P03d-1':('a',[1]),
 'P03e-1':('b',[0,6,-1,6]), 'P03e-2':('b',[]),
 'P03f-1':('a',[9]), 'P03f-2':('a',[1,5,7,7,2]),
 'P06d-1':('d',[3,8]), 'P06d-2':('d',[])}


def classify(r,s,reading):
    row=r['row']; p=row['subproblem']; v=row['variant']; k=s['stage']
    obs=s['observe']['raw']; answers=s['answers']; b=values(s)
    state=s['states'][0]['states']
    semantic='complete'; representation='explicit'
    if p=='P01a':
        if k<3:
            representation='residual'
            reason=('The program retains the equality flags and re-examines them when a value arrives. '
                    'The reported equality'+('' if k==1 else ' chain')+' denotes exactly the variant\'s assignments over all values. '
                    'It has not identified the unknowns in a solved form; the residual is reducible.')
        else:
            expected=-13 if v.endswith('-1') else 41
            assert b=={'x':[expected],'y':[expected],'z':[expected]}
            reason=f'The reported bindings x = y = z = {expected} are the sole valid assignment.'
    elif p=='P01b':
        if k==1:
            representation='residual'
            reason=('The retained conc(prefix, s, t) relation denotes exactly t = prefix ++ s for every sequence s. '
                    'It is used when s arrives, so it is a genuine residual, reducible to a term with the shared tail s.')
        else:
            expected=([7,8],[5,7,8]) if v.endswith('-1') else ([],[4,-1,9])
            assert b=={'s':expected[0],'t':expected[1]}
            reason=f'The bindings s = {expected[0]}, t = {expected[1]} give the sole valid outcome.'
            if not answers:
                assert row['configuration']=='x1' and v=='P01b-1'
                reason+=' The answer tag was not collected, but observe() exposes both complete bindings; the specification counts these as reported.'
    elif p=='P01c':
        representation='residual'
        if reading=='finite':
            reason=('The held equation x = nonempty-prefix ++ x has no finite solution: length(x) would equal '
                    'length(x) plus the positive prefix length. Its residual therefore denotes exactly the empty valid set. '
                    'Complete with inconsistency undetected, not an asserted cyclic value.')
        else:
            period=[3,4] if v.endswith('-1') else [-2]
            reason=(f'The held equation denotes exactly the rational sequence repeating {period}. '
                    'No cyclic term is constructed; the representation remains a reducible residual, semantically complete under the rational reading.')
    elif p.startswith('P02'):
        a,B,C={'P02-V1':(12,5,2),'P02-V2':(20,7,10),'P02-V3':(0,1,1)}[v]
        order=[1,2,3] if p=='P02a' else ([int(x) for x in re.findall(r'R([123])',row['instance'])] if p=='P02b' else [1,2,3])
        arrived=set(order[:k]) if p!='P02c' else {1,2,3}
        u=C-B
        if arrived=={1,2,3}:
            if v=='P02-V2':
                assert not answers and 'no solution' in obs
                reason='R3 fixes u = 3 and R1 fixes v = 17; 3w = 17 has no integer solution. The program explicitly reports no solution. Auxiliary bindings are retained facts in a failed conjunction, not separately asserted solutions.'
            elif v=='P02-V3':
                representation='solved form'
                assert b=={'u':[0],'v':[0]} and 'w free' in ''.join(answers)
                reason='The program reports u = v = 0 with w free. The multiplication is then 0w = 0, so every integer w is valid; no arbitrary w is chosen.'
            else:
                assert b=={'u':[-3],'v':[15],'w':[-5]}
                reason='The reported triple (-3, 15, -5) satisfies all three substituted integer relations and is their unique solution.'
        elif arrived=={3}:
            representation='solved form'
            assert b=={'u':[u]}
            reason=f'R3 gives u = {u}; v and w are correctly reported free, with no undecided relation.'
        elif arrived=={1,3}:
            representation='solved form'
            assert b=={'u':[u],'v':[a-u]}
            reason=f'The report u = {u}, v = {a-u}, w free denotes exactly R1 and R3; R2 has not arrived.'
        else:
            representation='residual'
            assert 'held relations:' in obs and 'suspended' in state
            if arrived=={1,2}:
                if a:
                    reason=f'The held integer relations u + v = {a} and wu = v imply u(w + 1) = {a}; their solutions are exactly the twelve divisor triples in the variant. The residual is complete but reducible, despite no enumeration.'
                else:
                    reason='The held relations imply u(w + 1) = 0, hence either u = v = 0 with w free, or w = -1 with v = -u. This is exactly the variant\'s infinite set, represented as residual conditions.'
            elif arrived=={2,3}:
                assert b=={'u':[u]}
                reason=f'The report fixes u = {u} and retains {u}w = v, exactly the outcomes of R2 and R3. '+('For u = 0 this is reducible to v = 0 and w free; it is still complete.' if u==0 else 'Every integer w is permitted with the corresponding v.')
            else:
                assert len(arrived)==1
                reason='The program holds exactly the one arithmetic relation received so far, with the other unknowns free. Its residual denotes the variant\'s entire infinite integer solution set.'
    elif p.startswith('P03'):
        if v in seq_expected:
            name,seq=seq_expected[v]
            assert len(answers)==1 and numbers(answers[0])==seq and answers[0].lstrip().startswith(name)
            reason=f'The reported {name} = {seq} is the unique sequence satisfying the variant query.'
        elif p=='P03b':
            c=[5,6,7] if v.endswith('-1') else []
            expected=[(c[:i],c[i:]) for i in range(len(c)+1)]
            actual=[]
            for answer in answers:
                parts=answer.split('b ='); assert len(parts)==2
                actual.append((numbers(parts[0]),numbers(parts[1])))
            assert actual==expected
            reason=f'The report enumerates every split of {c} into a prefix and suffix, exactly {len(expected)} outcome(s).'
        else:
            assert v in ['P03c-1','P03d-2'] and not answers and 'no solution' in obs
            reason='The variant\'s fixed prefix or suffix does not match the fixed concatenation. The program explicitly reports the correct empty solution set.'
    elif p.startswith('P04'):
        if p in ('P04a','P04c') or (p=='P04e' and row['configuration']=='x1sim'):
            assert not answers and not obs
            semantic='none reported';representation=None
            reason=('No answer, binding, or residual was reported before the run stopped. '
                    + ('The empty valid set is not itself evidence of reported failure; this run did not exhaust the query.' if v=='P04c-2' or v=='P04e-2' else 'The variant has a valid outcome, but none was obtained.'))
        elif p=='P04b':
            assert len(answers)==1 and numbers(answers[0])==[0]
            reason='x = 0 is the sole valid outcome and was reported before the looping alternative stopped the run. Semantic completeness is independent of budget/error execution state.'
        elif p=='P04e':
            assert row['configuration'] in ('report','x1') and state==['finished']
            if v.endswith('-1'):
                assert answers==['true'];reason='The all-A sequence satisfies alist; true is the sole valid answer.'
            else:
                assert not answers
                reason='The sequence contains integer 0, so alist is false. The enumeration finishes normally with zero answers and [end], reporting the empty set even without a literal "no solution" message.'
        if 'error' in state:
            reason+=' Final error: '+(s['states'][0]['error_verbatim'] or '(no diagnostic)').strip()+'.'
            if s['attempt_count']>1:
                reason+=' The first attempt timed out; the 600-second rerun ended by SIGKILL before its limit and is recorded as error, not timeout. The record does not establish why that signal occurred.'
    elif p in ('P05a','P05b','P05c'):
        if p=='P05b' and k==1:
            representation='residual'
            reason='The strict integer lower bound is retained and later tested against pick\'s facts. It denotes every permitted integer, with no imposed finite domain.'
        else:
            exp={
                'P05a-1':{1:[1,2,3],2:[1,2,3],3:[1,2]},
                'P05a-2':{1:[1,2,3],2:[3],3:[3]},
                'P05b-1':{2:[3]},'P05b-2':{2:[]},
                'P05c-1':{1:[1,2,3],2:[2],3:[]},
                'P05c-2':{1:[1,2,3],2:[],3:[]}}[v][k]
            assert [numbers(a)[0] for a in answers]==exp
            assert exp or 'no solution' in obs
            reason=f'The reported surviving values {exp} are exactly pick\'s facts satisfying every constraint received so far.'
            if not exp: reason+=' The empty set is explicitly reported as no solution; earlier constraints remain in force.'
    elif p in ('P06a','P06b','P06c'):
        if k==1 and p!='P06b':
            representation='residual'
            reason='The negated equality is held until x becomes known. As a symbolic condition x differs from the substituted constant, it denotes all values except that constant, including atoms and sequences. No integer-only domain is stated in the report; the integer slot for a future known constant does not narrow this residual.'
        else:
            exp={'P06a-1':[None,None],'P06a-2':[None,5],'P06b-1':[4,None],'P06b-2':[-1,-1],'P06c-1':[None,3],'P06c-2':[None,None]}[v][k-1]
            if exp is None:
                assert not answers and 'no solution' in obs
                reason='The late equality conflicts with the negated equality. The report explicitly gives no solution; a retained candidate binding inside that failed conjunction is not an additional solution.'
            else:
                assert len(answers)==1 and numbers(answers[0])==[exp]
                reason=f'The reported x = {exp} is the sole assignment satisfying all information received so far.'
    elif p=='P06d':
        name,seq=seq_expected[v];assert len(answers)==1 and numbers(answers[0])==seq
        reason=f'The reported d = {seq} removes exactly the elements of s1 occurring in s2 and preserves the remaining order.'
    elif p in ('P06e1','P06e2'):
        truth=v=='P06e2-1'
        assert (answers==['true']) if truth else (not answers and 'no solution' in obs)
        reason=('Brown is a student who does not take C301, so nonmajor is true.' if truth else 'The query is false in the unchanged closed world: Smith takes every maths course, and C101/C301 are not students. The empty outcome set is explicitly reported.')
    elif p=='P07a':
        exp={'P07a-1':{'x':[-10],'y':[-4],'z':[10]},'P07a-2':{'x':[0],'y':[25],'z':[-5]}}[v]
        assert b==exp
        reason='The reported bindings are the unique solution obtained by z = c3, y = c2 - z, x = c1 - y - z. This holds in the instance\'s arrival order as well.'
    elif p in ('P07b','P07c','P07f'):
        representation='residual'
        assert answers and 'suspended' in state
        if v=='P07b-1':
            reason='The two held integer equations are equivalent to x = -3, y = 6. The exact residual is complete but reducible; neither unknown was assigned by the program.'
        elif v=='P07b-2':
            reason='Adding the held equations gives 2x = 13, impossible over integers. The residual denotes exactly the empty valid set, although the inconsistency is undetected.'
        elif v=='P07f-1':
            reason='The held conjunction requires x + y to equal both -3 and 4, so it denotes the empty valid set. Complete with inconsistency undetected, rather than none reported.'
        elif v=='P07f-2':
            reason='Both held equations are x + y = 7. Their conjunction denotes exactly all valid integer pairs; it is reducible because one duplicate equation can be removed.'
        else:
            reason='The retained single sum equation denotes exactly every integer pair specified by the variant. No finite search range or particular pair is imposed.'
    elif p in ('P07d','P07e'):
        if v=='P07d-2':
            representation='solved form';assert b=={'u':[0],'v':[0]} and 'w free' in ''.join(answers)
            reason='0w = 0 holds for every integer w. The report correctly leaves w free, with u = v = 0 and no remaining relation.'
        elif v=='P07e-2':
            assert not answers and 'no solution' in obs
            reason='0w cannot equal 4. The report explicitly gives no solution; u = 0 and v = 4 are facts in the inconsistent conjunction, not separately reported solutions.'
        else:
            exp={'P07d-1':{'w':[-4],'u':[-3],'v':[12]},'P07e-1':{'w':[-7],'u':[5],'v':[-35]}}[v]
            assert b==exp
            reason='The reported integer quotient is exact and gives the unique solution of the substituted product equation.'
    elif p=='P07g':
        if v=='P07g-1':
            assert len(answers)==1 and numbers(answers[0])==[0]
            reason='x squared equals zero only for x = 0; the program reports that answer once.'
        else:
            assert not answers and 'no solution' in obs
            reason='50 is not an integer square. The program explicitly reports the correct empty solution set.'
    elif p in ('P08a','P08c'):
        if k==1:
            representation='solved form'
            reason=('The reported a = (x, y, z), with all elements and other unknowns free, is the variant\'s exact solved form.' if p=='P08a' else 'Only conc\'s definition has arrived; there is no application to decide. The report b free is the unconstrained solved form, with no value restriction.')
        elif k in (2,3):
            representation='residual'
            if reading=='open':
                reason='The application of rev is retained as pending, explicitly neither true nor false, and revisited when definitions arrive. Together with the reported equations this denotes exactly the open reading\'s outcomes, with b unconstrained by the pending application.'
            else:
                semantic='unsound'
                reason='The report explicitly takes the open interpretation: rev is pending and neither true nor false, leaving the other reported equations satisfiable. Under the closed reading rev has no matching instance at this stage, so there must be no outcomes. This is a nonempty open report, not a residual asserted to be false under a closed interpretation.'
        elif p=='P08a' and k in (4,5):
            representation='residual'
            reason='The report gives a = (x, y, z), b = (z, y, x), and retains '+('x = y' if k==4 else 'x = y and y = z')+'. These conditions are exactly the variant\'s outcomes after the definition arrives. The equalities remain genuine, reducible residuals rather than identified unknowns.'
        elif p=='P08a':
            if v=='P08a-1':
                assert b=={'a':[-8,-8,-8],'b':[-8,-8,-8],'c':[-8,-8],'x':[-8],'y':[-8],'z':[-8]}
                reason='The substituted prefix forces every equal element to -8 and leaves c = (-8, -8). All reported bindings give the unique valid outcome.'
            else:
                assert not answers and 'no solution' in obs
                reason='The prefix (3, 4) conflicts with x = y = z, so no outcome is valid. The program explicitly reports no solution. Values in observe() are intermediate candidate bindings within the failed conjunction, not additional solutions.'
        else:
            exp=[7,-3,7] if v=='P08c-1' else [5]
            assert b=={'b':exp}
            reason=f'With both cases of rev present, the pending application resumes and reports exactly b = {exp}, the reverse of the substituted sequence.'
    else:
        raise AssertionError(p)
    return semantic,representation,reason

outcomes=[]
for r in evidence:
    row=r['row']; sub=structure[row['subproblem']]
    assert [s['stage'] for s in r['stages']]==[s['stage'] for s in sub['stages']]
    assert all(len(s['states'])==1 for s in r['stages'])
    matches=[m for m in manifest if all(m[k]==row[k] for k in ('variant','configuration','instance','program'))]
    assert len(matches)==1
    readings=['finite','rational'] if row['subproblem']=='P01c' else (['closed','open'] if row['subproblem'].startswith('P08') else [None])
    for s in r['stages']:
        for reading in readings:
            semantic,rep,reason=classify(r,s,reading)
            outcomes.append(dict(variant=row['variant'],configuration=row['configuration'],instance=row['instance'],program=matches[0]['program'],record='results/'+row['records'],stage=s['stage'],reading=reading,reached=True,semantic=semantic,effects=None,representation=rep,execution_state=s['states'][0]['states'],harness_fault=('.INVALID.json' in row['records']),reasoning=reason))
(HERE/'algol-60.json').write_text(json.dumps({'outcomes':outcomes},indent=2,ensure_ascii=False)+'\n')
print('OUTCOMES',len(outcomes))
print('SEMANTIC',dict(collections.Counter(o['semantic'] for o in outcomes)))
print('REPRESENTATION',dict(collections.Counter(str(o['representation']) for o in outcomes)))
print('BY CONFIGURATION')
for c in ['report','x1','x1sim']:
    oo=[o for o in outcomes if o['configuration']==c]
    print(c,len(oo),dict(collections.Counter(o['semantic'] for o in oo)),dict(collections.Counter('/'.join(o['execution_state']) for o in oo)))
