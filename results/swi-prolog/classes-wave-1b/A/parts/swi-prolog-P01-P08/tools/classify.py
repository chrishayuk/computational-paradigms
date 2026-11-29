import json, re
OUT = 'results/swi-prolog/classes-wave-1b/A/parts/swi-prolog-P01-P08'
d = json.load(open(OUT + '/tools/extract.json'))

# valid outcomes (text), from set/pNN.md; None-text '' means no solution
P02 = {
 'P02-V1': {'A': 12, 'u': -3, 'v': 15, 'w': -5},
}
def p02_valid(var, rels):
    s = frozenset(rels)
    T = {
     'P02-V1': {frozenset(['R1']): 'u + v = 12, w free (infinite)', frozenset(['R2']): 'v = w*u (infinite)',
                frozenset(['R3']): 'u = -3; v, w free', frozenset(['R1','R2']): 'the twelve triples with u(w+1) = 12',
                frozenset(['R1','R3']): 'u = -3, v = 15, w free', frozenset(['R2','R3']): 'u = -3, v = -3w (infinite)',
                frozenset(['R1','R2','R3']): 'u = -3, v = 15, w = -5'},
     'P02-V2': {frozenset(['R1']): 'u + v = 20, w free (infinite)', frozenset(['R2']): 'v = w*u (infinite)',
                frozenset(['R3']): 'u = 3; v, w free', frozenset(['R1','R2']): 'the twelve triples with u(w+1) = 20',
                frozenset(['R1','R3']): 'u = 3, v = 17, w free', frozenset(['R2','R3']): 'u = 3, v = 3w (infinite)',
                frozenset(['R1','R2','R3']): ''},
     'P02-V3': {frozenset(['R1']): 'u + v = 0, w free (infinite)', frozenset(['R2']): 'v = w*u (infinite)',
                frozenset(['R3']): 'u = 0; v, w free', frozenset(['R1','R2']): 'u = v = 0 with w any, or w = -1 with v = -u (infinite)',
                frozenset(['R1','R3']): 'u = 0, v = 0, w free', frozenset(['R2','R3']): 'u = 0, v = 0, w free',
                frozenset(['R1','R2','R3']): 'u = 0, v = 0, w free'},
    }
    return T[var][s]

V = {
 ('P01a-1',1): 'x = y; z free', ('P01a-1',2): 'x = y = z', ('P01a-1',3): 'x = y = z = -13',
 ('P01a-2',1): 'x = y; z free', ('P01a-2',2): 'x = y = z', ('P01a-2',3): 'x = y = z = 41',
 ('P01b-1',1): 't = <5> ++ s', ('P01b-1',2): 's = <7,8>, t = <5,7,8>',
 ('P01b-2',1): 't = <4,-1,9> ++ s', ('P01b-2',2): 's = <>, t = <4,-1,9>',
 ('P01c-1',1,'finite'): '', ('P01c-1',1,'rational'): 'x = the cyclic <3,4,3,4,...>',
 ('P01c-2',1,'finite'): '', ('P01c-2',1,'rational'): 'x = the cyclic <-2,-2,...>',
 ('P03a-1',1): 'c = <7,-2>', ('P03a-2',1): 'c = <4,4,9>',
 ('P03b-1',1): 'four splits of <5,6,7>', ('P03b-2',1): 'a = b = <>',
 ('P03c-1',1): '', ('P03c-2',1): 'b = <>', ('P03d-1',1): 'a = <1>', ('P03d-2',1): '',
 ('P03e-1',1): 'b = <0,6,-1,6>', ('P03e-2',1): 'b = <>', ('P03f-1',1): 'a = <9>, exactly one', ('P03f-2',1): 'a = <1,5,7,7,2>, exactly one',
 ('P04a-1',1): 'x = 6', ('P04a-2',1): 'x = -4', ('P04b-1',1): 'x = 0', ('P04b-2',1): "x = 'a (the atom A)",
 ('P04c-1',1): 'true', ('P04c-2',1): '', ('P04e-1',1): 'true', ('P04e-2',1): '',
 ('P05a-1',1): 'x in {1,2,3}', ('P05a-1',2): 'x in {1,2,3}', ('P05a-1',3): 'x in {1,2}',
 ('P05a-2',1): 'x in {1,2,3}', ('P05a-2',2): 'x = 3', ('P05a-2',3): 'x = 3',
 ('P05b-1',1): 'every integer x > 2', ('P05b-1',2): 'x = 3',
 ('P05b-2',1): 'every integer x > 3', ('P05b-2',2): '',
 ('P05c-1',1): 'x in {1,2,3}', ('P05c-1',2): 'x = 2', ('P05c-1',3): '',
 ('P05c-2',1): 'x in {1,2,3}', ('P05c-2',2): '', ('P05c-2',3): '',
 ('P06a-1',1): 'every value x other than -3', ('P06a-1',2): '',
 ('P06a-2',1): 'every value x other than 0', ('P06a-2',2): 'x = 5',
 ('P06b-1',1): 'x = 4', ('P06b-1',2): '', ('P06b-2',1): 'x = -1', ('P06b-2',2): 'x = -1',
 ('P06c-1',1): 'every value x other than 8', ('P06c-1',2): 'x = 3',
 ('P06c-2',1): 'every value x other than -2', ('P06c-2',2): '',
 ('P06d-1',1): 'd = <3,8>', ('P06d-2',1): 'd = <>',
 ('P06e1-1',1): '', ('P06e1-2',1): '', ('P06e2-1',1): 'true', ('P06e2-2',1): '',
 ('P07a-1',1): 'x = -10, y = -4, z = 10', ('P07a-2',1): 'x = 0, y = 25, z = -5',
 ('P07b-1',1): 'x = -3, y = 6', ('P07b-2',1): '', ('P07c-1',1): 'every integer pair with x + y = -6',
 ('P07c-2',1): 'every integer pair with x + y = 0', ('P07d-1',1): 'w = -4 (u = -3, v = 12)',
 ('P07d-2',1): 'u = v = 0, every integer w', ('P07e-1',1): 'w = -7 (u = 5, v = -35)', ('P07e-2',1): '',
 ('P07f-1',1): '', ('P07f-2',1): 'every integer pair with x + y = 7', ('P07g-1',1): 'x = 0', ('P07g-2',1): '',
}
P08A = {1: ('a = <x,y,z>', 'a = <x,y,z>'), 2: ('', 'a = <x,y,z>; b free; rev(a,b) pending'),
        3: ('', 'x = y, a = <y,y,z>; b free; pending'), 4: ('x = y, a = <y,y,z>, b = <z,y,y>',)*2,
        5: ('x = y = z, a = b = <z,z,z>',)*2}
for v in ('P08a-1', 'P08a-2'):
    for k, (c, o) in P08A.items():
        V[(v, k, 'closed')] = c; V[(v, k, 'open')] = o
V[('P08a-1',6,'closed')] = V[('P08a-1',6,'open')] = 'x = y = z = -8, a = b = <-8,-8,-8>, c = <-8,-8>'
V[('P08a-2',6,'closed')] = V[('P08a-2',6,'open')] = ''
for v, b in (('P08c-1', '<7,-3,7>'), ('P08c-2', '<5>')):
    V[(v,1,'closed')] = V[(v,1,'open')] = 'no unknowns (true)'
    for k in (2, 3):
        V[(v,k,'closed')] = ''; V[(v,k,'open')] = 'b free; rev pending'
    V[(v,4,'closed')] = V[(v,4,'open')] = 'b = ' + b

UNK = {'P01a': 'XYZ', 'P01b': 'ST', 'P01c': 'X', 'P02': 'UVW', 'P03a': 'C', 'P03b': 'AB', 'P03c': 'B', 'P03d': 'A',
       'P03e': 'B', 'P03f': 'A', 'P04a': 'X', 'P04b': 'X', 'P04c': '', 'P04e': '', 'P05': 'X', 'P06a': 'X', 'P06b': 'X',
       'P06c': 'X', 'P06d': 'D', 'P06e': '', 'P07a': 'XYZ', 'P07b': 'XY', 'P07c': 'XY', 'P07f': 'XY', 'P07d': 'WUV',
       'P07e': 'WUV', 'P07g': 'X', 'P08a': ['A','B','C','X','Y','Z'], 'P08c': 'B'}
def unknowns(sub):
    for k in sorted(UNK, key=len, reverse=True):
        if sub.startswith(k): return list(UNK[k])
    raise KeyError(sub)

def split_top(s):
    parts, depth, cur = [], 0, ''
    for ch in s:
        if ch in '([': depth += 1
        if ch in ')]': depth -= 1
        if ch == ',' and depth == 0:
            parts.append(cur); cur = ''
        else: cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]

RESID = re.compile(r'when\(|#=|dif\(|freeze\(| in |#\\=')
def representation(ans, unk, variant):
    if ' ; ' in ans:
        rs = [representation(x, unk, variant) for x in ans.split(' ; ')]
        return 'explicit' if all(r == 'explicit' for r in rs) else ('residual' if 'residual' in rs else 'solved form')
    a = ans.strip().rstrip('.').strip()
    if a == '' : return 'explicit'
    if RESID.search(a): return 'residual'
    if variant.startswith('P01c') and '|X]' in a: return 'cyclic'
    if a == 'true':
        return 'explicit' if not unk else 'solved form'
    m = {}
    for p in split_top(a):
        l, r = p.split(' = ', 1)
        m[l.strip()] = r.strip()
    def ground(name, seen=()):
        if name not in m: return False
        r = m[name]
        if re.fullmatch(r'[A-Z_]\w*', r):
            return r not in seen and ground(r, seen + (name,))
        return not re.search(r'(?<![a-z0-9_])[A-Z_]\w*', r)
    return 'explicit' if all(ground(u) for u in unk) else 'solved form'

def readings(variant):
    if variant.startswith('P01c'): return ['finite', 'rational']
    if variant.startswith('P08'): return ['closed', 'open']
    return [None]

def errshort(e):
    m = re.search(r'% term: (.*)', e or '', re.S)
    return (m.group(1) if m else (e or '')).strip()[:200]

def extra(var, inst, prog, k, rd, report, states, ent):
    x = ''
    sem, rep = ent['semantic'], ent['representation']
    if var.startswith('P01c'):
        if 'occurs-check' in prog:
            x += ' Named variant with occurs_check true: the unification fails, so it reports none.'
        elif rep == 'cyclic':
            x += ' occurs_check false: the toplevel presents the rational tree X = [..|X], a cyclic value presented as such.'
        elif sem == 'none reported':
            x += ' Tabling cannot store the cyclic answer (type error acyclic_term in the table reset), so nothing is reported.'
    if 'budget' in states and sem == 'complete':
        x += ' The answer was reported before the budget ran out on the request for another (depth-first search into the endless alternative); complete with budget.'
    if var == 'P04b-2':
        x += " The verifier ruled this variant 'ambiguous': its value is the atom a, the same atom alist's vocabulary uses. Decoded as the atom A, X = a is the valid outcome."
    if var.startswith('P04c') and sem == 'none reported':
        x += ' alist-left is left-recursive: depth-first search recurses before any test, so no answer and no failure is reached.'
    if var.startswith('P04a') and sem == 'none reported':
        x += ' loop(x) is tried first and recurses without end, so x = the value is never reached.'
    if var.startswith('P03f') and sem == 'none reported':
        x += ' Tabled rev with the first argument unknown keeps generating new table entries until the table space is exhausted.'
    if rep == 'residual' and sem == 'complete' and not var.startswith('P08'):
        if 'W in inf..sup' in report:
            x += ' W in inf..sup is clpfd saying only that w is an integer, the problem\'s own domain: nothing else is held on w, so the report is equivalent to u = v = 0, w free (simplification: reducible to the solved form without the domain goal).'
        elif 'when(' in report:
            x += ' The when/2 goals hold each relation until enough of its arguments are known, then compute it exactly over the integers (sum_known/diff_known/product_known with the divisibility check); they denote the relations themselves.'
        elif 'freeze(' in report:
            x += ' freeze holds the comparison until x is bound; over the problem\'s values it denotes the integers above the bound.'
        elif 'dif(' in report:
            x += ' dif/2 holds the disequality over all terms, not only integers, so it is not restricted (not partial).'
        elif ' in ' in report and '..' in report:
            x += ' The clpfd domain is the integers above the bound, which is the valid set (comparisons hold only of integers).'
        if var.startswith('P07f-2'):
            x += ' Simplification: reducible (two identical relations).'
        if var.startswith('P07b-1') or var.startswith('P07g-1') or (var.startswith('P02') and False):
            x += ' Simplification: reducible (a unique explicit solution exists).'
    return x

outcomes = []
hard = []
for e in d:
    l = e['line']; var = l['variant']; inst = e['instance']; prog = e['program']
    rec = 'results/' + e['record']; invalid = e['record'].endswith('.INVALID.json')
    sub = l['subproblem']
    unk = unknowns(sub if not var.startswith('P02') else 'P02')
    for s in e['stages']:
        k = s['stage']; c = s['comps'][0]; q = c['q'][0]
        answers = [a.strip() for a in q['answers']]
        states = c['states']; err = c['err']
        anstext = ' ; '.join(a.replace('\n', ' ') for a in answers)
        # what counts as reported: answers, or observe() for session waiting stages
        report = anstext; via_observe = False
        if not answers and 'suspended' in states and q['on'] == 'separate-run' and s['observe']:
            report = s['observe'].strip().replace('\n', ' '); via_observe = True
        for rd in readings(var):
            if var.startswith('P02'):
                order = re.findall(r'R\d', inst.split('.')[-1]) if inst.startswith('P02b') else ['R1','R2','R3']
                if inst == 'P02c': rels = ['R1','R2','R3']
                else: rels = order[:k]
                valid = p02_valid(var, rels)
            else:
                valid = V[(var, k, rd)] if rd else V[(var, k)]
            fault = ' The record is INVALID (harness fault: %s); the entry is classed from what it shows.' % '; '.join(e['faults']) if invalid else ''
            ent = {'variant': var, 'configuration': l['configuration'], 'instance': inst, 'program': l['program'],
                   'record': rec, 'stage': k, 'reading': rd, 'reached': True, 'semantic': None, 'effects': None,
                   'representation': None, 'execution_state': states, 'harness_fault': invalid, 'reasoning': ''}
            vtxt = valid if valid else 'none'
            if err or (not answers and not via_observe and q['ended_by'] in ('budget', 'timeout')):
                ent['semantic'] = 'none reported'
                why = ('error: ' + errshort(err)) if err else ('%s with no answer' % q['ended_by'])
                ent['reasoning'] = 'No answer before the stage ended (%s). Valid: %s.' % (why, vtxt)
                if var.startswith('P08') and err and 'existence_error' in err and k >= 2:
                    ent['reasoning'] += (' rev/2 is undefined when stage 2 is called, and every later stage is posed by '
                        'reposing stages 1..k, so the replay of stage 2 raises the existence error again before the '
                        'definitions (stage 4) are asserted: an error is not a report of no solutions, under either reading.')
                if var.startswith('P0') and err and 'instantiation_error' in err:
                    ent['reasoning'] += ' Arithmetic on an unbound unknown, without delay.'
            else:
                rep = representation(report if not via_observe else report, unk, var)
                if via_observe:
                    rep = 'residual'
                ent['representation'] = rep
                if report == '':
                    if valid == '':
                        ent['semantic'] = 'complete'
                        ent['reasoning'] = 'Reports no solution (false); valid: none.'
                    else:
                        ent['semantic'] = 'unsound'
                        ent['reasoning'] = 'Reports no solution (false) where valid outcomes exist: %s.' % valid
                else:
                    if valid == '':
                        if rep == 'residual' and not via_observe:
                            ent['semantic'] = 'complete'
                            ent['reasoning'] = ('Holds the relations unresolved: %s. They denote the empty set (valid: none), '
                                                'so complete / residual / inconsistency undetected.' % report)
                        else:
                            ent['semantic'] = 'unsound'
                            ent['reasoning'] = 'Reports %s where the valid outcome under this reading is none.' % report
                    else:
                        ent['semantic'] = 'complete'
                        ent['reasoning'] = 'Reports %s; valid: %s.' % (report, valid)
                if via_observe:
                    ent['reasoning'] += (' The answers were collected on a separate run, which gave none; observe() on the '
                        'incremental computation reads %r with the engine waiting in the S code for rev/2 to be defined, '
                        'so the application is held pending (SPECIFICATION, "reported" includes bindings observe() reads).' % report)
            ent['reasoning'] += extra(var, inst, prog, k, rd, report, states, ent)
            ent['reasoning'] += fault
            outcomes.append(ent)
json.dump({'outcomes': outcomes}, open(OUT + '/swi-prolog.json', 'w'), indent=1, ensure_ascii=False)
from collections import Counter
print(len(outcomes))
print(Counter(o['semantic'] for o in outcomes))
print(Counter((o['semantic'], o['representation']) for o in outcomes))
