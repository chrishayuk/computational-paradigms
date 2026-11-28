"""Builds python.json: the token spans (tokens.json, from classify.py) and the
outcome classes of every stage of every P16 behaviour record. The values
and held relations of each stage were checked against the valid outcomes
by verify.py (all 459 stage-attempts, every mode). Reads records only."""
import json, glob, os, re
ROOT = '~/cp-roles/classifier-1D-A/'
OUT = '~/cp-roles/classes-1D-A/python-P16/'

tokens = json.load(open(OUT + 'tokens.json'))


def cost_record(cfg, inst):
    f = glob.glob(ROOT + 'results/python/%s/P16/raw/%s.cost.*.json' % (cfg, inst))
    return json.load(open(f[0])) if f else None


def ops_of(cr, k):
    if cr is None:
        return None
    st = [s for s in cr['stages'] if s['stage'] == k][0]
    return {c['id']: c['problem_operations'] for c in st['attempts'][-1]['computations']}


def entry(cfg, rec, path, st, cr):
    run = rec['run']
    sub = run['subproblem']; n = run['parameters']['n']; m = n // 4
    k = st['stage']
    at = st['attempts'][-1]
    comps = at['computations']
    main = [c for c in comps if c['id'] == 'main'][0]
    states = sorted(set(s for c in comps for s in c['execution_state']['states']))
    # joint state: suspended if any computation holds work; P16b's contributors finish
    joint = main['execution_state']['states']
    nans = sum(len(q['answers']) for c in comps for q in c['queries'])
    steps = {c['id']: c['steps']['stage'] for c in comps}
    susp = main['suspended']['at_boundary']
    ops = ops_of(cr, k)
    obs = []
    e = dict(configuration=cfg, instance=run['instance'], program=os.path.basename(run['program']['path']),
             record=path, stage=k, reached=True, attempts=len(st['attempts']), posed=at['posed']['how'])
    if cfg == 'extended':
        unk = 'unknowns are S Vars of the suspension queue (unbound Var rendered by name in the bindings dict)'
    else:
        unk = 'an unknown without a value is absent from the bindings dict (known); relations name unknowns by string'
    X = 'x_1 .. x_%d' % n
    if sub == 'P16a':
        j = (n + 1) // 2
        if k == 1:
            e.update(semantic='complete', representation='residual', simplification='reduced',
                     identical_to_posed=True,
                     residual_size='%d succ relations held, 2 unknown occurrences each; input %d relations over %d unknowns' % (n - 1, n - 1, n),
                     residual_equivalence='The held relations are exactly succ(x_i, x_(i+1)), i = 1..%d (verify.py: set equality with the posed chain), in arrival order %s. Over the integers their conjunction is x_i = x_1 + i - 1 for every integer x_1, the valid outcome. Reduced: %d unknowns with one degree of freedom need %d relations, each with at least 2 unknown occurrences.' % (n - 1, run['parameters']['order'][0], n, n - 1))
        else:
            e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None,
                     residual_size=None,
                     residual_equivalence='One answer gives x_i = i - %d for every i = 1..%d (j = ceil(n/2) = %d), equal to the valid outcome (verify.py); no relation left held; nothing failed.' % (j, n, j))
    elif sub == 'P16b':
        if k == 1:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=True,
                     residual_size='%d succ relations held (x_1 .. x_%d); input %d relations over %d unknowns, from 4 contributors' % (n, n + 1, n, n + 1),
                     residual_equivalence='The shared store holds exactly the four contributions succ(x_i, x_(i+1)), i = 1..%d (verify.py), equivalent to x_i = x_1 + i - 1.' % n)
            obs.append('spawned C1..C4 (%s): each finished with no answer and nothing registered of its own; the relations they posted are held in the store main registered (main: suspended, %d)' % (
                'one after another' if cfg != 'stdlib-concurrency' else 'side by side, in threads, under one lock', susp))
        elif k == 2:
            e.update(semantic='complete', representation='residual', simplification='reducible', identical_to_posed=True,
                     residual_size='%d succ + 4 primitive + relations (fresh t1, t2, t3), 12 unknown occurrences in the + relations; input the same %d + 4' % (n, n),
                     residual_equivalence='Held: the chain and (((x_1 + x_(m+1)) + x_(2m+1)) + x_(3m+1)) + x_(4m+1) = total decomposed with fresh t1..t3 (verify.py). With t1..t3 existential this is the chain with total = 5x_1 + 10m, the valid outcome. Reducible: total = 5x_1 + 10m is two primitive relations (5 . x_1 = u, u + %d = total) in place of four.' % (10 * m))
        else:
            e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                     residual_equivalence='Answer gives x_i = i - 1 for i = 1..%d and total = %d = 10m (verify.py); t1, t2, t3 also bound (fresh unknowns of the decomposition); nothing held or failed.' % (n + 1, 10 * m))
    elif sub in ('P16c', 'P16d', 'P16d2'):
        if k == 1:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=True,
                     residual_size='%d succ relations held (%d per chain); input %d relations over %d unknowns' % (2 * (n - 1), n - 1, 2 * (n - 1), 2 * n),
                     residual_equivalence='Held exactly the posed x and y chains (verify.py); each chain determined up to its first element, as the valid outcome.')
        elif sub in ('P16c', 'P16d') and k == 2:
            e.update(semantic='complete', representation='residual', simplification='reduced', identical_to_posed=False,
                     residual_size='%d y relations held + %d x bindings; input %d relations' % (n - 1, n, 2 * (n - 1) + 1),
                     residual_equivalence='Answer gives x_i = i - 1, i = 1..%d; the y chain is held untouched, exactly its %d posed relations (verify.py): y determined only up to y_1, the valid outcome. Classified on the residual, since the y relations remain to be decided; the x part is explicit.' % (n, n - 1))
        elif sub == 'P16c' and k == 3:
            e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                     residual_equivalence='Answer gives x_i = i - 1 and y_i = i + 4, i = 1..%d (verify.py); nothing held.' % n)
        elif sub == 'P16d' and k == 3:
            e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None, residual_size=None,
                     residual_equivalence='Valid outcome: none. The program tests x_%d = 0 against the known x_%d = %d, records it under "relations found not to hold" (registered with cp.held, read by observe), prints "no solution" and gives no answer. The state it holds therefore denotes the empty set. The x bindings x_i = i - 1 are left in place and the %d y relations stay held (verify.py); taken alone, the bindings would denote an invalid outcome, so this class is sensitive to reading the failure record as part of the report (see notes).' % (n, n, n - 1, n - 1))
            obs.append('contradiction detected at stage 3, in %s steps after its relation arrived (one evaluation of =); the y chain: no binding, its %d relations still held, never examined; stage 2\'s reported x values are withdrawn only by the printed "no solution", not by unbinding' % (steps['main'], n - 1))
        elif sub == 'P16d2' and k == 2:
            e.update(semantic='complete', representation='residual', simplification='inconsistency undetected', identical_to_posed=True,
                     residual_size='%d relations held (both chains and x_%d = x_1); input the same %d' % (2 * (n - 1) + 1, n, 2 * (n - 1) + 1),
                     residual_equivalence='Held exactly the posed relations (verify.py). The x chain gives x_%d = x_1 + %d, with x_%d = x_1 that is %d = 0: no integer solution, so the residual denotes the empty set, which is the valid outcome, but the program does not report it (as P07f: complete / residual / inconsistency undetected).' % (n, n - 1, n, n - 1))
            obs.append('stages.json numbers the problem file\'s stage 3 as stage 2 (QUESTIONS Q15). Contradiction not detected: no evaluator combines relations; x_n = x_1 waits with the rest')
    e['execution_state'] = joint
    if any(c['steps']['budget_exhausted'] for c in comps) or at['safety_limit']['hit']:
        raise SystemExit('budget/timeout found: ' + path)
    obs.insert(0, unk)
    obs.append('alternatives held: 0 (none registered)')
    obs.append('suspended at the boundary: %s (%s)' % (susp, ', '.join('%s: %s' % kv for kv in main['suspended']['items'].items()) or 'none'))
    obs.append('answers collected: %d; steps this stage: %s' % (nans, steps))
    if ops:
        obs.append('problem operations this stage (cost record): %s' % ops)
    if sub in ('P16c', 'P16d') and k == 2 and ops:
        obs.append('examinations of the y chain at stage 2: 0 (succ = %d = the x chain\'s %d relations, each decided once; the y relations are indexed only under y unknowns, and all remain held)' % (ops['main'].get('succ', 0), n - 1))
    if sub == 'P16c' and k == 3 and ops:
        obs.append('examinations of the x chain at stage 3: 0 (succ = %d = the y chain\'s relations; no x relation was still held)' % ops['main'].get('succ', 0))
    obs.append('no conclusion withdrawn' if not (sub == 'P16d' and k == 3) else 'conclusion withdrawn: stage 2\'s x values (by the "no solution" report)')
    obs.append('manual actions: none')
    e['observations'] = '; '.join(obs)
    e['rule'] = 'SPECIFICATION.md Outcomes 1-3; problems/16-shared-information.md valid outcomes' + (
        '; P07f (inconsistency undetected)' if sub == 'P16d2' and k == 2 else '')
    return e


outcomes = []
for cfg in ['core', 'extended', 'stdlib-concurrency']:
    for p in sorted(glob.glob(ROOT + 'results/python/%s/P16/raw/*.behaviour.*.json' % cfg)):
        rec = json.load(open(p))
        assert not rec['harness_faults'] and not p.endswith('INVALID.json')
        cr = cost_record(cfg, rec['run']['instance'])
        for st in rec['stages']:
            outcomes.append(entry(cfg, rec, os.path.relpath(p, ROOT), st, cr))

expr = []
for cfg in ['core', 'stdlib-concurrency', 'extended']:
    for sub in ['P16a', 'P16b', 'P16c', 'P16d', 'P16d2']:
        if cfg == 'extended':
            reason = ('succ, = and + are transcribed as evaluators (P), but a relation between unknowns cannot be stated in Python without code that holds it: '
                      'the listed suspension queue holds the goals, and the program adds R (the evaluators\' tests of which places are known and their verdict to wait) '
                      'and its own Relation wrapper (S). Meaning kept on every input.')
        else:
            reason = ('succ, = and + are transcribed as evaluators (P); the relations must be held until values arrive, which needs code the problem does not give '
                      '(R by rule 19 if written for succ alone, which core allows). The program of record instead supplies a general propagator (S), so by rule 19 its '
                      'results stand for core plus that mechanism (see notes). Meaning kept on every input.')
        if sub == 'P16b':
            reason += (' The four contributors are separate computations sharing the store' +
                       (' (run one after another).' if cfg != 'stdlib-concurrency' else ' (threads, side by side, one lock: C).'))
        if sub == 'P16d2':
            reason += ' The contradiction itself is not detected (no relations are combined), which is an outcome (inconsistency undetected), not a change of meaning.'
        expr.append(dict(configuration=cfg, subproblem=sub, direction=None,
                         expressibility='expressible with reformulation', reason=reason))

s_mech = []
for cfg, texts in [('core', ['P16a', 'P16b', 'P16c', 'P16d', 'P16d2']),
                   ('stdlib-concurrency', ['P16a', 'P16b', 'P16c', 'P16d', 'P16d2']),
                   ('extended', ['P16a', 'P16b', 'P16c', 'P16d', 'P16d2'])]:
    for t in texts:
        key = '%s/%s.py' % (cfg, t)
        if key not in tokens:
            key = 'core/%s.py' % t
        sp = tokens[key]
        S = sum(s['to'] - s['from'] + 1 for s in sp if s['class'] == 'S')
        imp = sum(s['to'] - s['from'] + 1 for s in sp if s['class'] == 'S' and 'listed S mechanism' in s['construct'])
        if cfg == 'extended':
            s_mech.append(dict(configuration=cfg, program=t + '.py', mechanism='suspension queue (S/suspend.py: Var, deref, Queue.wait, bind, run, held)',
                               listed_at_phase_4=True, tokens=imp,
                               note='in-program tokens: the import line; the mechanism itself is 537 tokens, counted once for the configuration'))
            s_mech.append(dict(configuration=cfg, program=t + '.py', mechanism='Relation: goal wrapper turning an evaluator into a queue goal (deref places, evaluate, wait / record failure / bind), with its failed list',
                               listed_at_phase_4=False, tokens=S - imp,
                               note='program-supplied; the same class appears in extended P02, P06, P07, P09e (reused across problems: rule 19)'))
        else:
            s_mech.append(dict(configuration=cfg, program=t + '.py', mechanism='propagation by need: store of bindings, held relations indexed under their unknowns, list of newly valued unknowns (place, examine, propagate, post)',
                               listed_at_phase_4=False, tokens=S,
                               note='program-supplied, general over relations (dispatch through an evaluator table); counted once per configuration by rule 12' + ('; text shared with core' if cfg == 'stdlib-concurrency' and t != 'P16b' else '')))

out = dict(tokens=tokens, outcomes=outcomes, mode_differences=[], expressibility=expr, late_definition=[], s_mechanisms=s_mech)
json.dump(out, open(OUT + 'python.json', 'w'), indent=1)
print(len(outcomes), 'outcome entries')
