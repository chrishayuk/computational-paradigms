#!/usr/bin/env python3
"""Classifier A's checking script for algol-60 P13 and P14 (batch 1D).

Reads the raw records (read-only), parses each stage's verbatim answers,
and compares them with the valid outcomes of problems/13 and problems/14.
Prints one line per stage of every record, as JSON lines, to stdout.
Usage: python3 -I check_records.py REPO_ROOT > summary.jsonl
"""
import gzip, json, os, re, sys

ROOT = sys.argv[1]

def load(p):
    if p.endswith('.gz'):
        with gzip.open(p, 'rt') as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)

def seq(text):
    """Parse '(1, 2, ...)' into a list of ints, or None."""
    m = re.match(r'\s*\((.*)\)\s*$', text, re.S)
    if not m:
        return None
    body = m.group(1).strip()
    if body == '':
        return []
    try:
        return [int(x) for x in re.split(r'\s*,\s*', body.replace('\n', ' ').strip())]
    except ValueError:
        return None

def expected(sub, n, stage):
    if sub.startswith('P13'):
        s = list(range(1, n + 1))
        k = n * (n + 1) // 2
        r = list(range(n, 0, -1))
        return {'P13a': {'s': s}, 'P13b': {'s': s, 'k': k}, 'P13c': {'s': s, 'r': r},
                'P13d': {'s': s, 'r': r}, 'P13e': {'k': k}, 'P13f': {'r': r}}[sub]
    if sub == 'P14b':
        return {'r1': 2, 'r2': 3}
    # P14a / P14c by stage
    table = {1: {}, 2: {}, 3: {'r1': 2}, 4: {'r1': 2}, 5: {'r1': 2, 'r2': 3},
             6: {'r1': 2, 'r2': 3}, 7: {'r1': 2, 'r2': 3, 'r3': 4}}
    return table[stage]

def parse(sub, text):
    """Return a dict of the values the answer denotes, or None if unparseable."""
    t = text
    out = {}
    if sub.startswith('P14'):
        if t.strip() == 'no unknowns':
            return {}
        for name, v in re.findall(r'(r\d+)\s*=\s*(-?\d+)', t):
            out[name] = int(v)
        return out if out else None
    # P13
    m = re.search(r'k\s*=\s*(-?\d+)', t)
    if m:
        out['k'] = int(m.group(1))
    m = re.search(r's\s*=\s*(\([^)]*\))', t, re.S)
    if m:
        out['s'] = seq(m.group(1))
    m = re.search(r'r\s*=\s*(\([^)]*\))', t, re.S)
    if m:
        out['r'] = seq(m.group(1))
    return out if out else None

def main():
    for conf in ('report', 'x1', 'x1sim'):
        for prob in ('P13', 'P14'):
            d = os.path.join(ROOT, 'results/algol-60', conf, prob)
            for sub in sorted(os.listdir(d)):
                rd = os.path.join(d, sub)
                if not os.path.isdir(rd):
                    continue
                for fn in sorted(os.listdir(rd)):
                    if not (fn.endswith('.json') or fn.endswith('.json.gz')):
                        continue
                    p = os.path.join(rd, fn)
                    r = load(p)
                    run = r['run']
                    n = run['parameters'].get('n')
                    subp = run['subproblem']
                    for st in r['stages']:
                        k = st['stage']
                        for at in st['attempts']:
                            c = at['computations'][0]
                            ans = [a['verbatim'] for q in c['queries'] for a in q['answers']]
                            parsed = [parse(subp, a) for a in ans]
                            exp = expected(subp, n, k)
                            match = None
                            if parsed:
                                match = all(pa == exp for pa in parsed) if all(pa is not None for pa in parsed) else False
                            es = c['execution_state']
                            rec = {
                                'record': os.path.relpath(p, ROOT), 'conf': conf, 'instance': run['instance'],
                                'mode': run['mode'], 'stage': k, 'attempt': at['attempt'],
                                'posed': at['posed']['how'], 'reason': at['posed']['reason'],
                                'n_answers': len(ans), 'answers_match_valid': match,
                                'answer_lengths': [len(a) for a in ans],
                                'answer_head': [a[:80] for a in ans],
                                'ended_by': [q['ended_by'] for q in c['queries']],
                                'states': es['states'], 'error': (es.get('error_verbatim') or '')[:300],
                                'budget_exhausted': c['steps'].get('budget_exhausted'),
                                'steps_stage': c['steps'].get('stage'), 'restated': c['steps'].get('restated'),
                                'restart_cost': c['steps'].get('restart_cost'),
                                'ops': c.get('problem_operations'),
                                'observe': (at['observe'].get('raw') or '')[:400],
                                'bindings': at['observe'].get('bindings'),
                                'safety': at['safety_limit'], 'exit': at['exit'],
                                'wall': at.get('wall_time_s'), 'cpu': at.get('cpu_time_s'), 'rss': at.get('max_rss_kb'),
                                'stderr_tail': (at.get('stderr') or '')[-300:],
                                'manual_actions': at.get('manual_actions'),
                                'harness_faults': r.get('harness_faults'),
                                'store': {q: v for q, v in ((at.get('store') or {}).get('quantities') or {}).items()},
                                'notes_n': len(at.get('notes') or []),
                            }
                            print(json.dumps(rec))

main()
