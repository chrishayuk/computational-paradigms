import json, sys, glob, os, re
sys.path.insert(0,'.')
from summarize import load, expected
R='~/cp-roles/classifier-1D-A/'
def key(p):
    d=load(p); run=d['run']; res=[]
    for st in d['stages']:
        for at in st['attempts']:
            for c in at['computations']:
                ans=[a['verbatim'] for q in c['queries'] for a in q['answers']]
                if run['problem']=='P13':
                    ex=expected(run['subproblem'],run['parameters']['n'])[0]; ans=['VALID' if a==ex else 'INVALID:'+a[:60] for a in ans]
                e=c['execution_state']['error_verbatim']
                el=e.strip().splitlines()[-1] if e else None
                b=at['observe'].get('bindings') or {}
                bsig={k:(len(v), v[:30], v[-30:]) for k,v in b.items()}
                res.append(dict(stage=st['stage'],attempt=at['attempt'],states=c['execution_state']['states'],answers=ans,err=el,
                    safety=at['safety_limit']['hit'], susp=c['suspended']['at_boundary'], alts=c['alternatives']['at_boundary'],
                    bind=bsig, steps=c['steps']['stage'], print=at['print'][:200] if run['problem']=='P14' else len(at['print'])))
    return run, res, d['harness_faults']
for cfg in ['core','stdlib-concurrency','extended']:
    for prob in ['P13','P14']:
        files=sorted(glob.glob(R+'results/python/%s/%s/raw/*.json*'%(cfg,prob)))
        beh={}
        for p in files:
            if '.behaviour.' in p: run,res,f=key(p); beh[run['instance']]=(p,res)
        for p in files:
            if '.behaviour.' in p: continue
            run,res,f=key(p); bp,bres=beh[run['instance']]
            diffs=[]
            for a,b in zip(res,bres):
                for k in ('states','answers','err','safety','susp','alts','bind','print'):
                    if a[k]!=b[k]: diffs.append((a['stage'],k,b[k],a[k]))
            if len(res)!=len(bres): diffs.append(('n-attempts',len(bres),len(res)))
            print(cfg, run['instance'], run['mode'], os.path.basename(p), 'faults' if f else '', 'SAME' if not diffs else diffs)
