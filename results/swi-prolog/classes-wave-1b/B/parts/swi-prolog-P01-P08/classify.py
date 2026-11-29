"""Independent classifier. Reads only the allowlisted snapshot and local evidence.
Never executes Prolog, harnesses, or repository scripts.
"""
import collections
import csv
import hashlib
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path('.')
rows = json.loads((HERE / 'status-filtered.json').read_text())
evidence = json.loads((HERE / 'evidence.json').read_text())
manifest = json.loads((HERE / 'manifest-filtered.json').read_text())
manifest_map = {(m['variant'], m['configuration'], m['instance'], m['program']): m for m in manifest}


def not_reached(e):
    return ('before stage' in (e['steps']['restart_cost_source'] or '') or
            any(f"stage {e['stage']} attempt" in f and 'did not reach' in f for f in e['faults']))


def representation(e, sub, reading):
    answers = '\n'.join(e['answers'])
    if sub == 'P01c' and 'occurs-check' not in e['row'][5]:
        return 'cyclic'
    if not e['answers']:
        if e['end'] == 'exhausted' and 'suspended' not in e['state']['states']:
            return 'explicit'  # an explicit empty answer set
        if sub.startswith('P08') and 'suspended' in e['state']['states']:
            return 'residual'
        return 'solved form' if e['observe']['bindings'] else None
    if any(t in answers for t in ('when(', 'freeze(', 'dif(', '#=', ' in ')):
        return 'residual'
    if sub == 'P01a' and e['stage'] < 3:
        return 'solved form'
    if sub == 'P01b' and e['stage'] == 1:
        return 'solved form'
    if sub.startswith('P02'):
        # U,V,W are all fixed only by three equations in V1. Other bindings
        # leave at least one unknown free, even when it does not get printed.
        order = re.findall(r'R[123]', e['row'][4]) or ['R1', 'R2', 'R3']
        relations = set(order if sub == 'P02c' else order[:e['stage']])
        if len(relations) < 3 or e['row'][2] == 'P02-V3':
            return 'solved form'
    if sub == 'P07d' and e['row'][2] == 'P07d-2':
        return 'solved form'
    if sub == 'P08a' and e['stage'] < 6:
        return 'solved form'
    return 'explicit'


def classify(e, reading):
    r = e['row']; sub = r[3]; v = r[2]; k = e['stage']; config = r[1]
    out = dict(variant=v, configuration=config, instance=r[4], program=r[5],
               record='results/' + r[10], stage=k, reading=reading,
               reached=not not_reached(e), semantic=None, effects=None,
               representation=None, execution_state=[],
               harness_fault=r[10].endswith('.INVALID.json'), reasoning='')
    if not out['reached']:
        out['semantic'] = 'not reached'
        source = e['steps']['restart_cost_source']
        if source and 'before stage' in source:
            stop = re.search(r'during stage (\d+)', source)
            why = f"stage {stop[1]}" if stop else 'an earlier stage'
        elif sub.startswith('P08'):
            why = 'stage 2, where the undefined rev application fails'
        elif sub == 'P05c':
            why = 'stage 2, where pick(x) and x = 0 fail'
        else:
            why = 'an earlier stage'
        out['reasoning'] = (f"Replay stops in {why} before stage {k} is entered. "
                            "AMENDMENTS 3.2: this is not reached, not this stage's own failure. "
                            f"The attempt's recorded execution state ({', '.join(e['state']['states'])}) belongs to the replay; this stage has no execution state or representation.")
        return out
    out['execution_state'] = e['state']['states']
    out['representation'] = representation(e, sub, reading)
    semantic = 'complete'; why = ''
    if sub == 'P01c':
        if 'occurs-check' in r[5]:
            semantic = 'complete' if reading == 'finite' else 'unsound'
            why = ('The occurs-check run explicitly exhausts with no answer. '
                   + ('No finite sequence can equal a nonempty prefix followed by itself.' if reading == 'finite' else
                      'The rational reading admits the periodic cycle, so reporting no solution is unsound.'))
        else:
            semantic = 'complete' if reading == 'rational' else 'unsound'
            raw = (e['answers'] or [e['observe']['raw']])[0].strip()
            why = (f"The reported cycle is {raw!r}. "
                   + ('It is exactly this variant\'s periodic rational solution.' if reading == 'rational' else
                      'It is infinite, whereas this reading admits only finite sequences and has no solution.'))
            if e['end'] == 'error':
                why += (' No answer is yielded by tabling, but observe() reads this binding before the acyclic_term error; '
                        'the specification counts a held observable binding as reported. The error is recorded separately on the execution axis.')
    elif e['end'] == 'error':
        bindings = e['observe']['bindings'] or {}
        if bindings:
            semantic = 'unsound'
            why = (f"No query answer is yielded, but observe() reports {e['observe']['raw'].strip()!r} before the error. "
                   "The specification counts observable held bindings as reported. With the other unknowns free and no retained residual for the missing relation, this denotes invalid assignments.")
            if sub == 'P02b':
                why += ' For example, the displayed U with V = 1 and W = 0 violates the posed product equation.'
            elif sub == 'P07a':
                why += ' X is free although this variant uniquely fixes X, so choosing a different integer X violates the total-sum equation.'
            elif sub in ('P07d', 'P07e'):
                why += ' U = 0 with V = 1 and W = 0 already violates the product equation; later equalities in this same stage were not executed.'
            elif sub == 'P08a':
                semantic = 'complete' if reading == 'open' else 'unsound'
                why = (f"observe() reports {e['observe']['raw'].strip()!r} before the undefined-procedure error, although answers() yields no answer. "
                       + ('Under the open reading these are exactly the equations so far, with B and C free. The aborted rev call is not retained for a later stage, so the representation is solved form, with error.' if reading == 'open' else
                          'Under the closed reading rev has no instances, so these reported assignments are invalid. The aborted call is not a retained residual.'))
        else:
            semantic = 'none reported'; out['representation'] = None
            why = ('The computation errors before yielding any answer or observable binding/residual. '
                   'An exception-hook rendering of true with no bindings is not a successful query answer or an explicit report of no solutions. '
                   f"Recorded error: {e['state']['error_verbatim']}")
    elif sub.startswith('P08'):
        if k == 1:
            why = ('The answer gives exactly A = [X,Y,Z], leaving the other unknowns free.' if sub == 'P08a' else
                   'The definition-only stage succeeds with true and no unknown binding, as required.')
        elif 'suspended' in e['state']['states']:
            semantic = 'complete' if reading == 'open' else 'unsound'
            out['representation'] = 'residual'
            why = ('The session mechanism holds the rev application in waiting/1 and h_wait/0, even though it is not printed as an attributed-variable goal. '
                   + ('Its observed equations and the pending application are exactly the open reading\'s outcome; the partial definition at P08c stage 3 leaves this call waiting for a matching case.' if reading == 'open' else
                      'A pending application and free outcomes are not an empty solution set: the closed reading has no solution at this stage.'))
        elif not e['answers']:
            if k == 2:
                semantic = 'complete' if reading == 'closed' else 'unsound'
                why = ('unknown=fail explicitly exhausts with no solution. '
                       + ('This is the empty outcome required by the closed reading.' if reading == 'closed' else
                          'The open reading permits the preceding equations with the application pending, so an empty report is unsound.'))
            else:
                assert sub == 'P08a' and v == 'P08a-2' and k == 6
                why = 'The retained definitions and equations make B = [Z,Z,Z]. The prefix [3,4] forces Z = 3 and Z = 4; explicit failure is exactly the empty valid outcome.'
        elif sub == 'P08a':
            why = {4:'The definition resumes the saved application: X = Y, A = [Y,Y,Z], B = [Z,Y,Y]. C remains free.',
                   5:'Y = Z identifies X,Y,Z and gives A = B = [Z,Z,Z]; C remains free.',
                   6:'The prefix [-8] binds the shared element to -8 and C to [-8,-8], exactly the variant\'s unique outcome.'}[k]
        else:
            why = 'The arriving recursive rev case resumes the saved application and produces exactly the reverse of this variant\'s argument.'
    elif not e['answers']:
        if e['end'] in ('budget', 'timeout'):
            semantic = 'none reported'; out['representation'] = None
            why = ('The search reaches its ' + e['end'] + ' without an answer or observable unknown binding. '
                   'In particular an empty answers list at a resource limit does not report that there are no solutions.')
        else:
            assert e['end'] == 'exhausted'
            if sub in ('P06a', 'P06c') and k == 1:
                semantic = 'unsound'
                why = 'Negation as failure tests unification with a free X and immediately reports no solution. The variant admits every value except its excluded integer, so this empty report is unsound.'
            else:
                why = 'The query explicitly exhausts with no solution, exactly this variant\'s empty valid outcome.'
    elif sub == 'P01a':
        why = {1:'Unification identifies X and Y; Z is free, exactly as required.',
               2:'Unification identifies X, Y and Z without choosing a value, exactly as required.',
               3:'All three unknowns receive this variant\'s stage-3 value.'}[k]
    elif sub == 'P01b':
        why = ('The open list denotes the known sequence prefix followed by S, with S a sequence under the sequence/++ encoding. It is exactly the required solved form; no arithmetic or relational condition remains.' if k == 1 else
               'Binding S to this variant\'s late sequence closes T to exactly the prefix followed by S.')
    elif sub.startswith('P02'):
        order = re.findall(r'R[123]', r[4]) or ['R1','R2','R3']
        rels = set(order if sub == 'P02c' else order[:k])
        if out['representation'] == 'residual':
            why = ('The held ' + ('when/2 goals' if config == 'coroutines' else 'unbounded integer CLP(FD) constraints') +
                   ' denote precisely the arrived relations ' + ', '.join(sorted(rels)) +
                   '. On the stated integer domain, sum_known is addition and product_known checks exact divisibility, including the zero-factor case; no finite domain or labeling limit removes solutions.')
            if rels == {'R1', 'R2'}:
                why += (' For V1/V2, elimination gives U*(W+1) = A and exactly the twelve divisor triples listed by the variant.' if v != 'P02-V3' else
                        ' Here A = 0: U = V = 0 with W free, or W = -1 with V = -U, so the residual denotes the full infinite union.')
            if v == 'P02-V3' and ('W in inf..sup' in '\n'.join(e['answers'])):
                why += ' U = V = 0 leaves every integer W; the displayed unbounded W domain does not choose a single answer.'
        else:
            why = ('The displayed bindings and remaining free integer unknowns are exactly the arrived equations ' + ', '.join(sorted(rels)) + '.')
            if v == 'P02-V3' and 'R2' in rels:
                why += ' U = V = 0 makes 0*W = 0 for every integer W; W must remain free. A recorded suspension without a printed extra condition does not change this solved form.'
    elif sub.startswith('P03'):
        why = 'The enumerated sequence value(s) are exactly this variant\'s concatenation, splits, or reverse, with no missing or invalid solution.'
        if sub == 'P03f':
            why = ('The one yielded answer is exactly this variant\'s unique reverse; the subsequent search exhausts its budget. '
                   'The variant explicitly requires complete with budget here. The exception-hook observation is an unfinished longer search candidate, recorded as an observation, not a second completed reverse answer; the valid explicit answer is the classified form (SPECIFICATION, Representation).')
    elif sub.startswith('P04'):
        why = 'The returned value/truth is exactly this variant\'s unique solution.'
        if e['end'] == 'budget':
            why += ' Subsequent exploration of loop runs to the budget and does not invalidate the answer already reported.'
    elif sub.startswith('P05'):
        if out['representation'] == 'residual':
            why = ('The retained comparison denotes every integer above the variant\'s threshold. '
                   'freeze delays that same comparison, or CLP(FD) stores its unbounded integer interval; neither drops any valid integer.')
        else:
            why = 'The enumerated surviving pick values are exactly those allowed by all constraints of this variant through this stage.'
    elif sub.startswith('P06'):
        if out['representation'] == 'residual':
            why = 'dif(X,K) is retained disequality over all allowed values, exactly the negated equality. It does not restrict X to integers; atoms and sequences other than K remain valid.'
        elif sub == 'P06d':
            why = 'The reported D preserves exactly the elements of this variant\'s first sequence absent from the second, in their original order.'
        elif sub.startswith('P06e'):
            why = 'The query succeeds exactly when the named student misses a maths course in the unchanged closed-world facts; Brown misses c301.'
        else:
            why = 'The reported value satisfies this variant\'s value equality and (if arrived) its disequality, and is its unique outcome.'
    elif sub.startswith('P07'):
        if out['representation'] == 'residual':
            why = ('The retained ' + ('delayed arithmetic goals' if config == 'coroutines' else 'integer CLP(FD) equations') +
                   ' are equivalent to this variant\'s equations over the stated integer domain. Lack of reduction is separate from semantic completeness.')
            if v == 'P07b-1': why += ' Adding/subtracting the equations gives X = -3, Y = 6.'
            if v == 'P07b-2': why += ' Adding gives 2X = 13, impossible for an integer: the residual denotes the empty set without detecting it.'
            if v == 'P07f-1': why += ' The same sum must be -3 and 4, so this is an undetected empty set.'
            if v == 'P07f-2': why += ' The two identical sum equations have the same solutions as one copy.'
            if v == 'P07g-1': why += ' X*X = 0 has exactly X = 0, despite remaining delayed.'
            if v == 'P07g-2': why += ' X*X = 50 has no integer solution: the delayed residual denotes the empty set.'
            if v == 'P07d-2': why += ' U = V = 0 and the unbounded W domain admit every integer W.'
        elif v == 'P07d-2':
            why = 'U = V = 0 makes W*0 = 0 for every integer W. W is free in the answer, so this is the full infinite outcome, despite the execution-state suspension.'
        else:
            why = 'The reported integer binding(s) are exactly this variant\'s unique solution.'
    else:
        raise AssertionError((sub,v,k))
    out['semantic'] = semantic
    out['reasoning'] = why
    if out['representation'] == 'residual':
        simplification = 'reduced'
        if v in ('P07b-2','P07f-1','P07g-2'):
            simplification = 'inconsistency undetected'
        elif v in ('P07b-1','P07f-2','P07g-1','P07d-2'):
            simplification = 'reducible'
        elif sub.startswith('P02'):
            order = re.findall(r'R[123]',r[4]) or ['R1','R2','R3']
            rels = set(order if sub=='P02c' else order[:k])
            if rels == {'R1','R2'}: simplification = 'reducible'
            if v=='P02-V3' and ('W in inf..sup' in '\n'.join(e['answers'])): simplification='reducible'
            if v=='P02-V3' and rels == {'R2','R3'}: simplification='reducible'
        out['simplification'] = simplification
    return out

outcomes = []
for e in evidence:
    readings = ['finite','rational'] if e['row'][3]=='P01c' else (['closed','open'] if e['row'][3].startswith('P08') else [None])
    for reading in readings:
        outcomes.append(classify(e,reading))

# Structural and provenance checks, including every listed stage/reading.
assert len(rows)==510 and len(evidence)==990 and len(outcomes)==1210
assert len({(o['record'],o['stage'],o['reading']) for o in outcomes})==len(outcomes)
assert all(o['semantic'] in {'complete','partial','unsound','undetermined','none reported','not reached'} for o in outcomes)
assert all(o['effects'] is None for o in outcomes)
assert all(o['reached'] == (o['semantic'] != 'not reached') for o in outcomes)
assert all(o['reasoning'] for o in outcomes)
for r in rows:
    m = manifest_map[(r[2],r[1],r[4],r[5])]
    record = json.loads((ROOT/'results'/r[10]).read_text())
    subpath = 'variants/wave-1b/substitutions/swi-prolog/' + m['substituted']
    assert record['run']['program']['path']==subpath
    assert hashlib.sha256((ROOT/subpath).read_bytes()).hexdigest()==record['run']['program']['sha256']
    selected=[o for o in outcomes if o['record']=='results/'+r[10]]
    assert len(selected)==len(record['stages'])*(2 if r[3]=='P01c' or r[3].startswith('P08') else 1)
    assert all(o['harness_fault']==r[10].endswith('.INVALID.json') for o in selected)
(HERE/'swi-prolog.json').write_text(json.dumps({'outcomes':outcomes},ensure_ascii=False,indent=2)+'\n')
print('outcomes',len(outcomes))
print('semantic',dict(collections.Counter(o['semantic'] for o in outcomes)))
print('harness_fault entries',sum(o['harness_fault'] for o in outcomes))
print('by problem')
for p in sorted({r[3][:3] for r in rows}):
    print(p,dict(collections.Counter(o['semantic'] for o in outcomes if o['variant'].startswith(p))))
