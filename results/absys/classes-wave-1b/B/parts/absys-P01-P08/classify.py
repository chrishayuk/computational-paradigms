"""Independent, hand-specified outcome decisions applied to the eligible records."""
import collections
import gzip
import hashlib
import json
import re
from pathlib import Path

ROOT=Path('.')
OUT=Path(__file__).resolve().parent
with gzip.open(OUT/'compact.json.gz','rt') as f:
    data=json.load(f)
frontiers=json.loads((OUT/'frontier-checks.json').read_text())
frontier={(x['variant'],x['configuration'],x['stage']):x for x in frontiers}

def decision(r,s,reading):
    v,sub,k=r['variant'],r['subproblem'],s['stage']
    a=s['attempts'][-1]
    p=a['print'] or ''
    sem,rep,simp='complete','explicit',None
    reached=True
    states=a['computations'][0]['execution_state']['states'][:]
    if sub=='P01a':
        val=-13 if v.endswith('-1') else 41
        if k<3:
            rep,simp='residual','reducible'
            why=('The observed suspended equation x = y' if k==1 else 'The observed suspended equations x = y and y = z')+' denote exactly the variant\'s equality assignments, with unmentioned unknowns free. The machine retains equality processes rather than merging the variables; a shared-variable solved form would be smaller.'
        else:why=f'The observed x = y = z = {val} is exactly the unique variant solution.'
    elif sub=='P01b':
        prefix='[5]' if v.endswith('-1') else '[4,-1,9]'
        if k==1:
            rep,simp='residual','reducible'
            why=f'The observed t = {prefix} ++ m and suspended s = m denote exactly t = {prefix} ++ s over sequence tails. conc has reduced to a structural binding and an equality process; identifying s with m would remove that process.'
        else:why='The observed s and t are exactly the late sequence and its concatenation with the variant prefix, including the empty late tail in P01b-2.'
    elif sub=='P01c':
        rep='cyclic'
        cycle='[3,4,3,4,...]' if v.endswith('-1') else '[-2,-2,...]'
        sem='unsound' if reading=='finite' else 'complete'
        why=f'The printer explicitly marks the cyclic tail with ↻, denoting {cycle}. '+('No finite sequence can equal a nonempty prefix followed by itself; this cyclic reported value is invalid under the finite reading.' if reading=='finite' else 'This is exactly the unique rational-tree solution under the rational reading.')
    elif sub in ('P02a','P02b','P02c'):
        n=int(v[-1]);A,B,C={1:(12,5,2),2:(20,7,10),3:(0,1,1)}[n]
        order=[1,2,3] if sub!='P02b' else [int(x) for x in re.findall(r'R([123])',r['instance'])]
        rels=set(order if sub=='P02c' else order[:k])
        u=C-B
        if 'suspended   ' in p:
            rep='residual'
            if rels=={1,2}:
                simp='reducible'
                why=f'The held relations u + v = {A} and w*u = v are precisely the information received. Eliminating v gives u*(w+1) = {A}; '+('its integer solutions are the twelve variant triples.' if A else 'its solutions are u = v = 0 with arbitrary w, or w = -1 and v = -u.')+' No solution is discarded by retaining both relations unresolved.'
            elif rels=={2,3}:
                simp='reducible' if u==0 else 'reduced'
                why=f'The observation binds u = {u} and holds w*{u} = v. This denotes exactly the variant\'s integer family '+('v = 0 with w free; the zero-product relation could be simplified.' if u==0 else f'v = {u}*w with w free.')
            else:
                simp='reduced'
                why=f'The observed arithmetic residual is exactly R{next(iter(rels))} with this variant\'s constants; all other unknowns remain free in their stated integer domains.'
        elif p.startswith('No derivation survives'):
            assert n==2 and rels=={1,2,3}
            why='The empty report is exact: R3 gives u = 3, R1 then v = 17, and 3*w = 17 has no integer solution.'
        elif rels=={1,2,3} and n!=3:
            why='The observation gives exactly (u,v,w) = (-3,15,-5), the unique integer solution of all three substituted relations.'
        else:
            rep='solved form'
            if rels=={3}:why=f'The observation fixes u = {u}; v and w are free. This is exactly R3\'s family.'
            elif rels=={1,3}:why=f'The observation fixes u = {u}, v = {A-u}, with w free; this is exactly R1 and R3.'
            else:
                assert n==3 and rels=={1,2,3}
                why='The observation gives u = v = 0 and leaves w free. Every integer w satisfies 0*w = 0, so this is the full infinite solution family, not a missing value or an empty result.'
    elif sub.startswith('P03'):
        expected={
            'P03a-1':'c = [7,-2]', 'P03a-2':'c = [4,4,9]',
            'P03b-1':'the four prefix/suffix splits of [5,6,7]', 'P03b-2':'a = b = []',
            'P03c-1':'no solution, because [2] is not a prefix of [1,2,3]',
            'P03c-2':'b = []', 'P03d-1':'a = [1]',
            'P03d-2':'no solution, because [1] is not a suffix of [1,2,3]',
            'P03e-1':'b = [0,6,-1,6]', 'P03e-2':'b = []',
            'P03f-1':'a = [9]', 'P03f-2':'a = [1,5,7,7,2]'}[v]
        why=f'The observed report is exactly {expected}.'
        if sub=='P03f':why+=' The unique valid answer is present in a hibernating derivation. Other observed branches still contain their pending conc/rev obligations; their provisional longer lists are not unconditional answers. The explicit answer is the more explicit valid form (SPECIFICATION, Representation), while budget and suspended describe the remaining work.'
    elif sub.startswith('P04'):
        if sub=='P04a' and r['configuration']=='absys-depth-first':
            rep,simp='residual','reducible'
            val=6 if v.endswith('-1') else -4
            why=f'observe() exposes both held branches: loop(x) and the unevaluated equation x = {val}. Under the least-relation semantics loop is empty, so their residual disjunction denotes exactly x = {val}. No binding to that value has yet been derived. This is held executable state, not an echo of input; eliminating the empty loop branch would simplify it.'
        elif sub in ('P04a','P04b'):
            why='The observed bound branch is exactly the variant\'s one valid value. The other branch still holds loop(x), whose least relation is empty, so it adds no solution. The explicit valid value is the more explicit form, and the endless branch accounts for budget.'
        else:
            why=('The successful, ground derivation reports true, exactly as every element of the variant sequence is the atom A.' if v.endswith('-1') else 'The explicit empty report is exact: the variant sequence contains integer 0, which is not the atom A required by alist.')
    elif sub=='P05a':
        if k==1:why='The three observed values {1,2,3} are exactly pick\'s closed-world facts; the later comparison has not arrived.'
        elif k==2:
            sem,rep='none reported',None
            why='Both attempts time out (60 s, then 600 s) while executing stage 2. Neither a stage-2 answer nor an end-of-stage state is available. The retry stdout contains only replayed stage-1 values; these are not stage-2 conclusions.'
        else:
            reached=False;sem='not reached';rep=None;states=[]
            why='Both attempts for stage 3 stop while replaying stage 2: stdout ends at the completed stage-1 .help response, before stage 2 returns. Stage-3 text was queued by the harness but never executed by the sequential repl. Amendment 3(2) therefore requires not reached; the recorded timeout belongs to the blocking replay, not execution of stage 3.'
    elif sub=='P05b':
        f=frontier[(v,r['configuration'],k)]
        if k==1:
            rep,simp='residual','reducible'
            why=f'The full observed state has {f["singleton_branches"]} singleton branches and one positive-integer recursive tail. Projecting its arithmetic chains gives exactly {f["union"]}, as checked by check_frontiers.py. pos(q) has least relation q >= 1; unfolding its two cases preserves the union, including the unelaborated tail. The finite printed values alone are only a subset, but the held residual represents the whole infinite family.'
        elif v=='P05b-1':
            why='A hibernating derivation reports x = 3, the only member of pick above 2. The arithmetic-chain checker also projects every unfinished branch and intersects it with pending pick(x); the union is exactly {3}. The still-elaborating larger candidates retain pick obligations and are not unconditional solutions. The valid explicit form is selected for representation.'
        else:
            rep,simp='residual','inconsistency undetected'
            why='All observed branches retain the positive-integer chains for x > 3 and the added pick(x) obligation (sometimes inside the abbreviated queue). pick permits only {1,2,3}; the intersection is empty in every branch, as checked by check_frontiers.py. Thus the residual denotes exactly the empty variant outcome, but the system has not detected or reported exhaustion and remains at budget.'
    elif sub=='P05c':
        if k==1:why='The observed {1,2,3} is exactly pick\'s closed-world set.'
        elif v=='P05c-1' and k==2:why='The retained x = 2 is the unique pick fact satisfying the stage-2 equation.'
        elif v=='P05c-1':why='The empty report is exact because the accumulated equations require both x = 2 and x = 3.'
        else:why='The empty report is exact: stage 2 requires x = 0, outside pick\'s {1,2,3}. Adding x = 1 at stage 3 cannot undo that contradiction.'
    elif sub in ('P06a','P06c'):
        sem='unsound'
        excluded=0 if sub=='P06a' else 8
        final=5 if sub=='P06a' else 3
        why=(f'The machine reports no surviving derivation, but every value except {excluded} is valid at stage 1.' if k==1 else f'The machine still reports no surviving derivation, although x = {final} satisfies the earlier negation and is the unique valid outcome.')+' The negation was decided on an unbound x rather than retained as the required condition; this is an explicit false no-solutions conclusion, not absence of a report.'
    elif sub=='P06b':
        why='The observed x = 4 is exactly the stage-1 assignment.' if k==1 else 'The explicit empty report is exact: x = 4 and not(x = 4) contradict each other.'
    elif sub=='P06d':
        why=('The observed d = [3,8] removes all 1s and 5s from [5,3,5,8,1], preserving order.' if v.endswith('-1') else 'The observed d = [] is exact: both 2 and 4 occur in the second sequence [4,2,9].')+' This holds for both the recursive program and the separately recorded set-forming program.'
    elif sub.startswith('P06e'):
        why={
            'P06e1-1':'The empty report is exact: SMITH takes both maths courses, so no maths course witnesses nonmajor(SMITH).',
            'P06e1-2':'The empty report is exact: C101 is not a student in the closed world.',
            'P06e2-1':'The ground successful derivation is true: BROWN is a student and does not take maths course C301.',
            'P06e2-2':'The empty report is exact: C301 is not a student in the closed world.'}[v]
    elif sub.startswith('P07'):
        if sub in ('P07b','P07c','P07f','P07g'):
            rep='residual'
            simp,why={
                'P07b-1':('reducible','The held x+y=3 and -9+y=x are equivalent to x+y=3 and x-y=-9; they denote exactly x=-3,y=6.'),
                'P07b-2':('inconsistency undetected','The held x+y=10 and 3+y=x imply 2*x=13, impossible for integer x. The residual therefore denotes exactly the empty set, without detecting it.'),
                'P07c-1':('reduced','The held x+y=-6 is exactly the variant\'s infinite integer family; neither unknown is determined.'),
                'P07c-2':('reduced','The held x+y=0 is exactly the variant\'s infinite integer family; neither unknown is determined.'),
                'P07f-1':('inconsistency undetected','The held x+y=-3 and x+y=4 cannot both hold. They denote exactly the empty valid outcome, although the machine leaves both suspended.'),
                'P07f-2':('reducible','The two held copies of x+y=7 denote exactly all integer pairs summing to 7. Removing a duplicate would give a smaller equivalent residual.'),
                'P07g-1':('reducible','The held x*x=0 denotes exactly integer x=0. It is equivalent to the variant\'s unique solution but is not solved.'),
                'P07g-2':('inconsistency undetected','The held x*x=50 has no integer solution, since 7^2 < 50 < 8^2. It denotes exactly the empty valid outcome, without reporting the inconsistency.')}[v]
        elif sub=='P07a':why='The observed tuple is exactly '+('x=-10,y=-4,z=10' if v.endswith('-1') else 'x=0,y=25,z=-5')+', obtained from the variant\'s three equations. The same tuple is observed in every presentation order.'
        elif v=='P07d-2':
            rep='solved form';why='The observation binds u=v=0 and leaves w uninstantiated, with no residual. Every integer w satisfies 0*w=0, exactly the variant\'s infinite solution family.'
        elif v=='P07e-2':why='The empty report is exact: u=0,v=4 would require 0*w=4, impossible for every integer w.'
        else:why='The observed value is exactly '+('w=-4, with u=-3,v=12.' if sub=='P07d' else 'w=-7, with u=5,v=-35.')
    elif sub.startswith('P08'):
        redefine='P08c.redefine' in r['program']
        pending=(sub=='P08a' and k in (2,3)) or (sub=='P08c' and (k==2 or (k==3 and not redefine)))
        if pending:
            rep='residual'
            if reading=='closed':
                simp='inconsistency undetected'
                why='The observed pending '+('revmore' if sub=='P08c' and k==3 else 'rev')+' application is a held residual condition. Under the closed reading its undefined relation has no instances, so the conjunction denotes the empty valid outcome. The system has not recognized that emptiness; a free b displayed alongside this condition is not an unconditional solution.'
            else:
                simp='reducible'
                why='The application is explicitly held awaiting '+('revmore\'s remaining case' if sub=='P08c' and k==3 else 'rev\'s definition')+'. Under the open reading it imposes no current value restriction: the other observed equations and free b are exactly the variant outcomes. The waiting application is retained for later stages; omitting it would give a smaller stage-local representation with the same current solution set.'
        elif sub=='P08a':
            if k==1:
                rep='solved form';why='The observation a=[x,y,z], with x,y,z and unmentioned unknowns free, is exactly the stage-1 structural assignment under either reading.'
            elif k in (4,5):
                rep,simp='residual','reducible'
                why='The pending rev application has been discharged. The observed equality graph identifies x=y=h1=h2=h6 and z=h3=h4=h5, so a=[y,y,z] and b=[z,y,y]'+(' with y=z as well' if k==5 else '')+'. This is exactly the variant family under either reading. The machine still holds separate equality processes; quotienting those equalities yields a smaller solved form.'
            elif v=='P08a-1':why='The observation x=y=z=-8, a=b=[-8,-8,-8], c=[-8,-8] is exactly the variant\'s unique final solution under both readings.'
            else:why='The explicit empty report is exact under both readings: stage 5 makes every element of b equal, while stage 6 requires its first two elements to be 3 and 4.'
        else:
            if k==1:why='Defining conc succeeds with no query unknowns or pending application; the single ground derivation denotes true under both readings.'
            elif k==3:
                assert redefine
                sem='complete' if reading=='closed' else 'unsound'
                why='The named redefine program has failed the nonempty rev query against the empty-list base case, leaving no derivation. '+('That explicit empty report is exactly the closed reading\'s outcome.' if reading=='closed' else 'The open reading requires b free with the application pending, so this no-solutions conclusion is invalid.')
            else:
                assert k==4
                if redefine:
                    sem='unsound';why='No derivation survives after the named redefine program already discarded the query at stage 3. Both readings now require the unique reversed variant sequence; reporting none is unsound. Stage 4 was executed, so this is not not reached.'
                else:why='The observation b='+('[7,-3,7]' if v.endswith('-1') else '[5]')+' is exactly the reverse of the variant sequence under both readings; the pending continuation has resumed.'
    else:raise AssertionError((v,sub,k))
    if r['record']=='harness fault':
        why+=' This record is named .INVALID.json: its harness fault is the missing restart-cost measurement on stage 3 attempt 1; the flag applies to every entry.'
    return dict(reached=reached,semantic=sem,effects=None,representation=rep,execution_state=states,harness_fault='.INVALID.json' in r['records'],reasoning=why,simplification=simp)

outcomes=[]
for r in data:
    program=r['manifest']['program']
    assert program==r['program']
    source='variants/wave-1b/substitutions/absys/'+r['manifest']['substituted']
    assert source==r['run']['program']['path']
    assert hashlib.sha256((ROOT/source).read_bytes()).hexdigest()==r['run']['program']['sha256']
    readings=['finite','rational'] if r['subproblem']=='P01c' else ['closed','open'] if r['subproblem'].startswith('P08') else [None]
    for s in r['stages']:
        for reading in readings:
            entry=dict(variant=r['variant'],configuration=r['configuration'],instance=r['instance'],program=program,record='results/'+r['records'],stage=s['stage'],reading=reading)
            entry.update(decision(r,s,reading));outcomes.append(entry)

keys=[tuple(x[k] for k in ('variant','configuration','instance','program','record','stage','reading')) for x in outcomes]
assert len(keys)==len(set(keys))
assert len(outcomes)==630
(OUT/'absys.json').write_text(json.dumps({'outcomes':outcomes},indent=2,ensure_ascii=False)+'\n')
print('Entries:',len(outcomes))
print('Semantic:',dict(collections.Counter(x['semantic'] for x in outcomes)))
print('Representation:',dict(collections.Counter(str(x['representation']) for x in outcomes)))
print('Harness-fault entries:',sum(x['harness_fault'] for x in outcomes))
for config in sorted({r['configuration'] for r in data}):
    print(config,dict(collections.Counter(x['semantic'] for x in outcomes if x['configuration']==config)))
