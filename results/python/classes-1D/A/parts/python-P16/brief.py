import json, sys, glob, os
ROOT='~/cp-roles/classifier-1D-A/'
for cfg in ['core','extended','stdlib-concurrency']:
    for p in sorted(glob.glob(ROOT+f'results/python/{cfg}/P16/raw/*.json')):
        if sys.argv[1] not in p: continue
        r=json.load(open(p))
        row=[cfg, os.path.basename(p).split('.2026')[0], 'F' if r['harness_faults'] else '', str(r['notes'])[:80] if r['notes'] else '']
        for st in r['stages']:
            for at in st['attempts']:
                cs=[]
                for c in at['computations']:
                    ans=[a for qq in c['queries'] for a in qq['answers']]
                    cs.append('%s:%s a%d s%d st%d%s%s'%(c['id'],'/'.join(c['execution_state']['states']),len(ans),c['suspended']['at_boundary'] or 0,c['steps']['stage'] or -1,' BEX' if c['steps']['budget_exhausted'] else '',' ops=%s'%c['problem_operations'] if c.get('problem_operations') else ''))
                fl=[l for l in at['observe']['raw'].split('\n') if 'not to hold' in l]
                fl=fl[0][-60:] if fl else ''
                row.append('S%d.%d[%s|%s|%s|out:%s]'%(st['stage'],at['attempt'],at['posed']['how'],'; '.join(cs),fl,at['stdout'][:60].replace('\n','\\n')))
        print(' '.join(row))
