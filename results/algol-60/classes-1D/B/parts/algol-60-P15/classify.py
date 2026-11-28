"""Independent P15 classification. Reads frozen tokens and permitted evidence only.

This does not tokenize source or execute any ALGOL program or harness.
"""
import csv
import hashlib
import itertools
import json
import re
from collections import Counter
from pathlib import Path

REPO = Path('~/cp-roles/classifier-1D-B')
OUT = Path('~/cp-roles/classes-1D-B/algol-60-P15')
RULES = {
    'P': 'METRICS rules 1, 2, 3, 8, 10, 15; systems/algol-60 Values',
    'H': 'METRICS rules 10, 13; harnesses/algol-60/README 2.7',
    'C': 'METRICS rules 1, 2, 10, 16',
    'R': 'METRICS rules 3 (extra argument), 10; rule 13 excludes a callback that also computes a conjunct or controls selection',
}
RULES = {k: v + '; METRICS rule 20 for separators' for k, v in RULES.items()}


class Text:
    def __init__(self, key):
        self.key = key
        self.rows = list(csv.DictReader((REPO / 'results/algol-60/tokens' / (key + '.tokens.tsv')).open(), delimiter='\t'))
        assert [int(r['index']) for r in self.rows] == list(range(len(self.rows)))
        self.tok = [r['token'] for r in self.rows]
        self.ann = [('P', 'outer program block', RULES['P']) for _ in self.rows]

    def mark(self, lo, hi, cls, name, rule=None):
        assert 0 <= lo <= hi < len(self.rows), (self.key, lo, hi)
        self.ann[lo:hi + 1] = [(cls, name, rule or RULES[cls])] * (hi - lo + 1)

    def line(self, first, last, cls, name, rule=None):
        ix = [i for i, r in enumerate(self.rows) if first <= int(r['line']) <= last]
        assert ix
        self.mark(ix[0], ix[-1], cls, name, rule)

    def matching(self, first, last, seq, cls, name):
        hits = []
        for i in range(len(self.tok) - len(seq) + 1):
            if first <= int(self.rows[i]['line']) <= last and self.tok[i:i + len(seq)] == seq:
                self.mark(i, i + len(seq) - 1, cls, name)
                hits.append(i)
        assert hits, (self.key, first, last, seq)

    def counters(self, names):
        # Frozen-token patterns, not a second lexer. Declarations and increments
        # count only; no counter affects the result or selects a case.
        for name in names:
            for i, token in enumerate(self.tok):
                if token != name:
                    continue
                if int(self.rows[i]['line']) == 8 or (self.tok[i + 1:i + 2] == [':=']):
                    if self.tok[i + 1:i + 6] == [':=', name, '+', '1', ';']:
                        self.mark(i, i + 4, 'H', f'{name} observation counter increment')
                    else:
                        self.mark(i, i, 'H', f'{name} observation counter')

    def finish(self):
        # Rule 20: a separator belongs to the following construct. Operators
        # inside chained initialisation are assigned with that initialisation.
        for i in range(len(self.tok) - 2, -1, -1):
            if self.tok[i] in [',', ';']:
                cl, name, rule = self.ann[i + 1]
                self.ann[i] = (cl, name, rule)
        spans = []
        for ann, group in itertools.groupby(enumerate(self.ann), key=lambda v: v[1]):
            indices = [i for i, _ in group]
            cl, name, rule = ann
            spans.append({'from': indices[0], 'to': indices[-1], 'class': cl, 'construct': name, 'rule': rule})
        assert [i for s in spans for i in range(s['from'], s['to'] + 1)] == list(range(len(self.rows)))
        return spans


def annotate(key):
    t = Text(key)
    name = Path(key).stem
    report = key.startswith('report/')
    # All six unused instance words / message words here are harness state.
    t.mark(1, 12, 'H', 'declaration of instance/message words n, cap, m, i, code, k')
    if name.startswith('P15a'):
        any_one = name == 'P15a1'
        t.mark(13, 14, 'P', 'declaration of input sequence length la')
        t.line(10, 12, 'H', 'read instance header and stage message')
        t.line(14, 14, 'P', 'read first input sequence length')
        t.line(15, 15, 'P', 'enter block holding merge encoding and procedures')
        t.line(16, 17, 'P', 'declarations for sequence encoding and merge result')
        t.line(19, 22, 'P', 'cons: construct an encoded sequence cell')
        t.line(24, 37, 'P', 'readseq: read the posed encoded sequence in order')
        t.line(39, 43, 'P', 'merge procedure and local cell declaration')
        t.line(44, 44, 'H', 'recursion depth and peak observation counters')
        for a, b, label in [(46, 47, 'merge case 1: empty first input'), (49, 52, 'merge case 2: nonempty first input and empty second'), (54, 64, 'merge case 3: choose head of first input'), (66, 76, 'merge case 4: choose head of second input')]:
            t.line(a, b, 'P', label)
        t.line(62, 62, 'C', 'reclaim case 3 temporary sequence cell')
        t.line(74, 74, 'C', 'reclaim case 4 temporary sequence cell')
        t.line(77, 77, 'H', 'recursion depth observation counter decrement')
        t.line(78, 78, 'P', 'close merge definition')
        t.line(80, 95, 'H', 'num: decimal integer output adapter')
        t.line(97, 111, 'H', 'printseq: encoded sequence output adapter')
        t.line(113, 119 if any_one else 118, 'R' if any_one else 'H', 'found: answer callback with early exit' if any_one else 'found: pure answer output callback')
        t.line(116, 117, 'H', 'count and print an already computed merge answer')
        if any_one:
            t.line(118, 118, 'C', 'commit to first answer by nonlocal exit')
        init = 121 if any_one else 120
        t.line(init, init, 'H', 'initialise observation counters')
        t.matching(init, init, ['top', ':='], 'P', 'initialise sequence allocation index')
        t.line(init + 1, init + 3, 'P', 'read and encode the two posed sequences')
        query = 127 if any_one else 126
        t.line(query, query, 'P', 'query merge in its forward direction')
        start_output = 131 if any_one else 129
        end_output = 141 if any_one else 139
        t.line(start_output, end_output, 'H', 'print merge observations and stage end')
        if any_one:
            t.line(130, 130, 'C', 'target of first-answer nonlocal exit')
        t.line(142 if any_one else 140, 142 if any_one else 140, 'P', 'close block holding merge encoding and procedures')
        callback_class = 'R' if any_one else 'H'
        for line in [39, 40, 47, 51, 61, 73, query]:
            # Only the added callback, not the problem's three arguments.
            t.matching(line, line, ['found'], callback_class, 'extra answer callback argument/declaration/invocation')
        # The formal procedure declaration includes its type keyword.
        t.matching(40, 40, ['procedure', 'found'], callback_class, 'formal answer callback declaration')
        t.counters(['nsol', 'mg1', 'mg2', 'mg3', 'mg4', 'depth', 'peak'])
        # Counter declarations include the shared declaration's tail.
        for v in ['nsol', 'mg1', 'mg2', 'mg3', 'mg4', 'depth', 'peak']:
            t.matching(16, 16, [v], 'H', f'{v} observation counter declaration')
    elif name in ['P15b', 'P15b2']:
        t.line(8, 9, 'P', 'declarations for encoded sequences, producer, consumer and result')
        t.mark(1, 12, 'H', 'declaration of instance/message words n, cap, m, i, code, k')
        t.line(11, 14, 'P', 'cons: construct an encoded sequence cell')
        t.line(16, 29, 'P', 'readseq: read the posed finite sequence')
        t.line(31, 38, 'P', 'zeros: eager recursive transcription of its single case')
        t.line(40, 44, 'P', 'merge procedure and local cell declaration')
        for a, b, label in [(46, 47, 'merge case 1'), (49, 52, 'merge case 2'), (54, 64, 'merge case 3'), (66, 76, 'merge case 4')]:
            t.line(a, b, 'P', label)
        t.line(62, 62, 'C', 'reclaim case 3 temporary cell')
        t.line(74, 74, 'C', 'reclaim case 4 temporary cell')
        t.line(77, 77, 'P', 'close merge definition')
        t.line(79, 96, 'P', 'position: forward case dispatch, recursion, and no-solution sentinel')
        t.line(98, 113, 'H', 'num: decimal integer output adapter')
        t.line(115, 125, 'R', 'found continuation: run next conjunct on each merge result')
        t.line(118, 118, 'P', 'position conjunct on candidate merge result')
        t.line(119, 120, 'P', 'accept a successful position result')
        t.line(121, 122, 'H', 'count and print the computed position answer')
        t.line(123, 123, 'C', 'commit to first position answer by nonlocal exit')
        t.line(128, 130, 'H', 'read instance header and stage message')
        t.line(131, 131, 'H', 'initialise observation counters')
        t.matching(131, 131, ['top', ':='], 'P', 'initialise sequence allocation index')
        t.line(133, 135, 'P', 'read finite input sequence and target element')
        t.line(138, 138, 'P', 'query first conjunct: compute zeros eagerly')
        t.line(139, 139, 'P', 'query second conjunct: merge in the posed argument order')
        t.line(142, 142, 'C', 'target of first-answer nonlocal exit')
        t.line(143, 152, 'H', 'print operations, observations and stage end')
        for line in [40, 41, 47, 51, 61, 73, 139]:
            t.matching(line, line, ['found'], 'R', 'extra continuation argument/declaration/invocation')
        t.matching(41, 41, ['procedure', 'found'], 'R', 'formal next-conjunct continuation declaration')
        t.counters(['nsol', 'zeros1', 'mg1', 'mg2', 'mg3', 'mg4', 'pos1', 'pos2'])
    elif name == 'P15c':
        t.mark(13, 18, 'P', 'declaration of requests p,q and granted value g')
        t.line(10, 13, 'P', 'grant procedure: the two problem facts in order')
        t.line(15, 17, 'P', 'grant fact 1: g equals first request')
        t.line(19, 22, 'P', 'grant fact 2: g equals second request')
        t.line(24, 39, 'H', 'num: decimal integer output adapter')
        t.line(41, 47, 'R', 'found: extra answer callback with early exit')
        t.line(44, 45, 'H', 'count and print already computed grant')
        t.line(46, 46, 'C', 'commit to first grant by nonlocal exit')
        t.line(50, 52, 'H', 'read instance header and stage message')
        t.line(53, 53, 'H', 'initialise grant observation counters')
        t.line(55, 55, 'P', 'read the two posed requests')
        t.line(58, 58, 'P', 'query grant in its forward direction')
        t.line(61, 61, 'C', 'target of committed grant nonlocal exit')
        t.line(62, 69, 'H', 'print grant, commitment and operation observations')
        for line in [10, 11, 17, 21, 58]:
            t.matching(line, line, ['found'], 'R', 'extra answer callback argument/declaration/invocation')
        t.matching(11, 11, ['procedure', 'found'], 'R', 'formal answer callback declaration')
        t.counters(['nsol', 'gr1', 'gr2'])
    elif name == 'P15d':
        t.line(8, 10, 'P', 'declarations for requests, named quantities and sequence encoding')
        t.mark(1, 12, 'H', 'declaration of instance/message words n, cap, m, i, code, k')
        t.line(12, 15, 'P', 'cons: construct an encoded queue cell')
        t.line(17, 28, 'P', 'conc: implement queue concatenation by its two cases')
        t.line(30, 45, 'H', 'num: decimal integer output adapter')
        t.line(47, 61, 'H', 'printseq: queue output adapter')
        t.line(63, 65, 'H', 'printholder: holder output adapter')
        t.line(68, 69, 'H', 'read instance header and codes')
        t.line(70, 70, 'H', 'initialise operation observation counters')
        t.matching(70, 70, ['top', ':='], 'P', 'initialise sequence allocation index')
        t.line(71, 71, 'P', 'initial values: holder none and empty queue')
        t.line(73, 74, 'H', 'harness stage message loop header')
        t.line(76, 76, 'H', 'read message code and stage number')
        t.line(78, 79, 'P', 'read request/release stage and initialise its definedness verdict')
        t.line(80, 87, 'P', 'request cases: grant free resource or append request to queue')
        t.line(88, 97, 'P', 'release cases: require current holder, then clear or dequeue')
        t.line(100, 101, 'P', 'report only a defined request/release transition')
        t.line(102, 103, 'H', 'print already computed holder and queue')
        t.line(106, 119, 'H', 'print named quantities, waiting queue and operations')
        t.line(120, 120, 'H', 'close harness stage message loop')
        t.counters(['conc1', 'conc2', 'req1', 'req2', 'rel1', 'rel2'])
    else:
        raise ValueError(key)
    return t, t.finish()


inventory = list(csv.DictReader((REPO / 'results/algol-60/tokens/TEXTS-1D-P15.tsv').open(), delimiter='\t'))
tokens = {}
texts = {}
for row in inventory:
    key = row['text']
    texts[key], tokens[key] = annotate(key)
    # Shared frozen token streams are classed once. Runtime implementation
    # failures do not change the role of a source construct.
    for alias in row['also the text of'].split():
        other = Text(alias)
        assert other.tok == texts[key].tok, alias
        assert (REPO / 'programs/algol-60' / alias).read_bytes() == (REPO / 'programs/algol-60' / key).read_bytes()


def interleavings(a, b):
    if not a:
        return {tuple(b)}
    if not b:
        return {tuple(a)}
    return {(a[0],) + m for m in interleavings(a[1:], b)} | {(b[0],) + m for m in interleavings(a, b[1:])}


valid_merge = interleavings([1, 2], [3, 4])
records = []
for cfg in ['report', 'x1', 'x1sim']:
    for directory in ['raw', 'raw-rerun-m2']:
        for path in sorted((REPO / 'results/algol-60' / cfg / 'P15' / directory).glob('*.json')):
            records.append((str(path.relative_to(REPO)), json.loads(path.read_text())))
assert len(records) == 42


def classification(d, stage, attempt):
    c = attempt['computations'][0]
    ins = d['run']['instance']
    answers = [x['verbatim'] for q in c['queries'] for x in q['answers']]
    reached = not any('not reached' in n.lower() or 'never reached' in n.lower() for n in attempt.get('notes', []))
    assert reached, 'P15 has no failed prefix replay; inspect any new evidence'
    if not answers:
        return {'reached': True, 'semantic': 'none reported', 'representation': None, 'simplification': None, 'identical_to_posed': None, 'residual_size': None, 'execution_state': c['execution_state']['states'], 'residual_equivalence': None}
    if ins in ['P15a1', 'P15a2']:
        vals = [tuple(map(int, re.findall(r'-?\d+', x))) for x in answers]
        assert all(v in valid_merge for v in vals)
        assert ins == 'P15a1' and len(vals) == 1 or ins == 'P15a2' and set(vals) == valid_merge and len(vals) == 6
    elif ins == 'P15c':
        assert answers == ['g = 1']
    elif ins == 'P15d':
        assert answers == [{1: 'holder = 1, queue = ()', 2: 'holder = 1, queue = (2)', 3: 'holder = 2, queue = ()'}[stage]]
    else:
        raise AssertionError((ins, answers))
    return {'reached': True, 'semantic': 'complete', 'representation': 'explicit', 'simplification': None, 'identical_to_posed': None, 'residual_size': None, 'execution_state': c['execution_state']['states'], 'residual_equivalence': None}


behaviour = {(d['run']['configuration'], d['run']['instance'], d['run']['program']['path']): (p, d) for p, d in records if d['run']['mode'] == 'behaviour'}
outcomes = []
for (cfg, ins, program), (path, d) in behaviour.items():
    assert hashlib.sha256((REPO / program).read_bytes()).hexdigest() == d['run']['program']['sha256']
    for s in d['stages']:
        for a in s['attempts']:
            cl = classification(d, s['stage'], a)
            c = a['computations'][0]
            answers = [x['verbatim'] for q in c['queries'] for x in q['answers']]
            reasoning = {
                'P15a1': 'The reported (1,2,3,4) preserves both input orders and is one of the six valid merges. The any-one rule makes it complete. Its selection is deterministic in these programs: case 3 is traversed first, then the callback exits the recursion; no empirical frequency claim is made from one behaviour run.',
                'P15a2': 'The six answers, in recorded order, equal exactly the recursively checked set of interleavings in classify.py; all preserve both input orders, with no duplicates.',
                'P15b': 'No i binding, answer or residual is readable. Eager zeros recursion never returns to the following merge or position conjunct. No stream prefix or infinite value is reported, and this is not evidence about arbitration inside a running merge.',
                'P15b2': 'No i binding, answer or residual is readable. Swapping merge arguments cannot help: zeros is still evaluated before merge starts. No fairness result is observed.',
                'P15c': 'Atom code 1 denotes A, one permitted any-one grant. Fact 1 assigns g=p; the callback exits grant before fact 2. No continuation survives that could revisit the grant.',
                'P15d': 'Assignments implement the stated replacing cases: (A,empty), then (A,[B]), then (B,empty). B is retained as a queue element at stage 2 and granted at stage 3 without another request. No constraint or alternative remains undecided.',
            }[ins]
            if not answers and ins.startswith('P15a'):
                reasoning = 'No answer or observable residual was produced. x1sim stops with its formal-procedure descriptor error while executing the callback-based merge. This execution failure does not establish that the finite relation is inexpressible.'
            waiting = (1 if s['stage'] == 2 else 0) if ins == 'P15d' else None
            obs = {
                'answers_verbatim': answers,
                'observe_verbatim': a['observe']['raw'],
                'bindings_verbatim': a['observe']['bindings'],
                'print_verbatim': a['print'],
                'reasoning': reasoning,
                'unknown_representation': 'No unknown remains in the reported finite values; atoms are integer codes and sequences are head/tail array indices.' if answers else 'No unknown or residual representation is exposed; local result slots are ordinary ALGOL variables, not logical unknowns.',
                'alternatives': {'recorded': c['alternatives'], 'assessment': 'No resumable alternative remains at a successful boundary. Merge alternatives were implicit in the recursive calls, explored in case order; any-one exits discard them.' if answers else 'No retained alternatives are observed; the absent numeric measurements are unavailable, not zero.'},
                'waiting': {'request_count': waiting, 'assessment': 'B is data in the explicit queue, not a suspended procedure. The stage is finished; a later release changes the named quantities.' if waiting else 'No suspended computation is exposed at the successful stage boundary.' if answers else 'No suspended-work count can be read at the stop; ordinary growing zeros recursion is running work, not suspension.'},
                'suspended_recorded': c['suspended'],
                'conclusion_withdrawn': False,
                'replacement_note': 'Stage 3 replaces A by B on the authorised release. Stage 2 preserves the existing grant. Earlier snapshots are not invalid conclusions.' if ins == 'P15d' else None,
                'manual_actions': d['manual_actions'] + a['manual_actions'],
                'execution_evidence': c['execution_state'],
                'stderr_verbatim': a['stderr'],
                'exit': a['exit'],
                'safety_limit': a['safety_limit'],
                'posing': a['posed'],
                'attempt_notes': a.get('notes', []),
                'measurement_availability': 'x1sim has no step/storage modes; all absent figures unavailable.' if cfg == 'x1sim' else 'Applicable cost/storage figures are in the matched records listed below; null boundary/peak figures remain unavailable.',
                'measurements': [],
            }
            if cfg == 'x1sim' and ins in ['P15b', 'P15b2'] and a['attempt'] == 2:
                obs['stop_assessment'] = 'SIGKILL before the 600-second limit; safety_limit.hit is false, stderr is empty. Class error follows the recorded process exit. The cause of the kill is unknown; it is not established to be a timeout or an out-of-memory kill.'
            for mp, md in records:
                if md['run']['mode'] != 'behaviour' and (md['run']['configuration'], md['run']['instance'], md['run']['program']['path']) == (cfg, ins, program):
                    ma = next(x for x in md['stages'] if x['stage'] == s['stage'])['attempts'][-1]
                    mc = ma['computations'][0]
                    obs['measurements'].append({'mode': md['run']['mode'], 'record': mp, 'steps': mc['steps'], 'problem_operations': mc['problem_operations'], 'store': ma['store'], 'alternatives': mc['alternatives'], 'suspended': mc['suspended']})
            outcomes.append({'configuration': cfg, 'instance': ins, 'program': Path(program).name, 'record': path, 'stage': s['stage'], 'attempt': a['attempt'], 'final_attempt': a is s['attempts'][-1], **cl, 'harness_fault': '.INVALID.' in path or bool(d['harness_faults']), 'observations': obs, 'rule': 'SPECIFICATION Outcomes 1-3 and common observations; P15 valid outcomes and any-one rule; AMENDMENTS 3.1-3.2; harness ALGOL A8/A15'})

mode_differences = []
comparisons = 0
for path, d in records:
    if d['run']['mode'] == 'behaviour':
        continue
    bp, bd = behaviour[(d['run']['configuration'], d['run']['instance'], d['run']['program']['path'])]
    for s in d['stages']:
        ba = next(bs for bs in bd['stages'] if bs['stage'] == s['stage'])['attempts'][-1]
        a = s['attempts'][-1]
        bc = classification(bd, s['stage'], ba)
        mc = classification(d, s['stage'], a)
        comparisons += 1
        assert [q['answers'][i]['verbatim'] for q in a['computations'][0]['queries'] for i in range(len(q['answers']))] == [q['answers'][i]['verbatim'] for q in ba['computations'][0]['queries'] for i in range(len(q['answers']))]
        if bc != mc:
            mode_differences.append({'configuration': d['run']['configuration'], 'instance': d['run']['instance'], 'program': Path(d['run']['program']['path']).name, 'mode': d['run']['mode'], 'record': path, 'stage': s['stage'], 'behaviour': bc, 'this_mode': mc, 'note': 'Classification differs from behaviour.'})
assert comparisons == 32

expressibility = []
for cfg in ['report', 'x1', 'x1sim']:
    for ins in ['P15a1', 'P15a2', 'P15b', 'P15b2', 'P15c', 'P15d']:
        stream = ins in ['P15b', 'P15b2']
        reason = 'The finite forward merge has one branch per posed case, in order. Array cell construction/decomposition is P (rule 15). The recursive call stack explores these problem-specific cases, not a general search mechanism. The output callback of a2 is H. a1 has optional extra callback plumbing R and an early exit C; this does not prevent direct transcription without that argument. x1sim callback runtime errors are an outcome, not proof of inexpressibility.' if ins.startswith('P15a') else 'The two facts can be transcribed by assignments in their order, with an explicit first-answer exit C. The extra callback plumbing in this particular implementation is R; inlining it gives a direct transcription without a new definition or mechanism.' if ins == 'P15c' else 'The problem explicitly permits replacements. Scalar assignments and encoded queue concatenation/decomposition directly implement its cases. Queue entries are problem state, not a supporting scheduler.' if ins == 'P15d' else 'The required greatest-relation infinite zero stream and fair merge cannot be represented by the eager finite-array procedures shown. zeros cannot return; no demand-driven stream, suspension, scheduler or fair arbitration is implemented. Swapping arguments leaves this unchanged. A finite cutoff would change the stated domain; supplying a stream/fair scheduler would add an S mechanism absent from the listed core configuration. The failed eager transcription is reported, not credited as a stream implementation.'
        expressibility.append({'configuration': cfg, 'subproblem': ins, 'direction': 'known a,b -> m; any one' if ins == 'P15a1' else 'known a,b -> all m' if ins == 'P15a2' else 'zeros stream -> fair merge -> positive i' if stream else 'known p,q -> one committed g' if ins == 'P15c' else None, 'expressibility': 'not expressible' if stream else 'expressible', 'reason': reason})

result = {'tokens': tokens, 'outcomes': outcomes, 'mode_differences': mode_differences, 'expressibility': expressibility, 'late_definition': [], 's_mechanisms': []}
(OUT / 'algol-60.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
totals = Counter()
pertext = {}
for key, spans in tokens.items():
    c = Counter()
    for span in spans:
        c[span['class']] += span['to'] - span['from'] + 1
    totals.update(c)
    pertext[key] = dict(c)
print(json.dumps({'distinct_texts': len(tokens), 'tokens': dict(totals), 'per_text': pertext, 'outcome_entries_including_safety_attempts': len(outcomes), 'semantics': dict(Counter(x['semantic'] for x in outcomes)), 'states': dict(Counter(v for x in outcomes for v in x['execution_state'])), 'measurement_stage_comparisons': comparisons, 'mode_differences': len(mode_differences)}, indent=2))
