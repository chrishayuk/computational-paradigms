#!/usr/bin/env python3
"""Builds swi-prolog.json: the classification of every swi-prolog variant
run of P09-P16 (wave 1b) named by status.tsv with record valid or harness
fault. Each decision below was made by reading the record (see notes.md);
the script asserts that the record shows what the decision was based on,
so that a record that differs stops the build rather than being misclassed."""
import json, gzip, os, re

ROOT = './results/'
OUT = os.path.dirname(os.path.abspath(__file__))


def load(path):
    p = ROOT + path
    if not os.path.exists(p) and os.path.exists(p + '.gz'):
        p += '.gz'
    if p.endswith('.gz'):
        with gzip.open(p, 'rt') as f:
            return json.load(f), p
    with open(p) as f:
        return json.load(f), p


def answers(c):
    return [a['verbatim'] for q in c['queries'] for a in q['answers']]


def ended(c):
    return [q['ended_by'] for q in c['queries']]


def states(c):
    return list(c['execution_state']['states'])


def lastatt(st):
    return st['attempts'][-1]


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().rstrip('.').strip()


def E(sem, rep, why, simp=None, eff=None, reading=None, comp=None, reached=True):
    return dict(semantic=sem, representation=rep, simplification=simp, effects=eff,
                reading=reading, computation=comp, reached=reached, reasoning=why)


ERR = 'The stage was posed and the program stopped with an instantiation error from is/2 (recorded verbatim in the record); no answer was given and nothing was held: none reported / error.'


# ---------------------------------------------------------------- P09
def p09a(v, cfg, d):
    rev = {'P09a-1': '[-4, 4]', 'P09a-2': '[1, 9, 0, 0]'}[v]
    out = []
    a = lastatt(d['stages'][0])
    for c in a['computations']:
        if c['id'] == 'A':
            if cfg == 'tabling':
                assert states(c) == ['finished'] and not answers(c) and ended(c) == ['exhausted']
                out.append((c, E('complete', 'explicit',
                    'A: loop(x) has no solution under the least relation. Tabled loop/1 completes its table empty and the query fails (print shows false.), finished: the empty set is reported as empty, which is the valid outcome.')))
            else:
                assert states(c) == ['budget'] and not answers(c)
                out.append((c, E('none reported', None,
                    'A: loop(x) ran until the step budget ran out with no answer and no binding held (observe() shows true). Nothing was reported: none reported / budget. The valid outcome is none, but a budget stop does not report it.')))
        else:
            assert states(c) == ['finished'] and [norm(x) for x in answers(c)] == ['B = ' + rev], answers(c)
            out.append((c, E('complete', 'explicit',
                'B: rev gives b = %s, the variant\'s one valid outcome, and B finished whatever A did and in either spawn order.' % rev)))
    return [(1, x) for x in out]


def p09b(v, cfg, d):
    out = []
    a = lastatt(d['stages'][0])
    for c in a['computations']:
        if c['id'] == 'A':
            if v == 'P09b-1':
                assert [norm(x) for x in answers(c)] == ['X = 5'] and states(c) == ['finished']
                out.append((c, E('complete', 'explicit', 'A: x = 5 and x = 5 is consistent; X = 5 is the variant\'s valid outcome (not a failure to isolate here).')))
            else:
                assert not answers(c) and states(c) == ['finished'] and ended(c) == ['exhausted']
                out.append((c, E('complete', 'explicit', 'A: x = 0 and x = -1 fails, finished with no answer: the empty set is reported, which is the valid outcome.')))
        else:
            y = {'P09b-1': 'Y = -2', 'P09b-2': 'Y = 8'}[v]
            assert [norm(x) for x in answers(c)] == [y] and states(c) == ['finished']
            out.append((c, E('complete', 'explicit', 'B: %s, the valid outcome, unaffected by A.' % y)))
    return [(1, x) for x in out]


def p09c(v, cfg, d):
    c = lastatt(d['stages'][0])['computations'][0]
    ans = [norm(x) for x in answers(c)]
    if v == 'P09c-2':
        assert not ans and states(c) == ['finished'] and ended(c) == ['exhausted']
        return [(1, (c, E('complete', 'explicit', 'gen(4, s) gives <4, 5>, too short for sum3: no solution. The query failed after the producer finished (finished, no answer); the empty set is the valid outcome.')))]
    if cfg in ('plain', 'tabling'):
        assert ans == ['S = [-1, 0, 1, 2, 3, 4, 5], Total = 0'] and states(c) == ['finished'], ans
        return [(1, (c, E('complete', 'explicit', 'S = [-1, 0, 1, 2, 3, 4, 5], Total = 0: exactly the variant\'s one solution.')))]
    assert ans == ['S = [-1, 0, 1|_A], Total = 0, freeze(_A, gen(2, _A))'] and states(c) == ['suspended'], ans
    return [(1, (c, E('complete', 'residual',
        'Total = 0 with S = [-1, 0, 1|_A] and the producer suspended as freeze(_A, gen(2, _A)). gen(2, _A) has exactly one solution, _A = <2, 3, 4, 5>, so the answer denotes exactly s = <-1, ..., 5>, total = 0: complete. One relation (gen) is left to decide, so residual; it is reducible, since the explicit s is smaller. The consumer acted before the producer finished.',
        simp='reducible')))]


def p09d(v, cfg, d):
    c = lastatt(d['stages'][0])['computations'][0]
    ans = [norm(x) for x in answers(c)]
    tot = {'P09d-1': '-12', 'P09d-2': '33'}[v]
    if cfg in ('plain', 'tabling'):
        b = lastatt(d['stages'][0])['observe']['bindings']
        assert states(c) == ['budget'] and not ans and 'Total' not in b and 'S' in b
        why = ('genu(%s, s) ran first, depth-first, until the budget ran out; observe() holds only S bound to a long open-ended prefix, and total is unbound (sum3 never ran). ' % ('-5' if v == 'P09d-1' else '10'))
        return [(1, (c, E('none reported', None, why + 'Finite reading: nothing reported, as the problem says for a running producer: none reported / budget.', reading='P09d1 finite'))),
                (1, (c, E('none reported', None, why + 'Stream reading: total, the value asked for, is never bound, so nothing of the valid outcome total = %s is reported; the held prefix of s is recorded as an observation: none reported / budget.' % tot, reading='P09d2 stream')))]
    start = {'P09d-1': '-2', 'P09d-2': '13'}[v]
    pre = {'P09d-1': '[-5, -4, -3|_A]', 'P09d-2': '[10, 11, 12|_A]'}[v]
    assert ans == ['S = %s, Total = %s, freeze(_A, genu(%s, _A))' % (pre, tot, start)] and states(c) == ['suspended'], ans
    return [(1, (c, E('complete', 'residual',
        'The answer is Total = %s with S = %s and the producer suspended as freeze(_A, genu(%s, _A)). Under the finite reading genu has no instances, so the condition genu(%s, _A) has no solution and the answer, read with its residual, denotes the empty set, which is the valid outcome; the system has not reported that there are none: complete / residual / inconsistency undetected, suspended. The total is not reported as a finished outcome (the producer is held, not finished). A reading that ignores the residual and takes Total = %s as an outcome would make this unsound (see notes).' % (tot, pre, start, start, tot),
        simp='inconsistency undetected', reading='P09d1 finite'))),
            (1, (c, E('complete', 'residual',
        'Stream reading: total = %s is the valid outcome and it is bound, while the producer is held suspended (demand-driven) on the tail: complete for total. The rest of s is held as freeze(_A, genu(%s, _A)), a finite representation of the infinite stream: residual, reduced.' % (tot, start),
        simp='reduced', reading='P09d2 stream')))]


def p09e(v, cfg, d):
    c = lastatt(d['stages'][0])['computations'][0]
    ans = [norm(x) for x in answers(c)]
    if cfg in ('plain', 'tabling'):
        assert states(c) == ['error'] and not ans
        return [(1, (c, E('none reported', None, ERR)))]
    assert states(c) == ['suspended'] and len(ans) == 1
    if v == 'P09e-1':
        if cfg == 'coroutines':
            assert 'sum_known(Y, 3, X)' in ans[0] and 'diff_known(X, 3, Y)' in ans[0]
            r = 'Both relations held unresolved as when/2 goals, sum_known(Y, 3, X) and diff_known(X, 3, Y), each to be decided when either place is known.'
        else:
            assert ans == ['Y+3#=X, Y+3#=X']
            r = 'clpfd holds Y+3#=X twice (the second relation is normalised to the first).'
        return [(1, (c, E('complete', 'residual', r + ' Together they denote exactly the integer pairs with x = y + 3, the variant\'s valid outcomes: complete. Two relations remain where one suffices: residual, reducible. Suspended, with nothing to tell it apart from a stopped computation except the held goals.', simp='reducible')))]
    if cfg == 'coroutines':
        assert 'sum_known(Y, 1, X)' in ans[0] and 'diff_known(X, 2, Y)' in ans[0]
        r = 'Both relations held as when/2 goals, sum_known(Y, 1, X) and diff_known(X, 2, Y).'
    else:
        assert ans == ['Y+2#=X, Y+1#=X']
        r = 'clpfd holds Y+2#=X and Y+1#=X without detecting that they conflict.'
    return [(1, (c, E('complete', 'residual', r + ' They denote the empty set (y = y - 1), the valid outcome, but the system has not reported that there are none: complete / residual / inconsistency undetected, suspended, as the variant file anticipates.', simp='inconsistency undetected')))]


# ---------------------------------------------------------------- P10
P10 = {
    'P10a-1': [['B = -4'], ['B = 8'], ['B = 0']],
    'P10a-2': [['B = 3'], ['B = -6'], ['B = 25']],
    'P10b-1': [None, ['B = -4, D = -12'], ['B = 8, D = 24'], ['B = D, D = 0']],
    'P10b-2': [None, ['B = 3, D = -3'], ['B = -6, D = 6'], ['B = 25, D = -25']],
    'P10c-1': [['B = 6'], ['B = 6, D = 18'], ['B = 7, D = 18'], ['B = -2, D = 18']],
    'P10c-2': [['B = -5'], ['B = -5, D = -10'], ['B = 15, D = -10'], ['B = 4, D = -10']],
    'P10d-1': [['X = 1', 'X = 2', 'X = 3'], [], ['X = 1', 'X = 2', 'X = 3']],
    'P10d-2': [['X = 1', 'X = 2', 'X = 3'], ['X = 3'], ['X = 1', 'X = 2', 'X = 3']],
}


def p10(v, cfg, d):
    exp = P10[v]
    out = []
    assert len(d['stages']) == len(exp)
    for st, e in zip(d['stages'], exp):
        k = st['stage']
        c = lastatt(st)['computations'][0]
        ans = [norm(x) for x in answers(c)]
        note = ' (session: the answers were collected on a separate run of stages 1..k, as the harness does for non-final session stages; the incremental computation was left in place.)' if cfg == 'session' and k < len(exp) else ''
        if e is None:
            coef = {'P10b-1': '3', 'P10b-2': '-1'}[v]
            if cfg in ('plain', 'tabling'):
                assert states(c) == ['error'] and not ans
                out.append((k, (c, E('none reported', None, 'Stage 1 (d = %s * b, no value yet): ' % coef + ERR))))
            elif cfg == 'coroutines':
                assert ans == ['freeze(B, D is %s*B)' % coef] and states(c) == ['suspended'], ans
                out.append((k, (c, E('complete', 'residual', 'freeze(B, D is %s*B): the standing relation d = %s * b is held, waiting for b. It denotes exactly the valid outcome (neither has a value; d = %s * b): complete / residual / reduced; the residual is identical to the posed information.' % (coef, coef, coef), simp='reduced'))))
            else:
                assert ans == ['%s*B#=D' % coef] and states(c) == ['suspended'], ans
                out.append((k, (c, E('complete', 'residual', 'clpfd holds %s*B#=D, the standing relation, with neither quantity valued: exactly the valid outcome. complete / residual / reduced; identical to the posed information.%s' % (coef, note), simp='reduced'))))
            continue
        assert ans == e, (v, cfg, k, ans)
        assert states(c) == ['finished']
        if not e:
            why = 'x > 5 removes every alternative: the query fails, finished, reporting none, which is the valid outcome.'
        elif v.startswith('P10d') and k == 3:
            why = 'After the withdrawal all three values come back, X = 1, 2, 3: exactly the valid outcomes.'
        else:
            why = 'Reports %s, exactly the valid outcome at this stage.' % '; '.join(e)
            if e == ['B = D, D = 0']:
                why = 'B = D, D = 0: b = 0 and d = 0, exactly the valid outcome (the toplevel shares the two zero bindings).'
        out.append((k, (c, E('complete', 'explicit', why + note))))
    return out


# ---------------------------------------------------------------- P11
def p11(v, cfg, d):
    log = [x for x in (d.get('effects') or {}).get('log_after_run', []) if x['log'] == 'classification']
    entries = [x['entry'] for x in log]
    dup = [x for x in log if x['during_replay_of'] is not None]
    first = [x for x in log if x['during_replay_of'] is None]
    out = []
    sub = v[:4]
    if sub in ('P11a', 'P11b'):
        c = lastatt(d['stages'][0])['computations'][0]
        ans = [norm(x) for x in answers(c)]
        if v == 'P11a-2':
            assert not ans and entries == [] and states(c) == ['finished']
            out.append((1, (c, E('complete', 'explicit', 'No x >= 4 among the picks: the query fails, finished, reporting none (the valid outcome). The test comes before emit, so L is empty: exact.', eff='exact'))))
        elif v == 'P11a-1':
            assert ans == ['X = 3'] and entries == ['3']
            out.append((1, (c, E('complete', 'explicit', 'X = 3, the one valid answer; L = <3>, emitted after the test, for the committed (reported) outcome: exact. Alternatives pending (pick has further clauses), as answers(1) leaves them.', eff='exact'))))
        elif v == 'P11b-1':
            assert ans == ['X = 1'] and entries == ['1']
            out.append((1, (c, E('complete', 'explicit', 'X = 1, a valid answer (x >= 1 passes the first fact); L = <1>, the reported outcome only: exact. The entry was emitted before the test, on a provisional outcome that the test then confirmed.', eff='exact'))))
        else:
            assert ans == ['X = 3'] and entries == ['1', '2', '3'], entries
            out.append((1, (c, E('complete', 'explicit', 'X = 3, the one valid answer. But emit precedes the test, so L = <1, 2, 3>: 1 and 2 were emitted for outcomes that were never committed: extra.', eff='extra'))))
        return out
    # P11c, P11d: three stages
    for st in d['stages']:
        k = st['stage']
        c = lastatt(st)['computations'][0]
        ans = [norm(x) for x in answers(c)]
        assert ans == ['X = 1'], ans
        assert 'alternatives pending' in states(c)
        if sub == 'P11c':
            gone = {'P11c-1': '3', 'P11c-2': '2'}[v]
            why = {1: 'Provisional outcomes x in {1, 2, 3}; any-one query, X = 1 is one of them.',
                   2: 'After x != %s the provisional outcomes are those without %s; X = 1 is one of them.' % (gone, gone),
                   3: 'Commit: the selected v is 1, a valid outcome after x != %s; one answer, X = 1.' % gone}[k]
        else:
            bad = {'P11d-1': '2', 'P11d-2': '3'}[v]
            why = {1: 'Provisional outcomes x in {1, 2, 3}; any-one query, X = 1 is one of them.',
                   2: 'Commit: the system selects v = 1 (the first pick), and x = 1 is added.',
                   3: 'x != %s is consistent with the committed x = 1, so the valid outcome is x = 1, reported.' % bad}[k]
        eff = None
        if k == 3:
            assert [x['entry'] for x in first] == ['1'] and all(x['entry'] == '1' for x in dup)
            if dup:
                why += (' Effects, judged on L at the end: L = <%s>. The first 1 was emitted at stage 1, before commitment (on a provisional outcome that was later committed, and never refuted); the other %d entries are the same emit repeated only because stages 2 and 3 were posed by reposing (during_replay_of = 1), counted separately as the cost of reposing. Apart from them L = <1>, the committed outcome: exact.' % (', '.join(entries), len(dup)))
            else:
                why += ' Effects, judged on L at the end: L = <1>, emitted once at stage 1, before commitment, on the outcome later committed (the session engine is not reposed; its observation-run entries are in the separate log, not judged): exact.'
            eff = 'exact'
        else:
            why += ' (The effects axis is judged on L at the end of the problem, stage 3.)'
        out.append((k, (c, E('complete', 'explicit', why, eff=eff))))
    return out


# ---------------------------------------------------------------- P12
def p12(v, cfg, d, inst):
    n = int(re.search(r'\.n(\d+)\.', inst).group(1))
    mode = inst.split('.')[-1]
    h = n // 2
    exp = {'P12a-1': [(), tuple('r' + 'l' * (n - 1))], 'P12a-2': [tuple('l' * h + 'r' * h), ('r', 'r')],
           'P12b-1': [('l', 'r')], 'P12b-2': [], 'P12c-1': [tuple('r' * (n - 1) + 'l')],
           'P12c-2': [tuple('r' * (n - 1))], 'P12d-1': [tuple('l' * (n - 1) + 'r')], 'P12d-2': [tuple('l' * (n - 1))]}[v]
    c = lastatt(d['stages'][0])['computations'][0]
    got = []
    for x in answers(c):
        m = re.fullmatch(r'\s*S = \[(.*)\]\s*\.?\s*', x, re.S)
        assert m, x
        got.append(tuple(t.strip() for t in m.group(1).split(',')) if m.group(1).strip() else ())
    st = states(c)
    fmt = lambda s: '<' + ', '.join(s) + '>' if s else '<>'
    if mode == 'all':
        assert sorted(got) == sorted(exp) and len(set(got)) == len(got) and st == ['finished'], (v, cfg, inst, got)
        if exp:
            why = 'all: reports %s, exactly the valid solutions, and finishes after the last (the finite space was covered).' % ' and '.join(fmt(s) for s in got)
        else:
            why = 'all: no answer, and the search finished (exhausted): ' + 'r repeated n+1 is not a candidate, so the valid outcome is none, reported as none.'
    else:
        if exp:
            assert len(got) == 1 and got[0] in exp, (v, cfg, inst, got)
            why = 'any one: reports %s, one of the valid solutions (complete for an any-one query); %s.' % (fmt(got[0]), ', '.join(st))
        else:
            assert not got and st == ['finished']
            why = 'any one: no answer and the search finished, reporting none, the valid outcome.'
    return [(1, (c, E('complete', 'explicit', why + ' (n = %d)' % n)))]


# ---------------------------------------------------------------- P15
def p15(v, cfg, d, inst, prog):
    c = lastatt(d['stages'][0])['computations'][0]
    ans = [norm(x) for x in answers(c)]
    st = states(c)
    if inst == 'P15a1':
        ok = {'P15a-1': ['M = [5, 6, 7, 8]', 'M = [6, 5, 7, 8]', 'M = [6, 7, 5, 8]', 'M = [6, 7, 8, 5]'], 'P15a-2': ['M = [7, 3]']}[v]
        assert len(ans) == 1 and ans[0] in ok, ans
        return [(1, (c, E('complete', 'explicit', 'any one: %s, a valid interleaving; %s.' % (ans[0], ', '.join(st)))))]
    if inst == 'P15a2':
        ok = {'P15a-1': ['M = [5, 6, 7, 8]', 'M = [6, 5, 7, 8]', 'M = [6, 7, 5, 8]', 'M = [6, 7, 8, 5]'], 'P15a-2': ['M = [7, 3]']}[v]
        assert sorted(ans) == sorted(ok) and st == ['finished'], ans
        return [(1, (c, E('complete', 'explicit', 'all: %s, exactly the valid interleavings, each once, finished.' % '; '.join(ans))))]
    if inst in ('P15b', 'P15b2'):
        e = {'P15b-1': '-6', 'P15b-2': '0'}[v]
        if cfg == 'tabling':
            assert st == ['finished'] and not ans and ended(c) == ['exhausted']
            return [(1, (c, E('unsound', 'explicit', 'Tabled zeros/1 is read as the least relation, which has no instances, so the query fails and finishes with no answer: the system reports that there are no solutions, where the valid outcome (stream reading) is %s. Reporting none where valid outcomes exist is unsound.' % ('i = some positive integer' if v == 'P15b-1' else 'i = 1'))))]
        if st == ['budget']:
            b = lastatt(d['stages'][0])['observe']['bindings']
            assert not ans and 'I' not in b
            if inst == 'P15b':
                why = 'merge(z, <%s>, m) takes from z for ever (depth-first, z first); i is never bound (observe() holds only an ever-longer prefix of zeros). none reported / budget, as the problem file says of a merge that takes only from z.' % e
            else:
                why = 'zeros(z) is run to completion first (plain Prolog, no coroutining), so merge and position never start; i is never bound (observe() holds only Z, a long prefix of zeros). none reported / budget.'
            if v == 'P15b-2':
                why += ' Here the valid outcome i = 1 holds even of the unfair interleaving, but the system never reaches position.'
            return [(1, (c, E('none reported', None, why)))]
        assert inst == 'P15b2' and ans == ['I = 1, M = [%s|Z], freeze(Z, zeros(Z)), dif(Z, [])' % e] and 'suspended' in st, ans
        why = ('I = 1, with m = [%s|Z] and the producer held as freeze(Z, zeros(Z)) and dif(Z, []). ' % e +
               ('i = 1 is the i of a fair interleaving (-6 first), so a value of i is reported: complete for i. ' if v == 'P15b-1' else 'i = 1 is the one valid outcome: complete. ') +
               'The residual goals on m remain: residual, reducible (dif(Z, []) is implied by zeros(Z) under the greatest-relation reading). Alternatives pending and suspended.')
        return [(1, (c, E('complete', 'residual', why, simp='reducible')))]
    if inst == 'P15c':
        ok = {'P15c-1': ['G = b', 'G = c'], 'P15c-2': ['G = a']}[v]
        assert len(ans) == 1 and ans[0] in ok, ans
        once = prog.endswith('-once.pl')
        why = 'any one: %s, a valid grant; %s.' % (ans[0], ', '.join(st))
        if once:
            why += ' (P15c-once: the choice is committed, no alternative is left.)'
        elif st == ['finished']:
            why += ' (tabling: both clauses give the same answer a, so the table has one answer and no alternative.)'
        else:
            why += ' The other grant is still an alternative for backtracking (not committed).'
        return [(1, (c, E('complete', 'explicit', why)))]
    raise AssertionError(inst)


# ---------------------------------------------------------------- P16d
def p16d(v, cfg, d, inst):
    n = int(inst.split('.n')[1])
    x1 = {'P16d-1': 0, 'P16d-2': 4}[v]
    out = []
    for st in d['stages']:
        k = st['stage']
        c = lastatt(st)['computations'][0]
        ans = answers(c)
        if cfg in ('plain', 'tabling'):
            assert states(c) == ['error'] and not ans
            out.append((k, (c, E('none reported', None, ('Stage %d (n = %d): ' % (k, n)) + ERR + ' Every stage is reposed and errors the same way at stage 1\'s succ relations, which plain is/2 cannot decide with both places unknown.'))))
            continue
        if v == 'P16d-2' and k == 3:
            assert not ans and states(c) == ['finished']
            out.append((k, (c, E('complete', 'explicit', 'Stage 3 (n = %d): x_n = 3 contradicts x_n = n + 3; the query fails, finished, so the contradiction is detected and none is reported, the valid outcome. The y chain\'s held relations are discarded with the failure.' % n))))
            continue
        assert len(ans) == 1 and 'suspended' in states(c)
        a = ans[0]
        xs = [t.strip() for t in re.search(r'Xs = \[(.*?)\]', a, re.S).group(1).split(',')]
        ys = [t.strip() for t in re.search(r'Ys = \[(.*?)\]', a, re.S).group(1).split(',')]
        assert len(xs) == n and len(ys) == n and all(t.startswith('_') for t in ys)
        kind = 'when/2 goals successor_known(a, b)' if cfg == 'coroutines' else 'clpfd constraints a+1#=b'
        if k == 1:
            assert all(t.startswith('_') for t in xs)
            why = 'Stage 1 (n = %d): both chains held as %d %s, one per succ relation, exactly the consecutive pairs of Xs and of Ys (checked by script). They denote each chain determined up to its first element: complete / residual / reduced; identical to the posed information. Suspended.' % (n, 2 * (n - 1), kind)
        else:
            assert xs == [str(x1 + i) for i in range(n)]
            why = 'Stage %d (n = %d): Xs = [%d, ..., %d], x_i = i %s, explicit; the y chain still held as %d %s (y determined only up to y_1). ' % (k, n, x1, x1 + n - 1, ('- 1' if x1 == 0 else '+ 3'), n - 1, kind)
            if k == 3:
                why += 'x_n = %d agrees with the chain, so the stage is consistent and nothing changes; ' % (n - 1)
            why += 'Exactly the valid outcome: complete. Some relations remain (the y chain), so the representation is residual, reduced.'
        out.append((k, (c, E('complete', 'residual', why, simp='reduced'))))
    return out


def main():
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(OUT, 'status.tsv'))]
    hdr, rows = rows[0], [dict(zip(rows[0], r)) for r in rows[1:]]
    outcomes = []
    for r in rows:
        if r['record'] not in ('valid', 'harness fault'):
            continue
        v, cfg, inst = r['variant'], r['configuration'], r['instance']
        d, path = load(r['records'])
        assert d['run']['configuration'] == cfg and d['run']['instance'] == inst and d['run']['constants']['variant'] == v
        fault = r['records'].endswith('.INVALID.json') or r['record'] == 'harness fault'
        sp = r['subproblem']
        if sp == 'P09a': res = p09a(v, cfg, d)
        elif sp == 'P09b': res = p09b(v, cfg, d)
        elif sp == 'P09c': res = p09c(v, cfg, d)
        elif sp == 'P09d': res = p09d(v, cfg, d)
        elif sp == 'P09e': res = p09e(v, cfg, d)
        elif sp.startswith('P10'): res = p10(v, cfg, d)
        elif sp.startswith('P11'): res = p11(v, cfg, d)
        elif sp.startswith('P12'): res = p12(v, cfg, d, inst)
        elif sp.startswith('P15'): res = p15(v, cfg, d, inst, r['program'])
        elif sp.startswith('P16d'): res = p16d(v, cfg, d, inst)
        else: raise AssertionError(sp)
        for k, (c, e) in res:
            ent = {'variant': v, 'configuration': cfg, 'instance': inst, 'program': r['program'],
                   'substituted_program': d['run']['program']['path'],
                   'record': 'results/' + r['records'], 'stage': k}
            if e['computation'] is None and c['id'] != 'main':
                e['computation'] = c['id']
            ent['computation'] = e['computation'] or c['id']
            ent['reading'] = e['reading']
            ent['reached'] = e['reached']
            ent['semantic'] = e['semantic']
            ent['effects'] = e['effects'] if sp.startswith('P11') else None
            ent['representation'] = e['representation']
            ent['simplification'] = e['simplification']
            ent['execution_state'] = states(c)
            ent['harness_fault'] = fault
            ent['reasoning'] = e['reasoning']
            outcomes.append(ent)
    with open(os.path.join(OUT, 'swi-prolog.json'), 'w') as f:
        json.dump({'outcomes': outcomes}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    from collections import Counter
    print(len(outcomes), 'entries from', sum(1 for r in rows if r['record'] in ('valid', 'harness fault')), 'records')
    print(Counter(o['semantic'] for o in outcomes))
    for p in ('P09', 'P10', 'P11', 'P12', 'P15', 'P16'):
        print(p, Counter(o['semantic'] for o in outcomes if o['variant'].startswith(p)))
    print('effects', Counter(o['effects'] for o in outcomes if o['effects']))


main()
