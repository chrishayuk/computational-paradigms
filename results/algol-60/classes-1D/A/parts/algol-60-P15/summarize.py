import json, glob, sys, os
root = '~/cp-roles/classifier-1D-A/results/algol-60'
files = sorted(glob.glob(root + '/*/P15/raw*/*.json*'))
for f in files:
    d = json.load(open(f))
    r = d['run']
    print('=====', os.path.relpath(f, root), r['mode'], r['posing'], 'complete', r['complete'], r.get('incomplete_reason'))
    for k in d:
        if k not in ('run', 'stages', 'record_format', 'made_up'):
            print(' top', k, json.dumps(d[k])[:600])
    for s in d['stages']:
        print(' stage', s['stage'], [k for k in s if k not in ('attempts', 'stage')])
        for k in s:
            if k not in ('attempts', 'stage'):
                print('   ', k, json.dumps(s[k])[:400])
        for a in s['attempts']:
            p = a['posed']
            print('  attempt', a['attempt'], 'limit', a['limit_s'], 'how', p['how'], p['reason'], 'replayed', p['replayed'])
            for k in a:
                if k not in ('attempt', 'limit_s', 'posed', 'computations'):
                    print('    ', k, json.dumps(a[k])[:700])
            for c in a['computations']:
                for q in c['queries']:
                    print('    query', q['id'], 'cap', q['cap'], 'ended_by', q['ended_by'], [x['verbatim'] for x in q['answers']])
                es = c['execution_state']
                print('    state', es['states'], 'err', es['error_verbatim'])
                st = c['steps']
                print('    steps', {k: st[k] for k in ('stage', 'restated', 'restart_cost', 'to_first_answer', 'to_end', 'budget_exhausted')}, 'rep', json.dumps(st.get('repeated_work'))[:300])
                for k in c:
                    if k not in ('id', 'queries', 'execution_state', 'steps'):
                        print('     ', k, json.dumps(c[k])[:900])
