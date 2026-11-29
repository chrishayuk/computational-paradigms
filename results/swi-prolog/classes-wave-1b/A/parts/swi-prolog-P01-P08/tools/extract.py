import json, gzip, sys, os
REPO = '.'
OUT = 'results/swi-prolog/classes-wave-1b/A/parts/swi-prolog-P01-P08'
rows = []
with open(os.path.join(REPO, 'results/VARIANT-STATUS.tsv')) as f:
    hdr = f.readline().rstrip('\n').split('\t')
    for line in f:
        c = line.rstrip('\n').split('\t')
        if c[0] != 'swi-prolog':
            continue
        r = dict(zip(hdr, c))
        if not r['variant'][:3] in ('P01','P02','P03','P04','P05','P06','P07','P08'):
            continue
        rows.append(r)
def load(p):
    p = os.path.join(REPO, 'results', p)
    if p.endswith('.gz'):
        return json.load(gzip.open(p, 'rt'))
    return json.load(open(p))
out = []
for r in rows:
    recs = [x for x in r['records'].replace(';', ' ').replace(',', ' ').split() if x]
    for rp in recs:
        if r['record'] not in ('valid', 'harness fault'):
            continue
        d = load(rp)
        ent = {'line': r, 'record': rp, 'program': d['run']['program']['path'],
               'instance': d['run']['instance'], 'params': d['run']['parameters'],
               'faults': d.get('harness_faults'), 'stages': []}
        for s in d['stages']:
            a = s['attempts'][-1]
            comps = []
            for c in a['computations']:
                qs = [{'answers': [x['verbatim'] for x in q['answers']], 'ended_by': q['ended_by'], 'on': q['collected_on']} for q in c['queries']]
                comps.append({'id': c['id'], 'q': qs, 'states': c['execution_state']['states'],
                              'err': c['execution_state']['error_verbatim'],
                              'susp': c['suspended']['at_boundary'] if c.get('suspended') else None})
            ent['stages'].append({'stage': s['stage'], 'nattempts': len(s['attempts']),
                                  'posed': a['posed']['how'] + '/' + a['posed']['reason'],
                                  'comps': comps, 'observe': a['observe']['raw'] if a.get('observe') else None,
                                  'stdout': a.get('stdout'), 'sep': bool(a.get('separate_run')),
                                  'safety': a['safety_limit']['hit'], 'notes_sep': (a.get('separate_run') or {}).get('notes') if isinstance(a.get('separate_run'), dict) else None})
        out.append(ent)
json.dump(out, open(os.path.join(OUT, 'tools/extract.json'), 'w'), indent=1)
print(len(rows), len(out))
