import json, sys, re, glob
sys.path.insert(0,'.')
from summarize import load, expected
R='~/cp-roles/classifier-1D-A/'
def errtail(e):
    if not e: return None
    lines=[l for l in e.strip().splitlines()]
    fns=re.findall(r'line (\d+), in (\w+)', e)
    return (lines[-1][:150], fns[-1] if fns else None)
for p in sys.argv[1:]:
    d=load(p); run=d['run']
    for st in d['stages']:
        for at in st['attempts']:
            for c in at['computations']:
                ans=[a['verbatim'] for q in c['queries'] for a in q['answers']]
                m=None
                if run['problem']=='P13':
                    ex=expected(run['subproblem'],run['parameters']['n'])[0]; m=[a==ex for a in ans]
                print(run['configuration'], run['instance'], run['mode'], 'st%d.a%d'%(st['stage'],at['attempt']), at['posed']['how'],
                      c['execution_state']['states'], 'steps',c['steps']['stage'], 'exh',c['steps']['budget_exhausted'],
                      'ans',m if m is not None else [x[:80] for x in ans], 'err',errtail(c['execution_state']['error_verbatim']),
                      'alts',c['alternatives']['at_boundary'],c['alternatives']['at_budget'],c['alternatives']['by_type'],
                      'susp',c['suspended']['at_boundary'], 'safety',at['safety_limit']['hit'],at['safety_limit']['action'],
                      'cpu',at.get('cpu_time_s'),'rss',at.get('max_rss_kb'),'ops',c['problem_operations'],
                      'store',{k:(v.get('at_boundary'),v.get('peak')) if isinstance(v,dict) else v for k,v in (at['store'].get('quantities') or {}).items()},
                      'faults',d['harness_faults'], 'notes', at['notes'][:3])
