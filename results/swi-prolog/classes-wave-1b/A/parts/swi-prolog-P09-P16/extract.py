#!/usr/bin/env python3
"""Compact summary of each variant record named by status.tsv (swi-prolog,
P09-P16, record valid). Reads only the records the status file names."""
import json, gzip, os, sys

ROOT = './results/'
OUT = os.path.dirname(os.path.abspath(__file__))


def load(path):
    p = ROOT + path
    if not os.path.exists(p) and os.path.exists(p + '.gz'):
        p = p + '.gz'
    if p.endswith('.gz'):
        with gzip.open(p, 'rt') as f:
            return json.load(f), p
    with open(p) as f:
        return json.load(f), p


def short(v, n=400):
    s = v if isinstance(v, str) else json.dumps(v)
    return s if len(s) <= n else s[:n] + '...[%d chars]' % len(s)


def main():
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(OUT, 'status.tsv'))]
    hdr, rows = rows[0], rows[1:]
    out = []
    filt = sys.argv[1] if len(sys.argv) > 1 else ''
    for r in rows:
        r = dict(zip(hdr, r))
        if r['record'] != 'valid' and r['record'] != 'harness fault':
            continue
        if filt and not r['variant'].startswith(filt):
            continue
        d, p = load(r['records'])
        out.append('=== %s %s %s %s %s' % (r['variant'], r['configuration'], r['instance'], r['program'], r['records']))
        out.append('  posing=%s complete=%s faults=%s' % (d['run'].get('posing'), d['run'].get('complete'), short(d.get('harness_faults'), 300)))
        for st in d['stages']:
            for a in st['attempts']:
                out.append('  stage %s attempt %s posed=%s' % (st['stage'], a['attempt'], a['posed']['how']))
                for c in a.get('computations', []):
                    es = c['execution_state']
                    out.append('    comp %s states=%s err=%s' % (c['id'], es['states'], short(es.get('error_verbatim'), 200)))
                    for q in c['queries']:
                        ans = [x['verbatim'] for x in q['answers']]
                        out.append('      q %s cap=%s ended=%s n=%d answers=%s' % (q['id'], q['cap'], q['ended_by'], len(ans), short(ans, 600)))
                    out.append('      susp=%s' % short((c.get('suspended') or {}).get('items'), 200))
                ob = a.get('observe') or {}
                out.append('    obs.raw: %s' % short(ob.get('raw'), 500))
                for k in ('stdout', 'stderr', 'effects', 'notes', 'manual_actions'):
                    if a.get(k):
                        out.append('    %s: %s' % (k, short(a[k], 500)))
                if a.get('safety_limit', {}).get('hit'):
                    out.append('    SAFETY: %s' % short(a['safety_limit']))
            for k in st:
                if k not in ('stage', 'attempts'):
                    out.append('  st.%s: %s' % (k, short(st[k], 500)))
        for k in d:
            if k not in ('run', 'stages', 'record_format', 'harness_faults', 'notes', 'manual_actions'):
                out.append('  top.%s: %s' % (k, short(d[k], 1500)))
    print('\n'.join(out))


main()
