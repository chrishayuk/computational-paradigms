# Checks python.json: valid JSON, and every token of every text covered by exactly one span.
import json, csv
T = '~/cp-roles/classifier-1D-A/results/python/tokens/'
d = json.load(open('~/cp-roles/classes-1D-A/python-P13-P14/python.json', encoding='utf-8'))
texts = [r[0] for r in csv.reader(open(T + 'TEXTS-1D-P13-P14.tsv'), delimiter='\t')][1:]
assert sorted(texts) == sorted(d['tokens']), (set(texts) ^ set(d['tokens']))
for t in texts:
    n = sum(1 for _ in open(T + t + '.tokens.tsv', encoding='utf-8')) - 1
    cov = [0] * n
    for s in d['tokens'][t]:
        assert s['class'] in 'PCRSH'
        for i in range(s['from'], s['to'] + 1): cov[i] += 1
    assert all(c == 1 for c in cov), t
print('ok:', len(texts), 'texts;', len(d['outcomes']), 'outcomes;', len(d['mode_differences']), 'mode differences')
