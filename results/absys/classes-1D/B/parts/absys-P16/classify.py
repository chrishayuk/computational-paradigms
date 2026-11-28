#!/usr/bin/env python3
"""Independent P16 classification. Reads frozen tokens/source/records; runs no Absys code."""
import collections
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re

SRC = Path('~/cp-roles/classifier-1D-B')
OUT = Path('~/cp-roles/classes-1D-B/absys-P16')
CONFIGS = ['absys', 'absys-depth-first', 'absys-wake-back']
DIRECTIONS = {
    'P16a': ['succ: a known -> b', 'succ: b known -> a', 'succ: both unknown'],
    'P16b': ['succ: a known -> b', 'succ: both unknown', 'total: all five boundaries unknown', 'total: five boundaries known -> total'],
    'P16c': ['succ: a known -> b', 'succ: both unknown'],
    'P16d': ['succ: a known -> b', 'succ: both unknown'],
    'P16d2': ['succ and endpoint equality: both endpoints unknown']
}


def read_json(p):
    with (gzip.open(p, 'rt') if p.suffix == '.gz' else p.open()) as f:
        return json.load(f)


def token_rows(key):
    p = SRC / 'results/absys/tokens' / (key + '.tokens.tsv')
    with p.open() as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    assert [int(r['index']) for r in rows] == list(range(len(rows)))
    return rows


def classify_text(key):
    rows = token_rows(key)
    toks = [r['token'] for r in rows]
    source = SRC / 'programs/absys' / key
    lines = source.read_text().splitlines()
    stage_at = {}
    stage = None
    for ln, line in enumerate(lines, 1):
        m = re.fullmatch(r'% STAGE (\d+)', line)
        if m:
            stage = int(m[1])
        stage_at[ln] = stage
    spans = []

    def add(a, b, name, rule='METRICS rule 1; class P'):
        spans.append({'from': a, 'to': b, 'class': 'P', 'construct': name, 'rule': rule})

    i = 0
    succs = []
    while i < len(rows):
        t = toks[i]
        st = stage_at[int(rows[i]['line'])]
        if t == "succ'":
            assert toks[i:i+13] == ["succ'", '=', 'lambda', 'a', ',', 'b', 'begin', 'b', '=', 'a', '+', '1', 'end']
            add(i, i+6, 'succ definition: lambda head and opening connective', 'METRICS rules 1, 10')
            add(i+7, i+11, 'succ definition body: b = a + 1', 'METRICS rules 1, 8, 10; relational arithmetic')
            add(i+12, i+12, 'succ definition closing connective', 'METRICS rules 1, 10')
            i += 13
        elif t == 'succ':
            assert toks[i+1] == '(' and toks[i+3] == ',' and toks[i+5] == ')'
            a, b = toks[i+2], toks[i+4]
            add(i, i+5, f'stage {st}: succ({a}, {b})')
            succs.append((a, b))
            i += 6
        elif t in ('begin', 'end'):
            add(i, i, f'stage {st}: conjunction {t}', 'METRICS rules 1, 10; problem conjunction')
            i += 1
        else:
            ln = rows[i]['line']
            j = i + 1
            while j < len(rows) and rows[j]['line'] == ln:
                j += 1
            assert toks[i+1] == '='
            if st is None:
                assert j-i == 3 and re.fullmatch(r'-?\d+', toks[i+2])
                name = 'stage constant declaration: ' + ' '.join(toks[i:j])
                rule = 'METRICS rule 1: problem information; harness substitutes only at its stage'
            else:
                name = f'stage {st}: ' + ' '.join(toks[i:j])
                rule = 'METRICS rules 1, 8; SPECIFICATION primitive decomposition of arithmetic' if t == 'total' else 'METRICS rule 1: stage equality'
            add(i, j-1, name, rule)
            i = j
    # Check the actual frozen token arguments and order, without tokenizing the source.
    name = Path(key).name
    n = int(re.search(r'\.n(\d+)', name)[1])
    sub = name.split('.')[0]
    if sub == 'P16a':
        order = name.split('.')[2]
        inds = list(range(1, n))
        if order == 'descending':
            inds.reverse()
        elif order == 'interleaved':
            inds = inds[::2] + inds[1::2]
        expected = [(f'x{k}', f'x{k+1}') for k in inds]
    elif sub == 'P16b':
        expected = [(f'x{k}', f'x{k+1}') for k in range(1, n+1)]
    else:
        expected = [(f'{v}{k}', f'{v}{k+1}') for v in 'xy' for k in range(1, n)]
    assert succs == expected, key
    assert [j for s in spans for j in range(s['from'], s['to']+1)] == list(range(len(rows)))
    return spans, len(rows)


def parse_report(raw):
    """Read only the reported retained state, not earlier stdout snapshots."""
    none = 'No derivation survives: the assertions are unsatisfiable.' in raw
    bindings = {m[1]: int(m[2]) for m in re.finditer(r'^\s+(x\d+|y\d+|total) = (-?\d+)\s*$', raw, re.M)}
    unbound = set(re.findall(r'^\s+([xy]\d+|total)\s+uninstantiated\s*$', raw, re.M))
    suspended = []
    for line in raw.splitlines():
        if 'suspended   ' in line:
            suspended += [item.strip() for item in line.split('suspended   ', 1)[1].split(';  ')]
    arcs, sums, eqs = [], [], []
    for item in suspended:
        formula = item.split('  (waits', 1)[0].strip()
        m = re.fullmatch(r'([xy]\d+) \+ 1 = ([xy]\d+)', formula)
        if m:
            arcs.append((m[1], m[2]))
            continue
        m = re.fullmatch(r'(\w+) \+ (\w+) = (\w+)', formula)
        if m:
            sums.append(tuple(m.groups()))
            continue
        m = re.fullmatch(r'(x\d+) = (x\d+)', formula)
        assert m, ('unrecognized suspended formula', item)
        eqs.append(tuple(m.groups()))
    return {'none': none, 'bindings': bindings, 'unbound': unbound,
            'arcs': arcs, 'sums': sums, 'eqs': eqs}


def expected_state(sub, n, stage):
    arcs, binds, eqs = [], {}, []
    if sub == 'P16a':
        if stage == 1:
            arcs = [(f'x{i}', f'x{i+1}') for i in range(1, n)]
        else:
            binds = {f'x{i}': i-(n+1)//2 for i in range(1, n+1)}
    elif sub == 'P16b':
        if stage <= 2:
            arcs = [(f'x{i}', f'x{i+1}') for i in range(1, n+1)]
        else:
            binds = {f'x{i}': i-1 for i in range(1, n+2)}
            binds['total'] = 10*(n//4)
    else:
        if stage == 1 or sub == 'P16d2':
            arcs = [(f'{v}{i}', f'{v}{i+1}') for v in 'xy' for i in range(1, n)]
        elif stage == 2:
            arcs = [(f'y{i}', f'y{i+1}') for i in range(1, n)]
            binds = {f'x{i}': i-1 for i in range(1, n+1)}
        elif sub == 'P16c':
            binds = {f'{v}{i}': i-1+(5 if v == 'y' else 0) for v in 'xy' for i in range(1, n+1)}
        if sub == 'P16d2' and stage == 2:
            eqs = [(f'x{n}', 'x1')]
    return arcs, binds, eqs


def verify_state(sub, n, stage, raw, comp):
    report = parse_report(raw)
    arcs, binds, eqs = expected_state(sub, n, stage)
    assert report['none'] == (sub == 'P16d' and stage == 3)
    assert report['bindings'] == binds, (sub, n, stage, 'bindings')
    assert collections.Counter(report['arcs']) == collections.Counter(arcs), (sub, n, stage, 'arcs')
    assert report['eqs'] == eqs
    if sub == 'P16b' and stage == 2:
        # Eliminate the three fresh auxiliaries in the printed four binary sums.
        sums = {c: (a, b) for a, b, c in report['sums']}
        assert len(sums) == 4
        def expand(v):
            if v not in sums:
                return [v]
            a, b = sums[v]
            return expand(a) + expand(b)
        assert expand('total') == [f'x{i}' for i in [1, n//4+1, n//2+1, 3*n//4+1, n+1]]
    else:
        assert not report['sums']
    count = len(report['arcs']) + len(report['sums']) + len(report['eqs'])
    assert comp['suspended']['at_boundary'] == count
    assert comp['alternatives']['at_boundary'] == (0 if report['none'] else 1)
    assert comp['execution_state']['states'] == (['suspended'] if count else ['finished'])
    # Verify that unconstrained chain positions are actually printed as unknown.
    if not report['none']:
        names = {f'x{i}' for i in range(1, n+1+(sub == 'P16b'))}
        if sub in ('P16c', 'P16d', 'P16d2'):
            names |= {f'y{i}' for i in range(1, n+1)}
        unknown_names = names - set(binds)
        if eqs:
            # Both endpoints display the one suspended equation; neither has a value.
            unknown_names.remove('x1')
            unknown_names.remove(f'x{n}')
            assert f'x1 = x{n}   (suspended: x{n} = x1)' in raw
            assert f'x{n} = x1   (suspended: x{n} = x1)' in raw
        assert report['unbound'] & names == unknown_names
    return report


def entry_for(record_path, data, st):
    run = data['run']
    sub, n, k = run['subproblem'], run['parameters']['n'], st['stage']
    assert len(st['attempts']) == 1
    att = st['attempts'][0]
    comp = att['computations'][-1]
    assert not att['safety_limit']['hit']
    assert not any(c['steps']['budget_exhausted'] for c in att['computations'])
    report = verify_state(sub, n, k, att['observe']['raw'], comp)
    residual = bool(report['arcs'] or report['sums'] or report['eqs'])
    simp = None
    if residual:
        simp = 'inconsistency undetected' if sub == 'P16d2' and k == 2 else ('reducible' if sub == 'P16b' and k == 2 else 'reduced')
    identical = (k == 1 or sub == 'P16b' and k == 2 or sub == 'P16d2' and k == 2) if residual else None
    if sub == 'P16a':
        inp, inp_occ = n-1+(k>=2), 2*(n-1)+(k>=2)
        reasoning = (f'The {n-1} retained primitive equations x[i]+1=x[i+1] telescope to x[i]=x[1]+i-1, with arbitrary integer x[1].' if k == 1 else f'Every printed x[i] was checked against i-{(n+1)//2}; these are exactly the unique outcomes after x[{(n+1)//2}]=0.')
    elif sub == 'P16b':
        inp, inp_occ = n+(4 if k>=2 else 0)+(k>=3), 2*n+(12 if k>=2 else 0)+(k>=3)
        if k == 1:
            reasoning = f'After C4, all {n} edges of the joint x[1]..x[{n+1}] chain are retained exactly. Telescoping gives x[i]=x[1]+i-1. Earlier contributor snapshots are prefixes, not the end of the joint stage.'
        elif k == 2:
            reasoning = f'All {n} edges remain. Symbolic elimination of the three fresh auxiliaries verifies precisely the sum of x[1], x[{n//4+1}], x[{n//2+1}], x[{3*n//4+1}], x[{n+1}]. It equals 5*x[1]+{10*(n//4)}. A smaller equivalent primitive representation retains the chain and total=5*x[{n//2+1}], reducing four sum relations to one multiplication.'
        else:
            reasoning = f'Every x[i]=i-1 and total={10*(n//4)} checked; these are the unique joint valid outcomes.'
    else:
        inp = 2*(n-1)+(k-1)
        inp_occ = 4*(n-1)+(2 if sub == 'P16d2' and k == 2 else k-1)
        if k == 1:
            reasoning = f'Two disjoint chains, each with all {n-1} primitive successor equations retained. Telescoping leaves exactly independent integer parameters x[1] and y[1].'
        elif sub == 'P16d2':
            reasoning = f'The original two chains plus the suspended equation x[{n}]=x[1] are retained exactly. The x chain implies x[{n}]-x[1]={n-1}, contradicting equality since n>1. Thus the residual denotes the empty set, just as the valid outcomes do; the machine has not detected it.'
        elif k == 2:
            reasoning = f'All x[i]=i-1 checked; all {n-1} y edges remain, with y[1] arbitrary integer. This is exactly the valid mixed explicit/residual outcome.'
        elif sub == 'P16c':
            reasoning = 'All x[i]=i-1 and y[i]=i+4 checked. No undecided relation remains; exactly the unique valid outcome.'
        else:
            reasoning = f'The report explicitly says no derivation survives. Stage 2 determined x[{n}]={n-1}; adding x[{n}]=0 is inconsistent. The empty report is exactly the empty valid set.'
    rel_count = len(report['arcs']) + len(report['sums']) + len(report['eqs'])
    occ_count = 2*len(report['arcs']) + 3*len(report['sums']) + 2*len(report['eqs'])
    summary = ('No derivation survives: the assertions are unsatisfiable.' if report['none'] else
               f'One retained derivation; {len(report["bindings"])} numeric problem-variable bindings; {len(report["arcs"])} successor relations, {len(report["sums"])} binary sum relations, {len(report["eqs"])} suspended equalities.')
    observations = {
        'reported_outcome': summary,
        'semantic_validation': reasoning,
        'verbatim_source': f'{record_path}#/stages/{k-1}/attempts/0/observe/raw',
        'unknowns': 'No surviving unknowns or y-chain state: the entire joint derivation was discarded.' if report['none'] else ('No problem unknown remains unbound.' if not residual else 'Named uninstantiated integer unknowns in native suspended arithmetic; P16d2 also displays its endpoint equality as suspended. No finite domain is imposed.'),
        'alternatives': {'count': comp['alternatives']['at_boundary'], 'unit': 'derivation', 'held_as': comp['alternatives']['held_as'], 'alternatives_pending': False},
        'suspended': {'count': rel_count, 'items': comp['suspended']['items'], 'behaviour_peak': None},
        'conclusion_withdrawn': 'The sole previously consistent joint derivation is rejected by the new contradiction; all its x bindings and uninstantiated y chain disappear. This is monotone constraint rejection, not a retraction of a reported definite value.' if report['none'] else 'None observed. P16d2 retains a derivation but reports no invalid numeric binding.',
        'manual_actions': att['manual_actions'],
        'posing': att['posed'],
        'measurements': 'Behaviour steps, store peaks, relation examination counts, repeated work and problem operations are unavailable. Paired cost/storage figures and their limitations are documented in absys.notes.md; null is not zero.'
    }
    if sub == 'P16b' and k == 1:
        observations['contributors'] = [{'id': c['id'], 'side_by_side': c['side_by_side'], 'shared_prefix_suspended': c['suspended']['at_boundary'], 'state': c['execution_state']['states']} for c in att['computations']]
        observations['contributor_mechanism'] = 'Four sections enter the same session sequentially, cumulatively sharing boundary variables. Operationally one conjunction; no four independent concurrent computations. Counts 1m,2m,3m,4m are snapshots of the same growing store and must not be summed.'
    if sub == 'P16c' and k > 1:
        observations['uninvolved_chain'] = 'State confirms the y chain remains unchanged at stage 2 and resolved x bindings remain unchanged at stage 3. Exact examinations of the uninvolved chain are unavailable; total steps alone do not establish a zero count.'
    if sub == 'P16d2' and k == 2:
        observations['contradiction'] = 'Not detected; both uninstantiated chains survive with the suspended equality. Cost run: 2 steps after the last equality arrives.'
    if report['none']:
        observations['contradiction'] = 'Detected at stage 3 in 1 step in the paired cost record. The y chain has no surviving state.'
    return {
        'configuration': run['configuration'], 'instance': run['instance'],
        'program': Path(run['program']['path']).name, 'record': record_path,
        'stage': k, 'reached': True, 'semantic': 'complete',
        'representation': 'residual' if residual else 'explicit',
        'simplification': simp, 'identical_to_posed': identical,
        'residual_size': {'unit': 'primitive relations left to decide / unknown occurrences',
                          'residual_relations': rel_count, 'residual_unknown_occurrences': occ_count,
                          'input_relations': inp, 'input_unknown_occurrences': inp_occ,
                          'numeric_bindings_beside_residual': len(report['bindings']),
                          'basis': 'Cumulative posed input, with succ expanded to one addition; five-term sum expanded to four binary additions. Numeric bindings are displayed separately and are not undecided relations.'} if residual else None,
        'execution_state': comp['execution_state']['states'],
        'residual_equivalence': 'Equivalent. ' + reasoning if residual else None,
        'observations': observations,
        'rule': 'SPECIFICATION Outcomes 1-3, residual equivalence and simplification; P16 valid outcomes' + ('; P07f empty residual example' if sub == 'P16d2' and k == 2 else ''),
        'harness_fault': '.INVALID.' in record_path or bool(data['harness_faults']),
        'outside_protocol': False
    }


def main():
    result = {'tokens': {}, 'outcomes': [], 'mode_differences': [], 'expressibility': [], 'late_definition': [], 's_mechanisms': []}
    totals = collections.Counter()
    with (SRC / 'results/absys/tokens/TEXTS-1D-P16.tsv').open() as f:
        inventory = list(csv.reader(f, delimiter='\t'))[1:]
    program_keys = []
    for key, aliases in inventory:
        spans, count = classify_text(key)
        result['tokens'][key] = spans
        totals['P'] += count
        origin = (SRC / 'programs/absys' / key).read_bytes()
        for other in [key] + aliases.split():
            assert (SRC / 'programs/absys' / other).read_bytes() == origin
            assert [r['token'] for r in token_rows(other)] == [r['token'] for r in token_rows(key)]
            program_keys.append(other)
            result['s_mechanisms'].append({'configuration': other.split('/')[0], 'program': Path(other).name, 'mechanism': 'none', 'listed_at_phase_4': True, 'tokens': 0, 'token_ranges': []})
    stages_doc = read_json(SRC / 'harnesses/stages.json')
    p16 = next(p for p in stages_doc['problems'] if p['problem'] == 'P16')
    expected_instances = {i['id'] for s in p16['subproblems'] for i in s['instances']}
    all_records = []
    comparisons = []
    store_discrepancies = []
    cost_data = []
    for conf in CONFIGS:
        records = []
        for dirname in ['raw', 'raw-rerun-m2']:
            records += sorted((SRC / 'results/absys' / conf / 'P16' / dirname).glob('*.json*'))
        behaviours = {}
        for path in records:
            data = read_json(path)
            run = data['run']
            assert run['configuration'] == conf and run['problem'] == 'P16'
            assert run['complete'] and not data['harness_faults']
            prog = SRC / run['program']['path']
            assert hashlib.sha256(prog.read_bytes()).hexdigest() == run['program']['sha256']
            assert (conf + '/' + prog.name) in program_keys
            assert not data['manual_actions']
            relpath = str(path.relative_to(SRC))
            entries = [entry_for(relpath, data, s) for s in data['stages']]
            if run['mode'] == 'behaviour':
                result['outcomes'] += entries
                assert run['instance'] not in behaviours
                behaviours[run['instance']] = (entries, data)
            else:
                # Keep only classification differences, as the brief requires.
                comparisons.append((entries, data))
                for s in data['stages']:
                    att = s['attempts'][0]
                    c = att['computations'][-1]
                    q = att['store']['quantities']
                    store_susp = sum(q[t]['boundary'] for t in ['susp_equations', 'susp_applications', 'susp_relations', 'susp_negations'])
                    if store_susp != c['suspended']['at_boundary']:
                        store_discrepancies.append({'record': relpath, 'stage': s['stage'], 'printed_suspended': c['suspended']['at_boundary'], 'store_suspended': store_susp})
                    cost_data.append({'configuration': conf, 'instance': run['instance'], 'mode': run['mode'], 'stage': s['stage'], 'steps': [c['steps']['stage'] for c in att['computations']]})
            all_records.append({'record': relpath, 'configuration': conf, 'instance': run['instance'], 'program': prog.name, 'mode': run['mode'], 'stages': len(entries), 'build': run['system_build']['commit']})
        assert set(behaviours) == expected_instances
        # Cross-check every P16 job in the permitted batch log.
        log = SRC / 'results/absys/logs' / ('1D-' + conf + '-P16.tsv')
        jobs = [line.split('\t') for line in log.read_text().splitlines() if line]
        expected_jobs = collections.Counter((r['instance'], r['program'], r['mode']) for r in all_records if r['configuration'] == conf)
        assert collections.Counter((j[2], j[3], j[4]) for j in jobs) == expected_jobs
        assert all(j[5] == 'exit 0' for j in jobs)
        for sub in p16['subproblems']:
            reason = 'The native lambda succ(a,b) body b=a+1 transcribes the integer relation in either propagation direction and retains it when both arguments are unknown. Stages add exactly the stated equalities and conjunctions; no R or S tokens are needed.'
            if sub['id'] == 'P16b':
                reason += ' The boundary total is the stated relational sum. Four contributions share the single incremental session and are sequential conjunctions, which is P16b\'s fallback in substance; the harness labels them spawn but supplies no independent concurrency.'
            if sub['id'] == 'P16d2':
                reason += ' Failure to detect the empty residual is an execution/simplification limitation; its exact contradictory relation is still expressible.'
            directions = DIRECTIONS[sub['id']]
            for direction in directions:
                result['expressibility'].append({'configuration': conf, 'subproblem': sub['id'], 'direction': direction, 'expressibility': 'expressible', 'reason': reason})
    # Behaviour entries are now available for every measurement record.
    lookup = {(e['configuration'], e['instance'], e['stage']): e for e in result['outcomes']}
    axes = ['reached', 'semantic', 'representation', 'simplification', 'identical_to_posed', 'residual_size', 'execution_state', 'harness_fault', 'outside_protocol']
    for entries, data in comparisons:
        for e in entries:
            b = lookup[(e['configuration'], e['instance'], e['stage'])]
            bc, mc = ({a: x[a] for a in axes} for x in [b, e])
            if bc != mc:
                result['mode_differences'].append({'configuration': e['configuration'], 'instance': e['instance'], 'program': e['program'], 'mode': data['run']['mode'], 'record': e['record'], 'stage': e['stage'], 'behaviour': bc, 'this_mode': mc, 'note': 'Independent comparison against the behaviour retained state.'})
    summary = {'distinct_texts': len(inventory), 'configuration_programs': len(program_keys),
               'tokens_by_class': {c: totals[c] for c in 'PCRSH'},
               'records_checked': len(all_records), 'behaviour_stages': len(result['outcomes']),
               'measurement_stages_compared': sum(r['stages'] for r in all_records if r['mode'] != 'behaviour'),
               'semantic': dict(collections.Counter(e['semantic'] for e in result['outcomes'])),
               'representation': dict(collections.Counter(e['representation'] for e in result['outcomes'])),
               'simplification': dict(collections.Counter(e['simplification'] for e in result['outcomes'] if e['simplification'])),
               'mode_classification_differences': len(result['mode_differences']),
               'store_discrepancy_count': len(store_discrepancies)}
    (OUT / 'absys.json').write_text(json.dumps(result, indent=2) + '\n')
    (OUT / 'checks.json').write_text(json.dumps({'summary': summary, 'records_checked': all_records, 'store_discrepancies': store_discrepancies, 'cost_data': cost_data}, indent=2) + '\n')
    # Final independent exact-coverage validation on the serialized output.
    reread = read_json(OUT / 'absys.json')
    for key, spans in reread['tokens'].items():
        pos = 0
        for span in spans:
            assert span['from'] == pos and span['to'] >= pos
            assert span['class'] in 'PCRSH'
            pos = span['to'] + 1
        assert pos == len(token_rows(key))
    assert len(reread['outcomes']) == 153
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
