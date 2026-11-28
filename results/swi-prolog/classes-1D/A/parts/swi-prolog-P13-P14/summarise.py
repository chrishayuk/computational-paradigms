import json, glob, os, sys, gzip
ROOT='~/cp-roles/classifier-1D-A'
out=[]
for f in sorted(glob.glob(ROOT+'/results/swi-prolog/*/P1[34]/raw/*.json*')):
    op = gzip.open if f.endswith('.gz') else open
    with op(f,'rt') as fh: r=json.load(fh)
    run=r['run']
    for st in r['stages']:
        for at in st['attempts']:
            for c in at['computations']:
                q=c['queries']
                ans=[a['verbatim'] for qq in q for a in qq['answers']]
                print('|'.join(map(str,[run['configuration'],run['instance'],os.path.basename(run['program']['path']),run['mode'],os.path.basename(f),
                  st['stage'],at['attempt'],at['posed']['how'],at['posed']['reason'],len(ans),
                  [qq['ended_by'] for qq in q],[qq.get('collected_on') for qq in q],c['execution_state']['states'],(c['execution_state']['error_verbatim'] or '')[:150].replace('\n',' '),
                  c['steps']['restated'],c['steps']['budget'],c['steps']['budget_exhausted'],c['suspended']['at_boundary'],
                  at['safety_limit']['hit'],at['safety_limit']['action'],len(at['observe']['raw'] or ''),
                  r['harness_faults'],len(ans[0]) if ans else 0,at['cpu_time_s'],at['max_rss_kb']])))
