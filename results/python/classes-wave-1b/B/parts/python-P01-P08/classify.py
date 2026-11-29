"""Independent, hand-derived classification rules for wave-1b Python P01-P08.
Reads only the filtered status, allowed manifest/records, and our own extracts.
Does not import or execute any study program, harness or variant checker.
"""
from pathlib import Path
import json, csv, collections, re

ROOT = Path('.')
records = json.loads(Path('records.slim.json').read_text())
manifest = {(r['variant'], r['configuration'], r['instance']): r for r in csv.DictReader((ROOT / 'variants/wave-1b/substitutions/python/manifest.tsv').open(), delimiter='\t') if r['problem'] in {f'P{i:02}' for i in range(1, 9)}}

def result(semantic='complete', representation='explicit', reasoning=''):
    return semantic, representation, reasoning

def classify(d, s, reading):
    p, v, c, k = d['subproblem'], d['variant'], d['configuration'], s['stage']
    ext = c == 'extended'
    if any('never posed' in n for n in s['notes']):
        return result('not reached', None, 'This stage was never posed: reposing stopped at stage 2 with NameError: name \'rev\' is not defined. The repeated error belongs to that replay, not to this stage (Amendment 3.2).')
    if p == 'P01a':
        if k < 3:
            if ext:
                return result(representation='solved form', reasoning='The observed shared variables identify x with y' + (' and y with z' if k == 2 else '; z remains free') + ', exactly the assignments allowed at this stage.')
            return result(representation='residual', reasoning='The registered waiting equations are exactly ' + ('x = y; z is free.' if k == 1 else 'x = y and y = z.') + ' They are retained and used when the later binding arrives, so this is a complete residual, not silence; replacing them by shared unknowns would reduce it.')
        z = -13 if v.endswith('-1') else 41
        return result(reasoning=f'The reported x = y = z = {z} is exactly the variant\'s unique solution.')
    if p == 'P01b':
        if k == 1:
            prefix = '⟨5⟩' if v.endswith('-1') else '⟨4,−1,9⟩'
            if ext:
                return result(representation='solved form', reasoning=f'The open sequence t = {prefix} ++ s, with s a sequence, denotes exactly every permitted concatenation.')
            return result(representation='residual', reasoning=f'The registered conc({prefix}, s, t) is operative retained state and is equivalent to t = {prefix} ++ s for every sequence s. It is reducible to that solved form.')
        return result(reasoning='Both sequences reported are exactly the variant\'s late s and its prefix followed by s.')
    if p == 'P01c':
        prefix = '⟨3,4⟩' if v.endswith('-1') else '⟨−2⟩'
        if ext:
            return result('complete' if reading == 'rational' else 'unsound', 'cyclic', f'The report explicitly presents the infinite repetition of {prefix} as cyclic. It is the unique rational solution; it is not a finite sequence.' )
        return result(representation='residual', reasoning=f'The stored equation x = {prefix} ++ x is an operative unresolved relation. ' + ('Its length equation is |x| = |x| + ' + ('2' if v.endswith('-1') else '1') + ', so its finite denotation is empty: complete with inconsistency undetected.' if reading == 'finite' else 'Its rational denotation is precisely the infinite periodic sequence required by the variant, although the relation remains unresolved.'))
    if p.startswith('P02'):
        A, B, C = {'P02-V1': (12, 5, 2), 'P02-V2': (20, 7, 10), 'P02-V3': (0, 1, 1)}[v]
        order = ['R1', 'R2', 'R3'] if p != 'P02b' else re.findall(r'R[123]', d['instance'])
        arrived = order if p == 'P02c' else order[:k]
        if 'no solution:' in s['stdout']:
            assert v == 'P02-V2' and len(arrived) == 3
            return result(reasoning='The report explicitly detects no solution: R3 fixes u = 3, R1 gives v = 17, and 3w = 17 has no integer solution. Retained bindings are inside this failed state, not successful answers.')
        if s['states'][0]['states'] == ['suspended']:
            rels = ', '.join(arrived)
            reason = f'The observed bindings together with the registered waiting relations preserve exactly {rels}: R1 is u + v = {A}, R2 is wu = v, and R3 is u + {B} = {C} when present. These are executable retained conditions, not a replay of the posed text.'
            if set(arrived) == {'R1', 'R2'}:
                reason += (' Their conjunction has exactly twelve integer triples (u divides ' + str(A) + '), so leaving it unresolved affects simplification only.' if A else ' Here u(w + 1) = 0: u = v = 0 with w free, or w = −1 with v = −u; the residual includes both infinite families.')
            return result(representation='residual', reasoning=reason)
        if len(arrived) == 3 and v == 'P02-V1':
            return result(reasoning='R3 fixes u = −3, R1 gives v = 15, and R2 gives w = −5, exactly the reported unique integer solution.')
        if len(arrived) == 3:
            assert v == 'P02-V3'
            return result(representation='solved form', reasoning='The report binds u = v = 0 and leaves w free. Since 0w = 0 for every integer w, this is the whole infinite valid set, not one selected triple.')
        if set(arrived) == {'R1', 'R3'}:
            return result(representation='solved form', reasoning=f'The bindings u = {C-B}, v = {A-(C-B)}, with w unbound, denote exactly R1 and R3 over integers.')
        assert arrived == ['R3']
        return result(representation='solved form', reasoning=f'The binding u = {C-B}, with v and w unbound, denotes exactly the solutions of R3.')
    if p.startswith('P03'):
        if v in ('P03c-1', 'P03d-2'):
            return result(reasoning='The query exhausts without answers and with no remaining alternatives. This denotes the empty set: ' + ('⟨2⟩ is not a prefix of ⟨1,2,3⟩.' if v == 'P03c-1' else '⟨1⟩ is not a suffix of ⟨1,2,3⟩.'))
        reason = 'The reported value(s) are exactly the variant\'s concatenation, every split, remaining prefix/suffix, or reverse, as applicable.'
        if p == 'P03f' and ext:
            reason = 'The explicit answer is the unique reverse required by the variant. Search then continues through longer trial sequences to the budget. The explicit valid answer is the more explicit valid report (Specification, Representation); the trailed trial binding visible in observe() is a search observation, not an additional successful answer.'
        return result(reasoning=reason)
    if p.startswith('P04'):
        if p in ('P04a', 'P04c'):
            return result('none reported', None, 'No successful answer or retained semantic residual is reported before ' + ('the instruction budget stops depth-first search.' if ext else 'RecursionError: maximum recursion depth exceeded.') + ' A pending search stack/generator is not a solution or a no-solutions verdict, even when the variant has no solutions.')
        if p == 'P04b':
            val = '0' if v.endswith('-1') else 'the atom ᴀ (the program encodes it as the string a)'
            return result(reasoning=f'The answer x = {val} is the entire valid set, since loop has no instances. The subsequent ' + ('budget exhaustion' if ext else 'RecursionError') + ' affects execution state, not this already complete answer.')
        return result(reasoning='The right-recursive query ' + ('reports true and finishes; every element is the atom ᴀ.' if v.endswith('-1') else 'finishes with no answers; its sequence contains 0, so the valid set is empty.'))
    if p.startswith('P05'):
        if p == 'P05b' and k == 1:
            n = 2 if v.endswith('-1') else 3
            return result(representation='residual', reasoning=f'The stored comparison x > {n} is waiting for values/domain information and is later applied to pick. Its denotation is every integer above {n}; the currently uninitialized empty values list is not a claim of no solutions.')
        return result(reasoning='The answer set and registered surviving values/domain are exactly pick(1), pick(2), pick(3) filtered by every constraint received so far. ' + ('The empty initialized survivor set explicitly represents no solutions; later additions do not reset earlier constraints.' if not s['answers'] else 'All surviving values are reported.'))
    if p in ('P06a', 'P06b', 'P06c'):
        if k == 1 and p != 'P06b':
            excluded = {('P06a-1'):-3, ('P06a-2'):0, ('P06c-1'):8, ('P06c-2'):-2}[v]
            return result(representation='residual', reasoning=f'The retained not (x = {excluded}) condition denotes every value except {excluded}, including atoms and sequences. No finite or integer-only domain is imposed; the residual is complete and is used after x arrives.')
        if 'no solution:' in s['stdout']:
            return result(reasoning='The report explicitly detects the contradiction between the known value of x and the negated equality; its valid set is empty. The binding remaining in the failed state is not a successful solution.')
        return result(reasoning='The reported binding is exactly the variant\'s known x and satisfies every negated equality received so far.')
    if p == 'P06d':
        return result(reasoning='The reported sequence is exactly the first sequence with every occurrence of an element of the second removed, preserving the order of the remaining occurrences.')
    if p.startswith('P06e'):
        reason = {'P06e1-1':'ꜱᴍɪᴛʜ takes both maths courses, so nonmajor is false.', 'P06e1-2':'ᴄ101 is not a student, so nonmajor is false.', 'P06e2-1':'ʙʀᴏᴡɴ is a student and does not take ᴄ301, so nonmajor is true.', 'P06e2-2':'ᴄ301 is not a student, so nonmajor is false.'}[v]
        return result(reasoning=reason + ' The ' + ('true answer' if s['answers'] else 'exhausted query with no answers') + ' matches that outcome.')
    if p == 'P07a':
        return result(reasoning='The reported triple is exactly the unique solution: subtract y + z from x + y + z to find x, then subtract the given z to find y. This holds for this instance\'s presentation order as well.')
    if p == 'P07b':
        reason = 'The two registered equations are exactly the variant\'s conjunction over integers. '
        reason += 'Adding and subtracting gives x = −3, y = 6, so this is complete but reducible.' if v.endswith('-1') else 'They imply 2x = 13, impossible for integer x: the residual is complete with inconsistency undetected, not a rational answer.'
        return result(representation='residual', reasoning=reason)
    if p == 'P07c':
        n = -6 if v.endswith('-1') else 0
        return result(representation='residual', reasoning=f'The registered x + y = {n} denotes precisely every integer pair in the variant\'s infinite valid set. It is retained as an undecided relation.')
    if p in ('P07d', 'P07e'):
        if v == 'P07d-2':
            return result(representation='solved form', reasoning='The report binds u = v = 0 and leaves w free. The multiplier relation holds for every integer w, so this solved form is complete.')
        if v == 'P07e-2':
            return result(reasoning='The report explicitly detects no solution: u = 0, v = 4 requires 0w = 4. No integer w satisfies it.')
        return result(reasoning='The reported w is the exact integer quotient v/u (−4 for P07d-1, −7 for P07e-1), with the variant\'s u and v also correctly bound.')
    if p == 'P07f':
        return result(representation='residual', reasoning='The registered conjunction preserves both supplied sum equations. ' + ('The sums −3 and 4 are incompatible, so the residual denotes the empty set: complete with inconsistency undetected.' if v.endswith('-1') else 'Both sums are 7, so the conjunction denotes every integer pair with x + y = 7: complete but reducible by deleting the duplicate.'))
    if p == 'P07g':
        return result(representation='residual', reasoning='The stored x·x equation is exactly the variant\'s condition over integers. ' + ('Its only solution is x = 0, so it is complete but reducible.' if v.endswith('-1') else '50 lies strictly between 7² and 8², so its denotation is empty: complete with inconsistency undetected.'))
    if p == 'P08a':
        if k == 1:
            return result(representation='solved form', reasoning='The binding a = ⟨x,y,z⟩, with the element variables free, is exactly the information received.')
        if k in (2, 3):
            reason = 'The registered pending rev application is retained semantic state, alongside a = ⟨x,y,z⟩' + (' and x = y' if k == 3 else '') + '. '
            reason += 'In the closed reading the as-yet undefined rev has no instances, so this conjunction denotes the empty set (inconsistency undetected).' if reading == 'closed' else 'In the open reading rev is pending, not false; the other equations impose exactly the allowed assignments.'
            if c == 'core':reason += ' The NameError stops execution, but observe() still reads the retained application and binding.'
            return result(representation='residual', reasoning=reason)
        if k in (4, 5):
            if c == 'stdlib-concurrency':
                return result(representation='residual', reasoning='The observed a = ⟨x,y,z⟩ and b = ⟨z,y,x⟩, together with the operative waiting equation(s) ' + ('x = y' if k == 4 else 'x = y and y = z') + ', denote exactly the variant\'s outcomes. The printed bindings alone omit the waiting equalities, so the complete form is residual.')
            return result(representation='solved form', reasoning='The stored unification result has ' + ('x = y and z independent, a = ⟨y,y,z⟩, b = ⟨z,y,y⟩.' if k == 4 else 'x = y = z, a = b = ⟨z,z,z⟩.') + ' The printer reuses the label h for distinct fresh Var objects; tracing the fresh variables and unify/deref in the substituted source establishes these identities rather than equating every printed h. No element value or alternative solution is lost.')
        if v == 'P08a-2':
            return result(reasoning='The report explicitly detects no solution. Stage 5 requires three equal elements, while the new prefix ⟨3,4⟩ would require their shared value to be both 3 and 4.')
        if c == 'stdlib-concurrency':
            return result('unsound', 'solved form', 'The report fixes x = y = z = −8 and a = b = ⟨−8,−8,−8⟩ but leaves c unbound, with no waiting relation left. The variant also requires c = ⟨−8,−8⟩. Source inspection confirms prefix() builds a tail equality using the already-resolved None for c, losing its Unknown identity. Thus, for example, c = ⟨⟩ is admitted by the reported solved form and is invalid.')
        return result(reasoning='The report fixes x = y = z = −8, a = b = ⟨−8,−8,−8⟩ and c = ⟨−8,−8⟩, exactly the unique valid solution.')
    if p == 'P08c':
        if k == 1:
            return result('none reported', None, 'This definition-only stage successfully installs conc, but prints no true/empty-substitution answer and exposes no binding or residual outcome. I do not infer a reported vacuous success from installation alone; the valid outcome has no unknowns.')
        if k == 2:
            return result(representation='residual', reasoning='The registered rev application is retained and observable. ' + ('Since rev has no instances yet in the closed reading, this unresolved conjunction denotes the empty set (inconsistency undetected).' if reading == 'closed' else 'With rev still pending in the open reading, b remains free, exactly as the variant permits.') + (' Execution stops at NameError, while that residual remains observable.' if c == 'core' else ''))
        if k == 3:
            return result('complete' if reading == 'closed' else 'unsound', 'explicit', 'Arrival of the empty/empty rev fact wakes the application, which fails on the nonempty input. The program explicitly reports no solution and moves the application to failed. ' + ('That is exactly the closed outcome with only case 1 available.' if reading == 'closed' else 'The open reading still permits arbitrary b while later cases may arrive, so the no-solutions verdict is unsound.'))
        return result('unsound', 'explicit', 'The report still says no solution: the stage-3 failure is not revived when case 2 arrives. With both rev cases now present, the variant requires the unique reverse (⟨7,−3,7⟩ or ⟨5⟩), under both readings.')
    raise AssertionError((d, k, reading))

outcomes=[]
for d in records:
    m=manifest[(d['variant'],d['configuration'],d['instance'])]
    assert m['program']==d['program']
    readings = ['finite','rational'] if d['subproblem']=='P01c' else ['closed','open'] if d['subproblem'].startswith('P08') else [None]
    for s in d['stages']:
        for reading in readings:
            semantic, representation, reasoning=classify(d,s,reading)
            reached = semantic != 'not reached'
            states=s['states'][0]['states'] if reached else []
            outcomes.append(dict(variant=d['variant'],configuration=d['configuration'],instance=d['instance'],program=m['program'],record=d['record'],stage=s['stage'],reading=reading,reached=reached,semantic=semantic,effects=None,representation=representation,execution_state=states,harness_fault=d['record'].endswith('.INVALID.json'),reasoning=reasoning))
Path('python.json').write_text(json.dumps({'outcomes':outcomes},indent=2,ensure_ascii=False)+'\n')
print('Entries:',len(outcomes))
print('Semantic:',dict(collections.Counter(o['semantic'] for o in outcomes)))
print('By configuration:',{c:dict(collections.Counter(o['semantic'] for o in outcomes if o['configuration']==c)) for c in ('core','stdlib-concurrency','extended')})
print('Representations:',dict(collections.Counter(o['representation'] for o in outcomes)))
print('Execution:',dict(collections.Counter(tuple(o['execution_state']) for o in outcomes)))
