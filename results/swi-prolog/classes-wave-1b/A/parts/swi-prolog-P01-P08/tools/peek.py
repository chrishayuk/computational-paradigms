import json, sys, gzip
p = sys.argv[1]
d = json.load(open(p))
print('faults', json.dumps(d.get('harness_faults'), indent=1)[:3000])
print('notes', d.get('notes'))
for s in d['stages']:
    if sys.argv[2:] and str(s['stage']) not in sys.argv[2:]: continue
    for a in s['attempts']:
        print('--- stage', s['stage'], 'attempt', a['attempt'], a['posed'])
        for c in a['computations']:
            print(' answers', [x['verbatim'] for q in c['queries'] for x in q['answers']], [ (q['ended_by'], q['collected_on']) for q in c['queries']])
            print(' state', c['execution_state'])
            print(' susp', c.get('suspended'))
        print(' observe', json.dumps(a.get('observe'))[:1500])
        print(' print', repr(a.get('print'))[:500])
        print(' stdout', repr(a.get('stdout'))[:500], 'stderr', repr(a.get('stderr'))[:800])
        print(' exit', a.get('exit'))
        print(' separate_run', json.dumps(a.get('separate_run'))[:1500])
