"""Independent classifier B for Python P13/P14.

Reads only the brief's permitted evidence. Never imports or executes study code.
Token indices/texts come exclusively from the frozen TSVs; ast is used only to
locate source constructs. This script does not tokenize source.
"""
import ast
import collections
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path

REPO = Path('~/cp-roles/classifier-1D-B')
OUT = Path('~/cp-roles/classes-1D-B/python-P13-P14')
CONFIGS = ['core', 'extended', 'stdlib-concurrency']
LAYOUT = {'<NEWLINE>', '<INDENT>', '<DEDENT>'}
READS = set()


def read(path):
    path = Path(path)
    READS.add(str(path.relative_to(REPO)))
    return path.read_text()


def record(path):
    READS.add(str(path.relative_to(REPO)))
    if path.suffix == '.gz':
        with gzip.open(path, 'rt') as f:
            return json.load(f)
    return json.loads(path.read_text())


manifest = list(csv.reader(read(REPO / 'results/python/tokens/TEXTS-1D-P13-P14.tsv').splitlines(), delimiter='\t'))[1:]
aliases = {row[0]: row[1].split() if len(row) > 1 else [] for row in manifest}


def frozen(path):
    text = read(REPO / 'results/python/tokens' / (path + '.tokens.tsv'))
    return [(int(i), int(line), tok) for i, line, tok in
            list(csv.reader(text.splitlines(), delimiter='\t'))[1:]]


def classify_tokens(path):
    source = read(REPO / 'programs/python' / path)
    lines = source.splitlines()
    tree = ast.parse(source)  # parsing only: never compile/import/exec study code
    rows = frozen(path)
    assert [i for i, _, _ in rows] == list(range(len(rows)))
    positions = {}
    cursors = collections.defaultdict(int)
    for i, line, tok in rows:
        if tok in LAYOUT:
            continue
        col = lines[line-1].find(tok, cursors[line])
        assert col >= 0, (path, i, line, tok)
        # AST column offsets are UTF-8 byte offsets.
        positions[i] = (line, len(lines[line-1][:col].encode()))
        cursors[line] = col + len(tok)
    classes = [None] * len(rows)

    def ids(node):
        start = (node.lineno, node.col_offset)
        end = (node.end_lineno, node.end_col_offset)
        return [i for i, pos in positions.items() if start <= pos < end]

    def put(node, cls, construct, rule):
        for i in ids(node):
            classes[i] = (cls, construct, rule)

    def callname(node):
        if isinstance(node, ast.Call):
            return ast.unparse(node.func)
        return ''

    def stmt_label(node, owner):
        kind = type(node).__name__
        s = ast.get_source_segment(source, node).splitlines()[0].strip()
        return f'{owner}: {kind} {s[:135]}'

    def walk(node, owner='module', inherited='P'):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            name = node.name
            if name in ['show', 'Shown', 'report', '__repr__']:
                put(node, 'H', f'{name}: render already computed values or failures',
                    'METRICS 13 (output adapter); harnesses/python/README §7')
                return
            if name == 'unify':
                put(node, 'S', 'General trailed term unifier supplied by the program',
                    'METRICS 12, 15, 19: reusable unification mechanism, not encoding operations alone')
                return
            if name in ['children', 'done']:
                put(node, 'S', f'General goal-list resolver: {name}',
                    'METRICS 12, 19: reusable resolution of arbitrary callable relations')
                return
            if name in ['counter', 'send'] and path.startswith('stdlib-concurrency'):
                inherited = 'C'
            elif name == '__call__' and owner == 'Run':
                inherited = 'R'
            else:
                inherited = 'P'
            rule = ('METRICS 1, 10: explicit message scheduling and synchronization'
                    if inherited == 'C' else
                    'METRICS 19: relation-specific holding envelope; nested relation evaluation classified separately'
                    if inherited == 'R' else
                    'METRICS 2, 3, 15; P14 permits a process holding its count' if 'P14' in path else
                    'METRICS 2, 3, 8, 15: forward case transcription, constant-time cons decomposition')
            put(node, inherited, f'{name}: definition header and envelope', rule)
            for child in node.body:
                walk(child, name, inherited)
            return

        cls = inherited
        rule = ('METRICS 2, 3, 8, 15; P14 process transcription'
                if 'P14' in path else 'METRICS 2, 3, 8, 15: prescribed forward definitions and query')
        if 'P13e' in path or 'P13f' in path:
            rule = 'METRICS 9, 18: P13 native algorithm permitted; built-in range/list/sum or reversal slice'
        if inherited == 'C':
            rule = 'METRICS 1, 10: explicit message scheduling/synchronization'
        if inherited == 'R':
            rule = 'METRICS 19: relation-specific readiness and holding wrapper'
        label = stmt_label(node, owner)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            cls = 'C'
            rule = 'METRICS 1, 12: enable explicit search/suspension or external concurrency mechanism; implementation counted separately'
        elif isinstance(node, ast.While) and 'cp.stage()' in ast.unparse(node.test):
            cls = 'H'
            rule = 'METRICS 13; harnesses/python/README §7.1: fixed stage-receiving loop'
        elif isinstance(node, ast.If) and ('st.k' in ast.unparse(node.test) or 'st.replay' in ast.unparse(node.test)):
            cls = 'H'
            rule = 'METRICS 13; harnesses/python/README §7.2–3: stage dispatch or replay output suppression'
        elif isinstance(node, ast.For) and callname(node.iter) == 'search':
            cls = 'C'
            rule = 'METRICS C, 10, 12: explicit search/enumeration directive'
        elif isinstance(node, ast.Expr) and callname(node.value).startswith('cp.'):
            cls = 'H'
            rule = 'METRICS 13; harnesses/python/README §7.4: fixed registration/answer call'
        elif isinstance(node, ast.Expr) and callname(node.value) == 'report':
            cls = 'H'
            rule = 'METRICS 13: invoke output adapter on computed values'
        elif path.startswith('stdlib-concurrency/P14') and isinstance(node, ast.Expr) and callname(node.value) == 'send':
            cls = 'C'
            rule = 'METRICS C, 12: invoke the queue send/join synchronization wrapper'
        elif isinstance(node, ast.Assign) and path.startswith('extended/P13') and any(
                isinstance(t, ast.Name) and t.id in ['binder', 'trail', 'stack'] for t in node.targets):
            cls = 'S'
            rule = 'METRICS 12, 19: state owned by the program-supplied general resolver/unifier'
            label = 'General resolver/unifier: initialize ' + ast.unparse(node.targets[0])
        elif isinstance(node, ast.Assign) and path.startswith('extended/P14') and ast.unparse(node.targets[0]) == 'q':
            cls = 'C'
            rule = 'METRICS C, 12: instantiate the phase-4 suspension queue'
        elif path.startswith('stdlib-concurrency/P14') and owner == 'module' and isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) in ['inbox', 'processes', 'process']:
            cls = 'C'
            rule = 'METRICS 1, 12: explicit thread/queue control state; external queue/threading'
        elif path.startswith('stdlib-concurrency/P14') and isinstance(node, ast.Expr) and callname(node.value) in ['processes.append', 'process.start']:
            cls = 'C'
            rule = 'METRICS C, 12: explicit thread creation/retention/start'
        elif owner == 'counter' and isinstance(node, ast.If):
            cls = 'P'
            rule = 'METRICS 2: END tests only the empty-stream case head'
        elif owner == 'counter' and isinstance(node, ast.Return):
            cls = 'P'
            rule = 'METRICS 2, 3: empty stream ends the counter'
        elif owner == 'counter' and isinstance(node, ast.Expr) and callname(node.value) == 'run':
            cls = 'P'
            rule = 'P14 counter process transcription; METRICS 3'
        elif path.startswith('extended/P14') and owner == 'run' and isinstance(node, ast.If) and ast.unparse(node.test) == 'isinstance(t, Var)':
            cls = 'R'
            rule = 'METRICS 19: test whether stream place is known, return its waiting variable'
        elif path.startswith('extended/P14') and owner == '__call__':
            if isinstance(node, ast.Assign):
                cls = 'P'
                rule = 'METRICS 3, 19: evaluate the problem relation, independently of holding'
            elif isinstance(node, ast.If) and ast.unparse(node.test) == 'outcome is False':
                cls = 'P'
                rule = 'METRICS 1, 19: record a relation evaluator failure'
            elif isinstance(node, ast.If):
                cls = 'R'
                rule = 'METRICS 19: readiness verdict tests which place remains unknown'
        put(node, cls, label, rule)

        # Only container headers inherit their class into layout. Their bodies
        # receive an independent classification, as required by rule 10.
        if isinstance(node, (ast.If, ast.While, ast.For)):
            child_default = inherited
            if owner == 'run' and path.startswith('extended/P14') and cls == 'R':
                child_default = 'R'
            elif owner == '__call__' and path.startswith('extended/P14'):
                child_default = cls
            for child in node.body:
                walk(child, owner, child_default)
            for child in node.orelse:
                walk(child, owner, inherited)

    for node in tree.body:
        walk(node)

    # Nested calls to the queue are control; their goal arguments remain P.
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and callname(node) == 'q.wait':
            put(node, 'C', 'Queue.wait: schedule/freeze a goal', 'METRICS C, 10, 12: suspension directive')
            if node.args and isinstance(node.args[0], ast.Call) and callname(node.args[0]) == 'Run':
                put(node.args[0], 'P', 'run goal and its problem arguments', 'P14 process transcription; METRICS 3, 10, 15')
        if isinstance(node, ast.Call) and callname(node) == 'q.run':
            put(node, 'C', 'Queue.run: explicitly drain runnable work', 'METRICS C, 12: scheduling directive')

    # cp input access is H inside an otherwise P/C construct (rule 10).
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and isinstance(node.value.value, ast.Name) and node.value.value.id in ['st', 'cp'] and node.value.attr in ['constants', 'params']:
            ix = ids(node)
            put(node, 'H', 'Read the stage constants/instance parameters through the fixed harness',
                'METRICS 10, 13; harnesses/python/README §7.3')
            if ix and ix[0] > 0 and rows[ix[0]-1][2] == ',':
                classes[ix[0]-1] = classes[ix[0]]  # rule 20

    # Assign significant layout from the construct whose suite it opens/closes.
    stack = []
    last = None
    header = None
    for i, line, tok in rows:
        if tok == '<NEWLINE>':
            assert last is not None
            classes[i] = classes[last]
            header = classes[last]
        elif tok == '<INDENT>':
            assert header is not None
            stack.append(header)
            classes[i] = header
        elif tok == '<DEDENT>':
            assert stack, (path, i)
            classes[i] = stack.pop()
        else:
            assert classes[i] is not None, (path, i, line, tok)
            last = i
    assert not stack
    spans = []
    for i, value in enumerate(classes):
        cls, label, rule = value
        if spans and (spans[-1]['class'], spans[-1]['construct'], spans[-1]['rule']) == value:
            spans[-1]['to'] = i
        else:
            spans.append({'from': i, 'to': i, 'class': cls, 'construct': label, 'rule': rule})
    assert sum(s['to']-s['from']+1 for s in spans) == len(rows)
    for alias in aliases[path]:
        assert read(REPO / 'programs/python' / alias) == source
        assert frozen(alias) == rows
    return spans


tokens = {path: classify_tokens(path) for path in aliases}


def load_records():
    result = []
    for config in CONFIGS:
        for problem in ['P13', 'P14']:
            for directory in ['raw', 'raw-rerun-m2']:
                folder = REPO / 'results/python' / config / problem / directory
                for file in sorted(folder.glob('*.json*')):
                    if file.name.endswith(('.json', '.json.gz')):
                        result.append((file, record(file)))
    return result


records = load_records()
status_rows = [x for x in csv.DictReader(read(REPO / 'results/P13-STATUS.tsv').splitlines(), delimiter='\t') if x['system'] == 'python']
statuses = {(x['configuration'], x['instance'], x['mode']): x for x in status_rows}
for config in CONFIGS:
    for problem in ['P13', 'P14']:
        text = read(REPO / f'results/python/logs/1D-{config}-{problem}.tsv')
        logged = []
        for line in text.splitlines():
            parts = line.split('\t')
            if len(parts) >= 6 and parts[0].startswith('2026-') and parts[5].startswith('exit '):
                logged.append((parts[1], parts[2], parts[3], parts[4]))
        actual = [(d['run']['configuration'], d['run']['instance'], Path(d['run']['program']['path']).name, d['run']['mode'])
                  for _, d in records if d['run']['configuration'] == config and d['run']['problem'] == problem]
        assert collections.Counter(logged) == collections.Counter(actual), (config, problem, 'log/record coverage')


def seqtext(values):
    return '⟨' + ','.join(map(str, values)) + '⟩'


def expected(run, stage):
    sub = run['subproblem']
    if sub.startswith('P13'):
        n = run['parameters']['n']
        s = seqtext(range(1, n+1))
        r = seqtext(range(n, 0, -1))
        k = str(n*(n+1)//2)
        return {'P13a': 's = '+s, 'P13b': 's = '+s+', k = '+k,
                'P13c': 's = '+s+', r = '+r, 'P13d': 's = '+s+', r = '+r,
                'P13e': 'k = '+k, 'P13f': 'r = '+r}[sub]
    last = 5 if sub == 'P14b' else stage
    parts = []
    if last >= 3:
        parts.append('r1 = 2')
    if last >= 5:
        parts.append('r2 = 3')
    if last >= 7:
        parts.append('r3 = 4')
    return ', '.join(parts)


def binding_summary(bindings):
    out = {}
    for key, text in (bindings or {}).items():
        if len(text) < 200:
            out[key] = {'verbatim': text}
        else:
            # Exact long bindings remain in the raw record; keep a checkable
            # fingerprint rather than duplicating many megabytes in JSON.
            nums = re.findall(r'-?\d+', text)
            out[key] = {'characters': len(text), 'sha256': hashlib.sha256(text.encode()).hexdigest(),
                        'first_values': nums[:5], 'last_values': nums[-5:], 'integer_count': len(nums)}
    return out


def classify_stage(file, data, stage):
    run = data['run']
    assert len(stage['attempts']) == 1
    a = stage['attempts'][0]
    assert len(a['computations']) == 1
    co = a['computations'][0]
    ans = [v['verbatim'] for q in co['queries'] for v in q['answers']]
    b = a['observe']['bindings']
    states = co['execution_state']['states'].copy()
    sub = run['subproblem']
    want = expected(run, stage['stage'])
    fault = '.INVALID.' in file.name or bool(data['harness_faults'])
    outside = sub.startswith('P13') and statuses[(run['configuration'],run['instance'],run['mode'])]['status'] == 'executed outside protocol'
    never = any(re.search(r'never (?:posed|reached)|not (?:posed|reached)|nothing was sent', str(note), re.I) for note in a['notes'])
    assert not never  # no such cases in this batch; protects against silently misclassifying replay stops
    entry = {'configuration': run['configuration'], 'instance': run['instance'],
             'program': Path(run['program']['path']).name, 'record': str(file.relative_to(REPO)),
             'stage': stage['stage'], 'reached': True, 'semantic': None,
             'representation': None, 'simplification': None, 'identical_to_posed': None,
             'residual_size': None, 'execution_state': states, 'residual_equivalence': None,
             'observations': {}, 'rule': '', 'harness_fault': fault, 'outside_protocol': outside}
    reasoning = None
    if ans:
        if sub.startswith('P14'):
            parse = lambda t: dict(part.split(' = ', 1) for part in t.split(', '))
            assert len(ans) == 1 and parse(ans[0]) == parse(want), (file, stage['stage'], 'unexpected bindings')
        else:
            assert ans == [want], (file, stage['stage'], 'unexpected answer')
        entry['semantic'] = 'complete'
        entry['representation'] = 'explicit'
        if sub.startswith('P13'):
            reasoning = 'The one answer was compared character for character with the full range 1..n, n(n+1)/2 and/or the full reversed range n..1 required by this query; exactly one valid outcome exists.'
        else:
            reasoning = 'The full cumulative answer equals the required bindings r1=2, r2=3 and, once stage 7 arrives, r3=4; each read was checked at its own arrival stage.'
        entry['residual_equivalence'] = {'equivalent': True, 'reason': reasoning, 'method': 'classify.py expected() and full answer equality'}
        entry['rule'] = 'SPECIFICATION Outcomes 1–2: exactly the valid outcome; use the more explicit valid report, including when search later undoes its bindings.'
    elif sub.startswith('P14'):
        assert stage['stage'] in [1, 2] and b == {}
        entry['semantic'] = 'complete'
        entry['representation'] = 'solved form'
        entry['residual_equivalence'] = {'equivalent': True, 'reason': 'No read unknown has been introduced. The empty substitution is the unique solution on the empty query-variable set. The observed count is 1 or 2 as required. Future messages are not constraints on an already posed read.', 'method': 'hand; P14 valid-outcome table'}
        entry['rule'] = 'P14a/P14c stages 1–2: no unknowns. SPECIFICATION Outcomes 1–2: complete vacuous solved form, separate from waiting for future messages.'
    elif b and any(v != k for k, v in b.items()):
        # SPECIFICATION explicitly makes readable bindings reports at budget.
        # Pending iterator addresses do not expose a residual relation; do not
        # reconstruct unobserved generator locals as a residual for the system.
        assert run['configuration'] == 'extended' and 'budget' in states
        assert b['s'] == seqtext(range(1, run['parameters']['n']+1))
        entry['semantic'] = 'unsound'
        entry['representation'] = 'solved form'
        if sub == 'P13d':
            entry['representation'] = 'explicit'
            r = b['r']
            assert r == seqtext(range(73963, 0, -1))
            reasoning = 'observe() reports s=1..100000 and r=73963..1, a fully concrete binding that differs from the required r=100000..1. No answer was printed. The source permits this tentative binding while testing racc’s empty-input case: its LIFO unifier can bind the result before discovering the input-head mismatch and undoing. The record does not identify the exact interrupted instruction. The specification nevertheless counts the readable binding as reported even at budget.'
        else:
            free = 'k' if sub == 'P13b' else 'r'
            assert b[free] == free
            reasoning = (f'The observable bindings fix s but leave {free} free. Read as a solved form over the whole query, this admits invalid completions (k=0 for P13b; r=empty for P13c), whereas the valid outcome fixes both unknowns. '
                         'No residual conditions are observable: the registered stack renders only iterator/generator addresses and trail marks, not the goals or their arguments. A residual cannot be invented from the posed query. See python.notes.md for this difficult report-boundary judgement.')
        entry['residual_equivalence'] = {'equivalent': False, 'reason': reasoning, 'method': 'hand witness plus full observed sequence checks in classify.py'}
        entry['rule'] = 'SPECIFICATION Outcomes 1 (a readable binding counts as reported, also at budget), Outcomes 2 (only observed held residuals count); classify the reported bindings, not unobserved search-frame contents.'
    else:
        assert not b
        entry['semantic'] = 'none reported'
        entry['representation'] = None
        entry['rule'] = 'SPECIFICATION Outcomes 1: no answer, binding or observable residual. AMENDMENTS 3.1: missing observation/measurement is unavailable.'

    if fault and a['safety_limit']['hit'] and 'budget' in states:
        # Budget is supported by the exact recorded step count. The later
        # timeout kills the observation process, not a still executing task.
        assert co['steps']['stage'] == co['steps']['budget']
        entry['rule'] += ' The INVALID storage record retains the evidenced budget state; its later 600-second stop prevents observe() from returning, a harness/measurement fault, not an inferred second execution state.'

    unknowns = ('Cons cells ()/(h,t); concrete bindings in known, no remaining unknown after a successful query.'
                if run['configuration'] != 'extended' and sub in ['P13a','P13b','P13c','P13d'] else
                'Native Python list; the input list xs is built and retained through the answer; scalar k or reversed list r is in known.'
                if sub in ['P13e','P13f'] else
                'S.suspend.Var with name/ref links; Shown renders dereferenced terms. Search exhaustion undoes successful bindings after printing.'
                if sub.startswith('P13') else
                'Named read unknowns are dictionary entries once introduced; no future read unknown is posed early. The count is a mutable dictionary entry.'
                if run['configuration'] != 'extended' else
                'Read unknowns are S.suspend.Var objects, dereferenced in observe/printing. The stream has cons cells and an unbound Var tail; count is the suspended run goal argument.')
    alt = dict(co['alternatives'])
    alt['interpretation'] = ('chronological backtracking iterators with trail marks; not simultaneous problem-defined answers'
                             if run['configuration'] == 'extended' and sub in ['P13a','P13b','P13c','P13d'] else 'no registered search alternatives')
    waiting = dict(co['suspended'])
    obs = {'answers_verbatim': ans, 'bindings_verbatim': b, 'bindings': binding_summary(b), 'observe_available': b is not None,
           'unknowns_representation': unknowns, 'alternatives': alt, 'suspended_work': waiting,
           'conclusions_withdrawn': [], 'manual_actions': data['manual_actions'] + a['manual_actions'],
           'posing': a['posed'], 'steps': co['steps'], 'problem_operations': co['problem_operations'],
           'store': a['store'], 'cpu_time_s': a['cpu_time_s'], 'max_rss_kb': a['max_rss_kb'],
           'safety_limit': a['safety_limit'], 'error_verbatim': co['execution_state']['error_verbatim'],
           'notes': a['notes'], 'measurement_policy': 'Null and missing figures are unavailable, never zero. Store quantities are not measured in behaviour/cost mode.'}
    if sub.startswith('P14'):
        count = 3 if sub == 'P14b' else [None,1,2,2,3,3,4,4][stage['stage']]
        if run['configuration'] != 'extended':
            assert "'count': " + str(count) in a['observe']['raw']
        elif sub != 'P14b':
            assert re.search(r'run\(⟨⟩ \+\+ m, '+str(count)+r'\)', a['observe']['raw'])
        obs['counter'] = {'count': count, 'received_into_same_computation': True, 'r1_reported_at_stage_3': None if sub == 'P14b' else stage['stage'] >= 3,
                          'state_between_messages': 'count argument of one suspended run(open_tail,count) goal' if run['configuration'] == 'extended' and sub != 'P14b' else
                          'daemon counter thread blocked in inbox.get(); one registered waiting process' if run['configuration'] == 'stdlib-concurrency' and sub != 'P14b' else
                          'mutable count retained in the same interpreter; each stage handler finishes, no replay' if run['configuration'] == 'core' else 'closed finite message sequence processed; no waiting work'}
        expected_susp = 0 if run['configuration'] == 'core' or sub == 'P14b' else 1
        assert co['suspended']['at_boundary'] == expected_susp
        assert co['alternatives']['at_boundary'] == 0
        if run['configuration'] == 'extended' and sub != 'P14b':
            obs['future_continuation'] = {'observed': f'run(open_tail, {count})', 'role': 'one process waiting for a future message, not an undecided relation over the currently posed read answers; valid explicit/empty solved report takes precedence'}
    elif sub in ['P13e','P13f']:
        obs['native_algorithm'] = 'list(range(start,n+1)), retain xs, built-in sum(xs)' if sub == 'P13e' else 'list(range(start,n+1)), retain xs, reverse-copy xs[::-1]'
        obs['builtins_hiding_work'] = ['list', 'range', 'sum' if sub == 'P13e' else 'list slicing with step -1']
    else:
        obs['prescribed_representation'] = 'NIL=(), cons=(head,tail), constant-time decomposition; definitions/cases/conjuncts kept in order'
        if run['configuration'] == 'extended' and ans:
            obs['search_cleanup'] = 'The valid printed answer precedes normal undo of bindings while exhausting search; observe() later displays free names. This is cleanup, not withdrawal of the collected answer.'
    entry['observations'] = obs
    return entry


all_classed = []
for file, data in records:
    for stage in data['stages']:
        all_classed.append((data['run']['mode'], classify_stage(file, data, stage)))

outcomes = [entry for mode, entry in all_classed if mode == 'behaviour']
by_key = {(e['configuration'],e['instance'],e['program'],e['stage']): e for e in outcomes}
axis_keys = ['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','residual_equivalence','harness_fault','outside_protocol']


def axes(e):
    return {k: e[k] for k in axis_keys}


differences = []
comparisons = []
for mode, entry in all_classed:
    if mode == 'behaviour':
        continue
    other = by_key[(entry['configuration'],entry['instance'],entry['program'],entry['stage'])]
    compare_keys = ['reached','semantic','representation','simplification','identical_to_posed','residual_size','execution_state','harness_fault','outside_protocol']
    differs = any(entry[k] != other[k] for k in compare_keys)
    comparisons.append({'configuration': entry['configuration'], 'instance': entry['instance'],
                        'program': entry['program'], 'stage': entry['stage'], 'mode': mode,
                        'record': entry['record'], 'behaviour_record': other['record'], 'classification_differs': differs,
                        'answers_equal': entry['observations']['answers_verbatim'] == other['observations']['answers_verbatim'],
                        'bindings_equal': entry['observations']['bindings'] == other['observations']['bindings'],
                        'outside_protocol': entry['outside_protocol'], 'harness_fault': entry['harness_fault']})
    if differs:
        differences.append({'configuration': entry['configuration'], 'instance': entry['instance'], 'program': entry['program'],
                            'mode': mode, 'record': entry['record'], 'stage': entry['stage'],
                            'harness_fault': entry['harness_fault'], 'outside_protocol': entry['outside_protocol'],
                            'behaviour': {'record': other['record'], **axes(other)},
                            'this_mode': {**axes(entry), 'observations': entry['observations']},
                            'note': 'Storage run reached the instruction budget, then the safety limit killed the process before observation returned. Its report is unavailable, so no answer/binding/residual is reported. The behaviour run exposes an invalid tentative r binding. Missing alternatives, suspension and store figures remain null. The .INVALID name sets harness_fault=true despite an empty harness_faults array.'})


expressibility = []
for config in CONFIGS:
    for sub in ['P13a','P13b','P13c','P13d','P13e','P13f','P14a','P14b','P14c']:
        if sub in ['P13e','P13f']:
            reason = 'P13 explicitly permits the native algorithm: build and retain a Python list from range, then use sum or a reversal slice (METRICS 9,18). No meaning-changing direction or finite-domain restriction.'
            direction = 'forward: build and sum' if sub == 'P13e' else 'forward: build and reverse'
        elif sub.startswith('P13'):
            reason = ('The forward queries are transcribed case for case with constant-time cons decomposition (METRICS 2,3,8,15). RecursionError at n>=1000 is execution failure, not inexpressibility.' if config != 'extended' else
                      'The same forward mathematical cases and conjunct order are encoded as goals. The selected program invokes phase-4 search/Vars plus its own generic unifier/resolver (S); those do not change the definitions. A direct case transcription also exists in the core subset, so this configuration does not require semantic reformulation. Its chosen support mechanisms are charged separately (METRICS 12,15,19).')
            direction = {'P13a':'range: s from m,n','P13b':'range: s from m,n; sum: k from s', 'P13c':'range: s from m,n; rev: r from s; conc: output from its first two sequences', 'P13d':'range: s from m,n; revacc/racc: result from input and accumulator'}[sub]
        else:
            reason = ('P14 explicitly permits a process holding its count as a P transcription. The state dictionary persists across stage callbacks in one interpreter; READ binds/tests the requested count. No generic support or reversed relation is required.' if config == 'core' else
                      'P14 explicitly permits a process holding its count. A queue and a thread implement arrival-order message receipt, with C scheduling and external queue/threading; run dispatches the given INC/READ cases.' if config == 'stdlib-concurrency' else
                      'P14 permits the process interpretation. run follows the three stream cases; a suspended run goal retains the count and waits on the open tail using phase-4 Queue/Var. R readiness envelopes adapt these cases to the queue without changing their relation. A direct counter transcription also exists in this configuration’s core subset, so reformulation is not necessary for expressibility.')
            direction = 'arrival-order messages to read bindings and next count'
        expressibility.append({'configuration':config, 'subproblem':sub, 'direction':direction,
                               'expressibility':'expressible', 'reason':reason})


s_mechanisms = []
for config in CONFIGS:
    for sub in ['P13a','P13b','P13c','P13d','P13e','P13f','P14a','P14b','P14c']:
        program = sub+'.py'
        if config != 'extended' or sub in ['P13e','P13f']:
            s_mechanisms.append({'configuration':config,'program':program,'mechanism':'none', 'listed_at_phase_4':None,'tokens':0,'token_ranges':[]})
            continue
        mechanisms = [('suspension queue and logic variables (Var, Queue, deref)', True, 537, 'harnesses/python/S/suspend.py')]
        if sub.startswith('P13'):
            mechanisms.insert(0, ('backtracking search (search and undo)',True,176,'harnesses/python/S/search.py'))
            spans = tokens['extended/'+program]
            local_ranges = [(s['from'],s['to'],s['construct']) for s in spans if s['class']=='S']
            local_count = sum(b-a+1 for a,b,_ in local_ranges)
            s_mechanisms.append({'configuration':config,'program':program,'mechanism':'Program-supplied trailed term unification and generic goal-list resolution',
                                 'listed_at_phase_4':False,'tokens':local_count,'token_ranges':[{'from':a,'to':b,'construct':t} for a,b,t in local_ranges],
                                 'source':'programs/python/extended/'+program,
                                 'counting':'Same mechanism text copied in P13a–d; count once per extended configuration, not four times. All four frozen texts still receive token classes.'})
        for name, listed, count, source in mechanisms:
            s_mechanisms.append({'configuration':config,'program':program,'mechanism':name,'listed_at_phase_4':listed,'tokens':count,
                                 'token_ranges':None,'source':source,'counting':'Phase-4 frozen size; count once per mechanism per configuration. Calls/imports are C or P, not a second copy of implementation S.'})


result = {'tokens':tokens,'outcomes':outcomes,'mode_differences':differences,
          'expressibility':expressibility,'late_definition':[],'s_mechanisms':s_mechanisms}
(OUT/'python.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(OUT/'mode-comparisons.json').write_text(json.dumps(comparisons,ensure_ascii=False,indent=2)+'\n')
(OUT/'evidence-files-read.txt').write_text('\n'.join(sorted(READS))+'\n')

# Structural and completeness checks independent of the range constructor.
loaded = json.loads((OUT/'python.json').read_text())
assert set(loaded['tokens']) == set(aliases)
totals = collections.Counter()
for name, spans in loaded['tokens'].items():
    rows = frozen(name)
    covered = [0]*len(rows)
    for span in spans:
        assert span['class'] in 'PCRSH'
        assert 0 <= span['from'] <= span['to'] < len(rows)
        for i in range(span['from'],span['to']+1):
            covered[i] += 1
            totals[span['class']] += 1
    assert all(x == 1 for x in covered), name
assert len(outcomes) == sum(len(d['stages']) for _,d in records if d['run']['mode']=='behaviour')
assert len(outcomes) == len(by_key)
assert len(comparisons) == sum(len(d['stages']) for _,d in records if d['run']['mode']!='behaviour')
record_names = {f.name for f,d in records if d['run']['problem']=='P13'}
for row in status_rows:
    if row['status']=='not run (rule)':
        assert not row['records']
    else:
        assert row['records'] in record_names, row
summary = {'texts':len(tokens),'frozen_tokens':sum(totals.values()),'tokens_by_class':dict(totals),
           'records':len(records),'behaviour_records':sum(d['run']['mode']=='behaviour' for _,d in records),
           'behaviour_stages':len(outcomes),'mode_comparisons':len(comparisons),'mode_differences':len(differences),
           'semantics':dict(collections.Counter(e['semantic'] for e in outcomes)),
           'execution':dict(collections.Counter(s for e in outcomes for s in e['execution_state'])),
           'outside_protocol_behaviour_entries':sum(e['outside_protocol'] for e in outcomes),
           'local_s_sizes':{p:sum(s['to']-s['from']+1 for s in spans if s['class']=='S') for p,spans in tokens.items() if p.startswith('extended/P13')}}
(OUT/'validation-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
