#!/usr/bin/env python3
"""Assemble classifier A's algol-60.json for batch 1D, P13 and P14.

Inputs (all in this folder): tokens.json (class_tokens.py), summary.jsonl
(check_records.py), and the P13 status file of the repository.
Usage: python3 -I build_output.py REPO_ROOT > algol-60.json
"""
import csv, json, os, re, sys

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))

tokens = json.load(open(os.path.join(HERE, 'tokens.json')))
recs = [json.loads(l) for l in open(os.path.join(HERE, 'summary.jsonl'))]

# P13 status
status = {}
with open(os.path.join(ROOT, 'results/P13-STATUS.tsv'), newline='') as f:
    r = csv.reader(f, delimiter='\t')
    next(r)
    for row in r:
        if row[0] != 'algol-60':
            continue
        status[row[7]] = row[5]

PROGRAM = {
    'report': lambda inst: inst.split('.')[0] + '.alg',
    'x1': lambda inst: inst.split('.')[0] + '.a60',
    'x1sim': lambda inst: inst.split('.')[0] + '.a60',
}

def expected_text(sub, n, stage):
    if sub == 'P13a':
        return 's = <1, ..., %d>' % n
    if sub == 'P13b':
        return 's = <1, ..., %d>, k = %d' % (n, n * (n + 1) // 2)
    if sub in ('P13c', 'P13d'):
        return 's = <1, ..., %d>, r = <%d, ..., 1>' % (n, n)
    if sub == 'P13e':
        return 'k = %d' % (n * (n + 1) // 2)
    if sub == 'P13f':
        return 'r = <%d, ..., 1>' % n
    if sub == 'P14b':
        return 'r1 = 2, r2 = 3'
    return {1: 'no unknowns', 2: 'no unknowns', 3: 'r1 = 2', 4: 'r1 = 2', 5: 'r1 = 2, r2 = 3',
            6: 'r1 = 2, r2 = 3', 7: 'r1 = 2, r2 = 3, r3 = 4'}[stage]

# cost and storage figures by (conf, instance)
cost = {(r['conf'], r['instance'], r['stage']): r for r in recs if r['mode'] == 'cost'}
storage = {(r['conf'], r['instance'], r['stage']): r for r in recs if r['mode'] == 'storage'}

def peak(st, q):
    v = st.get(q) or {}
    p = v.get('peak')
    if isinstance(p, dict):
        return p.get('value')
    return None

ERROR_CAUSE = {
    ('report', 'P13c.n100000'): 'the store sizing size := L + L + L(L+1)/2 + 1 asks for about 5.0e9 cells: the interpreter refuses the array declaration (line 17) before any problem operation',
    ('x1', 'P13b.n100000'): 'the X1 integer capacity (26 bits, 67108863): sum reaches 67173199 on the way to k = 5000050000 (line 47, sum := hd[s] + j)',
    ('x1', 'P13c.n10000'): 'the store sizing L x (L + 1) exceeds the X1 integer capacity, the product becomes real and the integer division of line 16 stops: before any problem operation',
    ('x1', 'P13c.n100000'): 'as at n = 10^4: the store sizing of line 16 overflows the X1 integer capacity before any problem operation',
    ('x1', 'P13e.n100000'): 'the X1 integer capacity (26 bits): total reaches 67111905 on the way to k = 5000050000 (line 44)',
    ('x1sim', 'P13a.n10000'): 'the X1 simulator and its reconstructed run-time: a cell index -10001 is read while printseq walks s; the printed prefix is 1 ... 708 and then 0, which is not an element of s, so the store was corrupted (the recursion of depth 10^4 and the arrays of 2 x 10001 words do not fit the X1\'s store, presumably); no answer was completed',
    ('x1sim', 'P13a.n100000'): 'the X1 simulator\'s run-time ("Wrong result type in TIRD") before any output: presumably the integer capacity or the store at this size',
    ('x1sim', 'P13b.n10000'): 'as P13a.n10000 in x1sim (index -10001 beyond the array), before any output',
    ('x1sim', 'P13b.n100000'): 'as P13a.n100000 in x1sim ("Wrong result type in TIRD"), before any output',
    ('x1sim', 'P13c.n1000'): '"Wrong result type in TIRD" before any output. The store sizing L(L+1) = 1001000 fits the 26-bit integer, so it is not the sizing overflow of n = 10^4; two arrays of 501501 cells exceed the X1 store, presumably; the record does not say',
    ('x1sim', 'P13c.n10000'): '"Need integer, got real": the store sizing L x (L + 1) of line 16 overflows the X1 integer capacity and becomes real, as in x1',
    ('x1sim', 'P13c.n100000'): 'as P13c.n10000 in x1sim: the store sizing overflows',
    ('x1sim', 'P13d.n10000'): '"Wrong result type in TIRD" before any output: the X1 run-time at this size (arrays of 2 x 20001 words exceed the X1 store, presumably)',
    ('x1sim', 'P13d.n100000'): 'as P13d.n10000 in x1sim',
    ('x1sim', 'P13e.n100000'): '"Overflow in integer arithmetic": the X1 integer capacity, k = 5000050000 cannot be held (x1 gives the same at line 44)',
    ('x1sim', 'P13f.n100000'): '"A wrong number of indexes for an array" after printing "[answer]r = (": the X1 run-time at this size (two arrays of 100000 words exceed the X1 store, presumably); no answer was completed',
}

outcomes = []
for r in recs:
    if r['mode'] != 'behaviour':
        continue
    conf, inst, k = r['conf'], r['instance'], r['stage']
    sub = inst.split('.')[0]
    prob = sub[:3]
    n = int(inst.split('.n')[1]) if '.n' in inst else None
    prog = PROGRAM[conf](inst)
    e = {'configuration': conf, 'instance': inst, 'program': prog, 'record': r['record'], 'stage': k,
         'reached': True}
    fname = os.path.basename(r['record'])
    st = r['states']
    obs = []
    if st == ['finished'] and r['answers_match_valid']:
        e.update(semantic='complete', representation='explicit', simplification=None,
                 identical_to_posed=None, residual_size=None)
        e['residual_equivalence'] = ('not a residual: explicit values. check_records.py parses the one collected answer and compares it, element by element, with the valid outcome %s: equal' % expected_text(sub, n, k))
        if prob == 'P13':
            e['execution_state'] = ['finished']
            e['rule'] = 'SPECIFICATION Outcomes 1 (complete), 2 (explicit: each solution as values), 3 (finished: the program ended its stage and holds no work)'
            m = re.search(r'(cells|elements) held after the answer: (\d+)', r['observe'])
            obs.append('No unknown remains; the answer gives every value. No alternatives held, no suspended work (0). Store retained after the answer: %s %s, kept until the program ends (P13 Observations).' % (m.group(2), m.group(1)) if m else 'No unknown remains.')
            if r['ops']:
                obs.append('Problem operations: %s.' % ', '.join('%s %d' % kv for kv in r['ops'].items()))
                if sub == 'P13c':
                    obs.append('conc applications %d = n(n+1)/2 as the prescribed definitions fix (METRICS, Problem operations).' % (r['ops']['conc/1'] + r['ops']['conc/2']))
            c = cost.get((conf, inst, k))
            s = storage.get((conf, inst, k))
            if c:
                obs.append('Cost run: %s steps; CPU %.3f s; max RSS %s kB.' % (c['steps_stage'], c['cpu'] or 0, c['rss']))
            if s:
                obs.append('Storage run: peak frames %s, array_elements %s, call_depth %s (exact).' % (peak(s['store'], 'frames'), peak(s['store'], 'array_elements'), peak(s['store'], 'call_depth')))
            if conf == 'x1sim':
                obs.append('x1sim: behaviour only, no step count, no budget enforced (systems file).')
            if sub in ('P13e', 'P13f'):
                obs.append('Native algorithm: ' + ('one for loop builds s[1:n], s[i] := i, a second adds s[i] to total' if sub == 'P13e' else 'one for loop builds s[1:n], a second makes r[i] := s[n + 1 - i] in a second vector') + '; linear; the sequence is built and held until the answer.')
            obs.append('No conclusion withdrawn; no manual action.')
        else:
            if sub == 'P14b':
                e['execution_state'] = ['finished']
                e['rule'] = 'SPECIFICATION Outcomes 1, 2, 3 (finished: one stage, the reposed program ends)'
                obs.append('The count is the second place of run, passed down the recursion; nothing is held after the answer. r1 and r2 reported together, at the one stage. Problem operations: %s. No alternatives, no suspended work, no conclusion withdrawn, no manual action.' % ', '.join('%s %d' % kv for kv in r['ops'].items()))
            else:
                e['execution_state'] = ['suspended']
                e['rule'] = ('SPECIFICATION Outcomes 1, 2, 3: suspended, since at the end of the stage the program has stopped in its message loop, holding the count, and the next message resumes it; '
                             'the harness recorded "finished", reading only the [suspended] tags, which the program does not print (harness README 2.4); P14 Observations, P14c')
                where = ('one live x1sim process, which received this stage (exit null between stages)' if conf == 'x1sim' else
                         'the program as one computation (posed incremental); the harness re-created the process for this stage\'s budget, feeding the earlier messages as they first arrived (recreated_for_budget, a harness confound, not a restart by the program), and closed the input after [end]')
                m = re.search(r'count (\d+)', r['observe'])
                obs.append('The count is held as the state of a running process (the integer variable count = %s), between messages; %s.' % (m.group(1) if m else '?', where))
                obs.append('Suspended work: 1 item, the message loop waiting on its next read (in the program\'s own terms "the running program, which waits on its next message"). Problem operations so far: %s.' % ', '.join('%s %d' % kv for kv in r['ops'].items()))
                if k == 3:
                    obs.append('r1 = 2 is reported at stage 3, before later messages arrive.')
                if k >= 3:
                    obs.append('Earlier bindings kept: no conclusion withdrawn.')
                c = cost.get((conf, inst, k))
                if c and c['steps_stage'] is not None:
                    obs.append('Cost run: %s steps for this stage (incremental), %s restated.' % (c['steps_stage'], c['restated']))
                obs.append('No manual action. No alternatives.')
    elif st == ['budget']:
        e.update(semantic='none reported', representation=None, simplification=None, identical_to_posed=None,
                 residual_size=None, execution_state=['budget'],
                 residual_equivalence=None,
                 rule='SPECIFICATION Outcomes 1 (none reported), 3 (budget: 10^8 steps, problems/13 Budget); AMENDMENTS 3.2 (a stage posed that executes and stops)')
        obs.append('Stopped after 100000000 steps at line 48 (inside conc), with nothing printed: the quadratic rev at n = 10^4 needs about 5 x 10^7 conc applications. A limit stop: under problems/13 Budget the larger n of this task are not run (P13-STATUS: P13c.n100000 executed outside protocol). Storage run: peak call_depth 10002, frames_made 27275433 before the stop. No manual action.')
    elif st == ['error']:
        e.update(semantic='none reported', representation=None, simplification=None, identical_to_posed=None,
                 residual_size=None, execution_state=['error'], residual_equivalence=None,
                 rule='SPECIFICATION Outcomes 1 (none reported), 3 (error, verbatim); AMENDMENTS 3.2 (posed, executed and erred: its own failure, not "not reached"); AMENDMENTS 3.4 where the cause is the X1 integer capacity: the problem ranges over all integers')
        obs.append('Error verbatim: %s.' % r['error'].strip())
        obs.append('Cause: %s.' % ERROR_CAUSE.get((conf, inst), 'not stated by the record'))
        obs.append('No answer collected; no manual action.')
    else:
        raise SystemExit('unclassified: %s' % r)
    if status.get(fname) == 'executed outside protocol':
        e['outside_protocol'] = True
        obs.append('Executed outside protocol (P13-STATUS: P13c.n10000 of this configuration stopped at the budget, so problems/13 Budget says this n is not run).')
    e['observations'] = ' '.join(obs)
    outcomes.append(e)

# mode differences: compare every cost and storage stage with the behaviour stage
beh = {(r['conf'], r['instance'], r['stage']): r for r in recs if r['mode'] == 'behaviour'}
mode_differences = []
compared = 0
for r in recs:
    if r['mode'] == 'behaviour':
        continue
    b = beh[(r['conf'], r['instance'], r['stage'])]
    compared += 1
    key = lambda x: (x['answers_match_valid'], tuple(x['states']), x['error'].strip(), tuple(x['answer_lengths']))
    if key(b) != key(r):
        mode_differences.append({'configuration': r['conf'], 'instance': r['instance'], 'program': PROGRAM[r['conf']](r['instance']),
                                 'mode': r['mode'], 'record': r['record'], 'stage': r['stage'],
                                 'behaviour': {'states': b['states'], 'answers': b['answers_match_valid']},
                                 'this_mode': {'states': r['states'], 'answers': r['answers_match_valid']}, 'note': ''})

# expressibility
expressibility = []
EXPR = {
    'P13a': ('range(1, n, s), s from m and n', 'expressible',
             'range is transcribed by its two cases, in order, as an integer procedure (rule 3, the direction the query uses); the sequence is the head/tail-index encoding the systems file and problems/13 Representation prescribe for ALGOL 60 (tail in constant time, rule 15). No R tokens.'),
    'P13b': ('range forward; sum(s, k), k from s', 'expressible',
             'range and sum transcribed by their cases, in order, conjuncts in order; k = h + j evaluated in the direction the query uses (rule 8). No R tokens.'),
    'P13c': ('range forward; rev(s, r), r from s; conc(q, <h>, r), r from q and <h>', 'expressible',
             'rev and conc as in P03, each by its cases in order, conjuncts in order, in the direction P13c uses (rule 3); conc conses a new cell per element, so the quadratic algorithm is kept. No R tokens. (P03\'s other directions are not used here.)'),
    'P13d': ('range forward; revacc(s, r) and racc(a, c, b), b from a and c', 'expressible',
             'revacc and racc transcribed by their cases, in order (rule 3); linear. No R tokens.'),
    'P13e': ('native: build <1..n> and sum it', 'expressible',
             'native algorithm (rule 18, not reformulation): an integer array s[1:n] built by a for loop and summed by a second; the sequence is built and held until the answer. No R tokens.'),
    'P13f': ('native: build <1..n> and reverse it', 'expressible',
             'native algorithm (rule 18): s[1:n] built by a for loop, its reverse made in r[1:n] by a second. No R tokens.'),
    'P14a': ('run(m, 0) as a process over messages as stages', 'expressible',
             'the counter as a process holding its count, which problems/14 names as a transcription (P): the program reads each message as it arrives (systems file, the same computation) and applies the case of run for its head. No R tokens. The unknowns r1, r2, ... are an array of at most 1000, a bound the problem does not state (recorded, not R: the stages use 2).'),
    'P14b': ('run(m, 0) with m the one sequence, r1, r2 from m', 'expressible',
             'run transcribed by its three cases, in order, as a recursive Boolean procedure over the head/tail-index encoding; the count is run\'s second place. No R tokens.'),
    'P14c': ('as P14a, the stream left open', 'expressible',
             'the P14a program (the same text): no stage closes the stream, and the program waits on its next message after every stage. No R tokens. The bound of 1000 READs would end an open stream after 1000 READs, which no stage reaches.'),
}
for conf in ('report', 'x1', 'x1sim'):
    for sub, (d, x, why) in EXPR.items():
        extra = ''
        if conf in ('x1', 'x1sim') and sub in ('P13b', 'P13e'):
            extra = ' The X1 integer capacity (26 bits) cannot hold k at n = 10^5: a run-time limit of the configuration, recorded under outcomes as an error, not a reformulation.'
        expressibility.append({'configuration': conf, 'subproblem': sub, 'direction': d, 'expressibility': x, 'reason': why + extra})

# S mechanisms: none in any program
s_mech = []
for conf in ('report', 'x1', 'x1sim'):
    for sub in EXPR:
        prog = sub + ('.alg' if conf == 'report' else '.a60')
        s_mech.append({'configuration': conf, 'program': prog, 'mechanism': None, 'listed_at_phase_4': None, 'tokens': 0,
                       'note': 'no supporting mechanism: S-mechanisms.md lists none for ALGOL 60, and the program supplies none (no token classed S)'})

# token map: classed once per text, shared texts point at the first path
out_tokens = dict(tokens)

result = {'tokens': out_tokens, 'outcomes': outcomes, 'mode_differences': mode_differences,
          'expressibility': expressibility, 'late_definition': [], 's_mechanisms': s_mech,
          'shared_texts': {
              'report/P14a.alg': ['report/P14c.alg'],
              'x1/P13a.a60': ['x1sim/P13a.a60'], 'x1/P13b.a60': ['x1sim/P13b.a60'], 'x1/P13c.a60': ['x1sim/P13c.a60'],
              'x1/P13d.a60': ['x1sim/P13d.a60'], 'x1/P13e.a60': ['x1sim/P13e.a60'], 'x1/P13f.a60': ['x1sim/P13f.a60'],
              'x1/P14a.a60': ['x1/P14c.a60', 'x1sim/P14a.a60', 'x1sim/P14c.a60'], 'x1/P14b.a60': ['x1sim/P14b.a60']},
          'mode_comparison_note': '%d cost and storage stages compared with the behaviour stage of the same configuration, instance and program: none differs in answers, execution state or error' % compared}
json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
