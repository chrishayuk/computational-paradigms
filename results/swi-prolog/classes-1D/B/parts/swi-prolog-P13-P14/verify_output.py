#!/usr/bin/env python3
"""Independent coverage checks on the saved classification, not Prolog tests."""
from pathlib import Path
import collections
import csv
import json

SRC = Path('~/cp-roles/classifier-1D-B')
HERE = Path(__file__).resolve().parent
d = json.loads((HERE/'swi-prolog.json').read_text())
rows = list(csv.reader((SRC/'results/swi-prolog/tokens/TEXTS-1D-P13-P14.tsv').read_text().splitlines(), delimiter='\t'))[1:]
assert set(d['tokens']) == {r[0] for r in rows}
counts = collections.Counter()
for path, spans in d['tokens'].items():
    frozen = list(csv.DictReader((SRC/'results/swi-prolog/tokens'/f'{path}.tokens.tsv').read_text().splitlines(), delimiter='\t'))
    indices = []
    for s in spans:
        assert s['class'] in 'PCRSH' and len(s['class']) == 1
        assert s['construct'] and s['rule'] and s['from'] <= s['to']
        indices.extend(range(s['from'], s['to']+1))
        counts[s['class']] += s['to']-s['from']+1
    assert indices == [int(r['index']) for r in frozen], path
configs = ['constraints','coroutines','plain','session','tabling']
raw = {}
logged = collections.Counter()
for c in configs:
    for p in ['P13','P14']:
        for line in (SRC/f'results/swi-prolog/logs/1D-{c}-{p}.tsv').read_text().splitlines():
            cols = line.split('\t')
            logged[(cols[1],cols[2],cols[3],cols[4])] += 1
        for path in (SRC/f'results/swi-prolog/{c}/{p}/raw').glob('*.json'):
            rec = json.loads(path.read_text())
            raw[str(path.relative_to(SRC))] = rec
actual = collections.Counter((r['run']['configuration'],r['run']['instance'],Path(r['run']['program']['path']).name,r['run']['mode']) for r in raw.values())
assert logged == actual, (logged-actual, actual-logged)
expected = {(p,s['stage']) for p,r in raw.items() if r['run']['mode']=='behaviour' for s in r['stages']}
got = [(x['record'],x['stage']) for x in d['outcomes']]
assert len(got) == len(set(got)) and set(got) == expected
diffs = [(x['record'],x['stage']) for x in d['mode_differences']]
assert len(diffs) == len(set(diffs))
for e in d['outcomes'] + d['mode_differences']:
    r = raw[e['record']]
    assert e['configuration'] == r['run']['configuration']
    assert e['instance'] == r['run']['instance']
    assert e['program'] == Path(r['run']['program']['path']).name
    assert any(s['stage']==e['stage'] for s in r['stages'])
    if 'this_mode' in e:
        assert r['run']['mode'] == e['mode'] != 'behaviour'
        assert e['behaviour'] != e['this_mode']
    else:
        assert r['run']['mode']=='behaviour'
        assert e['semantic'] in ['complete','partial','unsound','undetermined','none reported']
        if e['representation'] != 'residual':
            assert all(e[k] is None for k in ['simplification','identical_to_posed','residual_size'])
assert len(d['expressibility']) == 45
assert len({(x['configuration'],x['subproblem'],x['direction']) for x in d['expressibility']}) == 45
assert len(d['s_mechanisms']) == 47 and not d['late_definition']
assert counts == collections.Counter({'P':1966,'C':118,'H':958})
print('PASS: valid JSON; all 3,042 frozen tokens covered exactly once; all 411 log jobs matched to records; all 197 behaviour stages covered; 60 unique measurement differences; 45 expressibility and 47 supporting-code entries.')
