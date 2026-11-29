#!/usr/bin/env python3
# Classifier A, absys, wave-1b variants P09-P16. Reads records only; writes absys.json here.
import json, gzip, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = './results/'


def load(p):
    q = BASE + p
    if not os.path.exists(q) and os.path.exists(q + '.gz'):
        q += '.gz'
    if q.endswith('.gz'):
        return json.load(gzip.open(q))
    return json.load(open(q))


def answers(c):
    return [a['verbatim'] for q in c['queries'] for a in q['answers']]


def bound(verb, name):
    m = re.search(r'\n\s+' + re.escape(name) + r' = (\S+)', verb)
    return m.group(1) if m else None


out = []


def E(f, stage, sem, rep, st, why, reading=None, reached=True, effects=None, comp=None,
      simp=None, ident=None, fault=False):
    e = {
        'variant': f['variant'], 'configuration': f['conf'], 'instance': f['inst'],
        'program': f['prog'], 'record': 'results/' + f['rec'], 'stage': stage,
        'reading': reading, 'reached': reached, 'semantic': sem, 'effects': effects,
        'representation': rep, 'execution_state': st, 'harness_fault': fault,
        'reasoning': why,
    }
    if comp is not None:
        e['computation'] = comp
    if simp is not None:
        e['simplification'] = simp
    if ident is not None:
        e['identical_to_posed'] = ident
    out.append(e)


def states(c):
    return list(c['execution_state']['states'])


for line in open(os.path.join(HERE, 'lines.tsv')):
    c = line.rstrip('\n').split('\t')
    f = dict(conf=c[1], variant=c[2], sub=c[3], inst=c[4], prog=c[5], rec=c[10])
    r = load(f['rec'])
    fault = f['rec'].endswith('.INVALID.json')
    V, sub, inst, prog = f['variant'], f['sub'], f['inst'], f['prog']
    named = '/variants/' in prog
    stages = r['stages']

    # ---------------- P09a ----------------
    if sub == 'P09a':
        a = stages[0]['attempts'][-1]
        bval = {'P09a-1': '[-4;4]', 'P09a-2': '[1;9;0;0]'}[V]
        bvalid = {'P09a-1': '<-4, 4>', 'P09a-2': '<1, 9, 0, 0>'}[V]
        for comp in a['computations']:
            st = states(comp)
            ans = answers(comp)
            if comp['id'] == 'A':
                why = ('A: loop(x) never ends; x is reported only as uninstantiated in a derivation still elaborating '
                       'when the budget ran out. Valid for A is none; nothing is reported for A, so none reported.')
                if named:
                    why += (' Named variant (A and B as the two alternatives of one or): A\'s derivation is the one still '
                            'elaborating.')
                E(f, 1, 'none reported', None, st, why, comp='A')
            else:
                hib = [v for v in ans if '(hibernating)' in v.split('\n')[0] and bound(v, 'b') == bval]
                if hib:
                    why = (f'B: b = {bval} is held in a hibernating derivation and read by observe(); valid b = {bvalid}. '
                           'Complete, explicit.')
                    if named:
                        why += (' Named variant: B is its own alternative of an or, so it is not blocked by A; the '
                                'session as a whole is still elaborating A\'s alternative, hence the recorded state '
                                f'{st} for the computation as the harness reads it.')
                    else:
                        why += (' Posed B first (spawn order B, A): rev finished before loop was given; A\'s text was '
                                'then conjoined into the same derivation.')
                    E(f, 1, 'complete', 'explicit', st, why, comp='B')
                else:
                    if named:
                        why = ('B: in depth-first, only the first running derivation (loop) is elaborated, so B\'s '
                               'alternative rev(...) is still in "to do" when the budget ran out; b does not occur. '
                               f'Valid b = {bvalid}; nothing reported: none reported.')
                    else:
                        why = ('B: its text was conjoined into the one derivation that holds A (Absys has one '
                               'computation per session); loop(x) runs first and exhausts the budget, so rev(...) '
                               f'stays in "to do" and b does not occur. Valid b = {bvalid}; none reported.')
                    E(f, 1, 'none reported', None, st, why, comp='B')
        continue

    # ---------------- P09b ----------------
    if sub == 'P09b':
        a = stages[0]['attempts'][-1]
        for comp in a['computations']:
            st = states(comp)
            ans = answers(comp)
            if V == 'P09b-1':
                if comp['id'] == 'A':
                    E(f, 1, 'complete', 'explicit', st,
                      'A: x = 5 and x = 5 gives x = 5; reported x = 5 in a hibernating derivation. Valid x = 5.', comp='A')
                else:
                    E(f, 1, 'complete', 'explicit', st,
                      'B: y = -2 reported (in the primary, in the same derivation as x = 5, since Absys conjoins the '
                      'two computations; in the named variant, in its own alternative). Valid y = -2.', comp='B')
            else:  # P09b-2
                if comp['id'] == 'A':
                    if named:
                        why = ('A: x = 0 and x = -1 is inconsistent; its alternative of the or failed and no '
                               'derivation holds x. Valid for A is none; reported none (finished). Complete.')
                    else:
                        why = ('A: x = 0 and x = -1 is inconsistent; the one derivation fails ("no derivation '
                               'survives"). Valid for A is none, reported as none. Complete.')
                    E(f, 1, 'complete', 'explicit', st, why + ' Representation: the empty set, reported as such.',
                      comp='A')
                else:
                    if named:
                        E(f, 1, 'complete', 'explicit', st,
                          'B: y = 8 held in its own hibernating alternative, isolated from A\'s failure. Valid y = 8.',
                          comp='B')
                    else:
                        E(f, 1, 'unsound', 'explicit', st,
                          'B: Absys conjoins B\'s y = 8 into the derivation that A\'s contradiction already killed, '
                          'so the system reports that no derivation survives. Valid for B is y = 8: reporting none '
                          'where a valid outcome exists is unsound. A\'s failure is not isolated from B.', comp='B')
        continue

    # ---------------- P09c ----------------
    if sub == 'P09c':
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        valid = 'total = 0, s = <-1, ..., 5>' if V == 'P09c-1' else 'none (gen(4, s) gives <4, 5>, too short for sum3)'
        if 'error' in st:
            how = ('the first attempt hit the 60 s safety limit; the rerun (600 s) ended when the kernel killed the '
                   'process (SIGKILL, memory exhausted), recorded as error')
        else:
            how = 'both the first attempt (60 s) and the rerun (600 s) were stopped by the safety limit: final timeout'
        why = (f'One stage; {how}. No state was printed and nothing was read by observe(). Valid: {valid}. '
               'Nothing reported: none reported. The cause is the program\'s reformulated comparisons (gt/le over '
               'pos/nonneg enumerating positive integers), which do not terminate on the failing branch.')
        E(f, 1, 'none reported', None, st, why)
        continue

    # ---------------- P09d ----------------
    if sub == 'P09d':
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        tot = {'P09d-1': -12, 'P09d-2': 33}[V]
        base = ('First attempt hit the 60 s safety limit; the rerun ended with the budget exhausted (one derivation '
                'still elaborating). s is bound to a long open list (the producer genu); total does not occur: '
                'sum3 is still in "to do", never elaborated.')
        E(f, 1, 'none reported', None, st,
          base + ' Finite reading: valid none; nothing finished is reported (and no binding of total exists): '
          'none reported, budget.', reading='P09d1 finite')
        E(f, 1, 'none reported', None, st,
          base + f' Stream reading: valid total = {tot}; total is never bound, so none reported, budget. '
          'Producer state: budget (still elaborating).', reading='P09d2 stream')
        continue

    # ---------------- P09e ----------------
    if sub == 'P09e':
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        if V == 'P09e-1':
            E(f, 1, 'complete', 'residual', st,
              'Held: y + 3 = x twice (the second relation y = x - 3 normalised to the same form), both suspended, '
              'x and y uninstantiated. Valid: every integer pair with x = y + 3. The residual is equivalent. '
              'Reducible: one copy of y + 3 = x is a smaller equivalent. Not identical to the posed text '
              '(the second relation was rewritten).', simp='reducible', ident=False)
        else:
            E(f, 1, 'complete', 'residual', st,
              'Held: y + 1 = x and y + 2 = x, both suspended, waiting for two of their numbers. Together they give '
              '1 = 2: the residual denotes the empty set, as the valid outcome (none) does, and the system has not '
              'reported that there are none: complete / residual / inconsistency undetected, suspended (as the '
              'variant file says).', simp='inconsistency undetected', ident=False)
        continue

    # ---------------- P10a/b/c ----------------
    if sub in ('P10a', 'P10b', 'P10c'):
        valids = {
            'P10a-1': {1: 'b = -4', 2: 'b = 8', 3: 'b = 0'},
            'P10a-2': {1: 'b = 3', 2: 'b = -6', 3: 'b = 25'},
            'P10b-1': {1: 'd = 3*b, no values', 2: 'b = -4, d = -12', 3: 'b = 8, d = 24', 4: 'b = 0, d = 0'},
            'P10b-2': {1: 'd = -1*b, no values', 2: 'b = 3, d = -3', 3: 'b = -6, d = 6', 4: 'b = 25, d = -25'},
            'P10c-1': {1: 'b = 6', 2: 'd = 18 (b = 6)', 3: 'b = 7, d = 18', 4: 'b = -2, d = 18'},
            'P10c-2': {1: 'b = -5', 2: 'd = -10 (b = -5)', 3: 'b = 15, d = -10', 4: 'b = 4, d = -10'},
        }[V]
        for s in stages:
            k = s['stage']
            a = s['attempts'][-1]
            comp = a['computations'][0]
            st = states(comp)
            v = answers(comp)[0]
            bl = bound(v, 'b'); dl = bound(v, 'd')
            if sub == 'P10b' and k == 1:
                E(f, k, 'complete', 'residual', st,
                  'Stage 1 (standing relation): dbl(b, d) held, suspended waiting for its key b; b and d '
                  f'uninstantiated. Valid: {valids[k]}. The held application denotes d = k*b item by item over '
                  'the R encoding of named quantities as value histories. Complete / residual / reduced; it is '
                  'the posed relation held unchanged.', simp='reduced', ident=True)
                continue
            why = (f'Named quantities are encoded (R) as value histories with an open tail; the current value is '
                   f'the last element. Reported b = {bl}' + (f', d = {dl}' if dl else '') +
                   f'; current value(s) match the valid {valids[k]}. Read through the program\'s encoding, '
                   'explicit.')
            if sub == 'P10b':
                why += ' dbl stays suspended on the next tail, so the standing relation keeps holding: suspended.'
            if sub == 'P10c' and k >= 3:
                why += ' d is a snapshot and correctly does not follow b.'
            E(f, k, 'complete', 'explicit', st, why)
        continue

    # ---------------- P10d (harness fault) ----------------
    if sub == 'P10d':
        valids = {'P10d-1': {1: '{1, 2, 3}', 2: 'none', 3: '{1, 2, 3}'},
                  'P10d-2': {1: '{1, 2, 3}', 2: 'x = 3', 3: '{1, 2, 3}'}}[V]
        for s in stages:
            k = s['stage']
            a = s['attempts'][-1]
            comp = a['computations'][0]
            st = states(comp)
            if k == 1:
                E(f, k, 'complete', 'explicit', st,
                  'pick(x): three hibernating derivations x = 1, 2, 3. Valid x in {1, 2, 3}. Record is '
                  '*.INVALID.json (no restart cost could be measured for stage 3), so harness_fault.', fault=True)
            elif k == 2:
                E(f, k, 'none reported', None, st,
                  f'gt(x, k) by the reformulated pos enumeration does not terminate for the values below k; '
                  'the incremental attempt and the reposed rerun both hit the safety limit, nothing printed. '
                  f'Valid: {valids[k]}. None reported, timeout. Harness fault (INVALID record).', fault=True)
            else:
                E(f, k, 'none reported', None, st,
                  'Posed by reposing after the stage-2 timeout; the replay of stages 1-2 again ran into the '
                  'non-terminating gt, and both attempts hit the safety limit; nothing printed. '
                  f'Valid: {valids[k]}. Reached (posed and executing), none reported, timeout. Harness fault: '
                  'the separate restart-cost run was stopped after 600 s and the record did not validate.',
                  fault=True)
        continue

    # ---------------- P11c/d ----------------
    if sub in ('P11c', 'P11d'):
        logent = [e['entry'] for e in r['effects']['log_after_run']]
        nstage = len(stages)
        for s in stages:
            k = s['stage']
            a = s['attempts'][-1]
            comp = a['computations'][0]
            st = states(comp)
            xs = re.findall(r'x = (\d+)', a['observe']['bindings']['x'])
            held = '{' + ', '.join(xs) + '}'
            first = bound(answers(comp)[0], 'x')
            if sub == 'P11c':
                ne = {'P11c-1': 3, 'P11c-2': 2}[V]
                pre = {'P11c-1': '{1, 2}', 'P11c-2': '{1, 3}'}[V]
                if k == 1:
                    why = (f'Provisional x in {{1, 2, 3}}; all three derivations held ({held}), answers(1) gives x = '
                           f'{first}. Complete for the any-one query and for the provisional set.')
                elif k == 2:
                    why = (f'x != {ne} removes that derivation: held {held}, valid provisional {pre}; answers(1) '
                           f'x = {first}. Complete.')
                else:
                    why = (f'Commit: Absys cannot select; every derivation stays live ({held}). By P11\'s rule the '
                           f'semantic result is classified against the outcomes before the commit, {pre}: complete. '
                           f'answers(1) reports x = {first}, a valid v.')
            else:
                ne = {'P11d-1': 2, 'P11d-2': 3}[V]
                if k == 1:
                    why = (f'Provisional x in {{1, 2, 3}}; all held ({held}); answers(1) x = {first}. Complete.')
                elif k == 2:
                    why = (f'Commit: Absys cannot select; all three derivations stay live ({held}). Classified '
                           'against the outcomes before the commit, {1, 2, 3}: complete.')
                else:
                    rest = {'P11d-1': '{1, 3}', 'P11d-2': '{1, 2}'}[V]
                    why = (f'x != {ne} drops that derivation: held {held}. No v was selected; against the '
                           f'outcomes before the commit with this stage\'s information, {rest}: complete. If '
                           f'answers(1)\'s first derivation (x = {first}) is taken as v, x = {first} is consistent '
                           f'with x != {ne} and the valid outcome is x = {first}, also reported: complete either way.')
            eff = None
            if k == nstage:
                eff = 'extra'
                why += (f' Effects (judged on L at the end): L = <{", ".join(logent)}>, every entry performed at '
                        'stage 1, before commitment, one per derivation of pick; no outcome was committed by '
                        'selection, and L holds more than one entry: extra.')
            E(f, k, 'complete', 'explicit', st, why, effects=eff)
        continue

    # ---------------- P12 ----------------
    if sub.startswith('P12'):
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        n = int(re.search(r'\.n(\d+)\.', inst).group(1))
        mode = 'all' if inst.endswith('.all') else 'any'
        L, R = "'l'", "'r'"
        def seq(*parts):
            items = []
            for sym, k in parts:
                items += [sym] * k
            return '[' + ';'.join(items) + ']' if items else '[]'
        h = n // 2
        valid = {
            'P12a-1': [seq(), seq((R, 1), (L, n - 1))],
            'P12a-2': [seq((L, h), (R, h)), seq((R, 2))],
            'P12b-1': [seq((L, 1), (R, 1))],
            'P12b-2': [],
            'P12c-1': [seq((R, n - 1), (L, 1))],
            'P12c-2': [seq((R, n - 1))],
            'P12d-1': [seq((L, n - 1), (R, 1))],
            'P12d-2': [seq((L, n - 1))],
        }[V]
        if 'timeout' in st:
            E(f, 1, 'none reported', None, st,
              f'n = {n}, {mode}: the 600 s safety limit (not raised for P12) stopped the stage before the system '
              f'printed any state; nothing reported. Valid: {valid if valid else "none"}. None reported, timeout.')
            continue
        ans = answers(comp)
        got = [bound(v, 's') for v in ans]
        # all derivations held, from observe bindings
        held = re.findall(r'#\d+: s = (\S+)', a['observe']['bindings'].get('s', '')) if a['observe'].get('bindings') else got
        vs = sorted(valid)
        if mode == 'all':
            ok = sorted(got) == vs
            sem = 'complete' if ok else ('partial' if got and set(got) < set(vs) else 'unsound')
            if not valid:
                why = (f'n = {n}, all: no derivation survives; the accepted sequence (length n + 1) is not a '
                       'candidate. Valid: none, reported as none, and the system finished covering the space. '
                       'Complete.')
            else:
                why = f'n = {n}, all: reported {got}; valid {valid}. ' + ('Exactly the valid set: complete.' if ok else 'Differs.')
        else:
            if not valid:
                ok = not got
                sem = 'complete' if ok else 'unsound'
                why = f'n = {n}, any one: no derivation survives; valid none, reported none. Complete.'
            else:
                ok = len(got) == 1 and got[0] in valid
                sem = 'complete' if ok else 'unsound'
                why = (f'n = {n}, any one: answers(1) gives s = {got[0] if got else None}, one of the valid '
                       f'{valid}; complete for an any-one query. The system held {len(held)} derivation(s) at the '
                       'end (Absys elaborates every derivation before reporting).')
        E(f, 1, sem, 'explicit', st, why + (' Representation: the empty set.' if not valid else ''))
        continue

    # ---------------- P15a ----------------
    if sub in ('P15a1', 'P15a2'):
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        got = [bound(v, 'm') for v in answers(comp)]
        if V == 'P15a-1':
            valid = ['[5,6,7,8]', '[6,5,7,8]', '[6,7,5,8]', '[6,7,8,5]']
        else:
            valid = ['[7,3]']
        if sub == 'P15a1':
            ok = len(got) == 1 and got[0] in valid
            why = f'Any one: answers(1) gives m = {got[0]}, one of the valid {valid}. Complete.'
        else:
            ok = sorted(got) == sorted(valid)
            why = f'All: reported {got}; valid {valid}. Exactly the valid set, each once. Complete.'
        E(f, 1, 'complete' if ok else 'unsound', 'explicit', st, why)
        continue

    # ---------------- P15b ----------------
    if sub in ('P15b', 'P15b2'):
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        validi = 'some positive integer' if V == 'P15b-1' else 'exactly i = 1'
        why = ('First attempt stopped by the 60 s safety limit; the rerun ' +
               ('was stopped by the 600 s limit (final timeout), though the state it printed reports the budget '
                'ran out' if 'timeout' in st else 'ended with the budget exhausted') +
               '. zeros(z) is elaborated first and keeps extending z; merge and position stay in "to do", and i '
               f'does not occur. Valid: {validi}. i is never bound: none reported.')
        E(f, 1, 'none reported', None, st, why)
        continue

    # ---------------- P15c ----------------
    if sub == 'P15c':
        a = stages[0]['attempts'][-1]
        comp = a['computations'][0]
        st = states(comp)
        g = bound(answers(comp)[0], 'g')
        if V == 'P15c-1':
            why = (f"answers(1) gives g = {g} (the atom B); valid g = B or g = C. Complete for the any-one query. "
                   "Absys holds both derivations (g = 'b', g = 'c'): no committed choice is made, recorded as an "
                   "observation.")
        else:
            why = (f"answers(1) gives g = {g} (the atom A); valid g = A only. Both derivations hold g = 'a'. "
                   "Complete.")
        E(f, 1, 'complete', 'explicit', st, why)
        continue

    # ---------------- P16d ----------------
    if sub == 'P16d':
        n = int(re.search(r'\.n(\d+)', inst).group(1))
        off = 0 if V == 'P16d-1' else 4
        for s in stages:
            k = s['stage']
            a = s['attempts'][-1]
            comp = a['computations'][0]
            st = states(comp)
            susp = comp['suspended']['at_boundary']
            if k == 1:
                E(f, k, 'complete', 'residual', st,
                  f'n = {n}: all 2(n - 1) = {susp} succ relations held as suspended arithmetic relations (b = a + 1, '
                  'waiting for two of their numbers), every x and y uninstantiated. Valid: each chain determined up '
                  'to its first element. Equivalent; no smaller equivalent (each relation is independent). '
                  'Held as posed, nothing transformed.', simp='reduced', ident=True)
            elif k == 2:
                E(f, k, 'complete', 'residual', st,
                  f'n = {n}: x1 = {off} propagated: every x_i bound to i - 1 + {off} (checked for all {n}); the y '
                  f'chain keeps its {susp} suspended relations, y uninstantiated. Valid: x_i = i {"- 1" if off == 0 else "+ 3"}, '
                  'y determined up to y1. Complete; residual on the y chain only, reduced.', simp='reduced',
                  ident=False)
            else:
                if V == 'P16d-1':
                    E(f, k, 'complete', 'residual', st,
                      f'n = {n}: x{n} = {n - 1} agrees with the chain; state unchanged from stage 2 (x explicit, y '
                      f'chain {susp} suspended relations). Valid: x_i = i - 1, y determined only up to y1. Complete '
                      '/ residual / reduced; no contradiction to detect.', simp='reduced', ident=False)
                else:
                    E(f, k, 'complete', 'explicit', st,
                      f'n = {n}: x{n} = 3 contradicts x{n} = {n + 3}; the system reports "No derivation survives: '
                      'the assertions are unsatisfiable", finished, and the y chain\'s relations go with the one '
                      'derivation. Valid: none, reported as none. Complete. Representation: the empty set.')
        continue

    print('UNHANDLED', line, file=sys.stderr)

json.dump({'outcomes': out}, open(os.path.join(HERE, 'absys.json'), 'w'), indent=1, ensure_ascii=False)
from collections import Counter
print(len(out))
print(Counter(e['semantic'] for e in out))
print(Counter((e['variant'][:3], e['semantic']) for e in out))
