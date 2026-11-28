# Builds python.json: token classes (from classify_tokens.py) and the outcome classes of every
# P13 and P14 record of python, configurations core, stdlib-concurrency and extended.
# Reads the records with the standard json module only; runs no program of the study.
import json, glob, os, re, sys, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from summarize import load, seq, expected
from classify_tokens import TEXTS, classify, K

R = '~/cp-roles/classifier-1D-A/'
CFGS = ['core', 'stdlib-concurrency', 'extended']

# ---------------------------------------------------------------- status of P13 runs
status = {}
for row in csv.reader(open(R + 'results/P13-STATUS.tsv', encoding='utf-8'), delimiter='\t'):
    if row[0] == 'python':
        status[(row[1], row[2], row[4])] = row[5]

def errinfo(e):
    lines = e.strip().splitlines()
    fns = re.findall(r'line (\d+), in (\w+)', e)
    return lines[-1], fns[-1] if fns else None

# ---------------------------------------------------------------- P13
def p13_entry(path, d, at, c):
    run = d['run']; sub = run['subproblem']; n = run['parameters']['n']; cfg = run['configuration']
    ex = expected(sub, n)[0]
    ans = [a['verbatim'] for q in c['queries'] for a in q['answers']]
    st = c['execution_state']['states']
    steps = c['steps']['stage']
    alts = c['alternatives']; sus = c['suspended']
    b = at['observe'].get('bindings') or {}
    common = ('No manual action; no conclusion withdrawn (one stage). Steps %s (budget 10^8); CPU %s s, max RSS %s KiB '
              '(behaviour run, growth only).' % (steps, at.get('cpu_time_s'), at.get('max_rss_kb')))
    if cfg == 'extended' and sub in ('P13a', 'P13b', 'P13c', 'P13d'):
        held = ('Alternatives: the search stack (cp.pending "choice points of the search"), kept for backtracking, '
                '%s entries at the boundary; no suspended work registered (0).' % alts['at_boundary'])
        rep = 'Unknowns are S Vars (s, %s) bound by unification; sequences as cons cells.' % ('k' if sub == 'P13b' else ('r' if sub != 'P13a' else '-'))
    elif sub in ('P13e', 'P13f'):
        held = 'No alternatives (none registered, 0); no suspended work (0). Native algorithm: list(range(1, n+1)) held in xs, then %s.' % (
            'the built-in sum()' if sub == 'P13e' else 'the slice xs[::-1] (a reversed copy)')
        rep = 'No unknown left; the sequence is a Python list held until the answer is given.'
    else:
        held = 'No alternatives (none registered, 0); no suspended work (0).'
        rep = 'Unknowns held as values in the dict registered with cp.bindings; sequences as cons cells (h, t), <> as ().'
    e = dict(stage=1, reached=True)
    if 'finished' in st and ans and all(a == ex for a in ans):
        e.update(semantic='complete', representation='explicit', simplification=None, identical_to_posed=None,
                 residual_size=None, execution_state=['finished'],
                 residual_equivalence='Explicit: the one answer equals the valid outcome string exactly (%d answer(s); checked by summarize.py/compare.py: s = <1..n>%s).' % (
                     len(ans), {'P13a': '', 'P13b': ', k = n(n+1)/2', 'P13c': ', r = <n..1>', 'P13d': ', r = <n..1>', 'P13e': ' not asked; k = n(n+1)/2', 'P13f': ' not asked; r = <n..1>'}[sub]),
                 observations=' '.join([rep, held, 'Answer reported through cp.answer, observe() bindings agree.', common]),
                 rule='SPECIFICATION Outcomes 1-3; METRICS Answer completeness (1 of 1 valid answers, 0 invalid)')
    elif 'error' in st:
        last, fn = errinfo(c['execution_state']['error_verbatim'])
        e.update(semantic='none reported', representation=None, simplification=None, identical_to_posed=None,
                 residual_size=None, execution_state=['error'],
                 residual_equivalence=None,
                 observations=('Error verbatim (last line): "%s", raised in %s (line %s) at about 1000 levels of range_ '
                               'recursion: CPython default recursion limit, not raised (harnesses/python/QUESTIONS.md Q1; '
                               'problems/13 Representation: "where it is not raised, the error is the result"). The stage was '
                               'reached and executed; it failed of its own, not "not reached". observe(): bindings {} (nothing '
                               'bound before the error); no answer; nothing printed. %s %s %s') % (last, fn[1] if fn else '?', fn[0] if fn else '?', rep, held, common),
                 rule='SPECIFICATION Outcomes 1 (none reported), 3 (error, recorded verbatim); AMENDMENTS 3.2 (failed, not not-reached)')
    elif 'budget' in st:
        r_or_k = 'k' if sub == 'P13b' else 'r'
        sval = b.get('s'); other = b.get(r_or_k)
        s_ok = sval == seq(1, n)
        if other is not None and other not in ('r', 'k'):
            items = other.strip('⟨⟩').split(',')
            e.update(semantic='unsound', representation='explicit', simplification=None, identical_to_posed=None,
                     residual_size=None, execution_state=['budget'],
                     residual_equivalence=('Not equivalent: observe() read s = <1..%d> (valid) and r = <%s..1> (%d elements), '
                                           'but the valid r is <%d..1>. The r binding is transient: the budget paused the thread inside '
                                           'unify() while it tried racc case 2 (racc(<>, b, b)) on a nonempty a: the pair (c, b) was '
                                           'unified first, binding r to the accumulator c, before the pair (a, <>) failed and undid it. '
                                           'Checked by check_budget_bindings.py.') % (n, items[0], len(items), n),
                     observations=('%s Bindings read at the moment the budget ran out are reported (SPECIFICATION, Outcomes, '
                                   '"reported"), so the transient binding is the report. No answer through cp.answer. %s Budget '
                                   'reached at exactly 10^8 instructions (the thread paused; continuing after budget is possible). %s') % (rep, held.replace('at the boundary', 'at the budget'), common),
                     rule='SPECIFICATION Outcomes 1 (unsound), 3 (budget), "reported" paragraph')
        else:
            pend = alts['at_budget']
            e.update(semantic='undetermined', representation='residual', simplification='reducible', identical_to_posed=False,
                     residual_size=('s bound to <1..%d> (%s), %s unbound; the undecided goals (%s) lie in the search stack, %s '
                                    'choice points, which observe() renders only as opaque iterator objects, so the residual '
                                    'conditions cannot be read or sized. Input: the query of 2 relations, range(1, %d, s) and %s.') % (
                         n, 'equal to the valid s' if s_ok else 'NOT the valid s', r_or_k,
                         'sum(s, k) and its arithmetic goals' if sub == 'P13b' else 'rev(s, r) and its conc goals',
                         pend, n, 'sum(s, k)' if sub == 'P13b' else 'rev(s, r)'),
                     execution_state=['budget'],
                     residual_equivalence=('Cannot be established from the report: s is the valid value (checked by '
                                           'check_budget_bindings.py), %s is free in the bindings, and the relations still to decide '
                                           'are held only inside the opaque pending entries. Read from the program, those goals with '
                                           's would be equivalent to the valid outcome, but they are not reported in a readable form.') % r_or_k,
                     observations=('%s %s No answer through cp.answer. Budget reached at exactly 10^8 instructions (thread '
                                   'paused). %s') % (rep, held.replace('at the boundary', 'at the budget'), common),
                     rule='SPECIFICATION Outcomes 1 (undetermined), 2 (residual; "reported"), 3 (budget)')
    else:
        raise ValueError(path)
    return e

# ---------------------------------------------------------------- P14
VALID14 = {1: {}, 2: {}, 3: {'r1': 2}, 4: {'r1': 2}, 5: {'r1': 2, 'r2': 3}, 6: {'r1': 2, 'r2': 3}, 7: {'r1': 2, 'r2': 3, 'r3': 4}}

def parse_ans(a):
    out = {}
    for part in a.split(','):
        k, v = part.split('=')
        out[k.strip()] = int(v.strip())
    return out

def p14_entry(path, d, stg, at, c):
    run = d['run']; sub = run['subproblem']; cfg = run['configuration']; k = stg['stage']
    valid = {'r1': 2, 'r2': 3} if sub == 'P14b' else VALID14[k]
    ans = [a['verbatim'] for q in c['queries'] for a in q['answers']]
    got = parse_ans(ans[-1]) if ans else {}
    st = c['execution_state']['states']
    obs_raw = at['observe']['raw'].strip().replace('\n', ' | ')
    if cfg == 'core':
        how = ('The count is held as a value replaced (the dict entry state["count"], registered with cp.held), in the running '
               'program between stages; nothing is held as waiting work (0 suspended, 0 alternatives).')
    elif cfg == 'extended':
        how = ('The count is held as the argument of a suspended goal run(<> ++ m, c) of S\'s queue, waiting on the stream\'s '
               'unbound tail (the stream reading); %s goal(s) in q.held at the boundary, 0 alternatives. The r unknowns are S Vars.' % c['suspended']['at_boundary'])
    else:
        how = ('The count is held as the state of the counter process, a daemon thread blocked on its inbox (queue.Queue.get) '
               'between messages; %s registered thread(s) waiting at the boundary, 0 alternatives.' % c['suspended']['at_boundary'])
    if sub == 'P14b':
        how += ' One stage: the five messages are received in their order and the process then %s.' % (
            'ends at the end of the sequence (case 1)' if cfg != 'core' else 'returns from the loop over the sequence (case 1)')
    posed = ('Received into the running process (incremental, same process, no reposing: restart cost null).'
             if at['posed']['how'] in ('incremental', 'fresh') else 'Posed by reposing.')
    r1 = ''
    if k == 3 and sub != 'P14b':
        r1 = ' r1 is reported at stage 3, before later messages arrive.'
    open_ = ''
    if sub == 'P14c' and k == 7:
        open_ = (' P14c: %s' % ('finished in the harness\'s terms (no registered waiting work), but not restarted: the same process '
                               'waits in cp.stage() for further messages, holding the count.' if cfg == 'core' else
                               'suspended, waiting for further messages; the stream stays open.'))
    if got == valid and not at['observe']['raw'].count('no solution'):
        sem = 'complete'
    else:
        sem = 'unsound'
    rep = 'explicit'
    eq = ('Explicit: the last answer %s equals the valid outcome %s.' % (ans[-1], valid) if ans else
          'No unknowns at this stage; the program reports no answer and registers no failure (the failed list is empty), which is the valid outcome "no unknowns".')
    if cfg == 'extended' and 'suspended' in st:
        eq += ' The held goal run(<> ++ m, c) is the other form (residual over the stream\'s future messages), recorded as an observation (SPECIFICATION Outcomes 2, two forms).'
    e = dict(stage=k, reached=True, semantic=sem, representation=rep, simplification=None, identical_to_posed=None,
             residual_size=None, execution_state=list(st), residual_equivalence=eq,
             observations=' '.join([how, posed + r1 + open_, 'No conclusion withdrawn; no manual action. Steps %s (restated %s). observe(): %s' % (
                 c['steps']['stage'], c['steps']['restated'], obs_raw[:400])]),
             rule='SPECIFICATION Outcomes 1-3; problems/14 valid outcomes for stage %d' % k)
    if not ans:
        e['rule'] += '; a stage with no unknowns and no failure classed complete / explicit (the empty solution)'
    return e

# ---------------------------------------------------------------- outcomes and mode differences
outcomes = []; mode_diffs = []
def classify_record(path):
    d = load(path); run = d['run']; ents = []
    for stg in d['stages']:
        for at in stg['attempts']:
            for c in at['computations']:
                if run['problem'] == 'P13':
                    e = p13_entry(path, d, at, c)
                else:
                    e = p14_entry(path, d, stg, at, c)
                e['attempt'] = at['attempt']
                ents.append(e)
    return d, ents

def base(run, path):
    prog = os.path.basename(run['program']['path'])
    return dict(configuration=run['configuration'], instance=run['instance'], program=prog,
                record=os.path.relpath(path, R))

INVALID_NOTE = None
for cfg in CFGS:
    for prob in ['P13', 'P14']:
        files = sorted(glob.glob(R + 'results/python/%s/%s/raw/*.json*' % (cfg, prob)))
        beh = {}
        for p in files:
            if '.behaviour.' not in p:
                continue
            d, ents = classify_record(p); run = d['run']
            beh[run['instance']] = ents
            stt = status.get((cfg, run['instance'], 'behaviour')) if prob == 'P13' else None
            for e in ents:
                o = base(run, p); o.update({k: v for k, v in e.items() if k != 'attempt'})
                if stt == 'executed outside protocol':
                    o['outside_protocol'] = True
                    o['observations'] += ' Executed outside protocol (results/P13-STATUS.tsv: a smaller n of this configuration, task, program and mode was stopped by a limit).'
                if p.endswith('.INVALID.json'):
                    o['harness_fault'] = True
                outcomes.append(o)
        for p in files:
            if '.behaviour.' in p:
                continue
            d, ents = classify_record(p) if not p.endswith('.INVALID.json') else (load(p), None)
            run = d['run']
            stt = status.get((cfg, run['instance'], run['mode'])) if prob == 'P13' else None
            if p.endswith('.INVALID.json'):
                at = d['stages'][0]['attempts'][0]; c = at['computations'][0]
                this = dict(reached=True, semantic='none reported', representation=None, simplification=None,
                            identical_to_posed=None, residual_size=None, execution_state=['budget'],
                            residual_equivalence=None,
                            observations=('The computation reached its budget (steps 10^8, budget_exhausted true, state budget, '
                                          'basis "paused ... at exactly its budget"); then the fixed 600 s safety limit ran out '
                                          'before observe() and the storage measurement had been recorded (tracemalloc slows the run), the process was killed '
                                          '(SIGKILL), and observe() recorded nothing (raw "", bindings null; alternatives and '
                                          'suspended null, read as unavailable, AMENDMENTS 3.1). The budget ran out before the '
                                          'safety limit, so the state is budget, not timeout; the 600 s stop is a limit of the '
                                          'measurement (PROTOCOL, Modes: instrumented run). validate.py rejected the record: '
                                          '"safety limit hit, but no computation has state timeout".'),
                            rule='SPECIFICATION Outcomes 1, 3; PROTOCOL Modes of running; AMENDMENTS 3.1; brief: harness faults',
                            harness_fault=True)
                b = beh[run['instance']][0]
                diff = {k: (b[k], this[k]) for k in ('semantic', 'representation', 'residual_equivalence') if b[k] != this[k]}
                m = base(run, p); m.update(mode=run['mode'], stage=1,
                         behaviour={k: b[k] for k in ('semantic', 'representation', 'execution_state')},
                         this_mode=this, harness_fault=True,
                         note=('Differs from the behaviour run on the semantic axis only: behaviour (and cost) read the '
                               'transient bindings at the budget (unsound), this storage run read nothing (none reported). '
                               'Execution state agrees (budget). A fault of the harness\'s accounting of the safety limit, '
                               'not of the program; the semantic disagreement is an instrumentation fault (PROTOCOL, Modes).'))
                if stt == 'executed outside protocol':
                    m['outside_protocol'] = True
                mode_diffs.append(m)
                continue
            bents = beh[run['instance']]
            for b, e in zip(bents, ents):
                keys = ('semantic', 'representation', 'simplification', 'identical_to_posed', 'execution_state')
                dif = [k for k in keys if b[k] != e[k]]
                if dif:
                    m = base(run, p); m.update(mode=run['mode'], stage=e['stage'],
                             behaviour={k: b[k] for k in keys}, this_mode={k: e[k] for k in keys},
                             note='differs on ' + ', '.join(dif))
                    if stt == 'executed outside protocol':
                        m['outside_protocol'] = True
                    mode_diffs.append(m)

# ---------------------------------------------------------------- tokens
tokens = {}
spans_by_text = {}
for t in TEXTS:
    spans, n = classify(t)
    spans_by_text[t] = spans
    tokens[t + '.py'] = [{k: s[k] for k in ('from', 'to', 'class', 'construct', 'rule')} for s in spans]

# ---------------------------------------------------------------- expressibility
EXPR = []
for cfg in CFGS:
    for sub in ['P13a', 'P13b', 'P13c', 'P13d']:
        reason = {
            'core': 'range, sum, rev, conc, revacc and racc are transcribed forwards, one function per relation, by their cases in order, '
                    'in the one direction the query uses (METRICS rule 3); cons cells give a constant-time tail (problems/13 Representation). '
                    'No R tokens. The RecursionError from n = 10^3 is an outcome (CPython default limit), not a reformulation.',
            'extended': 'Each relation is transcribed as a generator of its cases (head unification, body goals in order) and solved by '
                        'S\'s backtracking search with the program\'s own unify and resolution (S); no R tokens. The core transcription '
                        'would also run here, so the definitions can be transcribed.'}
        reason['stdlib-concurrency'] = reason['core'] + ' (Same text as core.)'
        EXPR.append(dict(configuration=cfg, subproblem=sub, direction=None, expressibility='expressible', reason=reason[cfg]))
    for sub in ['P13e', 'P13f']:
        EXPR.append(dict(configuration=cfg, subproblem=sub, direction=None, expressibility='expressible',
                         reason='Native task: list(range(1, n+1)) built and held, then %s; a native algorithm is not reformulation '
                                '(METRICS rule 18), built-ins listed (rule 9).' % ('sum()' if sub == 'P13e' else 'the slice [::-1]')))
    for sub in ['P14a', 'P14b', 'P14c']:
        reason = {
            'core': 'The counter is implemented as a process holding its count (a dict entry replaced), one application of run\'s case per '
                    'message; the problem says this is a transcription (problems/14 Vocabulary). The 21 R tokens (a test of whether r '
                    'is already known, and an explicit "no case holds" branch) are defensive extras not needed for the problem\'s inputs, '
                    'not forced by the language.',
            'stdlib-concurrency': 'The counter is a thread holding its count, receiving messages from a queue in their order; the process '
                                  'reading is a transcription (problems/14). Threading/queue calls are C (and external mechanisms). The same '
                                  '21 R tokens as core are defensive extras.',
            'extended': 'run is transcribed by its three cases over a stream whose tail stays unbound, as a goal of S\'s suspension queue '
                        '(the stream reading the problem allows). The R tokens are the holding (rule 19: the wait test, the Run wrapper, '
                        'the stream\'s open-end pointer) and one "no case" branch, written because Python has no native suspension; with S '
                        'they are small and the definitions themselves are transcribed, so expressible.'}[cfg]
        EXPR.append(dict(configuration=cfg, subproblem=sub, direction=None, expressibility='expressible', reason=reason))

# ---------------------------------------------------------------- S mechanisms
SM = []
def stoks(t, key):
    return sum(s['to'] - s['from'] + 1 for s in spans_by_text[t] if s['_key'] == key)
for cfg in CFGS:
    for name in ['P13a', 'P13b', 'P13c', 'P13d', 'P13e', 'P13f', 'P14a', 'P14b', 'P14c']:
        t = cfg + '/' + name
        if t not in spans_by_text:     # a shared text, classed under its first path (core)
            t = 'core/' + name
        prog = name + '.py'
        found = False
        for key, mech, listed in [('S_import_search', 'backtracking search (S/search.py): search, undo (import only; its 176 tokens are counted once for extended in S-mechanisms.md)', True),
                                  ('S_import_suspend', 'suspension queue (S/suspend.py): Var, Queue, deref%s (import only; its 537 tokens are counted once for extended)' % (', Queue.wait, bind, run, held' if name.startswith('P14') else ', Queue.bind with the trail'), True),
                                  ('S_unify', 'unify: a unifier over terms with its binder Queue and trail (the program\'s own, general over relations)', False),
                                  ('S_resol', 'resolution: children and done, reduction of a goal list by a relation\'s cases (the program\'s own, general over relations)', False)]:
            n = stoks(t, key)
            if n:
                found = True
                SM.append(dict(configuration=cfg, program=prog, mechanism=mech, listed_at_phase_4=listed, tokens=n))
        if not found:
            SM.append(dict(configuration=cfg, program=prog, mechanism='none', listed_at_phase_4=None, tokens=0))

out = dict(tokens=tokens, outcomes=outcomes, mode_differences=mode_diffs, expressibility=EXPR, late_definition=[], s_mechanisms=SM)
json.dump(out, open(os.path.join(HERE, 'python.json'), 'w'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- report
tot = collections.Counter()
for t, spans in tokens.items():
    for s in spans:
        tot[s['class']] += s['to'] - s['from'] + 1
print('tokens by class (19 texts):', dict(tot), 'total', sum(tot.values()))
print('outcome entries:', len(outcomes), collections.Counter((o['semantic'], tuple(o['execution_state'])) for o in outcomes))
print('mode differences:', len(mode_diffs))
print('s mechanisms:', [(m['configuration'], m['program'], m['mechanism'][:20], m['tokens']) for m in SM if m['tokens']])
