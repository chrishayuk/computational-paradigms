"""Checks every reached stage of every P16 behaviour record against the valid outcomes of
problems/16-shared-information.md, by parsing the answer (bindings and held relations) and
the observe block, and comparing them with the expected bindings and residual relations.
Constants: P16a stage 2 k = 0; P16b stage 3 k = 0; P16c stage 2 x1 = 0, stage 3 y1 = 5;
P16d stage 2 x1 = 0, stage 3 xn = 0 (from the .constants files)."""
import json, re, glob, os, sys
sys.path.insert(0, '~/cp-roles/classes-1D-A/algol-60-P16')
from summarize import recs, ROOT

def parse(text):
    if text is None: return None
    vals, rels = {}, []
    head, sep, tail = text.partition('where ')
    for nm, v in re.findall(r'\b([xy]\d+|total) = (-?\d+)', head):
        vals[nm] = int(v)
    if sep:
        t = tail.replace('\n', ' ')
        for a, b in re.findall(r'succ\(([xy]\d+), ([xy]\d+)\)', t):
            rels.append(('succ', a, b))
        m = re.findall(r'(\w+|-?\d+) = (\w+|-?\d+) \+ (\w+|-?\d+) \+ (\w+|-?\d+) \+ (\w+|-?\d+) \+ (\w+|-?\d+)', t)
        for g in m: rels.append(('sum',) + g)
        for a, b in re.findall(r'(?<![\w(])(x\d+) = (x\d+)', t):
            rels.append(('eq', a, b))
    return vals, rels

def expected(sub, n, stage):
    """returns (bindings dict, list of residual relations, inconsistent flag)"""
    X = lambda i: f'x{i}'; Y = lambda i: f'y{i}'
    xchain = [('succ', X(i), X(i + 1)) for i in range(1, n)]
    ychain = [('succ', Y(i), Y(i + 1)) for i in range(1, n)]
    if sub == 'P16a':
        j = (n + 1) // 2
        if stage == 1: return {}, xchain, False
        return {X(i): i - j for i in range(1, n + 1)}, [], False
    if sub == 'P16b':
        m = n // 4
        chain = [('succ', X(i), X(i + 1)) for i in range(1, n + 1)]
        tot = ('sum', 'total', X(1), X(m + 1), X(2 * m + 1), X(3 * m + 1), X(4 * m + 1))
        if stage == 1: return {}, chain, False
        if stage == 2: return {}, chain + [tot], False
        b = {X(i): i - 1 for i in range(1, n + 2)}; b['total'] = 10 * m
        return b, [], False
    if sub in ('P16c', 'P16d'):
        if stage == 1: return {}, xchain + ychain, False
        if stage == 2: return {X(i): i - 1 for i in range(1, n + 1)}, ychain, False
        if sub == 'P16c':
            b = {X(i): i - 1 for i in range(1, n + 1)}; b.update({Y(i): i + 4 for i in range(1, n + 1)})
            return b, [], False
        return {X(i): i - 1 for i in range(1, n + 1)}, ychain, True  # the program's held state; valid outcome: none
    if sub == 'P16d2':
        if stage == 1: return {}, xchain + ychain, False
        return {}, xchain + ychain + [('eq', X(n), X(1))], False  # contradiction not detected by the program

def obs_parse(raw):
    held = raw.split('held relations: ', 1)[1].split('\n[bind', 1)[0].split('\nunknowns known', 1)[0].split('\n[suspended', 1)[0]
    binds = {k: int(v) for k, v in re.findall(r'\[bind (\w+)\](-?\d+)\[/bind\]', raw)}
    _, rels = parse('where ' + held) if held.strip() != 'none' else ({}, [])
    return binds, rels, ('no solution' in raw)

out = []
MODE = sys.argv[1] if len(sys.argv) > 1 else 'behaviour'
for c, f in recs(MODE):
    d = json.load(open(f))
    run = d['run']; sub = run['subproblem']; n = run['parameters']['n']
    for st in d['stages']:
        for at in st['attempts']:
            comp = at['computations'][0]
            ans = [a['verbatim'] for q in comp['queries'] for a in q.get('answers', [])]
            es = comp['execution_state']['states']
            row = dict(conf=c, file=os.path.basename(f), inst=run['instance'], stage=st['stage'], attempt=at['attempt'],
                       posed=at['posed']['how'] + '/' + at['posed']['reason'], states=es, nans=len(ans),
                       ops=comp['problem_operations'], susp=comp['suspended'].get('items'),
                       stderr=at['stderr'].strip()[-120:], notes=at.get('notes', []))
            if 'error' in es:
                row['check'] = 'error'
            else:
                eb, er, einc = expected(sub, n, st['stage'])
                raw = at['observe'].get('raw') or ''
                ob, orl, oinc = obs_parse(raw)
                if ans:
                    vals, rels = parse(ans[0])
                else:
                    vals, rels = None, None
                ok_obs = (ob == eb and sorted(orl) == sorted(er) and oinc == einc)
                if einc and sub == 'P16d':
                    ok_ans = (vals is None)
                else:
                    ok_ans = (vals == eb and sorted(rels) == sorted(er) and len(ans) == 1)
                row['check'] = 'OK' if (ok_obs and ok_ans) else f'MISMATCH obs={ok_obs} ans={ok_ans}'
                row['n_bind'] = len(ob); row['n_held'] = len(orl); row['nosol'] = oinc
                m = re.search(r'most examinations of one succ relation: (\d+)', raw)
                row['mostx'] = int(m.group(1)) if m else None
            out.append(row)
json.dump(out, open('~/cp-roles/classes-1D-A/algol-60-P16/check_outcomes.' + MODE + '.json', 'w'), indent=0)
for r in out:
    print(r['conf'], r['inst'], r['stage'], r['posed'], r['states'], r['check'], r.get('n_bind'), r.get('n_held'), r.get('nosol'), r['ops'], 'mostx', r.get('mostx'))
