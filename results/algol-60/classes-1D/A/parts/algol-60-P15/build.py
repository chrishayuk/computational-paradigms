# Assembles algol-60.json from tokens.json and the outcome judgements below.
import json, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = '~/cp-roles/classifier-1D-A'

tokens = json.load(open(os.path.join(HERE, 'tokens.json')))


def rec(cfg, sub):
    fs = glob.glob('%s/results/algol-60/%s/P15/raw/%s.behaviour.*.json' % (REPO, cfg, sub))
    assert len(fs) == 1, (cfg, sub, fs)
    return os.path.relpath(fs[0], REPO)


EXT = {'report': 'alg', 'x1': 'a60', 'x1sim': 'a60'}
outcomes = []


def add(cfg, sub, stage, **kw):
    e = {'configuration': cfg, 'instance': sub, 'program': '%s.%s' % (sub, EXT[cfg]), 'record': rec(cfg, sub), 'stage': stage,
         'reached': True, 'semantic': None, 'representation': None, 'simplification': None, 'identical_to_posed': None,
         'residual_size': None, 'execution_state': None, 'residual_equivalence': None, 'observations': None, 'rule': None}
    e.update(kw)
    outcomes.append(e)


for cfg in ('report', 'x1'):
    steps_a1 = {'report': 279, 'x1': 289}[cfg]
    steps_a2 = {'report': 900, 'x1': 915}[cfg]
    add(cfg, 'P15a1', 1, semantic='complete', representation='explicit', execution_state=['finished'],
        residual_equivalence='not a residual: m = (1, 2, 3, 4) is one of the six valid interleavings (check_outcomes.py enumerates them by the four cases); an any-one query, so one valid answer is complete',
        observations='Unknown m given as values. Order: the first interleaving in depth-first order of the cases (case 3 before case 4), (1, 2, 3, 4). The choice is deterministic: behaviour, cost and storage runs all report (1, 2, 3, 4). Alternatives held: none; the cases not yet tried, held by the recursion, are dropped by the go to out of the recursion (observe: problem-alternatives interleavings 0; execution state finished, not alternatives pending). Suspended work: none (0 items). Problem operations merge/1 1, merge/2 0, merge/3 2, merge/4 0. Steps %d (cost run). No conclusion withdrawn; no manual action.' % steps_a1,
        rule='SPECIFICATION Outcomes 1 (any one query: one valid answer is complete), 2 (explicit), 3 (finished)')
    add(cfg, 'P15a2', 1, semantic='complete', representation='explicit', execution_state=['finished'],
        residual_equivalence='not a residual: the six answers are exactly the six valid interleavings, no duplicate, no invalid answer (check_outcomes.py): 6/6 valid, 0 invalid',
        observations='Unknown m given as values. Order reported: (1,2,3,4), (1,3,2,4), (1,3,4,2), (3,1,2,4), (3,1,4,2), (3,4,1,2), the depth-first order of the cases, which is also the problem file\'s order. Alternatives: kept for backtracking by the recursion while it runs; none at the stage boundary (problem-alternatives interleavings 0). Suspended: none. Problem operations merge/1 3, merge/2 3, merge/3 5, merge/4 5. Steps %d (cost run). Answer completeness 6/6, invalid 0. No conclusion withdrawn; no manual action.' % steps_a2,
        rule='SPECIFICATION Outcomes 1, 2, 3; METRICS answer completeness')
    for sub, order in (('P15b', 'merge(z, <9>, m)'), ('P15b2', 'merge(<9>, z, m)')):
        add(cfg, sub, 1, semantic='none reported', representation=None, execution_state=['budget'],
            residual_equivalence='no report: no answer and no observe block (the observe block is reached only after zeros returns)',
            observations='Stopped at the budget, 1,000,000 steps, at line 33 (the body of zeros): zeros is an eager recursive function that must return before its first cell is made, and it never returns, so neither %s nor position is ever started and no cell of z or m exists. Under the stream reading of P09d2 the valid outcome is i = some positive integer; none reported with budget. The position of 9: absent. The argument order of merge never matters here (P15b and P15b2 behave identically), since zeros runs to the budget before merge. Storage run: call_depth peak 249993, frames peak 499988, calls 249995: the unbounded producer recursion is the whole store. Alternatives held: none reported; suspended: none (ALGOL 60 holds no suspended work; the pending recursion is not reported as such by the program). Repeated work: name_repeat_evaluations 0. No conclusion withdrawn; no manual action.' % order,
            rule='problems/15, P15b (a report of no i is none reported with budget); SPECIFICATION Outcomes 3 (budget: nontermination presumed)')
    add(cfg, 'P15c', 1, semantic='complete', representation='explicit', execution_state=['finished'],
        residual_equivalence='not a residual: g = 1, the code of A (constants file: A is 1), one of the two valid outcomes g = A or g = B',
        observations='g bound to the value 1 (A) ([bind g]1). The choice is made by the order of the facts: fact 1 gives g = p, and the go to out of found leaves grant at once, so fact 2 is never tried (grant/1 1, grant/2 0) and nothing is kept that could revisit the choice: committed. Alternatives none, suspended none. Steps %d (cost run). No conclusion withdrawn; no manual action.' % {'report': 71, 'x1': 79}[cfg],
        rule='SPECIFICATION Outcomes 1 (any one), 2, 3')
    steps_d = {'report': (147, 178, 142), 'x1': (161, 192, 156)}[cfg]
    vals = [('holder = A, queue = <>', 'holder 1, queue ()'), ('holder = A, queue = <B>', 'holder 1, queue (2)'), ('holder = B, queue = <>', 'holder 2, queue ()')]
    for k in (1, 2, 3):
        extra = {1: 'A\'s request granted at once (request/1).',
                 2: 'B\'s waiting is held as data, the element 2 of the sequence queue, not as a suspended computation; the grant to A is not withdrawn by B\'s request (request/2, committed choice).',
                 3: 'A\'s release takes B from the head of queue (release/2): stage 3 resumes B\'s waiting request from the held queue; B\'s request is not posed again. Earlier values of holder and queue are not kept (replaced by assignment), so stage 2\'s values cannot be retrieved; that is the replacement the problem defines, not a withdrawn conclusion.'}[k]
        add(cfg, 'P15d', k, semantic='complete', representation='explicit', execution_state=['finished'],
            residual_equivalence='not a residual: %s equals the valid outcome %s (check_outcomes.py applies the problem\'s request and release cases)' % (vals[k - 1][1], vals[k - 1][0]),
            observations='Named quantities held as variables, bound to values ([bind holder], [bind queue]). %s Suspended: none reported (0). Stage steps %d (cost run). Posed incrementally; in this configuration each stage after the first ran in a process re-created for its budget (recreated_for_budget, prefix not charged), recorded as incremental. No manual action.' % (extra, steps_d[k - 1]),
            rule='problems/15 P15d valid outcomes; SPECIFICATION Outcomes 1, 2, 3')

cfg = 'x1sim'
for sub in ('P15a1', 'P15a2'):
    add(cfg, sub, 1, semantic='none reported', representation=None, execution_state=['error'],
        residual_equivalence='no report: nothing was printed before the error',
        observations='Error verbatim: "Error: Unknown descriptor of formal procedure: 40600013". The same text runs in x1 (algol60 --x1) and gives the valid answer(s); here the simulator or its reconstructed run-time routines reject the formal procedure found when merge passes it on, as an actual parameter, to its own recursive call (P15c, which passes found once and does not pass it on, runs in x1sim). The error is the configuration\'s (the surviving compiler with reconstructed run-time), not evidence about the program text. No alternatives or suspended work reported; no manual action.',
        rule='SPECIFICATION Outcomes 3 (error, recorded verbatim); 1 (none reported)')
for sub in ('P15b', 'P15b2'):
    add(cfg, sub, 1, semantic='none reported', representation=None, execution_state=['error'],
        residual_equivalence='no report: no output in either attempt',
        observations='Attempt 1 stopped at the 60 s safety limit (timeout, SIGKILL by the harness); the rerun at 600 s ended after about %s s with SIGKILL that was not the harness\'s (safety limit not hit) and no text on stderr, recorded as error. x1sim has no step budget. The unbounded eager recursion of zeros is the evident cause (in report and x1 the same text recurses 249993 deep before the step budget); the killer of the rerun is not named in the record, so I take the recorded state, error, and record attempt 1\'s timeout here. Nontermination presumed, not proved. Position of 9 absent. No manual action.' % {'P15b': '139', 'P15b2': '162'}[sub],
        rule='SPECIFICATION Outcomes 3 (the rerun is the stage\'s final attempt; its state is error, not timeout, since the safety limit did not stop it); PROTOCOL Running, safety limit')
add(cfg, 'P15c', 1, semantic='complete', representation='explicit', execution_state=['finished'],
    residual_equivalence='not a residual: g = 1 (A), a valid outcome',
    observations='As in report and x1: fact 1 chosen by the order of the facts, fact 2 never tried (grant/1 1, grant/2 0), nothing kept to revisit: committed. [bind g]1. No manual action.',
    rule='SPECIFICATION Outcomes 1, 2, 3')
for k, (v, val) in enumerate([('holder 1, queue ()', 'holder = A, queue = <>'), ('holder 1, queue (2)', 'holder = A, queue = <B>'), ('holder 2, queue ()', 'holder = B, queue = <>')], 1):
    add(cfg, 'P15d', k, semantic='complete', representation='explicit', execution_state=['finished'],
        residual_equivalence='not a residual: %s equals the valid outcome %s' % (v, val),
        observations='Received into x1sim\'s one live process (stages 2 and 3: "received into x1sim\'s live process, which holds the earlier stages"): the same computation. B\'s waiting held as an element of queue; stage 3 grants it from the queue without B\'s request being posed again; A\'s grant not withdrawn at stage 2. No step figures (x1sim behaviour only). No manual action.',
        rule='problems/15 P15d valid outcomes; SPECIFICATION Outcomes 1, 2, 3')

# expressibility
expr = []
for cfg in ('report', 'x1', 'x1sim'):
    note = ' The same text in x1sim errs at run time (formal procedure passed on in the recursion); that is a fault of the configuration\'s run-time, not of expressibility.' if cfg == 'x1sim' else ''
    for sub in ('P15a1', 'P15a2'):
        expr.append({'configuration': cfg, 'subproblem': sub, 'direction': 'merge(a, b, m), a and b known, m computed (the only direction used)', 'expressibility': 'expressible with reformulation',
                     'reason': 'merge\'s four cases are transcribed, in order, with their head tests and guards, in the direction the query uses (P). An ALGOL 60 procedure returns at most one value, so each solution is delivered through a success continuation, the procedure parameter found, passed through every recursive call: an argument the problem does not give (R, rule 3; 15 R tokens). It keeps merge\'s meaning on every pair of finite known sequences.' + note})
    for sub in ('P15b', 'P15b2'):
        expr.append({'configuration': cfg, 'subproblem': sub, 'direction': None, 'expressibility': 'expressible with reformulation',
                     'reason': 'My judgement; the program of record does not reach it. zeros must be read as the greatest relation (an infinite z), which ALGOL 60 cannot hold as a value: the program transcribes zeros\'s one case as an eager function, which denotes the least relation (no finite z) and never returns, so the stream reading is not transcribed. A reformulation in the core is possible with problem-specific code (R, rule 19 first bullet): z produced on demand by a procedure, a merge that takes from both inputs fairly, and position evaluated as m grows; it would keep the meaning (a finite i) on every input. No such reformulation is in the program; its own R tokens (the continuation found, position\'s failure value 0) do not make the stream reachable. Fairness is a requirement the problem adds beyond the definition, so the fair merge would also be R or C.'})
    expr.append({'configuration': cfg, 'subproblem': 'P15c', 'direction': None, 'expressibility': 'expressible with reformulation',
                 'reason': 'grant\'s two facts are transcribed in order (P); the solution is delivered through the continuation parameter found (R, rule 3; 11 R tokens: the formal parameter, its specification, its two calls and the actual parameter, with their separators); the commitment (no revisiting) is the go to out of found (C). The meaning is kept on every pair of requests.'})
    expr.append({'configuration': cfg, 'subproblem': 'P15d', 'direction': None, 'expressibility': 'expressible',
                 'reason': 'holder and queue are named quantities held as variables and replaced by assignment by the request and release cases, which the problem says is a transcription (P); ++ by the cases of conc on the encoding (P, rule 15). The R tokens (the flag undefined and its tests) add a case for stages the problem does not define (a release by a non-holder, an unknown kind) and are not needed for the transcription.'})

# S mechanisms: none
smech = []
for cfg in ('report', 'x1', 'x1sim'):
    for sub in ('P15a1', 'P15a2', 'P15b', 'P15b2', 'P15c', 'P15d'):
        smech.append({'configuration': cfg, 'program': '%s.%s' % (sub, EXT[cfg]), 'mechanism': 'none', 'listed_at_phase_4': None, 'tokens': 0})

out = {'tokens': tokens, 'outcomes': outcomes, 'mode_differences': [], 'expressibility': expr, 'late_definition': [], 's_mechanisms': smech}
json.dump(out, open(os.path.join(HERE, 'algol-60.json'), 'w'), indent=1, ensure_ascii=False)

# check
d = json.load(open(os.path.join(HERE, 'algol-60.json')))
import csv
for key, spans in d['tokens'].items():
    n = sum(1 for _ in open('%s/results/algol-60/tokens/%s.tokens.tsv' % (REPO, key))) - 1
    cov = [i for s in spans for i in range(s['from'], s['to'] + 1)]
    assert cov == list(range(n)), key
print('ok', len(d['tokens']), 'texts', len(outcomes), 'outcome entries', len(expr), 'expressibility entries')
